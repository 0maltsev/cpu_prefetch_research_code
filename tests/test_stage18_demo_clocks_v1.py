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
import shutil
import sys
import time
from types import SimpleNamespace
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
        self.native_bin=self.f.root/'native/bin';self.native_bin.mkdir(parents=True,mode=0o700)
        self.private_runtime=self.native_bin.parent/'runtime';self.private_runtime.mkdir(mode=0o700)
        directories=[Path(value) for value in os.environ.get('LD_LIBRARY_PATH','').split(':') if value]
        directories.extend((Path('/usr/lib/x86_64-linux-gnu'),Path('/usr/lib')))
        for name in ('libstdc++.so.6','libgcc_s.so.1'):
            origin=next((directory/name for directory in directories if (directory/name).is_file()),None)
            self.assertIsNotNone(origin,'explicit software runtime library unavailable: '+name)
            shutil.copyfile(origin,self.private_runtime/name);(self.private_runtime/name).chmod(0o400)
        self.image=self.staged_image(self.endpoint)
        self.owner=None

    def staged_image(self,endpoint):
        target=self.native_bin/endpoint.name;shutil.copyfile(endpoint,target);target.chmod(0o500)
        raw=target.read_bytes();return clocks.runtime.ImageBinding(target,len(raw),hashlib.sha256(raw).hexdigest())

    def place(self,entry):
        try:self.real_place(dict(entry,controller_cpu=min(os.sched_getaffinity(0))))
        finally:(self.f.cg/'cgroup.procs').write_text('') # emulate kernel removal in the file-backed cgroup double

    def prepare(self,image=None):
        self.owner=self.f.prepare({role:image or self.image if role in ('near','far') else self.f.image for role in clocks.platform.ROLES})
        return self.owner

    def qualify(self,**kwargs):
        if self.owner is None:self.prepare()
        arguments=dict(deadline_ns=time.monotonic_ns()+300*10**9);arguments.update(kwargs)
        return clocks.qualify_clocks(platform_owner=self.owner,**arguments)

    def cumulative_cutoffs(self):
        start=time.monotonic_ns()
        return dict(near_deadline_ns=start+130*10**9,far_deadline_ns=start+260*10**9,
                    deadline_ns=start+500*10**9)

    def mode(self,value):(self.f.root/'test-mode').write_text(value)

    def result(self,pair):return json.loads((clocks.ROOT/pair/'result.json').read_bytes())

    def test_both_clock_children_use_private_runtime_and_strip_external_loader_environment(self):
        self.prepare();original=clocks.subprocess.Popen;environments=[];commands=[]
        def spawn(*args,**kwargs):
            if '--qualify-pair' in args[0]:
                environments.append(dict(kwargs['env']));commands.append(args[0])
            return original(*args,**kwargs)
        with patch.dict(os.environ,LD_LIBRARY_PATH='/SOFTWARE-foreign',LD_PRELOAD='/SOFTWARE-preload.so',
                        LD_AUDIT='/SOFTWARE-audit.so',LD_DEBUG='libs'),patch.object(clocks.subprocess,'Popen',side_effect=spawn):
            self.qualify()
        self.assertEqual(environments,[dict(PATH='/usr/bin:/bin',LC_ALL='C',LANG='C',TZ='UTC',
            LD_LIBRARY_PATH=str(self.private_runtime))]*2)
        for role,command in zip(('near','far'),commands,strict=True):
            self.assertEqual(command[1:],['--qualify-pair',role,'--output',str(clocks.ROOT/role/'clock-raw.json'),
                '--clock-policy',clocks.policy.POLICY_ID])
        self.owner.restore()

    def test_receipts_completion_and_live_proof_bind_policy_and_recomputed_outcomes(self):
        live=self.qualify();proof=live.proof()
        self.assertEqual(proof['schema_version'],'cpu-prefetch-stage18-demo-clock-proof/3')
        self.assertEqual(proof['clock_policy'],clocks.policy.contract())
        for name in ('attempt.json','completion.json'):
            self.assertEqual(json.loads((clocks.ROOT/name).read_bytes())['clock_policy'],clocks.policy.contract())
        for role in ('near','far'):
            raw=json.loads((clocks.ROOT/role/'clock-raw.json').read_bytes())
            expected=clocks.policy.verify_raw(raw,role)
            self.assertEqual(proof['pair_outcomes'][role],expected)
            self.assertEqual(self.result(role)['outcomes'],expected)
            self.assertEqual(self.result(role)['clock_policy'],clocks.policy.contract())
        self.owner.restore()

    def test_strict_failure_demo_pass_is_explicit_in_fresh_live_proof(self):
        self.mode('strict-fail-demo-pass');live=self.qualify();proof=live.proof()
        for role in ('near','far'):
            self.assertFalse(proof['pair_outcomes'][role]['strict_cross_core_passed'])
            self.assertFalse(proof['pair_outcomes'][role]['strict_pair_passed'])
            self.assertTrue(proof['pair_outcomes'][role]['selected_pair_passed'])
        self.owner.restore()

    def test_selected_twenty_us_tail_retains_failed_original_ten_us_in_live_proof(self):
        self.mode('strict-tail-fail-demo-pass');live=self.qualify();proof=live.proof()
        for role in ('near','far'):
            outcome=proof['pair_outcomes'][role]
            self.assertTrue(outcome['strict_cross_core_passed'])
            self.assertFalse(outcome['strict_pair_passed']);self.assertTrue(outcome['selected_pair_passed'])
            for worker in ('producer','consumer'):
                self.assertEqual(outcome['per_core_observations'][worker]['p99999_delta_picoseconds'],20000000)
                self.assertFalse(outcome['per_core_outcomes'][worker]['strict_passed'])
                self.assertTrue(outcome['per_core_outcomes'][worker]['selected_passed'])
        self.owner.restore()

    def test_tail_one_picosecond_above_approved_bound_stops_before_far(self):
        self.mode('tail-over-limit')
        with self.assertRaises(clocks.Error):self.qualify()
        self.assertTrue(self.owner.closed)
        self.assertFalse((clocks.ROOT/'far').exists());self.assertFalse((clocks.ROOT/'completion.json').exists())
        result=self.result('near');self.assertEqual(result['status'],'STOPPED')
        self.assertFalse(result['outcomes']['selected_pair_passed'])

    def test_missing_private_library_never_spawns_or_falls_back_to_parent_runtime(self):
        self.prepare();(self.private_runtime/'libgcc_s.so.1').unlink()
        with patch.object(clocks.subprocess,'Popen') as spawn,self.assertRaises((OSError,clocks.Error)):
            self.qualify()
        spawn.assert_not_called();self.assertTrue(self.owner.closed)

    def test_symlink_or_writable_runtime_cannot_supply_loader_environment(self):
        alias=self.private_runtime.with_name('runtime-alias');self.private_runtime.rename(alias)
        self.private_runtime.symlink_to(alias,target_is_directory=True)
        with self.assertRaises(clocks.Error):clocks._child_environment(self.image)
        self.private_runtime.unlink();alias.rename(self.private_runtime)
        self.private_runtime.chmod(0o777)
        try:
            with self.assertRaises(clocks.Error):clocks._child_environment(self.image)
        finally:self.private_runtime.chmod(0o700)

    def test_cumulative_cutoffs_preserve_shared_q15_deadline_and_bound_each_cleanup(self):
        cutoffs=self.cumulative_cutoffs()
        with patch.object(clocks.bounded,'_cleanup',wraps=clocks.bounded._cleanup) as cleanup:
            live=self.qualify(**cutoffs)
        proof=live.proof()
        self.assertEqual(proof['qualification_deadline_monotonic_ns'],cutoffs['deadline_ns'])
        expected=dict(near=cutoffs['near_deadline_ns'],far=cutoffs['far_deadline_ns'])
        for name in ('attempt.json','completion.json'):
            value=json.loads((clocks.ROOT/name).read_bytes())
            self.assertEqual(value['pair_deadlines_monotonic_ns'],expected)
        self.assertEqual(cleanup.call_count,2)
        for pair,call in zip(('near','far'),cleanup.call_args_list,strict=True):
            row=self.result(pair);end=expected[pair]
            self.assertEqual(row['qualification_deadline_monotonic_ns'],cutoffs['deadline_ns'])
            self.assertLessEqual(row['capture_deadline_monotonic_ns'],end-clocks.CLEANUP_NS)
            self.assertLess(row['completed_monotonic_ns'],end)
            self.assertLessEqual(call.kwargs['deadline_ns'],end)
        # Retired clock-stage cutoffs do not expire the shared proof needed by
        # Q15. Only this module's clock is modeled; kernel/cleanup clocks stay real.
        with patch.object(clocks,'time',SimpleNamespace(monotonic_ns=lambda:cutoffs['far_deadline_ns']+1)):
            self.assertEqual(live.proof()['qualification_deadline_monotonic_ns'],cutoffs['deadline_ns'])
        self.owner.restore()

    def test_partial_cumulative_cutoffs_reject_before_namespace_or_spawn(self):
        self.prepare();cutoffs=self.cumulative_cutoffs();del cutoffs['far_deadline_ns']
        with patch.object(clocks.subprocess,'Popen') as spawn,self.assertRaisesRegex(clocks.Error,'ordered original near/far'):
            self.qualify(**cutoffs)
        spawn.assert_not_called();self.assertFalse(clocks.ROOT.exists());self.assertTrue(self.owner.closed)

    def test_reversed_cumulative_cutoffs_reject_before_namespace_or_spawn(self):
        self.prepare();cutoffs=self.cumulative_cutoffs()
        cutoffs['near_deadline_ns'],cutoffs['far_deadline_ns']=cutoffs['far_deadline_ns'],cutoffs['near_deadline_ns']
        with patch.object(clocks.subprocess,'Popen') as spawn,self.assertRaisesRegex(clocks.Error,'ordered original near/far'):
            self.qualify(**cutoffs)
        spawn.assert_not_called();self.assertFalse(clocks.ROOT.exists());self.assertTrue(self.owner.closed)

    def test_cumulative_capture_timeout_reaps_inside_original_pair_cleanup_cutoff(self):
        self.prepare();self.mode('timeout');cutoffs=self.cumulative_cutoffs()
        clock=SimpleNamespace(monotonic_ns=time.monotonic_ns)
        register=self.owner.register_worker
        def registered(worker,*,role):
            register(worker,role=role)
            if role=='near':clock.monotonic_ns=lambda:cutoffs['near_deadline_ns']-clocks.CLEANUP_NS+1
        with patch.object(clocks,'time',clock),patch.object(self.owner,'register_worker',side_effect=registered), \
             patch.object(clocks.bounded,'_cleanup',wraps=clocks.bounded._cleanup) as cleanup, \
             self.assertRaisesRegex(clocks.Error,'deadline expired'):
            self.qualify(**cutoffs)
        self.assertEqual(cleanup.call_count,1)
        self.assertLessEqual(cleanup.call_args.kwargs['deadline_ns'],cutoffs['near_deadline_ns'])
        row=self.result('near');self.assertEqual(row['status'],'STOPPED')
        self.assertTrue(row['cleanup']['leader_reaped'] and row['cleanup']['process_group_gone'])
        self.assertFalse((clocks.ROOT/'far').exists());self.assertTrue(self.owner.closed)

    def test_uncertain_deadline_cleanup_retains_live_owner_and_rejects_new_transport(self):
        control_before=self.f.control.read_bytes();lease_before=self.f.lease.read_bytes()
        self.prepare();self.mode('timeout');cutoffs=self.cumulative_cutoffs()
        actual_cleanup=clocks.bounded._cleanup;register=self.owner.register_worker
        clock=SimpleNamespace(monotonic_ns=time.monotonic_ns)
        def registered(worker,*,role):
            register(worker,role=role)
            clock.monotonic_ns=lambda:cutoffs['near_deadline_ns']-clocks.CLEANUP_NS+1
        def uncertain(process,model,*,leader,force_stop,deadline_ns):
            self.assertEqual(leader.local_pid,process.pid)
            self.assertLessEqual(deadline_ns,cutoffs['near_deadline_ns'])
            raise clocks.bounded.Error('SOFTWARE cleanup deadline expired; ownership retained')
        try:
            with patch.object(clocks,'time',clock),patch.object(self.owner,'register_worker',side_effect=registered), \
                 patch.object(clocks.bounded,'_cleanup',side_effect=uncertain), \
                 self.assertRaisesRegex(clocks.Error,'original clock capture deadline expired') as raised:
                self.qualify(**cutoffs)
            self.assertTrue(any('SOFTWARE cleanup deadline' in note for note in raised.exception.__notes__))
            held=[(lease,row) for lease,row in clocks._QUARANTINED.items() if row[0] is self.owner]
            self.assertEqual(len(held),1);lease,row=held[0]
            _,process,leader,worker,role,original_end=row
            self.assertEqual(role,'near');self.assertEqual(leader.local_pid,process.pid)
            self.assertTrue(lease._active);self.assertTrue(clocks.supervisor._SUPERVISOR_LOCK.locked())
            self.assertIsNone(process.returncode);self.assertIsNone(clocks.bounded._peek(process.pid))
            os.fstat(worker.descriptor)
            self.assertLessEqual(original_end,cutoffs['near_deadline_ns'])
            self.assertIsNone(self.result('near')['cleanup'])
            self.assertFalse((clocks.ROOT/'far').exists());self.assertFalse((clocks.ROOT/'completion.json').exists())
            self.assertTrue(self.owner.closed);self.assertTrue(self.f.lease.read_bytes())
            self.assertEqual(self.f.control.read_text(),'0\n')
            with patch.object(clocks.supervisor.SupervisorLease,'enter',side_effect=AssertionError('blocking enter forbidden')):
                with self.assertRaisesRegex(clocks.Error,'quarantined'):self.qualify(**cutoffs)
        finally:
            # Test-only teardown of this known SOFTWARE child, after checking
            # production quarantine. This fresh allowance is never a retry API.
            for lease,row in list(clocks._QUARANTINED.items()):
                if row[0] is not self.owner:continue
                _,process,leader,worker,_,_=row
                proof=actual_cleanup(process,lease.identity_model,leader=leader,force_stop=True,
                                     deadline_ns=time.monotonic_ns()+5*10**9)
                self.assertTrue(proof.leader_reaped and proof.process_group_gone)
                if worker is not None:worker.close()
                for stream in (process.stdout,process.stderr):stream.close()
                lease.close();del clocks._QUARANTINED[lease]
                # Reset only the fixture's temporary OS doubles, after proof.
                (self.f.cg/'cgroup.procs').write_text('')
                self.f.control.write_bytes(control_before);self.f.lease.write_bytes(lease_before)

    def test_near_cleanup_crossing_cumulative_cutoff_stops_before_far(self):
        cutoffs=self.cumulative_cutoffs();clock=SimpleNamespace(monotonic_ns=time.monotonic_ns)
        cleanup_actual=clocks.bounded._cleanup
        def cleanup(*args,**kwargs):
            self.assertLessEqual(kwargs['deadline_ns'],cutoffs['near_deadline_ns'])
            result=cleanup_actual(*args,**kwargs)
            clock.monotonic_ns=lambda:cutoffs['near_deadline_ns']
            return result
        with patch.object(clocks,'time',clock),patch.object(clocks.bounded,'_cleanup',side_effect=cleanup), \
             self.assertRaisesRegex(clocks.Error,'deadline expired'):
            self.qualify(**cutoffs)
        row=self.result('near');self.assertEqual(row['status'],'STOPPED')
        self.assertTrue(row['cleanup']['leader_reaped'] and row['cleanup']['process_group_gone'])
        self.assertFalse((clocks.ROOT/'far').exists());self.assertFalse((clocks.ROOT/'completion.json').exists())
        self.assertTrue(self.owner.closed)

    def test_near_result_publication_crossing_cutoff_cannot_start_far(self):
        cutoffs=self.cumulative_cutoffs();clock=SimpleNamespace(monotonic_ns=time.monotonic_ns)
        record_actual=clocks._record
        def record(path,value):
            binding=record_actual(path,value)
            if path==clocks.ROOT/'near/result.json':clock.monotonic_ns=lambda:cutoffs['near_deadline_ns']
            return binding
        with patch.object(clocks,'time',clock),patch.object(clocks,'_record',side_effect=record), \
             self.assertRaisesRegex(clocks.Error,'deadline expired'):
            self.qualify(**cutoffs)
        self.assertTrue((clocks.ROOT/'near/clock-raw.json').is_file())
        self.assertFalse((clocks.ROOT/'far').exists());self.assertFalse((clocks.ROOT/'completion.json').exists())
        self.assertTrue((clocks.ROOT/'failure.json').is_file());self.assertTrue(self.owner.closed)

    def test_final_completion_publication_crossing_far_cutoff_cannot_mint_live_proof(self):
        cutoffs=self.cumulative_cutoffs();clock=SimpleNamespace(monotonic_ns=time.monotonic_ns)
        record_actual=clocks._record
        def record(path,value):
            binding=record_actual(path,value)
            if path==clocks.ROOT/'completion.json':clock.monotonic_ns=lambda:cutoffs['far_deadline_ns']
            return binding
        with patch.object(clocks,'time',clock),patch.object(clocks,'_record',side_effect=record), \
             self.assertRaisesRegex(clocks.Error,'deadline expired'):
            self.qualify(**cutoffs)
        self.assertTrue((clocks.ROOT/'completion.json').is_file())
        self.assertTrue((clocks.ROOT/'failure.json').is_file());self.assertTrue(self.owner.closed)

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
        with self.assertRaises(clocks.policy.Error):self.qualify()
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

    def test_raw_shape_counts_and_types_use_selected_policy_without_legacy_fallback(self):
        live=self.qualify();good=json.loads((clocks.ROOT/'near/clock-raw.json').read_bytes())
        for key,value in [('consumer_cpu',26),('producer_delta_count',1),('producer_prime_read_count',True),('cross_core_passed',1)]:
            wrong=copy.deepcopy(good);wrong[key]=value
            with self.assertRaises(clocks.policy.Error):clocks.policy.verify_raw(wrong,'near')
        with self.assertRaises(clocks.method.ClockError):clocks.method.verify_raw(good,'near')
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
