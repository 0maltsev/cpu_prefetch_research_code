"""Real files/locks/process exit with explicit systemd/physical readback doubles.

Constructed reports below test the independent observer, not scientific custody.
The optional codec case separately connects the actual prospective finalizer.
"""
import argparse
from contextlib import ExitStack
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_exit_v1 as exit_check

PROFILE='a'*64
INVOCATION='b'*32


def command(action):
    expected=exit_check._expected(action,PROFILE)
    return '{ '+' ; '.join(k+'='+expected[k] for k in ('path','argv[]','ignore_errors'))+' ; code=exited ; status=0 ; }'


def operator():
    return dict(Id=exit_check.platform.UNIT,FragmentPath='/run/systemd/system/'+exit_check.platform.UNIT,
        DropInPaths='',Restart='no',NRestarts='0',RemainAfterExit='no',KillMode='control-group',SendSIGKILL='yes',TimeoutStopUSec='4min',
        Environment='',EnvironmentFiles='',OnSuccess=exit_check.OBSERVER,OnFailure='',NeedDaemonReload='no',
        ExecStart=command('run'),ExecStopPost='{ path='+str(exit_check.platform.PYTHON)+' ; argv[]='+str(exit_check.platform.PYTHON)+
            ' -B '+str(exit_check.platform.RECOVERY_SCRIPT)+' ; ignore_errors=no ; code=exited ; status=0 ; }')


class ObserverTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory(prefix='demo-exit-SOFTWARE-');self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name);self.root.chmod(0o700)
        self.store=self.root/'store';self.store.mkdir(mode=0o700)
        self.exit=self.root/'exit';self.exit.mkdir(mode=0o700)
        self.clock=time.monotonic_ns();self.deadline=self.clock+60*10**9
        self.scope=dict(session_id='SOFTWARE_OBSERVER',declaration_sha256='1'*64,exact_request_sha256='2'*64,
            source_bank_report_sha256='3'*64,program_scope_sha256='4'*64,
            window_start_monotonic_ns=self.clock-10**9,
            window_end_monotonic_ns=self.clock-10**9+exit_check.platform.isolation.contract.CAP_NS)
        self.lock=self.store/'owner.lock';self.lock.touch(mode=0o400)
        self.archive=self.store/'archive';self.archive.write_bytes(b'SOFTWARE already verified archive');self.archive.chmod(0o400)
        self.terminal=self.root/'final.json'
        self.terminal.write_bytes(exit_check.records.canonical(dict(scope=self.scope,status='COMPLETE',final_family_complete=True,
            native_process_exit_verified=True,final_capture_custody_verified=True,controller_process_exit_verified=False,
            operational_exit_verified=False)));self.terminal.chmod(0o400)
        # A real exited process identity, independently of manager doubles.
        child=subprocess.Popen([sys.executable,'-B','-c','import time;time.sleep(.1)'])
        ticks=exit_check.platform._ticks(child.pid);child.wait(timeout=10)
        self.operator=operator();self.operator.update(MainPID='0',ControlPID='0',ActiveState='inactive',SubState='dead',
            Result='success',ExecMainCode='1',ExecMainStatus='0',ExecMainPID=str(child.pid),InvocationID=INVOCATION,
            ExecMainStartTimestampMonotonic=str(self.clock//1000-1),ExecMainExitTimestampMonotonic=str(time.monotonic_ns()//1000))
        self.observer=dict(Id=exit_check.OBSERVER,MainPID=str(os.getpid()),ControlGroup='/'+exit_check.OBSERVER,
            ActiveState='active',SubState='running',NRestarts='0',Restart='no',RemainAfterExit='yes',NeedDaemonReload='no',EnvironmentFiles='',
            Environment='',ExecStart=command('exit'),InvocationID='c'*32)
        self.handoff=dict(schema_version=exit_check.SCHEMA,scope=self.scope,boot_id=exit_check.platform.isolation._boot(),
            operator_profile_sha256=PROFILE,controller=dict(stable={k:self.operator[k] for k in exit_check._STABLE},
                invocation_id=INVOCATION,pid=child.pid,start_ticks=str(ticks),manager_start_us=self.operator['ExecMainStartTimestampMonotonic'],
                command=exit_check._command(self.operator['ExecStart']),recovery=exit_check._command(self.operator['ExecStopPost'])),
            final_terminal_path=str(self.terminal),final_terminal_sha256=hashlib.sha256(self.terminal.read_bytes()).hexdigest(),
            final_status='COMPLETE',final_family_complete=True,platform_owner=dict(SOFTWARE_READBACK_DOUBLE=True),
            store_lock_path=str(self.lock),root_identity=exit_check._identity(self.exit),external_exit_deadline_ns=self.deadline,
            catalog=dict(files=[dict(path=str(p),epoch=exit_check._epoch(p),sha256=None if p!=self.terminal else hashlib.sha256(p.read_bytes()).hexdigest())
                for p in (self.lock,self.archive,self.terminal)],directories=[dict(path=str(self.store),identity=exit_check._identity(self.store),names=sorted(os.listdir(self.store)))]),
            controller_process_exit_verified=False,operational_exit_verified=False,**exit_check.FLAGS)
        self.env=dict(INVOCATION_ID='c'*32,MONITOR_UNIT=exit_check.platform.UNIT,MONITOR_INVOCATION_ID=INVOCATION,
            MONITOR_SERVICE_RESULT='success',MONITOR_EXIT_CODE='exited',MONITOR_EXIT_STATUS='0')
        self.stack=ExitStack();self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(exit_check,'ROOT',self.exit))
        self.stack.enter_context(patch.object(exit_check.platform,'_root'))
        self.stack.enter_context(patch.object(exit_check.platform,'_membership',return_value='/'+exit_check.OBSERVER))
        self.stack.enter_context(patch.object(exit_check,'_unit',side_effect=lambda name,deadline:self.operator if name==exit_check.platform.UNIT else self.observer))
        self.readbacks=self.stack.enter_context(patch.object(exit_check,'_readbacks'))
        self.stack.enter_context(patch.dict(os.environ,self.env,clear=True))

    def run_observer(self):
        exit_check._save(self.exit/'controller-handoff.json',self.handoff,self.deadline)
        return exit_check.observe(operator_profile_sha256=PROFILE)

    def test_actual_exited_identity_and_sealed_custody_pass_once_without_raw_read(self):
        result=self.run_observer()
        self.assertEqual(result['status'],'DEMO_OPERATIONALLY_COMPLETE');self.assertTrue(result['operational_exit_verified'])
        self.assertTrue(result['observer_still_running']);self.assertFalse(result['raw_inverse_repeated'])
        self.assertEqual(self.readbacks.call_count,2)
        with self.assertRaises(FileExistsError):exit_check.observe(operator_profile_sha256=PROFILE)

    def test_full_stopping_prefix_is_verified_but_never_complete(self):
        terminal=json.loads(self.terminal.read_bytes());terminal.update(status='STOPPED',final_family_complete=False)
        self.terminal.chmod(0o600);self.terminal.write_bytes(exit_check.records.canonical(terminal));self.terminal.chmod(0o400)
        self.handoff.update(final_status='STOPPED',final_family_complete=False,final_terminal_sha256=hashlib.sha256(self.terminal.read_bytes()).hexdigest())
        self.handoff['catalog']['files'][-1].update(epoch=exit_check._epoch(self.terminal),sha256=self.handoff['final_terminal_sha256'])
        result=self.run_observer();self.assertEqual(result['status'],'DEMO_STOPPED_PREFIX_VERIFIED');self.assertFalse(result['final_family_complete'])

    def test_original_controller_cannot_be_its_own_exit_observer(self):
        self.handoff['controller']['pid']=os.getpid()
        with self.assertRaisesRegex(exit_check.Error,'own exit'):self.run_observer()
        self.assertFalse((self.exit/'observer-attempt.json').exists())

    def test_manager_monitor_invocation_must_match_original(self):
        os.environ['MONITOR_INVOCATION_ID']='d'*32
        with self.assertRaisesRegex(exit_check.Error,'manager trigger'):self.run_observer()

    def test_configured_monitor_environment_cannot_spoof_manager(self):
        self.observer['Environment']='MONITOR_EXIT_STATUS=0'
        with self.assertRaisesRegex(exit_check.Error,'overrides'):self.run_observer()

    def test_duplicate_success_failure_trigger_cannot_omit_monitor_evidence(self):
        self.operator['OnFailure']=exit_check.OBSERVER
        with self.assertRaisesRegex(exit_check.Error,'unambiguous'):self.run_observer()

    def test_restarted_or_reloaded_or_failed_controller_is_not_promoted(self):
        original=copy.deepcopy(self.operator)
        for key,value in [('InvocationID','d'*32),('NRestarts','1'),('NeedDaemonReload','yes'),('ExecMainStatus','1'),('ControlPID','17')]:
            with self.subTest(key=key):
                self.operator=copy.deepcopy(original);self.operator[key]=value
                with self.assertRaises(exit_check.Error):exit_check._stopped(self.handoff,PROFILE,self.deadline)

    def test_successful_controller_without_successful_stop_post_is_rejected(self):
        self.operator['ExecStopPost']=self.operator['ExecStopPost'].replace('status=0','status=1')
        with self.assertRaisesRegex(exit_check.Error,'stop-post'):self.run_observer()
        self.assertTrue((self.exit/'observer-attempt.json').exists());self.assertFalse((self.exit/'operational-exit.json').exists())

    def test_archive_epoch_change_stops_without_decoding_or_deleting_data(self):
        self.archive.chmod(0o600);self.archive.write_bytes(b'changed retained software evidence');self.archive.chmod(0o400)
        with self.assertRaisesRegex(exit_check.Error,'custody epoch'):self.run_observer()
        self.assertTrue(self.archive.is_file());self.assertFalse((self.exit/'operational-exit.json').exists())

    def test_new_unowned_store_file_cannot_be_adopted(self):
        (self.store/'unowned').touch(mode=0o400)
        with self.assertRaisesRegex(exit_check.Error,'census'):self.run_observer()

    def test_busy_original_store_is_not_observed_as_quiescent(self):
        # flock locks belong to open descriptions; a second open must fail even
        # in this process, independently of our manager/readback doubles.
        with self.lock.open('rb') as lock:
            exit_check.fcntl.flock(lock.fileno(),exit_check.fcntl.LOCK_EX|exit_check.fcntl.LOCK_NB)
            with self.assertRaises(BlockingIOError):self.run_observer()

    def test_original_process_must_actually_be_gone(self):
        with self.assertRaisesRegex(exit_check.Error,'still present'):
            exit_check._controller_gone(os.getpid(),exit_check.platform._ticks(os.getpid()))

    def test_unreaped_zombie_is_not_a_completed_controller_exit(self):
        child=subprocess.Popen([sys.executable,'-B','-c','import time;time.sleep(.1)'])
        try:
            ticks=exit_check.platform._ticks(child.pid)
            os.waitid(os.P_PID,child.pid,os.WEXITED|os.WNOWAIT)
            with self.assertRaisesRegex(exit_check.Error,'still present'):exit_check._controller_gone(child.pid,ticks)
        finally:child.wait(timeout=10)

    def test_saved_metadata_hash_cannot_replace_the_original_epoch(self):
        row=self.handoff['catalog']['files'][-1]
        row['sha256']='f'*64
        with self.assertRaisesRegex(exit_check.Error,'metadata bytes'):self.run_observer()

    def test_expired_original_window_stops_before_attempt(self):
        self.handoff['external_exit_deadline_ns']=time.monotonic_ns()-1
        with self.assertRaisesRegex(exit_check.Error,'deadline'):self.run_observer()
        self.assertFalse((self.exit/'observer-attempt.json').exists())

    def test_failed_restoration_preserves_custody_and_attempt(self):
        self.readbacks.side_effect=exit_check.Error('software restoration mismatch')
        with self.assertRaisesRegex(exit_check.Error,'restoration'):self.run_observer()
        self.assertTrue(self.archive.exists());self.assertTrue((self.exit/'observer-attempt.json').exists())


class CompositionTests(unittest.TestCase):
    options=None

    @unittest.skipUnless(os.geteuid()==0,'actual closed-child composition requires the root stand')
    def test_actual_prepared_finalizer_publishes_once_without_self_exit_claim(self):
        if self.options is None:self.skipTest('explicit codec libraries required for composition')
        import test_stage18_demo_finalization_v1 as fixture
        fixture.FinalTests.options=self.options;fixture.FinalTests.setUpClass()
        helper=fixture.FinalTests('runTest');self.addCleanup(helper.doCleanups)
        with ExitStack() as stack:
            props=operator();props.update(MainPID=str(os.getpid()),ExecMainPID=str(os.getpid()),ControlGroup='/'+exit_check.platform.UNIT,
                InvocationID=INVOCATION,ActiveState='active',SubState='running',ExecMainStartTimestampMonotonic=str(time.monotonic_ns()//1000))
            # Fixtures explicitly double all systemd/MSR/OS facts. Files, native
            # peer lifetime, original analysis, archive, release and ACK are real.
            owner=[]
            def prepare(f,s,p):
                props['ExecStopPost']=operator()['ExecStopPost']
                stack.enter_context(patch.object(exit_check,'ROOT',f.c.base/'exit'))
                stack.enter_context(patch.object(exit_check,'_unit',return_value=props))
                stack.enter_context(patch.dict(os.environ,INVOCATION_ID=INVOCATION))
                owner.append(exit_check.Preparation(finalizer=p,operator_profile_sha256=PROFILE,external_exit_ns=60*10**9))
            with helper.completed(before_collection=prepare,external_exit_ns=60*10**9) as (f,s,p):
                original=exit_check.final.Preparation.execute
                def finished(prepared):
                    result=original(prepared)
                    # The completed finish-stage cutoff is retired. Handoff
                    # must use its separately reserved ORIGINAL exit deadline.
                    prepared._operation_end=time.monotonic_ns()-1
                    return result
                with patch.object(exit_check.final.Preparation,'execute',side_effect=finished):result=owner[0].execute()
                self.assertEqual(result['status'],'STOPPED')
                handoff=json.loads((exit_check.ROOT/'controller-handoff.json').read_bytes())
                self.assertFalse(handoff['controller_process_exit_verified']);self.assertFalse(handoff['final_family_complete'])
                self.assertGreater(len(handoff['catalog']['files']),20)
                self.assertEqual(set(f.store._inventory),{(None if Path(row['path']).parent==f.store.root else Path(row['path']).parent.name,Path(row['path']).name)
                    for row in handoff['catalog']['files'] if f.store.root in Path(row['path']).parents})
                with self.assertRaisesRegex(exit_check.Error,'once-only'):owner[0].execute()


class ProspectiveBindingTests(unittest.TestCase):
    def test_environment_file_absence_requires_actual_typed_manager_read(self):
        deadline=time.monotonic_ns()+10**9
        with patch.object(exit_check,'_busctl',side_effect=['o "/org/freedesktop/systemd1/unit/SOFTWARE"','a(sb) 0']) as bus:
            exit_check._empty_environment_files(exit_check.platform.UNIT,deadline)
            self.assertEqual(bus.call_count,2)
        with patch.object(exit_check,'_busctl',side_effect=['o "/org/freedesktop/systemd1/unit/SOFTWARE"','a(sb) 1 "/tmp/env" false']):
            with self.assertRaisesRegex(exit_check.Error,'array must be empty'):exit_check._empty_environment_files(exit_check.platform.UNIT,deadline)

    def test_mutated_exit_allowance_stops_before_entering_finalization(self):
        # A controlled owner double isolates the pre-dispatch binding check.
        # It cannot establish a live finalization or scientific admission.
        class Finalizer:pass
        p=Finalizer();p.session=Finalizer();p.session.scope={}
        owner=object.__new__(exit_check.Preparation);owner.finalizer=p;owner._unit={};owner._profile=PROFILE
        owner._boot='SOFTWARE';owner._root_identity=[1,2];owner._seal='d'*64;owner._exit_ns=60*10**9
        owner._pid=os.getpid();owner._thread=threading.get_ident();owner.used=False
        owner._raw=exit_check.records.canonical(owner._state());exit_check._OWNERS[p]=(owner,owner._raw)
        owner._exit_ns+=1
        try:
            with patch.object(exit_check.final.Preparation,'execute',side_effect=AssertionError('finalization must not begin')) as dispatch:
                with self.assertRaisesRegex(exit_check.Error,'prospective exit binding'):owner.execute()
                dispatch.assert_not_called()
            self.assertTrue(owner.used)
        finally:exit_check._OWNERS.pop(p)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path)
    options,remaining=parser.parse_known_args()
    if all(vars(options).values()):CompositionTests.options=options
    elif any(vars(options).values()):parser.error('supply all six codec library bindings')
    unittest.main(argv=[sys.argv[0],*remaining])
