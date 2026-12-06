"""Actual IPC/custody/lifetime with explicit physical qualification/OS doubles.

The Python peer only copies constructed observations. It never dispatches native
capture code. The private Session constructor is not a production admission.
"""
import argparse
import base64
from contextlib import contextmanager,ExitStack
import copy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import time

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_execution_v1 as driver
import stage18_pilot_arena_v1 as arena
import test_stage18_demo_native_process_v1 as prestart
import test_stage18_demo_platform_v1 as platform_fixture
from test_stage18_native_source_channel_v1 import fixture as family_fixture
from stage18_demo_capture_fixtures import case,deadline

REAL_MODEL=driver.native.supervision.processes.ProcfsIdentityModel


class ExecutionTests(unittest.TestCase):
    options=None;revision='c'*40
    prepared=prestart.ProcessTests.prepared

    @classmethod
    def setUpClass(cls):
        prestart.fixtures.DemoStoreTests.setUpClass.__func__(cls)
        path=Path(sys.executable).resolve();raw=path.read_bytes()
        cls.image=driver.native.layouts.runtime.ImageBinding(path,len(raw),hashlib.sha256(raw).hexdigest())

    @contextmanager
    def running(self,*,full=True,mode='normal',dense=False,case_arguments=None):
        with case(full=full,dense_measurement=dense,**(case_arguments or {})) as c,ExitStack() as stack:
            pf=platform_fixture.PlatformTests('runTest');pf.setUp();stack.callback(pf.doCleanups)
            stack.enter_context(patch.object(driver.native.supervision.processes,'ProcfsIdentityModel',REAL_MODEL))
            self.declaration=c.declaration;self.family=family_fixture(True)
            self.family['ceiling_request']['declaration_sha256']=c.owner._declaration_sha
            self.family['source_bank_report_sha256']=c.owner._report_sha
            self.family=driver.guards.platform.monitored_family(self.family)
            def software_budgets(args):
                args['budgets'].update(source_loading_ns=5*10**9,worker_ns=8*10**9,checkpoint_ns=5*10**9,feedback_ns=30*10**9)
            p,store,output=stack.enter_context(self.prepared(change=software_budgets))
            pf.family=self.family;pf.f.scope=p.scope
            stack.enter_context(patch.object(driver.guards.platform,'_membership',side_effect=lambda pid:
                '/'+driver.guards.platform.UNIT if pid==os.getpid() else '/'+driver.guards.platform.isolation.UNIT+'/reserved'))
            platform=pf.prepare({role:self.image if role=='native' else pf.image for role in driver.guards.platform.ROLES})
            waiting=None;source=None;checkpoint=None
            try:
                pairs=[driver.native.wire.create_channel() for _ in range(3)]
                request=copy.deepcopy(p._request);request['custody']['store_scope_sha256']=store.scope_sha256
                context=dict(schema_version='cpu-prefetch-stage18-native-worker-context/1',request_sha256=driver.native.sha(request),
                    execution_admission_sha256='a'*64,readiness_scope='D463-DEMO360-SCOPED-READY-v1',
                    issued_at_epoch_seconds=int(time.time())-10,expires_at_epoch_seconds=int(time.time())+345800,
                    boot_id=p._boot,output_directory=dict(device=p._output[0],inode=p._output[1]),
                    channels=dict(source_descriptor=pairs[0][1].fileno(),checkpoint_descriptor=pairs[1][1].fileno(),
                        start_descriptor=pairs[2][1].fileno(),controller_pid=os.getpid()),program_scope=p._program,
                    startup_deadline_monotonic_ns=p._until,synthetic_test_only=False)
                driver.native._validate('request',request);driver.native._validate('context',context)
                entry=dict(schema_version='cpu-prefetch-stage18-native-worker-entry/1',profile=request['profile'],request_sha256=driver.native.sha(request),
                    context_sha256=driver.native.sha(context),program_scope_sha256=p._scope['program_scope_sha256'],execution_admission_sha256='a'*64,
                    store_scope_sha256=store.scope_sha256,source_revision=self.revision,observed_worker_sha256=self.image.sha256,
                    observed_worker_size_bytes=self.image.size_bytes,observed_boot_id=p._boot,observed_native_pid=1,observed_controller_pid=os.getpid(),
                    observed_output_directory=context['output_directory'],synthetic_test_only=False,waiting_for_parent_start_grant=True,
                    admission_signature_verified_by_worker=False,native_process_exit_verified=False,final_custody_verified=False,execution_authority=False)
                producer=c.checkpoint['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][1]['producer']
                fixture=dict(mode=mode,output=str(output),originals=str(c.root),original_names=[x.name for x in c.root.iterdir()],entry=entry,
                    checkpoint=c.checkpoint_ref,native_outcome=dict(native_complete=True,measurement_offered=producer['attempted'],
                        measurement_accepted=producer['accepted'],measurement_full=producer['full']))
                path=c.base/'peer.json';path.write_bytes(driver.base.archive.canonical(fixture))
                fds=[driver.native._sealed(driver.base.archive.canonical(v)) for v in (request,context)]
                lifetime=driver.native.supervision.Lifetime()
                try:
                    process=lifetime.spawn([str(self.image.path),'-B',str(ROOT/'tests/stage18_demo_execution_peer.py'),str(path),*[str(fd) for fd in fds]],
                        pass_fds=(*fds,p._output_fd,*[child.fileno() for _,child in pairs]),environment=p._environment)
                    for _,child in pairs:child.close()
                    waiting=driver.native.WaitingWorker(p,process,pairs,request,context,driver.base.archive.canonical(context),lifetime)
                finally:
                    for fd in fds:os.close(fd)
                waiting.observe_waiting();platform.environment._roles=['near','far','q15'];platform.environment._native=waiting
                platform.register_worker(waiting._worker,role='native')
                source=driver.channels.SourceParent(pairs[0][0],worker=waiting._worker,owner=c.owner,declaration=c.declaration,
                    scope=p.scope,maximum_loading_ns=p._request['session']['budgets']['source_loading_ns'])
                checkpoint=driver.channels.CheckpointParent(pairs[1][0],store=store,execution_admission_sha256='a'*64,worker=waiting._worker,
                    original_root=output,directory_fd=p._output_fd,scope=p.scope,declaration=c.declaration,maximum_checkpoint_bytes=1024**2,
                    maximum_retention_ns=300*10**9)
                for parent in (source,checkpoint):parent.bind_platform(platform);parent.bind_lifetime(waiting)
                # Only hardware qualification is doubled. Real signatures and
                # persistent native Q15 are separately exercised by D487.
                q15=object.__new__(driver.qualification.CompletedQ15);q15.prepared=SimpleNamespace(owner=platform)
                from test_stage18_demo_clock_policy_v3 import raw_fixture
                policy=driver.qualification.clocks.policy
                raw=raw_fixture()
                for stat in raw['per_core_observations'].values():
                    stat.update(p99999_delta_picoseconds=12000000,maximum_delta_picoseconds=12000000,
                        strict_passed=False,selected_passed=True)
                clock_proof=dict(clock_policy=policy.contract(),pair_outcomes={
                    role:policy.verify_raw(dict(raw,pair=role,consumer_cpu=1 if role=='near' else 8),role)
                    for role in ('near','far')})
                stack.enter_context(patch.object(driver.qualification.CompletedQ15,'proof',return_value=dict(q15_verified=True,
                    binding_scope=p.scope,platform_owner_sha256=driver.base.digest(platform.raw),clock_proof=clock_proof)))
                replays={c.replay._meta['shared_context_ordinal']:c.replay}
                for i in range(12):
                    if i not in replays:
                        replays[i]=arena.compile_context(c.declaration,shared_context_ordinal=i,geometry=c.replay._meta['geometry'],
                            maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,
                            deadline_ns=deadline(),valid_until_ns=time.monotonic_ns()+300*10**9)
                analysis=tuple(dict(population=c.population,replay=replays[row['shared_context_ordinal']],phase_bounds=c.f.bounds,
                    capacity_policy='TIGHT_EXACT_COUNTS_V1',reader_limits=driver.cycle.joined.encoded.live.reader.Limits(4*1024**2,8*1024**2,108,4096,deadline()),
                    scratch_parent=c.scratch,maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,
                    maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=4096,
                    maximum_schedule_payload_bytes=1024**2) for row in c.declaration['captures'])
                root=c.base/'controller';root.mkdir(mode=0o700)
                args=dict(waiting=waiting,source_parent=source,checkpoint_parent=checkpoint,q15=q15,root=root,
                    completion_deadline_ns=p._scope['window_end_monotonic_ns']-driver.EXIT_RESERVE_NS,
                    plot_control_ns=10**9,native_exit_ns=121*10**9,analysis_by_capture=analysis,
                    workspace_limits=driver.cycle.joined.Limits(16*1024**2,1024**2,500000,4*1024**2,0,4096,1024**2,deadline()),
                    maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=1000000,metadata_quota_bytes=32*1024**2,reserve_bytes=0)
                yield SimpleNamespace(c=c,p=p,store=store,waiting=waiting,source=source,checkpoint=checkpoint,platform=platform,pf=pf,args=args,output=output)
            finally:
                for parent in (source,checkpoint):
                    if parent is not None:parent.close()
                if waiting is not None and not waiting._closed:waiting.close()
                if not platform.closed:platform.restore()

    def session(self,f):return driver.Session(driver._TOKEN,**f.args)

    @contextmanager
    def raw_backend(self):
        import _ctypes
        from stage18_reconcile_native_v1 import NativeReconciler
        raw=self.options.raw_library.read_bytes()
        backend=NativeReconciler(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest(),
            maximum_array_bytes=16*1024**2)
        try:yield backend
        finally:
            _ctypes.dlclose(backend._image.library._handle);os.close(backend._image.descriptor)

    def test_native_raw_backend_reaches_original_derived_retention_before_ack(self):
        with self.raw_backend() as backend,self.running() as f:
            f.args['raw_backend']=backend;session=self.session(f)
            calls=[];original=backend.derive
            def observed(*args,**kwargs):
                result=original(*args,**kwargs);calls.append(result);return result
            with patch.object(backend,'derive',side_effect=observed):result=session.run()
            self.assertEqual(len(calls),2)
            self.assertEqual(result['status'],'STOPPED_MEASUREMENT_FULL')
            self.assertEqual(result['captures_acknowledged'],1)
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)
            self.assertIsNone(backend._candidate_guard)

    def test_changed_native_raw_budget_fails_before_start_grant(self):
        with self.raw_backend() as backend,self.running() as f:
            f.args['raw_backend']=backend;session=self.session(f);backend.maximum_array_bytes-=1
            with self.assertRaisesRegex(driver.Error,'changed'):session.run()
            self.assertFalse(f.waiting._grant_attempted)
            self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)
            self.assertEqual(list((f.store.root/'objects').iterdir()),[])

    def test_saved_raw_backend_dictionary_cannot_construct_session(self):
        with self.running() as f:
            f.args['raw_backend']={'image_sha256':'a'*64}
            with self.assertRaisesRegex(driver.Error,'actual owned native'):self.session(f)
            self.assertFalse(f.waiting._grant_attempted)

    def test_full_capture_is_granted_transferred_archived_released_and_stopped(self):
        with self.running() as f:
            session=self.session(f);result=session.run()
            self.assertEqual(result['status'],'STOPPED_MEASUREMENT_FULL');self.assertEqual(result['captures_acknowledged'],1)
            self.assertEqual(result['native_process']['returncode'],1);self.assertTrue(result['native_process']['native_start_grant_sent'])
            self.assertTrue(result['native_process']['cleanup']['leader_reaped']);self.assertTrue(f.platform.closed)
            self.assertEqual(f.pf.control.read_text(),'1\n');self.assertEqual(f.pf.lease.read_bytes(),b'')
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)
            self.assertEqual(set(x.name for x in f.output.iterdir()),{'s18-native-worker-entry.json'})
            self.assertEqual(json.loads((session.root/'terminal.json').read_bytes())['status'],'STOPPED_MEASUREMENT_FULL')
            for flag in driver.FLAGS:self.assertFalse(result[flag])
            with self.assertRaisesRegex(driver.Error,'consumed'):session.run()

    def test_child_exit_interrupts_long_source_wait_and_restores(self):
        with self.running(mode='exit_after_grant') as f:
            session=self.session(f);start=time.monotonic()
            with self.assertRaises((ValueError,FileNotFoundError)):session.run()
            self.assertLess(time.monotonic()-start,10);self.assertEqual(session.result['captures_acknowledged'],0)
            self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)
            self.assertEqual(f.pf.control.read_text(),'1\n');self.assertEqual(len(list((f.store.root/'objects').iterdir())),0)

    def test_saved_authority_and_unarmed_channel_cannot_construct_driver(self):
        with self.running() as f:
            with self.assertRaisesRegex(driver.Error,'qualified outer'):driver.Session({},**f.args)
            args=dict(f.args,q15={})
            with self.assertRaisesRegex(driver.Error,'physical subset'):driver.Session(driver._TOKEN,**args)
            f.source._platform_armed=False;f.source._platform_binding=None
            with self.assertRaises(ValueError):self.session(f)
            self.assertFalse(f.waiting._grant_attempted)

    def test_release_failure_keeps_originals_and_stops_without_ack_or_retry(self):
        with self.running() as f:
            session=self.session(f)
            with patch.object(driver.cycle.joined.Workspace,'retire',side_effect=OSError('SOFTWARE retirement failure')):
                with self.assertRaisesRegex(ValueError,'retirement failure'):session.run()
            self.assertEqual(session.result['captures_acknowledged'],0);self.assertTrue(f.waiting._closed)
            self.assertEqual(len(list(f.output.iterdir())),8);self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)
            self.assertTrue(f.platform.closed);self.assertEqual(f.pf.lease.read_bytes(),b'')

    def test_low_effective_count_does_not_stop_at_first_checkpoint(self):
        with self.running(full=False,dense=True) as f:
            session=self.session(f)
            # The SOFTWARE peer intentionally exits after its first ACK. A
            # correct demo driver requests the next capture, then stops on EOF.
            with self.assertRaises((ValueError,FileNotFoundError)):session.run()
            self.assertEqual(session.result['captures_acknowledged'],1);self.assertFalse(session.result['measurement_full_observed'])
            record=json.loads((session.root/'capture-0.json').read_bytes())
            self.assertEqual(record['checkpoint']['ack']['primary_gate'],'FAIL')
            self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)

    def test_native_marks_second_source_after_parent_wait_begins(self):
        with self.running(full=False,mode='delayed_second_source') as f:
            session=self.session(f)
            with self.assertRaises(ValueError):session.run()
            # Both real source exchanges passed. There is deliberately no second
            # constructed checkpoint, so exit then stops collection and restores.
            self.assertEqual(f.source.ordinal,2);self.assertEqual(f.checkpoint.ordinal,1)
            self.assertEqual(session.result['captures_acknowledged'],1)

    def test_foreign_thread_cannot_consume_attempt_or_close_actual_native(self):
        with self.running() as f:
            session=self.session(f);errors=[]
            def foreign():
                try:session.run()
                except driver.Error as error:errors.append(str(error))
            t=threading.Thread(target=foreign);t.start();t.join(3)
            self.assertEqual(len(errors),1);self.assertFalse(session.used)
            self.assertFalse(f.waiting._grant_attempted);self.assertFalse(f.waiting._closed)
            self.assertEqual(session.run()['status'],'STOPPED_MEASUREMENT_FULL')

    def test_changed_prospective_analysis_rejects_before_any_grant(self):
        with self.running() as f:
            session=self.session(f);session._analysis[200]['maximum_original_bytes']+=1
            with self.assertRaisesRegex(driver.Error,'analysis inputs changed before grant'):session.run()
            self.assertFalse(f.waiting._grant_attempted);self.assertTrue(f.waiting._closed)
            self.assertTrue(f.platform.closed);self.assertEqual(session.result['captures_acknowledged'],0)

    def test_body_failure_keeps_precedence_over_cleanup_and_restore_failures(self):
        with self.running(mode='exit_after_grant') as f:
            session=self.session(f);close=f.waiting.close;restore=f.platform.restore
            def failing_close():close();raise OSError('SOFTWARE secondary cleanup')
            def failing_restore():restore();raise OSError('SOFTWARE secondary restoration')
            with patch.object(f.waiting,'close',side_effect=failing_close),patch.object(f.platform,'restore',side_effect=failing_restore):
                with self.assertRaises((ValueError,FileNotFoundError)) as caught:session.run()
            self.assertNotIn('secondary',str(caught.exception))
            self.assertTrue(any('secondary cleanup' in x for x in caught.exception.__notes__))
            self.assertTrue(any('secondary restoration' in x for x in caught.exception.__notes__))
            self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)

    def test_repeated_signal_during_cleanup_cannot_skip_reap_and_restoration(self):
        with self.running() as f:
            session=self.session(f);close=f.source.close;original=signal.getsignal(signal.SIGTERM)
            def again():close();os.kill(os.getpid(),signal.SIGTERM)
            def first():os.kill(os.getpid(),signal.SIGTERM)
            with patch.object(session,'_collect',side_effect=first),patch.object(f.source,'close',side_effect=again):
                with self.assertRaisesRegex(driver.Error,'interrupted by signal') as caught:session.run()
            self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)
            self.assertTrue(any('signal during mandatory cleanup' in x for x in caught.exception.__notes__))
            self.assertIs(signal.getsignal(signal.SIGTERM),original)

    def test_capture_publication_failure_keeps_already_acknowledged_full(self):
        with self.running() as f:
            session=self.session(f);save=session._save
            def fail(name,value):
                if name=='capture-0.json':raise OSError('SOFTWARE capture publication failure')
                return save(name,value)
            with patch.object(session,'_save',side_effect=fail),self.assertRaisesRegex(OSError,'capture publication failure'):session.run()
            self.assertEqual(session.result['captures_acknowledged'],1);self.assertTrue(session.result['measurement_full_observed'])
            self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)

    def test_terminal_failure_preserves_prefix_and_never_returns_success(self):
        for after in (False,True):
            with self.subTest(after_write=after),self.running() as f:
                session=self.session(f);save=session._save
                def fail(name,value):
                    if name=='terminal.json':
                        if after:save(name,value)
                        raise OSError('SOFTWARE terminal publication failure')
                    return save(name,value)
                with patch.object(session,'_save',side_effect=fail),self.assertRaisesRegex(OSError,'terminal publication failure'):session.run()
                self.assertTrue(session.failed);self.assertEqual(session.result['status'],'FAILED_STOPPED')
                self.assertIn('terminal publication failure',session.result['failure'])
                self.assertEqual((session.root/'terminal.json').exists(),after)
                self.assertEqual(json.loads((session.root/'completion-failure.json').read_bytes())['status'],'FAILED_STOPPED')
                self.assertTrue(f.waiting._closed);self.assertTrue(f.platform.closed)


