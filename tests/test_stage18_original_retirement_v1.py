"""D445 real Linux FD/mmap censuses and owned D444 SOFTWARE integration."""
import argparse
from contextlib import contextmanager
from dataclasses import replace
import json
import mmap
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_original_retirement_v1 as retirement

CHILD='''import mmap,os,sys,threading
stream=mapping=thread=None
event=threading.Event()
print('READY',flush=True)
for line in sys.stdin:
 command=line.strip()
 if command=='open':stream=open(sys.argv[1],'rb')
 elif command=='map':
  stream=open(sys.argv[1],'rb');mapping=mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ);stream.close();stream=None
 elif command=='thread':
  thread=threading.Thread(target=event.wait);thread.start()
 elif command=='close':
  if mapping is not None:mapping.close();mapping=None
  if stream is not None:stream.close();stream=None
  if thread is not None:event.set();thread.join();thread=None
 elif command=='exit':break
 print('DONE',flush=True)
'''


@contextmanager
def child(path):
    worker=subprocess.Popen([sys.executable,'-B','-c',CHILD,str(path)],stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,close_fds=True)
    try:
        if worker.stdout.readline()!='READY\n':raise AssertionError('software observer child did not start')
        yield worker
    finally:
        if worker.poll() is None:
            worker.stdin.write('close\nexit\n');worker.stdin.flush()
        try:worker.communicate(timeout=10)
        except subprocess.TimeoutExpired:worker.kill();worker.communicate();raise


def command(worker,value):
    worker.stdin.write(value+'\n');worker.stdin.flush()
    if worker.stdout.readline()!='DONE\n':raise AssertionError('software observer child failed command')


class KernelTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(prefix='d445-software-');self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'original';self.path.write_bytes(b'original software bytes')
        s=self.path.stat();self.targets=frozenset({(s.st_dev,s.st_ino)})
        self.limits=retirement.Limits(4096,1024**2,time.monotonic_ns()+60*10**9)

    def observe(self,pid,children=(),**changes):
        return retirement.observe_process(pid,targets=self.targets,
            expected_start_ticks=retirement._identity(pid)[1],allowed_children=children,
            limits=replace(self.limits,**changes))

    def test_self_and_native_closed_aliases_have_actual_census(self):
        with child(self.path) as worker:
            p=self.observe(os.getpid(),(worker.pid,));n=self.observe(worker.pid)
            for record in (p,n):
                self.assertGreater(record['fd_count'],0);self.assertGreater(record['map_bytes'],0)
                self.assertEqual(record['original_aliases_observed'],0)
                self.assertEqual(len(record['maps_sha256']),64)

    def test_parent_descriptor_alias_is_rejected(self):
        with self.path.open('rb') as stream:
            with self.assertRaisesRegex(retirement.Error,'descriptor alias'):self.observe(os.getpid())
            os.fstat(stream.fileno())

    def test_parent_mapping_survives_closed_descriptor_and_is_rejected(self):
        with self.path.open('rb') as stream:mapping=mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ)
        try:
            # mmap may own an internal duplicate descriptor as well; trackfd=False
            # removes that duplicate, proving the maps route independently.
            mapping.close()
            with self.path.open('rb') as stream:mapping=mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ,trackfd=False)
            with self.assertRaisesRegex(retirement.Error,'mapping alias'):self.observe(os.getpid())
        finally:mapping.close()

    def test_native_descriptor_and_closed_fd_mapping_are_rejected(self):
        with child(self.path) as worker:
            command(worker,'open')
            with self.assertRaisesRegex(retirement.Error,'descriptor alias'):self.observe(worker.pid)
            command(worker,'close');command(worker,'map')
            # CPython mmap owns a duplicate fd unless trackfd=False; isolate the
            # maps checker too so a surviving descriptor cannot mask this route.
            with self.assertRaisesRegex(retirement.Error,'alias'):self.observe(worker.pid)
            with self.assertRaisesRegex(retirement.Error,'mapping alias'):
                retirement._maps(worker.pid,self.targets,self.limits)
            command(worker,'close');self.observe(worker.pid)

    def test_task_children_identity_and_bounds_fail_closed(self):
        with child(self.path) as worker:
            with self.assertRaisesRegex(retirement.Error,'children'):self.observe(os.getpid())
            command(worker,'thread')
            with self.assertRaisesRegex(retirement.Error,'threads'):self.observe(worker.pid)
            command(worker,'close')
            with self.assertRaisesRegex(retirement.Error,'FD census'):self.observe(worker.pid,maximum_fd_entries=1)
            with self.assertRaisesRegex(retirement.Error,'mapping census'):self.observe(worker.pid,maximum_maps_bytes=1)
            with self.assertRaisesRegex(retirement.Error,'unexpired'):self.observe(worker.pid,deadline_ns=time.monotonic_ns()-1)
            with self.assertRaisesRegex(retirement.Error,'identity'):
                retirement.observe_process(worker.pid,targets=self.targets,expected_start_ticks=0,
                    allowed_children=(),limits=self.limits)

    def test_disappearing_fd_and_unreadable_maps_do_not_become_clear(self):
        real=retirement.os.stat
        def missing(path,*args,**kwargs):
            if kwargs.get('dir_fd') is not None:raise FileNotFoundError('injected descriptor race')
            return real(path,*args,**kwargs)
        with patch.object(retirement.os,'stat',side_effect=missing),self.assertRaises(FileNotFoundError):self.observe(os.getpid())
        real_open=retirement.os.open
        def blocked(path,*args,**kwargs):
            if str(path).endswith('/maps'):raise PermissionError('injected proc refusal')
            return real_open(path,*args,**kwargs)
        with patch.object(retirement.os,'open',side_effect=blocked),self.assertRaises(PermissionError):self.observe(os.getpid())

    def test_invalid_limits_and_empty_targets_are_rejected(self):
        for value in (0,-1,True,1048577):
            with self.subTest(value=value),self.assertRaises(ValueError):
                retirement.Limits(value,1024,self.limits.deadline_ns).check()
        with self.assertRaisesRegex(retirement.Error,'physical'):
            retirement.observe_process(os.getpid(),targets=[],expected_start_ticks=1,allowed_children=(),limits=self.limits)

    def test_primary_read_failure_is_retained_when_close_also_fails(self):
        primary=OSError('original proc read failure');close=os.close
        def failed_close(fd):
            close(fd);raise OSError('secondary close failure')
        with patch.object(retirement.os,'read',side_effect=primary),patch.object(retirement.os,'close',side_effect=failed_close):
            with self.assertRaises(OSError) as caught:retirement._maps(os.getpid(),self.targets,self.limits)
        self.assertIs(caught.exception,primary)
        self.assertTrue(any('secondary close failure' in n for n in primary.__notes__))


