"""SOFTWARE OS doubles, real files/FDs and optional actual no-grant worker.

No systemd, cgroup, scheduler or hardware state is changed by these tests.
Only the explicit production-image cases run a child, without a start grant.
"""
import argparse
from contextlib import contextmanager
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_isolation_v1 as isolation
import test_stage18_demo_native_process_v1 as processes


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory(prefix='stage18-isolation-SOFTWARE-');self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name);self.cg=self.root/'reserved';self.cg.mkdir()
        (self.cg/'cgroup.procs').write_text('');(self.cg/'cgroup.events').write_text('populated 0\n')
        start=time.monotonic_ns()-10**9
        self.scope=dict(session_id='SOFTWARE_ISOLATION',declaration_sha256='1'*64,exact_request_sha256='2'*64,
                        source_bank_report_sha256='3'*64,program_scope_sha256='4'*64,
                        window_start_monotonic_ns=start,window_end_monotonic_ns=start+isolation.contract.CAP_NS)
        self.config=isolation.prospective_config(scope=self.scope,operator_revision='a'*40,remaining_work_ns=3600*10**9,cleanup_ns=300*10**9)
        self.affinity=set(os.sched_getaffinity(0));self.restores=[];self.retained=[];self.lifetimes=[]
        self.pre=dict(boot_id=isolation._boot(),partition_path=str(self.cg),operator_config=self.config,operator_script_sha256=isolation.CORE_SHA,
                      prestate=dict(partition_identity=self.identity(self.cg),keeper_deadline_monotonic_ns=self.scope['window_end_monotonic_ns']-10**9))
        def prepared(config):
            value=copy.deepcopy(self.pre);value['operator_config']=copy.deepcopy(config);return value
        self.core=SimpleNamespace(Q=self.root,prepare=prepared,restore=self.restored,
            retain=self.retain,read=lambda p:Path(p).read_text().strip(),identity=self.identity,
            isolated_state=lambda:dict(software_fixture=True),verify_remaining_lifetime=lambda *args:self.lifetimes.append(args))
        self.commands=dict(deadline=self.scope['window_end_monotonic_ns'],preparing=False)

    def identity(self,path):
        s=Path(path).stat(follow_symlinks=False);return [s.st_dev,s.st_ino]

    def retain(self,path,value):
        self.retained.append(value);Path(path).write_bytes(isolation.base.archive.canonical(value))

    def restored(self,state):
        self.restores.append(state)
        (self.root/'restoration.json').write_text(json.dumps(dict(verified=True,errors=[],partition_absent=True,
            root_restoration_verified=True,maintenance_restoration_verified=True)))

    def owner(self):
        return isolation.Isolation(isolation._TOKEN,scope=self.scope,core=self.core,preparation=self.pre,
            affinity=self.affinity,commands=self.commands,remaining_work_ns=3600*10**9,cleanup_ns=300*10**9)

    @contextmanager
    def os_double(self):
        # Affinity calls are simulated; real control bytes and FD epochs remain.
        with patch.object(isolation,'CG',self.cg),patch.object(isolation.os,'sched_setaffinity'):
            yield

    def test_original_core_bytes_remain_unchanged(self):
        raw=(ROOT/'tools/stage17_recovery_isolation_core_v1.py').read_bytes()
        self.assertEqual(len(raw),23863)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'49e20041be148142898e46bb6bc72d15cbb4b23859aee12403c5586594358a8a')
        old=b'and evidence.is_relative_to("/home/omaltsev/stage17-owner-evidence"), "owned evidence root required")'
        new=b'and evidence.is_relative_to("/var/lib/cpu-prefetch-stage18"), "owned evidence root required")'
        self.assertEqual(raw.count(old),1)
        demo=(ROOT/'tools/stage18_demo_isolation_core_v1.py').read_bytes()
        self.assertEqual(demo,raw.replace(old,new,1))
        self.assertEqual(len(demo),isolation.CORE_SIZE)
        self.assertEqual(hashlib.sha256(demo).hexdigest(),isolation.CORE_SHA)
        self.assertEqual(sum(a!=b for a,b in zip(raw.splitlines(),demo.splitlines(),strict=True)),1)

    def test_prospective_config_preserves_exact_four_day_end_and_new_namespace(self):
        self.assertEqual(self.config['unit_name'],'cpu-prefetch-recovery-stage18-demo-11.service')
        self.assertEqual(self.config['evidence_root'],'/var/lib/cpu-prefetch-stage18/stage18-demo-11/isolation')
        self.assertEqual(self.config['protected_work_ns'],3900*10**9)
        self.assertLess(self.config['lifecycle_seconds']*10**9+isolation.PREPARE_NS,
                        self.scope['window_end_monotonic_ns']-time.monotonic_ns())
        bad=copy.deepcopy(self.scope);bad['window_end_monotonic_ns']-=3*86400*10**9
        with self.assertRaisesRegex(isolation.Error,'four-day'):
            isolation.prospective_config(scope=bad,operator_revision='a'*40,remaining_work_ns=10**9,cleanup_ns=10**9)
        with self.assertRaisesRegex(isolation.Error,'cannot cover'):
            isolation.prospective_config(scope=self.scope,operator_revision='a'*40,remaining_work_ns=isolation.contract.CAP_NS,cleanup_ns=10**9)

    def test_idle_observation_is_not_hardware_or_execution_qualification(self):
        with self.os_double():
            owner=self.owner();report=owner.observe_idle();self.assertEqual(report['binding_scope'],self.scope)
            self.assertTrue(self.lifetimes)
            for flag in isolation.FLAGS:self.assertFalse(report[flag])
            result=owner.restore()
            for field in ('cpu_isolation_restoration_verified','maintenance_restoration_verified','controller_affinity_restoration_verified'):
                self.assertTrue(result[field])
            self.assertFalse(result['hardware_restoration_verified']);self.assertFalse(result['compaction_restoration_verified'])
            self.assertFalse(result['operational_exit_verified']);self.assertEqual(result['errors'],[])
            with self.assertRaisesRegex(isolation.Error,'stopped'):owner.restore()
            self.assertEqual(len(self.restores),1)

    def test_changed_scope_bytes_stop_owner_and_do_not_accept_saved_json(self):
        with self.os_double():
            owner=self.owner();owner._scope_raw+=b' '
            with self.assertRaisesRegex(isolation.Error,'metadata changed'):owner.observe_idle()
            with self.assertRaisesRegex(isolation.Error,'stopped'):owner.observe_idle()
        with self.assertRaisesRegex(isolation.Error,'only actual preparation'):
            isolation.Isolation(None,scope=self.scope,core=self.core,preparation=self.pre,affinity=self.affinity,
                commands=self.commands,remaining_work_ns=10**9,cleanup_ns=10**9)

    def test_busy_or_replaced_partition_stops_without_restoration_actions(self):
        with self.os_double():
            for changed in ('busy','identity'):
                with self.subTest(changed=changed):
                    owner=self.owner()
                    if changed=='busy':(self.cg/'cgroup.procs').write_text('123\n')
                    else:self.pre['prestate']['partition_identity'][1]+=1;owner=self.owner()
                    with self.assertRaisesRegex(isolation.Error,'not empty'):owner.observe_idle()
                    self.assertTrue(owner._failed);self.assertEqual(self.restores,[])
                    (self.cg/'cgroup.procs').write_text('')

    def test_ordered_single_use_qualification_fds_do_not_claim_success(self):
        with self.os_double():
            owner=self.owner()
            for role in ('near','far','q15'):
                with owner.qualification_entry(role=role) as entry:
                    fd=entry['descriptor'];self.assertGreaterEqual(os.fstat(fd).st_ino,1)
                    self.assertEqual(entry['relative_path'],'/'+isolation.UNIT+'/reserved')
                with self.assertRaises(OSError):os.fstat(fd)
            with self.assertRaisesRegex(isolation.Error,'order or reuse'):
                with owner.qualification_entry(role='q15'):pass
            owner.restore()

    def test_failed_qualification_entry_stops_next_role_but_restores(self):
        with self.os_double():
            owner=self.owner()
            with self.assertRaisesRegex(RuntimeError,'fixture'):
                with owner.qualification_entry(role='near'):raise RuntimeError('fixture failure')
            with self.assertRaisesRegex(isolation.Error,'stopped'):
                with owner.qualification_entry(role='far'):pass
            self.assertIsNone(owner._placement);owner.restore();self.assertEqual(len(self.restores),1)

    def test_live_native_prevents_os_cleanup_and_preserves_error_evidence(self):
        with self.os_double():
            owner=self.owner();owner._native=SimpleNamespace(process=SimpleNamespace(poll=lambda:None))
            with self.assertRaisesRegex(isolation.Error,'restoration incomplete'):owner.restore()
            self.assertEqual(self.restores,[]);self.assertIn('native is still live',self.retained[-1]['errors'][0])

    def test_expired_window_cleanup_is_bounded_and_never_extends_collection(self):
        with self.os_double():
            owner=self.owner();owner._end=time.monotonic_ns()-1;before=time.monotonic_ns()
            with self.assertRaisesRegex(isolation.Error,'restoration incomplete'):owner.restore()
            self.assertLessEqual(self.commands['deadline']-before,isolation.STOP_NS+10**9)
            report=self.retained[-1];self.assertTrue(report['operational_deadline_overrun'])
            self.assertTrue(report['cpu_isolation_restoration_verified']);self.assertFalse(report['execution_authority'])

    def test_failed_os_restore_still_attempts_affinity_and_retains_failure(self):
        with self.os_double() as _,patch.object(self.core,'restore',side_effect=RuntimeError('OS fixture failed')):
            owner=self.owner()
            with self.assertRaisesRegex(isolation.Error,'restoration incomplete'):owner.restore()
            report=self.retained[-1];self.assertTrue(report['controller_affinity_restoration_verified'])
            self.assertFalse(report['cpu_isolation_restoration_verified']);self.assertIn('OS fixture failed',report['errors'])

    def test_native_placement_rejects_json_before_writes_and_cannot_retry(self):
        with self.os_double():
            owner=self.owner()
            with self.assertRaisesRegex(isolation.Error,'actual owned waiting'):owner.place_waiting({})
            self.assertEqual((self.cg/'cgroup.procs').read_text(),'')
            with self.assertRaisesRegex(isolation.Error,'stopped'):owner.place_waiting({})
            owner.restore()

    def test_prepare_owns_actual_result_and_cleans_failed_post_prepare_observation(self):
        model=SimpleNamespace(verify_stable=lambda:None,direct_children=lambda:{})
        with self.os_double(),patch.object(isolation.os,'geteuid',return_value=0),patch.object(isolation,'_load_core',return_value=self.core), \
             patch('stage17_process_group_supervisor_v3.ProcfsIdentityModel',return_value=model):
            owner=isolation.prepare(scope=self.scope,operator_revision='a'*40,remaining_work_ns=3600*10**9,cleanup_ns=300*10**9)
            owner.restore();self.assertEqual(len(self.restores),1)
            self.pre['prestate']['keeper_deadline_monotonic_ns']=self.scope['window_end_monotonic_ns']+1
            with self.assertRaisesRegex(isolation.Error,'keeper/boot/partition differs'):
                isolation.prepare(scope=self.scope,operator_revision='a'*40,remaining_work_ns=3600*10**9,cleanup_ns=300*10**9)
            self.assertEqual(len(self.restores),2)

    def test_existing_children_block_preparation_before_loading_os_core(self):
        model=SimpleNamespace(verify_stable=lambda:None,direct_children=lambda:{123:'SOFTWARE-source-worker'})
        with patch.object(isolation.os,'geteuid',return_value=0),patch.object(isolation,'_load_core') as loaded, \
             patch('stage17_process_group_supervisor_v3.ProcfsIdentityModel',return_value=model):
            with self.assertRaisesRegex(isolation.Error,'children remain'):
                isolation.prepare(scope=self.scope,operator_revision='a'*40,remaining_work_ns=3600*10**9,cleanup_ns=300*10**9)
            loaded.assert_not_called();self.assertEqual(self.restores,[])

    def test_duplicate_or_oversize_restoration_report_is_never_success(self):
        for raw in (b'{"verified":true,"verified":false}',b' '* (1024**2+1)):
            with self.subTest(length=len(raw)),self.os_double():
                def restore(_): (self.root/'restoration.json').write_bytes(raw)
                with patch.object(self.core,'restore',side_effect=restore):
                    with self.assertRaisesRegex(isolation.Error,'restoration incomplete'):self.owner().restore()
                self.assertFalse(self.retained[-1]['cpu_isolation_restoration_verified'])

    def test_os_restore_never_polls_or_reaps_a_still_owned_native_leader(self):
        with self.os_double():
            owner=self.owner()
            def forbidden():raise AssertionError('must not reap a supervised leader')
            owner._native=SimpleNamespace(_closed=False,process=SimpleNamespace(poll=forbidden))
            with self.assertRaisesRegex(isolation.Error,'restoration incomplete'):owner.restore()
            self.assertEqual(self.restores,[]);self.assertIn('native is still live or owned',self.retained[-1]['errors'][0])