class AccountingTests(unittest.TestCase):
    def test_plot_boundary_wait_includes_controls_and_recovery_with_setup_only_once(self):
        # Bounded transport doubles isolate arithmetic; the separate real IPC
        # case exercises a native marker delayed after the first actual ACK.
        s=object.__new__(driver.Session);s.root=Path('/SOFTWARE/UNUSED')
        s._completed=0;s._deadline=10**14;s._plot_control_ns=7;s._native_exit_ns=100
        s._budgets=dict(setup_ns=20,source_loading_ns=10,worker_ns=30,checkpoint_ns=40,feedback_ns=50)
        s.scope=dict(window_end_monotonic_ns=10**14)
        s.waiting=SimpleNamespace(_context=dict(startup_deadline_monotonic_ns=10000))
        ceilings=[];tail=[]
        def serve(*,deadline_ns):ceilings.append(deadline_ns);return dict(deadline_monotonic_ns=deadline_ns)
        s.source=SimpleNamespace(serve=serve)
        s.checkpoint=SimpleNamespace(receive=lambda **kw:SimpleNamespace(ordinal=s._completed,deadline_ns=kw['deadline_ns']))
        s.platform=SimpleNamespace(check=lambda **kw:None)
        s._grant=lambda:None;s._validate=lambda:None;s._save=lambda *args:None;s._wait_native_exit=tail.append
        s._retain=lambda pending:dict(ack=dict(analyzed_capture=dict(measurement_full=int(pending.ordinal==90))))
        with patch.object(Path,'mkdir'),patch.object(driver.time,'monotonic_ns',return_value=1000):s._collect()
        first=10000+20+60*10**9+7+10
        self.assertEqual(ceilings[0],first);self.assertEqual(ceilings[89],first+89*130)
        self.assertEqual(ceilings[90],first+90*130+60*10**9+7)
        self.assertEqual(tail,[ceilings[90]+120+100])

    def test_exit_observation_at_deadline_is_failure_even_if_child_has_exited(self):
        session=object.__new__(driver.Session)
        session.waiting=SimpleNamespace(_lifetime=SimpleNamespace(exited=lambda:True,drain=lambda:None))
        with patch.object(driver.time,'monotonic_ns',return_value=100),self.assertRaisesRegex(driver.Error,'exit observed after'):
            session._wait_native_exit(100)

    def test_full_after_several_successes_retains_stopping_capture_without_completing_it(self):
        summary=dict(schema_version='cpu-prefetch-stage18-native-worker-return/1',stop=8,attempted=4,completed=3,retained=4,analyzed=4,
            restoration_verified=True,cleanup_verified=True,final_publication_succeeded=True,synthetic_test_only=False,
            native_process_exit_verified=False,final_custody_verified=False,execution_authority=False)
        output=dict(returncode=1,stdout=driver.base.archive.canonical(summary).decode()+'\n')
        self.assertEqual(driver._native_return(output,acknowledged=4,full=True),summary)
        summary['completed']=4;output['stdout']=driver.base.archive.canonical(summary).decode()+'\n'
        with self.assertRaisesRegex(driver.Error,'counts'):driver._native_return(output,acknowledged=4,full=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','raw-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();ExecutionTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