class IntegrationTests(unittest.TestCase):
    options=None

    @classmethod
    def setUpClass(cls):
        if cls.options is None:raise unittest.SkipTest('explicit codec library paths required')
        from test_stage18_encoded_retention_v1 import EncodedRetentionTests
        cls.fixture_type=EncodedRetentionTests;cls.fixture_type.options=cls.options
        cls.fixture_type.setUpClass();cls.addClassCleanup(cls.fixture_type.doClassCleanups)

    def test_owned_capture_probe_rechecks_real_aliases_and_latches_failure(self):
        case=self.fixture_type();case.setUp();self.addCleanup(case.doCleanups)
        with case.fixture.pair() as pair,case.owned(pair) as store:
            capture=case.retain(pair,store)
            path=case.root/'s18-e0-warmup-producer.bin'
            with child(path) as worker:
                with _pinned(worker.pid) as pinned:
                    limits=retirement.Limits(4096,1024**2,pair.deadline_ns)
                    probe=retirement.RetirementProbe(capture,worker=pinned,limits=limits)
                    before={p.name:p.read_bytes() for p in case.root.iterdir()}
                    first=probe.observe();second=probe.observe()
                    self.assertEqual(first['checkpoint_binding'],capture.snapshot()['checkpoint_binding'])
                    self.assertEqual(second['targets'],first['targets']);self.assertEqual(len(first['targets']),7)
                    self.assertTrue(first['both_processes_original_aliases_clear'])
                    for flag in retirement.FALSE_FLAGS:self.assertIs(first[flag],False)
                    schema=json.loads((ROOT/'config/schemas/stage18-original-retirement-v1.schema.json').read_bytes())
                    Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema);validator.validate(first)
                    for flag in retirement.FALSE_FLAGS:
                        self.assertTrue(list(validator.iter_errors(dict(first,**{flag:True}))))
                    if output:=os.environ.get('D445_SOFTWARE_EVIDENCE_DIRECTORY'):
                        destination=Path(output);destination.mkdir(mode=0o700,parents=True,exist_ok=False)
                        (destination/'observation.json').write_text(json.dumps(first,indent=2,sort_keys=True)+'\n')
                    held=case.root/'quarantined-software-original'
                    path.rename(held)
                    try:self.assertEqual(probe.observe()['targets'],first['targets'])
                    finally:held.rename(path)
                    first['targets'].clear();self.assertEqual(len(probe.observe()['targets']),7)
                    errors=[]
                    thread=threading.Thread(target=lambda:_capture_error(probe,errors));thread.start();thread.join()
                    self.assertEqual(len(errors),1);probe.observe()
                    command(worker,'map')
                    with self.assertRaisesRegex(retirement.Error,'alias'):probe.observe()
                    command(worker,'close')
                    with self.assertRaisesRegex(retirement.Error,'stopped'):probe.observe()
                    self.assertEqual({p.name:p.read_bytes() for p in case.root.iterdir()},before)

    def test_historical_json_cannot_construct_probe(self):
        with self.assertRaisesRegex(retirement.Error,'actual live'):
            retirement.RetirementProbe({},worker=None,limits=retirement.Limits(1,1,1))


@contextmanager
def _pinned(pid):
    worker=retirement.PinnedWorker(pid)
    try:yield worker
    finally:worker.close()


def _capture_error(probe,errors):
    try:probe.observe()
    except ValueError as error:errors.append(str(error))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path)
    options,remaining=parser.parse_known_args()
    if all(getattr(options,k) is not None for k in vars(options)):IntegrationTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
