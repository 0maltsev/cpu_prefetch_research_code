"""Real C++/Python local checkpoint IPC over constructed original captures."""
import argparse
from contextlib import contextmanager
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_checkpoint_channel_v1 as wire
import stage18_live_retention_v1 as retention
import test_stage18_session_archive_v1 as fixtures

PYTHON_PEER=r'''
import array,os,socket,sys,threading,time
from pathlib import Path
s=socket.socket(fileno=int(sys.argv[1]))
if sys.argv[3]!='-':
    def wait():
        os.read(int(sys.argv[4]),1)
        time.sleep(.3)
    t=threading.Thread(target=wait);t.start()
    Path(sys.argv[3]).write_text('READY');t.join()
raw=Path(sys.argv[2]).read_bytes()
if sys.argv[5]=='rights':
    fd=os.open('/dev/null',os.O_RDONLY)
    s.sendmsg([raw],[(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array('i',[fd]))]);os.close(fd)
else:s.send(raw)
try:s.recv(8192)
except OSError:pass
'''


class ChannelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):fixtures.LiveAnalysisTests.setUpClass.__func__(cls)

    def setUp(self):
        self.case=fixtures.LiveAnalysisTests('test_original_unresolved_without_final_cleanup_or_custody')
        self.addCleanup(self.case.doCleanups);self.case.setUp()
        self.feedback=self.case.base/'feedback';self.feedback.mkdir(mode=0o700)

    def scope(self):
        owner=self.case.fixture.case.owner;start=time.monotonic_ns()-10**9
        return dict(session_id='SOFTWARE-D437-CHANNEL',declaration_sha256=owner._declaration_sha,
            exact_request_sha256='1'*64,program_scope_sha256='2'*64,source_bank_report_sha256=owner._report_sha,
            window_start_monotonic_ns=start,window_end_monotonic_ns=start+wire.CAP_NS)

    def fixture(self,pair):
        cp=self.case.checkpoint;row=cp['prospective_capture'];producer=cp['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][1]['producer']
        return dict(data_kind='SOFTWARE_STAGE18_CHECKPOINT_PEER',scope=self.scope(),
            identity=dict(execution_ordinal=0,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],prospective_capture_sha256=wire.live.checkpoint.family.sha(row)),
            checkpoint=dict(self.case.checkpoint_ref),native_outcome=dict(native_complete=True,measurement_offered=producer['attempted'],measurement_accepted=producer['accepted'],measurement_full=producer['full']),
            deadline_monotonic_ns=pair.deadline_ns)

    def request(self,f):
        binding=dict(f['scope'],**f['identity'],checkpoint_sha256=f['checkpoint']['sha256'])
        return dict(schema_version=wire.REQUEST,binding=binding,deadline_monotonic_ns=f['deadline_monotonic_ns'],
            checkpoint={k:f['checkpoint'][k] for k in ('file_name','size_bytes','sha256')},native_outcome=f['native_outcome'],execution_authority=False)

    @contextmanager
    def running(self,f,*,python_raw=None,rights=False,busy=False,changes=None,parent_type=wire.CheckpointParent):
        parent_socket,worker_socket=wire.create_channel();process=owned=parent=None;directory=None;gate_read=gate_write=None
        path=self.case.base/('request.json' if python_raw is not None else 'peer.json')
        path.write_bytes(python_raw if python_raw is not None else wire.live.checkpoint.custody.archive.canonical(f))
        try:
            passed=[worker_socket.fileno()]
            if python_raw is None:
                command=[str(self.peer),str(worker_socket.fileno()),str(os.getpid()),str(path)]
            else:
                ready='-';gate='0'
                if busy:
                    gate_read,gate_write=os.pipe2(os.O_CLOEXEC);passed.append(gate_read)
                    ready=str(self.case.base/'thread-ready');gate=str(gate_read)
                command=[sys.executable,'-B','-c',PYTHON_PEER,str(worker_socket.fileno()),str(path),ready,gate,'rights' if rights else 'plain']
            process=subprocess.Popen(command,pass_fds=passed,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            worker_socket.close()
            if busy:
                os.close(gate_read);gate_read=None;end=time.monotonic()+5
                while not Path(ready).exists() and time.monotonic()<end:time.sleep(.005)
                self.assertTrue(Path(ready).exists())
            owned=wire.PinnedWorker(process.pid);directory=os.open(self.case.root,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
            settings=dict(worker=owned,original_root=self.case.root,directory_fd=directory,scope=f['scope'],declaration=self.case.fixture.case.declaration,
                maximum_checkpoint_bytes=1024**2,maximum_retention_ns=wire.CAP_NS)
            settings.update(changes or {})
            parent=parent_type(parent_socket,**settings);parent_socket.close()
            if busy:os.write(gate_write,b'G');os.close(gate_write);gate_write=None
            yield parent,process
        finally:
            if parent is not None:parent.close()
            parent_socket.close();worker_socket.close()
            for fd in (directory,gate_read,gate_write):
                if fd is not None:os.close(fd)
            if process is not None:
                try:process.communicate(timeout=5)
                except subprocess.TimeoutExpired:process.kill();process.communicate(timeout=5)
            if owned is not None:owned.close()

    def retained(self,pair,f):
        return retention.retain_capture(self.case.root,feedback_root=self.feedback,scope=f['scope'],analysis_arguments=self.case.args(pair),
            maximum_record_bytes=8*1024**2,maximum_record_nodes=500000,maximum_total_metadata_bytes=32*1024**2,reserve_bytes=0)

    def complete(self,full=False):
        if full:self.case.load_capture(full=True)
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair)
            with self.running(f) as (parent,process):
                pending=parent.receive(deadline_ns=pair.deadline_ns)
                self.assertEqual(pending.ordinal,0)
                with self.retained(pair,f) as kept:
                    ack=parent.acknowledge(kept,deadline_ns=pending.deadline_ns)
                    output,error=process.communicate(timeout=10)
                    self.assertEqual(process.returncode,0,error.decode())
                    result=json.loads(output)
                    self.assertEqual(result['receipt'],asdict(kept.receipt))
                    stored=json.loads((self.feedback/kept.receipt.file_name).read_bytes())
                    self.assertEqual(result['receipt_schema_identity'],stored['schema_version'])
                    self.assertEqual(result['receipt_role'],'STAGE18_LIVE_RETENTION')
                    self.assertEqual(result['receipt_media_type'],'application/json')
                self.assertEqual(parent.ordinal,1);self.assertEqual(parent.stopped,full)
                self.assertFalse(parent.failed)
        self.assertTrue(result['retained']);self.assertEqual(result['primary_gate'],'UNRESOLVED')
        self.assertEqual(result['analyzed_capture']['measurement_full'],int(full))
        self.assertEqual(result['stopped'],full);self.assertEqual(result['next_ordinal'],1)
        self.assertFalse(result['native_capture_executed']);self.assertFalse(result['execution_authority'])
        self.assertFalse(ack['final_custody_verified']);self.assertFalse(ack['raw_release_authority'])
        self.assertEqual(len(list(self.case.root.iterdir())),7)
        self.assertEqual(len(list(self.feedback.iterdir())),2)

    def test_cpp_peer_accepts_only_owned_durable_unresolved_feedback(self):self.complete()
    def test_cpp_peer_preserves_full_and_stops_without_promoting_primary_gate(self):self.complete(full=True)

    def test_unowned_receipt_cannot_acknowledge(self):
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair)
            with self.running(f) as (parent,process):
                parent.receive(deadline_ns=pair.deadline_ns)
                with self.assertRaises(wire.Error):parent.acknowledge({},deadline_ns=pair.deadline_ns)
                self.assertTrue(parent.stopped);self.assertTrue(parent.failed)
                process.communicate(timeout=5);self.assertNotEqual(process.returncode,0)
        self.assertEqual(list(self.feedback.iterdir()),[])

    def test_mutated_retention_receipt_withholds_ack_and_preserves_evidence(self):
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair)
            with self.running(f) as (parent,process):
                parent.receive(deadline_ns=pair.deadline_ns)
                with self.retained(pair,f) as kept:
                    path=self.feedback/kept.receipt.file_name
                    os.chmod(path,0o600);path.write_bytes(path.read_bytes()+b' ');os.chmod(path,0o400)
                    with self.assertRaises((wire.Error,retention.Error)):parent.acknowledge(kept,deadline_ns=pair.deadline_ns)
                    self.assertTrue(parent.failed)
                    process.communicate(timeout=5);self.assertNotEqual(process.returncode,0)
        self.assertEqual(len(list(self.case.root.iterdir())),7)
        self.assertEqual(len(list(self.feedback.iterdir())),2)

    def test_malformed_scope_checkpoint_deadline_and_authority_stop_before_publication(self):
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair);original=self.request(f)
            for kind in ('scope','checkpoint','deadline','authority'):
                message=json.loads(json.dumps(original))
                if kind=='scope':message['binding']['source_bank_report_sha256']='0'*64
                if kind=='checkpoint':message['checkpoint']['sha256']='0'*64
                if kind=='deadline':message['deadline_monotonic_ns']=1
                if kind=='authority':message['execution_authority']=True
                raw=wire.live.checkpoint.custody.archive.canonical(message)
                with self.subTest(kind=kind),self.running(f,python_raw=raw) as (parent,process):
                    with self.assertRaises(wire.Error):parent.receive(deadline_ns=pair.deadline_ns)
                    self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
                    process.communicate(timeout=5)
        self.assertEqual(list(self.feedback.iterdir()),[])

    def test_noncanonical_and_descriptor_bearing_requests_are_rejected_without_leaks(self):
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair);canonical=wire.live.checkpoint.custody.archive.canonical(self.request(f))
            for raw,rights in ((b' '+canonical,False),(canonical,True)):
                before=len(os.listdir('/proc/self/fd'))
                with self.subTest(rights=rights),self.running(f,python_raw=raw,rights=rights) as (parent,process):
                    with self.assertRaises(wire.Error):parent.receive(deadline_ns=pair.deadline_ns)
                    process.communicate(timeout=5)
                self.assertEqual(len(os.listdir('/proc/self/fd')),before)

    def test_constructor_and_wait_allow_busy_worker_until_checkpoint(self):
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair);raw=wire.live.checkpoint.custody.archive.canonical(self.request(f))
            with self.running(f,python_raw=raw,busy=True) as (parent,process):
                pending=parent.receive(deadline_ns=pair.deadline_ns)
                self.assertEqual(pending.native_observation['task_ids'],[process.pid])
                self.assertFalse(parent.failed)

    def test_pending_request_cannot_be_received_again(self):
        with self.case.fixture.pair() as pair:
            f=self.fixture(pair)
            with self.running(f) as (parent,process):
                parent.receive(deadline_ns=pair.deadline_ns)
                with self.assertRaises(wire.Error):parent.receive(deadline_ns=pair.deadline_ns)
                self.assertTrue(parent.failed);process.communicate(timeout=5)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--native-peer',type=Path,required=True)
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    args,remaining=parser.parse_known_args();ChannelTests.peer=args.native_peer.resolve(strict=True)
    for name,value in vars(args).items():
        if name!='native_peer':setattr(fixtures.previous.previous.cold.NativeJoinColdTests,name,value)
    unittest.main(argv=[sys.argv[0],*remaining])