class NativePlacementTests(unittest.TestCase):
    options=None;revision=None
    prepared=processes.ProcessTests.prepared
    spawn=processes.ProcessTests.spawn

    @classmethod
    def setUpClass(cls):
        if cls.options is None:raise unittest.SkipTest('explicit production image not supplied; no fallback image')
        processes.ProcessTests.setUpClass.__func__(cls)

    def test_actual_no_grant_child_with_os_placement_doubles_and_reap_before_restore(self):
        with self.prepared() as (p,store,root):
            fixture=EnvironmentTests('runTest');fixture.setUp()
            try:
                fixture.scope=p.scope
                with fixture.os_double():
                    owner=fixture.owner()
                    for role in ('near','far','q15'):
                        with owner.qualification_entry(role=role):pass
                    with self.spawn(p,store) as worker:
                        real_read=Path.read_text
                        def read(path,*args,**kwargs):
                            if str(path)==f'/proc/{worker.process.pid}/cgroup':return '0::/'+isolation.UNIT+'/reserved\n'
                            return real_read(path,*args,**kwargs)
                        with patch.object(Path,'read_text',read),patch.object(isolation.os,'sched_getaffinity',return_value={2}):
                            report=owner.place_waiting(worker)
                        self.assertEqual(report['native_pid'],worker.process.pid)
                        self.assertFalse(report['native_start_grant_sent']);self.assertIsNone(worker.process.poll())
                        self.assertEqual(set(root.iterdir()),{root/'s18-native-worker-entry.json'})
                    self.assertEqual(worker.process.returncode,1)
                    (fixture.cg/'cgroup.procs').write_text('') # simulated kernel removal after actual reap
                    owner.restore();self.assertEqual(len(fixture.restores),1)
            finally:fixture.doCleanups()

    def test_wrong_observed_membership_stops_after_move_until_actual_child_reaped(self):
        with self.prepared() as (p,store,root):
            fixture=EnvironmentTests('runTest');fixture.setUp()
            try:
                fixture.scope=p.scope
                with fixture.os_double():
                    owner=fixture.owner()
                    for role in ('near','far','q15'):
                        with owner.qualification_entry(role=role):pass
                    with self.spawn(p,store) as worker:
                        real_read=Path.read_text
                        def read(path,*args,**kwargs):
                            if str(path)==f'/proc/{worker.process.pid}/cgroup':return '0::/SOFTWARE-wrong-membership\n'
                            return real_read(path,*args,**kwargs)
                        with patch.object(Path,'read_text',read),patch.object(isolation.os,'sched_getaffinity',return_value={2}):
                            with self.assertRaisesRegex(isolation.Error,'cgroup/affinity differs'):owner.place_waiting(worker)
                        self.assertTrue(owner._failed);self.assertIs(owner._native,worker)
                        self.assertEqual((fixture.cg/'cgroup.procs').read_text(),str(worker.process.pid)+'\n')
                        with self.assertRaisesRegex(isolation.Error,'stopped'):owner.place_waiting(worker)
                        self.assertEqual(set(root.iterdir()),{root/'s18-native-worker-entry.json'})
                    self.assertEqual(worker.process.returncode,1)
                    (fixture.cg/'cgroup.procs').write_text('');owner.restore()
                    self.assertEqual(len(fixture.restores),1)
            finally:fixture.doCleanups()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path);parser.add_argument('--revision')
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path)
    options,remaining=parser.parse_known_args();NativePlacementTests.options=options if options.native else None
    NativePlacementTests.revision=options.revision
    unittest.main(argv=[sys.argv[0],*remaining])
