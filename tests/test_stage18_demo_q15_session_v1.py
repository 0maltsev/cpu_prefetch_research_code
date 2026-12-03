"""Real demo clocks + sealed Q15 SOFTWARE peer/signatures/pipe/cleanup.

All privileged deployment/cgroup/MSR/cache observations are explicit doubles.
The C++ test peer emits synthetic Q15 payloads and does no hardware work.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import unittest
from contextlib import ExitStack
from unittest import mock

R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools'),str(R/'tests')]
import stage18_demo_q15_session_v1 as session
import test_stage18_demo_clocks_v1 as clocks_fixture
import test_stage17_s180_q15_authority_v1 as signatures
import test_stage17_s180_q15_session_v1 as old


class SessionTests(unittest.TestCase):
    endpoint=None
    clock_endpoint=None

    def setUp(self):
        self.stack=ExitStack();self.addCleanup(self.stack.close)
        self.cf=clocks_fixture.ClockTests('runTest');self.cf.endpoint=self.clock_endpoint;self.cf.setUp()
        self.addCleanup(self.cf.doCleanups);self.f=self.cf.f;self.hardware=self.f
        self.root=self.f.root/'q15-qualification';self.cache=self.f.root/'cache';self.cache.mkdir()
        for name,value in dict(level='3',type='Unified',size='128K',coherency_line_size='64').items():
            (self.cache/name).write_text(value+'\n')
        original_stat=Path.stat
        class RootStatDouble:
            def __init__(self,value):self.value=value
            def __getattr__(self,name):return 0 if name=='st_uid' else getattr(self.value,name)
        def stat_double(path,*args,**kwargs):
            value=original_stat(path,*args,**kwargs)
            return RootStatDouble(value) if path==self.root else value
        # Only the required privileged Q15 directory UID is simulated. All
        # file epochs/modes/bytes/inodes and kernel process observations are real.
        self.stack.enter_context(mock.patch.object(Path,'stat',stat_double))
        self.stack.enter_context(mock.patch.object(session,'ROOT',self.root))
        self.stack.enter_context(mock.patch.object(session.authority,'ROOT',self.root))
        schema=copy.deepcopy(session.authority._schema().schema)
        schema['properties']['evidence_root_binding']['properties']['absolute_path']['const']=str(self.root)
        self.stack.enter_context(mock.patch.object(session.authority,'_schema',return_value=session.authority.Draft202012Validator(schema)))
        self.stack.enter_context(mock.patch.object(session.method,'CACHE',self.cache))
        self.image=self.cf.staged_image(self.endpoint)
        images={role:self.cf.image if role in ('near','far') else self.image if role=='q15' else self.f.image for role in session.platform.ROLES}
        self.owner=self.cf.owner=self.f.prepare(images)
        # Exercise the launcher's cumulative clock cutoffs while the shared
        # later qualification deadline remains available to the Q15 session.
        self.clock=self.cf.qualify(**self.cf.cumulative_cutoffs())
        self.production_place=session._place;self.stack.enter_context(mock.patch.object(session,'_place',side_effect=self.place))
        original_cleanup=session.bounded._cleanup;self.actual_cleanup=original_cleanup
        def cleanup(*args,**kwargs):
            value=original_cleanup(*args,**kwargs)
            if value.leader_reaped and value.process_group_gone and self.f.cg.exists():(self.f.cg/'cgroup.procs').write_text('')
            return value
        self.stack.enter_context(mock.patch.object(session.bounded,'_cleanup',side_effect=cleanup))
        self.signatures=signatures.AuthorityTests('runTest');self.signatures.setUp();self.addCleanup(self.signatures.doCleanups)
        self.base=self.signatures.base;self.signed=[];self.revision='b'*40;self.profile='e'*64
        self.data=old.templates();self.fixture_root=self.f.root/'q15-fixtures';self.fixture_root.mkdir()
        self.publish_templates()

    def publish_templates(self):
        for name,value in self.data.items():(self.fixture_root/name).write_bytes(session.archive.canonical(value))

    def place(self,entry):self.production_place(dict(entry,controller_cpu=min(os.sched_getaffinity(0))))

    def signer(self,path):
        self.signed.append(path.name)
        subprocess.run(['/usr/bin/ssh-keygen','-Y','sign','-f',str(self.signatures.key),'-n','cpu-prefetch-stage17',str(path)],
            check=True,capture_output=True,timeout=10)
        return Path(str(path)+'.sig')

    def prepare(self):
        return session.prepare(platform_owner=self.owner,clock_owner=self.clock,base_validation=self.base,
                               source_revision=self.revision,operator_profile_sha256=self.profile)

    def execute(self,prepared=None,signer=None):return (prepared or self.prepare()).execute(signer=signer or self.signer)
    def mode(self,value):(self.f.root/'q15-test-mode').write_text(value)
    def terminal(self):return json.loads((self.root/'terminal.json').read_bytes())

    def stopped(self):
        value=self.terminal();self.assertEqual(value['status'],'STOPPED');self.assertTrue(self.owner.failed)
        self.assertFalse(value['execution_authority']);self.assertFalse(session.supervisor.ProcfsIdentityModel().direct_children())
        if value['native_pid'] is not None:
            self.assertTrue(value['cleanup']['leader_reaped'] and value['cleanup']['process_group_gone'])
            with self.assertRaises(ProcessLookupError):os.kill(value['native_pid'],0)
        self.assertTrue(self.owner.closed);self.assertEqual(self.f.lease.read_bytes(),b'')
        self.assertEqual(self.f.control.read_text(),'1\n')
        self.assertEqual([self.f.value(cpu) for cpu in (0,1,8)],[0,0,0])

    def test_persistent_read_write_child_uses_private_runtime_without_external_loader_hooks(self):
        prepared=self.prepare();original=session.subprocess.Popen;environments=[]
        def spawn(*args,**kwargs):
            if '--execute-stage17-q15-session-v1' in args[0]:environments.append(dict(kwargs['env']))
            return original(*args,**kwargs)
        with mock.patch.dict(os.environ,LD_LIBRARY_PATH='/SOFTWARE-foreign',LD_PRELOAD='/SOFTWARE-preload.so',
                             LD_AUDIT='/SOFTWARE-audit.so'),mock.patch.object(session.subprocess,'Popen',side_effect=spawn):
            result=self.execute(prepared)
        self.assertEqual(result['document']['status'],'Q15_RW_VERIFIED')
        self.assertEqual(environments,[dict(PATH='/usr/bin:/bin',LANG='C',LC_ALL='C',TZ='UTC',
            LD_LIBRARY_PATH=str(self.cf.private_runtime))])
        self.assertEqual(len(self.signed),2);self.owner.restore()

    def test_missing_private_runtime_stops_before_signing_or_spawning_q15(self):
        prepared=self.prepare();(self.cf.private_runtime/'libstdc++.so.6').unlink()
        with mock.patch.object(session.subprocess,'Popen') as spawn,self.assertRaises((OSError,session.clocks.Error)):
            self.execute(prepared)
        spawn.assert_not_called();self.assertEqual(self.signed,[]);self.stopped()

    def test_same_process_buffer_separate_signatures_original_budget_and_scoped_live_completion(self):
        prepared=self.prepare();result=self.execute(prepared);value=result['document']
        self.assertEqual(value['status'],'Q15_RW_VERIFIED');self.assertFalse(value['execution_authority'])
        self.assertEqual(self.signed,['q15-r-authorization.json','q15-w-authorization.json'])
        self.assertEqual(int((self.f.root/'q15-write-entered').read_text()),value['native_pid'])
        self.assertEqual(len(result['raw_bindings']),9);self.assertEqual(self.owner.environment._roles,['near','far','q15'])
        self.assertTrue(value['cleanup']['leader_reaped'] and value['cleanup']['process_group_gone'])
        completed=prepared.completed();proof=completed.proof();self.assertTrue(proof['q15_verified'])
        self.assertEqual(proof['qualification_deadline_monotonic_ns'],self.clock.proof()['qualification_deadline_monotonic_ns'])
        self.assertEqual(proof['binding_scope'],self.owner.owner['binding_scope']);self.assertEqual(len(proof['files']),21)
        for name in session.FLAGS:self.assertFalse(proof[name])
        for key in ('read_barrier','write_barrier'):
            self.assertEqual(value[key]['pid'],value['native_pid'])
            self.assertEqual(value[key]['quiescence']['task_ids'],[value['native_pid']])
            self.assertEqual(value[key]['msr_readbacks'],value['original_msr_readbacks'])
        self.assertEqual(value['read_barrier']['pipe_inode'],value['write_barrier']['pipe_inode'])
        self.owner.restore()

    def test_existing_incomplete_ready_file_waits_for_actual_pipe_barrier(self):
        self.mode('delayed-ready');original=session._waiting;observed=[]
        def waiting(worker,control_fd):
            value=original(worker,control_fd)
            cue=self.hardware.root/'q15-close-publication'
            if (self.hardware.root/'q15-ready-incomplete').exists() and not cue.exists():
                self.assertFalse(value);self.assertEqual(self.signed,['q15-r-authorization.json'])
                self.assertEqual((self.root/'stage17-q15-session-waiting-v1.json').stat().st_size,0)
                observed.append(True);cue.write_text('allow durable publication')
            return value
        with mock.patch.object(session,'_waiting',side_effect=waiting):result=self.execute()
        self.assertEqual(observed,[True]);self.assertEqual(result['document']['status'],'Q15_RW_VERIFIED')

    def test_unavailable_procfs_barrier_stops_and_reaps_without_fallback(self):
        original=session.method.compaction._read
        def read(path,maximum):
            if Path(path).name=='syscall':raise PermissionError('software ptrace access denied')
            return original(path,maximum)
        with mock.patch.object(session.method.compaction,'_read',side_effect=read):
            with self.assertRaisesRegex(PermissionError,'ptrace access denied'):self.execute()
        self.assertEqual(len(self.signed),1);self.stopped()

    def test_denied_read_signature_never_spawns_or_signs_write(self):
        def denied(path):raise ValueError('software read signing denied')
        with self.assertRaisesRegex(ValueError,'signing denied'):self.execute(signer=denied)
        self.assertIsNone(self.terminal()['native_pid']);self.stopped()

    def test_denied_write_signature_reaps_waiting_read_worker(self):
        def denied(path):
            if path.name.startswith('q15-w'):raise ValueError('software write signing denied')
            return self.signer(path)
        with self.assertRaisesRegex(ValueError,'write signing denied'):self.execute(signer=denied)
        self.assertTrue((self.root/'stage17-q15-r-result-v4.json').is_file());self.stopped()

    def test_preexisting_signature_path_is_never_adopted(self):
        prepared=self.prepare();(self.root/'q15-r-authorization.json.sig').write_bytes(b'foreign')
        with self.assertRaisesRegex(session.SessionError,'signature path already occupied'):self.execute(prepared)
        self.assertEqual(self.signed,[]);self.stopped()

    def test_migrated_cpu_rejects_before_write_signature(self):
        self.data['q15-r-cpu-migration-raw-v1.json']['samples'][-1]['cpu']=26;self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'CPU/migration'):self.execute()
        self.assertEqual(self.signed,['q15-r-authorization.json']);self.stopped()

    def test_nonlockfree_atomic_rejects_before_write_signature(self):
        self.data['q15-r-atomic-layout-raw-v1.json']['pointer_atomic_runtime_lock_free']=False;self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'atomic/layout'):self.execute()
        self.assertEqual(len(self.signed),1);self.stopped()

    def test_wrong_page_rejects_before_write_signature(self):
        self.data['q15-r-address-residency-raw-v1.json']['regions'][0]['wrong_node_page_count']=1;self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'residency'):self.execute()
        self.assertEqual(len(self.signed),1);self.stopped()

    def test_wrong_prefetch_capability_rejects_before_write_signature(self):
        self.data['q15-r-software-prefetch-raw-v1.json']['producer_extended_leaf_ecx']=0x100;self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'PRFCHW'):self.execute()
        self.assertEqual(len(self.signed),1);self.stopped()

    def test_uninformative_h0_regular_counter_never_authorizes_write(self):
        self.data['q15-r-output-v3.json']['regular_probe']['counter_value']=0;self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'distinguish'):self.execute()
        self.assertEqual(len(self.signed),1);self.stopped()

    def test_wrong_full_restore_readback_fails_despite_zero_exit(self):
        self.data['q15-w-output-v3.json']['restore_readback'][2]['complete_value_hex']='0000000000000010';self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'apply/restore'):self.execute()
        self.assertEqual(self.terminal()['cleanup']['returncode'],0);self.stopped()

    def test_existing_native_counter_tolerance_is_retained(self):
        self.data['q15-w-output-v3.json']['regular_probe']['counter_value']=2000;self.publish_templates()
        self.assertEqual(self.execute()['document']['status'],'Q15_RW_VERIFIED')

    def test_exceeded_native_counter_tolerance_stops(self):
        self.data['q15-w-output-v3.json']['regular_probe']['counter_value']=2001;self.publish_templates()
        with self.assertRaisesRegex(session.SessionError,'counter tolerance'):self.execute()
        self.stopped()

    def test_live_write_timeout_reaps_without_retry(self):
        self.mode('timeout');original=session._before
        def before(deadline):
            if (self.hardware.root/'q15-write-entered').exists():raise session.SessionError('software original Q15 timeout')
            original(deadline)
        with mock.patch.object(session,'_before',side_effect=before):
            with self.assertRaisesRegex(session.SessionError,'original Q15 timeout'):self.execute()
        self.stopped()

    def test_uncertain_q15_cleanup_retains_lease_and_cannot_claim_restoration(self):
        self.mode('timeout');prepared=self.prepare()
        control_before=(str(self.owner.owner['control_prestate'])+'\n').encode()
        original_before=session._before;child=session.bounded
        deadline=session.archive.parse_json(prepared._context)['qualification_deadline_monotonic_ns']
        primary=session.SessionError('SOFTWARE first Q15 deadline expired')
        captured=[]
        def before(deadline):
            if (self.hardware.root/'q15-write-entered').exists():raise primary
            original_before(deadline)
        def uncertain(process,model,*,leader,force_stop,deadline_ns):
            self.assertEqual(leader.local_pid,process.pid)
            self.assertLessEqual(deadline_ns,deadline)
            captured.append((process,model,leader))
            raise child.Error('SOFTWARE bounded Q15 cleanup uncertainty')
        actual_cleanup=self.actual_cleanup
        try:
            with mock.patch.object(session,'_before',side_effect=before), \
                 mock.patch.object(session.bounded,'_cleanup',side_effect=uncertain), \
                 self.assertRaises(session.SessionError) as raised:
                self.execute(prepared)
            self.assertIs(raised.exception,primary)
            self.assertTrue(any('bounded Q15 cleanup uncertainty' in note for note in primary.__notes__))
            held=[(lease,row) for lease,row in session.clocks._QUARANTINED.items() if row[0] is self.owner]
            self.assertEqual(len(held),1);lease,row=held[0]
            _,process,leader,worker,role,original_end=row
            self.assertEqual(role,'q15');self.assertEqual(captured[0][0],process)
            self.assertTrue(lease._active);self.assertTrue(session.supervisor._SUPERVISOR_LOCK.locked())
            self.assertIsNone(process.returncode);self.assertIsNone(child._peek(process.pid));os.fstat(worker.descriptor)
            self.assertLessEqual(original_end,deadline)
            self.assertEqual(self.terminal()['status'],'STOPPED');self.assertIsNone(self.terminal()['cleanup'])
            self.assertTrue(self.owner.closed);self.assertTrue(self.f.lease.read_bytes())
            self.assertEqual(self.f.control.read_text(),'0\n')
            with mock.patch.object(session.supervisor.SupervisorLease,'enter',side_effect=AssertionError('blocking enter forbidden')):
                with self.assertRaisesRegex(session.clocks.Error,'quarantined'):session.clocks._transport_available()
            with self.assertRaises(session.SessionError):prepared.completed()
        finally:
            # Explicit test-only retirement of the known SOFTWARE worker. The
            # production path retains ownership for independent StopPost recovery.
            for lease,row in list(session.clocks._QUARANTINED.items()):
                if row[0] is not self.owner:continue
                _,process,leader,worker,_,_=row
                proof=actual_cleanup(process,lease.identity_model,leader=leader,force_stop=True,
                                     deadline_ns=time.monotonic_ns()+5*10**9)
                self.assertTrue(proof.leader_reaped and proof.process_group_gone)
                if worker is not None:worker.close()
                for stream in (process.stdout,process.stderr):stream.close()
                lease.close();del session.clocks._QUARANTINED[lease]
                # Reset only temporary OS doubles after actual family cleanup.
                (self.f.cg/'cgroup.procs').write_text('')
                self.f.control.write_bytes(control_before);self.f.lease.write_bytes(b'')

    def test_escaped_child_is_reaped_and_rejects_success(self):
        self.mode('escape')
        with self.assertRaisesRegex(session.SessionError,'abnormal cleanup'):self.execute()
        self.assertTrue(self.terminal()['cleanup']['descendants_detected_after_leader_exit']);self.stopped()

    def test_console_overflow_stops_before_write(self):
        self.mode('console')
        with self.assertRaisesRegex(session.SessionError,'console bound'):self.execute()
        self.assertLessEqual(len(bytes.fromhex(self.terminal()['console_hex'])),16385)
        self.assertEqual(len(self.signed),1);self.stopped()

    def test_nonzero_write_exit_retains_read_evidence(self):
        self.mode('exit-write')
        with self.assertRaisesRegex(session.SessionError,'abnormal cleanup'):self.execute()
        self.assertTrue((self.root/'stage17-q15-r-result-v4.json').is_file());self.stopped()

    def test_signing_deadline_interrupts_callback_and_restores_timer_handler(self):
        original=signal.setitimer;old=signal.getsignal(signal.SIGALRM)
        def timer(kind,seconds,*args):return original(kind,min(seconds,.05),*args)
        def blocked(path):time.sleep(60)
        with mock.patch.object(session.signal,'setitimer',side_effect=timer):
            with self.assertRaisesRegex(session.SessionError,'signing exceeded'):self.execute(signer=blocked)
        self.assertEqual(signal.getsignal(signal.SIGALRM),old);self.assertEqual(signal.getitimer(signal.ITIMER_REAL),(0.0,0.0))
        self.stopped()

    def test_complete_file_ceiling_fits_explicit_external_reservation(self):
        self.assertLessEqual(32*(65536+4096),session.METADATA_BYTES)
        self.assertLessEqual(session.TOTAL_FILES+1,session.METADATA_INODES)

    def test_changed_preparation_latches_restores_and_never_dispatches(self):
        p=self.prepare();path=self.root/'preparation.json';path.chmod(0o600);path.write_bytes(path.read_bytes()+b' ')
        with self.assertRaisesRegex(session.SessionError,'preparation changed'):self.execute(p)
        self.assertFalse((session.platform.ROOT/'worker-q15.json').exists());self.assertTrue(self.owner.closed)
        with self.assertRaises(Exception):self.execute(p)

    def test_invalid_cache_stops_before_creating_namespace(self):
        (self.cache/'size').write_text('unknown\n')
        with self.assertRaisesRegex(session.SessionError,'LLC geometry'):self.prepare()
        self.assertFalse(self.root.exists());self.assertTrue(self.owner.closed)

    def test_foreign_q15_namespace_is_preserved_and_no_failure_appended(self):
        self.root.mkdir();path=self.root/'keep';path.write_bytes(b'foreign evidence')
        with self.assertRaises(FileExistsError):self.prepare()
        self.assertEqual(set(self.root.iterdir()),{path});self.assertEqual(path.read_bytes(),b'foreign evidence')
        self.assertTrue(self.owner.closed)

    def test_repeat_attempt_never_retries_or_reuses_completed_work(self):
        p=self.prepare();self.execute(p)
        with self.assertRaisesRegex(session.SessionError,'already consumed'):self.execute(p)
        self.assertTrue(self.owner.closed);self.assertEqual(len(self.signed),2)

    def test_changed_completed_raw_fails_permanently_without_adoption(self):
        p=self.prepare();self.execute(p);completed=p.completed();path=self.root/'q15-r-output-v3.json'
        raw=path.read_bytes();path.write_bytes(raw+b' ')
        with self.assertRaisesRegex(session.SessionError,'evidence changed'):completed.proof()
        path.write_bytes(raw)
        with self.assertRaisesRegex(session.SessionError,'no retry'):completed.proof()
        self.owner.restore()

    def test_completed_proof_survives_action_deadline_without_extending_it(self):
        p=self.prepare();self.execute(p);completed=p.completed();proof=completed.proof()
        deadline=proof['qualification_deadline_monotonic_ns']
        with mock.patch.object(session.time,'monotonic_ns',return_value=deadline+1):
            later=completed.proof()
        self.assertEqual(later['qualification_deadline_monotonic_ns'],deadline)
        self.assertFalse(later['original_action_deadline_extended']);self.owner.restore()

    def test_mutated_programme_image_revision_or_profile_cannot_change_live_completion(self):
        p=self.prepare();p.revision='c'*40
        with self.assertRaisesRegex(session.SessionError,'programme metadata changed'):self.execute(p)
        self.assertEqual(self.signed,[]);self.assertTrue(self.owner.closed)

    def test_saved_records_cannot_construct_live_prepared_or_completed_owner(self):
        with self.assertRaisesRegex(session.SessionError,'live demo preparation'):
            session.PreparedQ15(None,owner=self.owner,clock_owner=self.clock,base=self.base,context={},validators={},
                preparation={},image=self.image,revision=self.revision,profile=self.profile)
        with self.assertRaisesRegex(session.SessionError,'actual successful'):
            session.CompletedQ15(None,prepared=None,bindings=[])
        self.owner.restore()

    def test_failed_terminal_publication_keeps_original_failure_and_restores(self):
        save=session.platform._save
        def fail(path,value):
            if path.name=='terminal.json':raise OSError('SOFTWARE terminal publication failed')
            return save(path,value)
        def denied(path):raise ValueError('SOFTWARE signing denied')
        with mock.patch.object(session.platform,'_save',fail),self.assertRaisesRegex(ValueError,'signing denied') as caught:
            self.execute(signer=denied)
        self.assertTrue(any('terminal publication failed' in note for note in caught.exception.__notes__))
        self.assertTrue(self.owner.closed);self.assertEqual(self.f.lease.read_bytes(),b'')

    def test_changed_authenticated_trust_semantics_stops_before_signing(self):
        p=self.prepare();p.base.resolutions['S17-EXT-003'].semantic_context['trust']['measurements']['principal']='foreign'
        with self.assertRaisesRegex(session.SessionError,'programme metadata changed'):self.execute(p)
        self.assertEqual(self.signed,[]);self.assertTrue(self.owner.closed)

    def test_changed_validation_schema_stops_before_signing(self):
        p=self.prepare();p.validators['stage17-phase-action-result-v4.schema.json'][1].schema['additionalProperties']=True
        with self.assertRaisesRegex(session.SessionError,'programme metadata changed'):self.execute(p)
        self.assertEqual(self.signed,[]);self.assertTrue(self.owner.closed)

    def test_finalization_failure_preserves_success_receipt_and_durable_stop(self):
        p=self.prepare();original=session._binding
        def fail(path):
            if path.name=='q15-w-output-v3.json' and (self.root/'terminal.json').exists():
                raise OSError('SOFTWARE final binding failure')
            return original(path)
        with mock.patch.object(session,'_binding',side_effect=fail),self.assertRaisesRegex(OSError,'final binding failure'):
            self.execute(p)
        self.assertEqual(self.terminal()['status'],'Q15_RW_VERIFIED')
        failure=json.loads((self.root/'completion-failure.json').read_bytes())
        self.assertEqual(failure['status'],'Q15_COMPLETION_STOPPED');self.assertIn('final binding failure',failure['failure'])
        self.assertFalse(failure['execution_authority']);self.assertIsNone(p._completion);self.assertTrue(self.owner.closed)


    def test_deadline_after_terminal_publication_retains_durable_stop(self):
        p=self.prepare();original=session._before
        def before(deadline):
            if (self.root/'terminal.json').exists():raise session.SessionError('SOFTWARE terminal crossed deadline')
            return original(deadline)
        with mock.patch.object(session,'_before',side_effect=before),self.assertRaisesRegex(session.SessionError,'crossed deadline'):
            self.execute(p)
        failure=json.loads((self.root/'completion-failure.json').read_bytes())
        self.assertTrue(failure['terminal_publication_fully_bound']);self.assertIn('crossed deadline',failure['failure'])
        self.assertIsNone(p._completion);self.assertTrue(self.owner.closed)

    def test_terminal_binding_failure_retains_original_terminal_and_durable_stop(self):
        p=self.prepare();original=session._binding
        def binding(path):
            if path.name=='terminal.json':raise OSError('SOFTWARE terminal bind failure')
            return original(path)
        with mock.patch.object(session,'_binding',side_effect=binding),self.assertRaisesRegex(OSError,'terminal bind failure'):
            self.execute(p)
        self.assertEqual(self.terminal()['status'],'Q15_RW_VERIFIED')
        failure=json.loads((self.root/'completion-failure.json').read_bytes())
        self.assertFalse(failure['terminal_publication_fully_bound']);self.assertIsNone(failure['terminal'])
        self.assertIn('terminal bind failure',failure['failure']);self.assertIsNone(p._completion);self.assertTrue(self.owner.closed)

    def test_signal_stops_reaps_restores_original_handlers_without_retry(self):
        previous={n:signal.getsignal(n) for n in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP)}
        original=session._waiting;sent=[]
        def waiting(worker,control_fd):
            if not sent:sent.append(True);os.kill(os.getpid(),signal.SIGTERM)
            return original(worker,control_fd)
        with mock.patch.object(session,'_waiting',side_effect=waiting),self.assertRaisesRegex(session.SessionError,'interrupted by signal'):
            self.execute()
        self.assertEqual(previous,{n:signal.getsignal(n) for n in previous});self.stopped()

    def test_original_low_descriptor_limit_stops_before_spawning(self):
        p=self.prepare()
        with ExitStack() as held:
            for _ in range(130):held.enter_context(open('/dev/null','rb'))
            with self.assertRaisesRegex(session.SessionError,'inherited descriptors'):self.execute(p)
        self.assertIsNone(self.terminal()['native_pid']);self.stopped()

    def test_changed_actual_prestate_stops_before_read_signature(self):
        p=self.prepare();self.f.set_value(8,15)
        with self.assertRaisesRegex(session.SessionError,'H0/full MSR prestate'):self.execute(p)
        self.assertEqual(self.signed,[]);self.assertIsNone(self.terminal()['native_pid']);self.stopped()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--endpoint',type=Path,required=True)
    parser.add_argument('--clock-endpoint',type=Path,required=True)
    args,remaining=parser.parse_known_args();SessionTests.endpoint=args.endpoint.resolve(strict=True)
    SessionTests.clock_endpoint=args.clock_endpoint.resolve(strict=True);unittest.main(argv=[sys.argv[0],*remaining])
