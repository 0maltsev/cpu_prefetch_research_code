"""Real closed-child/custody composition with disclosed native/physical doubles."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
from types import SimpleNamespace
import sys
import threading
import time
import unittest
from unittest.mock import patch,Mock

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_finalization_v1 as final
import test_stage18_demo_execution_v1 as fixtures
from stage18_demo_finalization_fixtures import publish


class FinalTests(fixtures.ExecutionTests):
    """Inherit helper methods only; base regressions are a separate invocation."""
    @contextmanager
    def completed(self,*,before_seal=None,before_collection=None,external_exit_ns=0):
        with self.running(case_arguments=dict(clock_offset_ns=120*10**9)) as f:
            final_runtime=(30+360*30+30)*10**9
            f.args['completion_deadline_ns']=f.p._scope['window_end_monotonic_ns']-final.execution.EXIT_RESERVE_NS-final_runtime-external_exit_ns
            session=self.session(f);root=f.c.base/'final';root.mkdir(mode=0o700)
            controls=tuple(dict(requested_geometry=f.c.f.geometry,resources=f.c.f.resources,monitoring=f.c.f.monitoring,
                hardware_control=f.c.f.hardware,expected_layout=f.c.f.expected_layout,expected_hardware_cpus=f.c.f.cpus) for _ in range(360))
            prepared=final.Preparation(session=session,root=root,controls_by_capture=controls,
                limits=final.capture.Limits(8*1024**2,8*1024**2,1000000,64*1024**2,2048,0,4096,1024**2,session.scope['window_end_monotonic_ns']-external_exit_ns),
                per_capture_ns=30*10**9,setup_ns=30*10**9,finish_ns=30*10**9,maximum_frame_bytes=1024**2,maximum_total_frame_bytes=128*1024**2)
            if before_collection:before_collection(f,session,prepared)
            collect=session._collect
            def software_publication():
                collect();publish(f,session)
                if before_seal:before_seal(f,session)
            with patch.object(session,'_collect',side_effect=software_publication):session.run()
            yield f,session,prepared

    def test_real_archived_control_frame_and_stopped_family_without_second_raw_analysis(self):
        with self.completed() as (f,s,p):
            with patch.object(final.capture.checkpoint.phase.kernel,'_derive',side_effect=AssertionError('second raw reconciliation forbidden')), \
                 patch.object(f.c.population,'analyze_run',side_effect=AssertionError('second numerical analysis forbidden')), \
                 patch.object(final.platform,'_restored_readbacks',wraps=final.platform._restored_readbacks) as readbacks, \
                 patch.object(final.capture,'finalize_capture',wraps=final.capture.finalize_capture) as finalize_capture, \
                 patch.object(final.family,'project',wraps=final.family.project) as projection:
                result=p.execute()
            control_args=finalize_capture.call_args.kwargs['analysis_arguments']
            for field in ('maximum_metadata_bytes','maximum_metadata_nodes'):
                self.assertNotEqual(s._analysis[0][field],getattr(p.limits,field))
                self.assertEqual(control_args[field],getattr(p.limits,field))
            self.assertTrue(all(call.args[1]<p.limits.deadline_ns for call in readbacks.call_args_list))
            self.assertLess(projection.call_args.kwargs['deadline_ns'],p.limits.deadline_ns)
            self.assertEqual(result['status'],'STOPPED');self.assertEqual(result['family']['captures_checked'],1)
            self.assertTrue(result['final_capture_custody_verified']);self.assertFalse(result['final_family_complete'])
            self.assertTrue(result['native_process_exit_verified']);self.assertFalse(result['operational_exit_verified'])
            self.assertEqual(result['raw_analyses_performed'],0);self.assertEqual(len(result['transactions']),1)
            disclosure=result['clock_evidence']
            self.assertTrue(disclosure['outcome_informed_policy'])
            self.assertFalse(disclosure['clock_policy']['continuous_latency_error_guarantee'])
            self.assertEqual(disclosure['clock_policy']['per_core_policy_limits']['p99999_delta_picoseconds'],20000000)
            self.assertEqual(disclosure['clock_policy']['strict_per_core_policy_limits']['p99999_delta_picoseconds'],10000000)
            for role in ('near','far'):
                for worker in ('producer','consumer'):
                    outcome=disclosure['pair_outcomes'][role]
                    self.assertEqual(outcome['per_core_observations'][worker]['p99999_delta_picoseconds'],12000000)
                    self.assertFalse(outcome['per_core_outcomes'][worker]['strict_passed'])
                    self.assertTrue(outcome['per_core_outcomes'][worker]['selected_passed'])
            self.assertFalse(disclosure['pair_outcomes']['far']['strict_pair_passed'])
            self.assertTrue(disclosure['pair_outcomes']['far']['selected_pair_passed'])
            self.assertEqual(disclosure,s.result['clock_evidence'])
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)
            self.assertTrue((p.root/'reports/terminal.json').is_file())
            with self.assertRaisesRegex(final.Error,'consumed'):p.execute()

    def test_changed_terminal_cannot_substitute_successful_closed_owner(self):
        with self.completed() as (f,s,p):
            path=s.root/'terminal.json';path.chmod(0o600);path.write_bytes(path.read_bytes());path.chmod(0o400)
            with self.assertRaises(final.Error):p.execute()
            self.assertTrue(p.failed);self.assertFalse(p.result['final_capture_custody_verified'])

    def test_changed_native_receipt_is_not_accepted_as_original_ack(self):
        with self.completed() as (f,s,p):
            path=f.output/'s18-e0-native-record.json';doc=json.loads(path.read_bytes());doc['feedback']['receipt']['sha256']='f'*64
            path.chmod(0o600);path.write_bytes(final.base.archive.canonical(doc));path.chmod(0o400)
            with self.assertRaisesRegex(ValueError,'publication changed|byte reference'):p.execute()
            self.assertEqual(list((p.root/'captures').iterdir()),[])

    def test_coherent_ledger_change_after_completion_is_not_a_new_baseline(self):
        with self.completed() as (f,s,p):
            path=f.output/'s18-native-session-ledger.json';doc=json.loads(path.read_bytes())
            doc['contexts'][4]['release_end']['absolute_nanoseconds']+=1
            path.chmod(0o600);path.write_bytes(final.base.archive.canonical(doc));path.chmod(0o400)
            with self.assertRaisesRegex(final.Error,'completed publication changed'):p.execute()

    def test_closed_platform_metadata_cannot_change_its_expected_restore_value(self):
        with self.completed() as (f,s,p):
            s.platform.owner['control_prestate']=0;f.pf.control.write_text('0\n')
            with self.assertRaisesRegex(final.Error,'platform capsule changed'):p.execute()
            # Only a SOFTWARE file was changed; leave the fixture restored.
            f.pf.control.write_text('1\n')

    def test_deleting_final_validation_after_frame_derivation_prevents_success(self):
        with self.completed() as (f,s,p):
            execute=p._final_capture
            def lost(*args,**kwargs):
                result=execute(*args,**kwargs);(p.root/'captures'/result['validation']['file_name']).unlink();return result
            with patch.object(p,'_final_capture',side_effect=lost),self.assertRaises(OSError):p.execute()
            self.assertTrue(p.failed);self.assertFalse(p.result['final_capture_custody_verified'])
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)

    def test_uncertain_native_worker_is_rejected_even_when_sealed_and_schema_valid(self):
        def mutate(f,s):
            path=f.output/'s18-e0-native-record.json';doc=json.loads(path.read_bytes());doc['worker_result']['native_complete']=False
            raw=final.base.archive.canonical(doc);path.chmod(0o600);path.write_bytes(raw);path.chmod(0o400)
            path=f.output/'s18-native-session-ledger.json';ledger=json.loads(path.read_bytes())
            for ref in [ledger['capture_records'][0]['artifact'],*ledger['artifacts']]:
                if ref['file_name']=='s18-e0-native-record.json':ref.update(size_bytes=len(raw),sha256=final.base.digest(raw))
            path.chmod(0o600);path.write_bytes(final.base.archive.canonical(ledger));path.chmod(0o400)
        with self.completed(before_seal=mutate) as (f,s,p):
            with self.assertRaisesRegex(ValueError,'final result or certainty'):p.execute()

    def test_terminal_failure_after_write_retains_failed_completion(self):
        with self.completed() as (f,s,p):
            publish=p._publish
            def fail(name,value):
                result=publish(name,value)
                if name=='terminal.json':raise OSError('SOFTWARE final publication failure')
                return result
            with patch.object(p,'_publish',side_effect=fail),self.assertRaisesRegex(OSError,'final publication failure'):p.execute()
            self.assertTrue(p.failed);self.assertEqual(p.result['status'],'FAILED_PREFIX_RETAINED')
            self.assertTrue((p.root/'reports/terminal.json').exists());self.assertTrue((p.root/'reports/failure.json').exists())

    def test_saved_session_cannot_prepare_final_validation(self):
        with self.assertRaisesRegex(final.Error,'actual fixed demo Session'):
            final.Preparation(session={},root=None,controls_by_capture=(),limits=None,per_capture_ns=1,setup_ns=1,finish_ns=1,maximum_frame_bytes=1,maximum_total_frame_bytes=1)

    def test_collection_deadline_must_leave_the_entire_reserved_final_pass(self):
        with self.running() as f:
            session=self.session(f);root=f.c.base/'no-final-reserve';root.mkdir(mode=0o700)
            controls=tuple(dict(requested_geometry=f.c.f.geometry,resources=f.c.f.resources,monitoring=f.c.f.monitoring,
                hardware_control=f.c.f.hardware,expected_layout=f.c.f.expected_layout,expected_hardware_cpus=f.c.f.cpus) for _ in range(360))
            limits=final.capture.Limits(8*1024**2,8*1024**2,1000000,64*1024**2,2048,0,4096,1024**2,session.scope['window_end_monotonic_ns'])
            with self.assertRaisesRegex(final.Error,'prospective budget'):
                final.Preparation(session=session,root=root,controls_by_capture=controls,limits=limits,per_capture_ns=30*10**9,
                    setup_ns=30*10**9,finish_ns=30*10**9,maximum_frame_bytes=1024**2,maximum_total_frame_bytes=128*1024**2)
            self.assertFalse(session.used);self.assertFalse(f.waiting._grant_attempted)
            self.assertEqual(list(root.iterdir()),[])


# Do not inherit/run the already registered base test methods a second time.
for _name in tuple(name for name in dir(fixtures.ExecutionTests) if name.startswith('test_')):
    setattr(FinalTests,_name,None)


class BudgetTests(unittest.TestCase):
    def test_inventory_scan_crossing_stage_deadline_cannot_return_a_live_guard(self):
        class Owner:pass
        s=Owner();s._state=lambda:{};s._seal=final.execution.native.sha({})
        clock=[90];s.store=SimpleNamespace(_guard=lambda:clock.__setitem__(0,101));s.owner=SimpleNamespace(_check=lambda:None)
        p=object.__new__(final.Preparation);p.session=s;p.limits=SimpleNamespace(deadline_ns=1000)
        p._operation_end=100;p._pid=os.getpid();p._thread=threading.get_ident();p._last=0;p.failed=False
        p._state=lambda:{};p._seal=s._seal;p._session_seal=s._seal;p._namespace_guard=lambda:None
        final._PREPARATIONS[s]=p
        try:
            with patch.object(final.time,'monotonic_ns',side_effect=lambda:clock[0]),self.assertRaisesRegex(final.Error,'exhausted during guard'):
                p._guard()
        finally:final._PREPARATIONS.pop(s)

    def test_expired_family_prelude_cannot_receive_a_fresh_first_capture_budget(self):
        p=object.__new__(final.Preparation);p.limits=SimpleNamespace(deadline_ns=1000)
        p._operation_end=100;p._pair_ns=30;p.session=SimpleNamespace(_completed=1)
        def guard():final.need(final.time.monotonic_ns()<p._deadline(),'expired setup')
        p._guard=guard;p._lineage=Mock(side_effect=AssertionError('lineage must not run'))
        with patch.object(final.time,'monotonic_ns',return_value=101),self.assertRaisesRegex(final.Error,'expired setup'):
            next(p._frames({}, {}, {}))
        p._lineage.assert_not_called()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();FinalTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
