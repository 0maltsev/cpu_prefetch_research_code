"""Real sealed SOFTWARE ELF/pidfd/subreaper transport, no clock measurements.

Run the integration cases on a root Linux software-test host with procfs namespace
access. Systemd, cgroup/sysctl/MSR discovery are explicit temporary-file doubles.
The endpoint is never a production helper or scientific qualification result.
"""
import argparse
from contextlib import ExitStack
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools'),str(R/'tests')]
import stage18_demo_clocks_v1 as clocks
import test_stage18_demo_platform_v1 as fixtures

REAL_MODEL=clocks.supervisor.ProcfsIdentityModel
REAL_AFFINITY=os.sched_setaffinity


class ClockTests(unittest.TestCase):
    endpoint=None

    def setUp(self):
        self.f=fixtures.PlatformTests('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.stack=ExitStack();self.addCleanup(self.stack.close);self.parent=os.getpid()
        self.stack.enter_context(patch.object(clocks,'ROOT',self.f.root/'clock-qualification'))
        self.stack.enter_context(patch.object(clocks.platform,'ROOT',self.f.root/'compaction'))
        self.stack.enter_context(patch.object(clocks.supervisor,'ProcfsIdentityModel',REAL_MODEL))
        self.stack.enter_context(patch.object(os,'sched_setaffinity',REAL_AFFINITY))
        self.stack.enter_context(patch.object(clocks.platform,'_membership',side_effect=lambda pid:
            '/'+clocks.platform.UNIT if pid==self.parent else '/'+clocks.platform.isolation.UNIT+'/reserved'))
        self.stack.enter_context(patch.object(clocks.method.compaction,'_membership',
            return_value='/'+clocks.platform.isolation.UNIT+'/reserved'))
        self.real_place=clocks._place;self.stack.enter_context(patch.object(clocks,'_place',side_effect=self.place))
        raw=self.endpoint.read_bytes();self.image=clocks.runtime.ImageBinding(self.endpoint,len(raw),hashlib.sha256(raw).hexdigest())
        self.owner=None

    def place(self,entry):
        try:self.real_place(dict(entry,controller_cpu=min(os.sched_getaffinity(0))))
        finally:(self.f.cg/'cgroup.procs').write_text('') # emulate kernel removal in the file-backed cgroup double

    def prepare(self,image=None):
        self.owner=self.f.prepare({role:image or self.image if role in ('near','far') else self.f.image for role in clocks.platform.ROLES})
        return self.owner

    def qualify(self,**kwargs):
        if self.owner is None:self.prepare()
        return clocks.qualify_clocks(platform_owner=self.owner,deadline_ns=kwargs.get('deadline_ns',time.monotonic_ns()+300*10**9))

    def mode(self,value):(self.f.root/'test-mode').write_text(value)

    def result(self,pair):return json.loads((clocks.ROOT/pair/'result.json').read_bytes())

    def test_real_sealed_helpers_order_reap_and_bind_only_demo_clock_subset(self):
        live=self.qualify();proof=live.proof();self.assertTrue(proof['clock_pairs_qualified'])
        self.assertEqual(self.owner.environment._roles,['near','far'])
        self.assertEqual(proof['binding_scope'],self.f.f.scope)
        self.assertEqual(proof['binding_scope']['window_end_monotonic_ns']-proof['binding_scope']['window_start_monotonic_ns'],345600*10**9)
        for flag in clocks.FLAGS:self.assertFalse(proof[flag])
        for pair in ('near','far'):
            row=self.result(pair);self.assertEqual(row['status'],'CLOCK_PAIR_QUALIFIED')
            self.assertTrue(row['cleanup']['leader_reaped'] and row['cleanup']['process_group_gone'])
            self.assertEqual(row['worker_sha256'],self.image.sha256)
            with self.assertRaises(ProcessLookupError):os.kill(row['native_pid'],0)
        self.assertGreaterEqual(self.result('far')['started_monotonic_ns'],self.result('near')['completed_monotonic_ns'])
        self.assertFalse(REAL_MODEL().direct_children());self.owner.restore()

    def test_near_failure_preserves_raw_prevents_far_and_restores_without_retry(self):
        self.mode('fail-near')
        with self.assertRaisesRegex(clocks.Error,'helper failed'):self.qualify()
        self.assertFalse((clocks.ROOT/'far').exists());self.assertTrue((clocks.ROOT/'near/clock-raw.json').exists())
        self.assertEqual(self.result('near')['status'],'STOPPED');self.assertTrue(self.owner.closed)
        self.assertEqual(self.f.control.read_text(),'1\n');self.assertEqual(self.f.lease.read_bytes(),b'')
        with self.assertRaises(Exception):self.qualify()
        self.assertFalse((clocks.ROOT/'far').exists())

    def test_far_failure_keeps_successful_near_and_restores_all_controls(self):
        self.mode('fail-far')
        with self.assertRaisesRegex(clocks.Error,'helper failed'):self.qualify()
        self.assertEqual(self.result('near')['status'],'CLOCK_PAIR_QUALIFIED');self.assertEqual(self.result('far')['status'],'STOPPED')
        self.assertTrue(self.result('far')['cleanup']['leader_reaped']);self.assertTrue(self.owner.closed)
        self.assertEqual(self.f.control.read_text(),'1\n');self.assertFalse(REAL_MODEL().direct_children())

    def test_timeout_stops_reaps_restores_and_never_resets_original_deadline(self):
        self.mode('timeout');self.prepare();end=self.owner.owner['binding_scope']['window_end_monotonic_ns']
        with patch.object(clocks,'_before',side_effect=clocks.Error('original clock capture deadline expired')), \
             self.assertRaisesRegex(clocks.Error,'deadline expired'):self.qualify()
        self.assertTrue(self.result('near')['cleanup']['leader_reaped']);self.assertLess(self.result('near')['cleanup']['returncode'],0)
        self.assertEqual(self.owner.owner['binding_scope']['window_end_monotonic_ns'],end)
        self.assertFalse((clocks.ROOT/'far').exists());self.assertTrue(self.owner.closed)

    def test_console_overflow_is_bounded_and_restored(self):
        self.mode('console')
        with self.assertRaisesRegex(clocks.Error,'console bound'):self.qualify()
        row=self.result('near');self.assertLessEqual(len(bytes.fromhex(row['console_hex'])),clocks.CONSOLE_BYTES+1)
        self.assertTrue(row['cleanup']['leader_reaped']);self.assertFalse((clocks.ROOT/'far').exists());self.assertTrue(self.owner.closed)

    def test_malformed_raw_is_retained_and_never_counted_as_success(self):
        self.mode('malformed')
        with self.assertRaises(clocks.records.ArchiveError):self.qualify()
        self.assertEqual((clocks.ROOT/'near/clock-raw.json').read_bytes(),b'{partial')
        self.assertIsNotNone(self.result('near')['raw']);self.assertFalse((clocks.ROOT/'far').exists());self.assertTrue(self.owner.closed)

    def test_signal_preserves_first_failure_restores_handlers_and_reaps(self):
        self.mode('signal');before={n:clocks.signal.getsignal(n) for n in (clocks.signal.SIGTERM,clocks.signal.SIGINT,clocks.signal.SIGHUP)}
        with self.assertRaisesRegex(clocks.Error,'interrupted by signal'):self.qualify()
        self.assertTrue(self.result('near')['cleanup']['leader_reaped']);self.assertFalse((clocks.ROOT/'far').exists())
        self.assertEqual(before,{n:clocks.signal.getsignal(n) for n in before});self.assertTrue(self.owner.closed)

    def test_escaped_descendant_is_reaped_and_family_is_rejected(self):
        self.mode('escape')
        with self.assertRaisesRegex(clocks.Error,'abnormal cleanup'):self.qualify()
        row=self.result('near');self.assertTrue(row['cleanup']['descendants_detected_after_leader_exit'])
        self.assertTrue(row['cleanup']['process_group_gone']);self.assertFalse(REAL_MODEL().direct_children());self.assertTrue(self.owner.closed)

    def test_raw_change_latches_live_proof_even_after_repair(self):
        live=self.qualify();p=clocks.ROOT/'near/clock-raw.json';raw=p.read_bytes();p.write_bytes(raw+b' ')
        with self.assertRaisesRegex(clocks.Error,'evidence changed'):live.proof()
        p.write_bytes(raw)
        with self.assertRaisesRegex(clocks.Error,'no retry'):live.proof()
        self.owner.restore()

    def test_returned_proof_cannot_change_retained_bindings(self):
        live=self.qualify();value=live.proof();value['completion']['sha256']='f'*64
        self.assertNotEqual(live.proof()['completion']['sha256'],'f'*64);self.owner.restore()

    def test_existing_completed_namespace_and_roles_cannot_start_again(self):
        self.qualify()
        with self.assertRaisesRegex(clocks.Error,'fresh ordered'):self.qualify()
        self.assertEqual(self.owner.environment._roles,['near','far']);self.assertTrue(self.owner.closed)
        self.assertFalse((clocks.ROOT/'failure.json').exists())

    def test_original_qualification_budget_cannot_be_extended(self):
        self.prepare()
        with self.assertRaisesRegex(clocks.Error,'qualification budget'):
            self.qualify(deadline_ns=time.monotonic_ns()+1801*10**9)
        self.assertFalse(clocks.ROOT.exists());self.assertTrue(self.owner.closed)

    def test_failed_attempt_publication_restores_without_spawning(self):
        save=clocks.platform._save
        def fail(path,value):
            if path.name=='attempt.json':raise OSError('SOFTWARE durable attempt failure')
            return save(path,value)
        with patch.object(clocks.platform,'_save',fail),self.assertRaisesRegex(OSError,'attempt failure'):self.qualify()
        self.assertFalse((clocks.ROOT/'near').exists());self.assertTrue(self.owner.closed)

    def test_changed_bound_image_is_rejected_before_spawning(self):
        p=self.f.root/'changed-image';p.write_bytes(self.endpoint.read_bytes());p.chmod(0o500)
        image=clocks.runtime.ImageBinding(p,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest());self.prepare(image)
        p.chmod(0o700);raw=bytearray(p.read_bytes());raw[-1]^=1;p.write_bytes(raw)
        with self.assertRaisesRegex(clocks.runtime.RuntimeError,'pinned executable hash'):self.qualify()
        self.assertFalse((clocks.platform.ROOT/'worker-near.json').exists());self.assertTrue(self.owner.closed)

    def test_raw_shape_counts_and_types_use_original_accepted_method(self):
        live=self.qualify();good=json.loads((clocks.ROOT/'near/clock-raw.json').read_bytes())
        for key,value in [('consumer_cpu',26),('producer_delta_count',1),('producer_prime_read_count',True),('cross_core_passed',1)]:
            wrong=copy.deepcopy(good);wrong[key]=value
            with self.assertRaises(clocks.method.ClockError):clocks.method.verify_raw(wrong,'near')
        self.owner.restore()

    def test_saved_reports_cannot_construct_live_clock_capability(self):
        self.prepare()
        with self.assertRaisesRegex(clocks.Error,'fresh ordered'):clocks.VerifiedClocks(None,owner=self.owner,completion={},bindings=[],started=0,deadline=1)
        self.owner.restore()

    def test_metadata_ceiling_fits_finite_declared_reservation(self):
        n=clocks.RECORD_LIMITS
        total=2*(n['intent.json']+n['result.json']+clocks.FILE_BYTES)+n['attempt.json']+n['completion.json']+n['failure.json']
        self.assertLessEqual(total+clocks.METADATA_INODES*4096,clocks.METADATA_BYTES)

    def test_existing_foreign_clock_namespace_is_preserved_without_appending_failure(self):
        clocks.ROOT.mkdir();marker=clocks.ROOT/'keep';marker.write_bytes(b'old evidence')
        with self.assertRaises(FileExistsError):self.qualify()
        self.assertEqual(set(clocks.ROOT.iterdir()),{marker});self.assertEqual(marker.read_bytes(),b'old evidence')

    def test_mutated_original_deadline_metadata_permanently_fails_live_proof(self):
        live=self.qualify();live._deadline+=1
        with self.assertRaisesRegex(clocks.Error,'metadata changed'):live.proof()
        self.assertTrue(self.owner.failed);self.owner.restore()

    def test_raw_failure_is_not_replaced_by_later_result_publication_error(self):
        self.mode('fail-near');save=clocks.platform._save
        def fail(path,value):
            if path.name=='result.json':raise OSError('SOFTWARE result publication failure')
            return save(path,value)
        with patch.object(clocks.platform,'_save',fail),self.assertRaisesRegex(clocks.Error,'helper failed') as caught:self.qualify()
        self.assertTrue(any('result publication failed' in note for note in caught.exception.__notes__))
        self.assertTrue(self.owner.closed);self.assertFalse((clocks.ROOT/'far').exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--endpoint',type=Path,required=True)
    args,remaining=parser.parse_known_args();ClockTests.endpoint=args.endpoint.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*remaining])
