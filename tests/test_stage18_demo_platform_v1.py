"""D482 SOFTWARE files/locks/MSR-byte I/O with explicit privileged OS doubles.

No stand/sysctl/cgroup/hardware mutation. One actual fork tests owner death;
systemd, namespace, scheduler and device discovery are simulated boundaries.
"""
from contextlib import ExitStack
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import shlex
import sys
import time
import types
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools'),str(R/'tests')]
import stage18_demo_platform_v1 as platform
import test_stage18_demo_isolation_v1 as fixtures


class PlatformTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.EnvironmentTests('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.root=self.f.root;self.cg=self.root/'unit/reserved';self.cg.parent.mkdir()
        self.f.cg.rename(self.cg);self.f.cg=self.cg
        (self.root/'runtime').mkdir(mode=0o700)
        self.script=self.root/'runtime/stop_post.py';self.script.write_bytes(platform.stop_post_script());self.script.chmod(0o400)
        self.image=platform.runtime.ImageBinding(self.script,self.script.stat().st_size,hashlib.sha256(self.script.read_bytes()).hexdigest())
        self.control=self.root/'control';self.control.write_text('1\n');self.lease=self.root/'lease';self.lease.write_bytes(b'')
        self.family=platform.monitored_family(dict(schema_version='cpu-prefetch-stage18-exact-demo-family-input/1',
            ceiling_request=dict(captures=[dict(monitoring=dict(environment_sources=[])) for _ in range(360)])))
        self.f.scope['exact_request_sha256']=platform.isolation.native.sha(self.family)
        self.f.pre['partition_path']=str(self.cg);self.f.pre['operator_config']['evidence_root']=str(self.root/'isolation')
        state=self.f.pre['prestate'];state.update(root=dict(software_root='unchanged'),maintenance_before={},
            keeper_pid=70002,keeper_start_ticks='17',unit_identity=self.f.identity(self.cg.parent))
        (self.cg.parent/'cgroup.procs').write_text('');(self.cg.parent/'supervisor').mkdir()
        (self.cg.parent/'supervisor/cgroup.procs').write_text('70002\n')
        self.files={}
        for cpu in platform.CPUS:
            p=self.root/f'msr-{cpu}';p.write_bytes(bytes(0x1a4+8));self.files[cpu]=p
        self.core=self.f.core
        self.core.configure=lambda _:None;self.core.root_state=lambda:dict(software_root='unchanged')
        self.core.TIMER_SERVICES={};self.core.systemd_state=lambda _:{'UnitFileState':'enabled','ActiveState':'active'}
        self.core.restore=self.restore_os
        self.stack=ExitStack();self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(platform,'ROOT',self.root/'platform'))
        self.stack.enter_context(patch.object(platform,'RECOVERY_SCRIPT',self.script))
        self.stack.enter_context(patch.object(platform,'_root'))
        # Managed / and /tmp are mapped to UID65534. Stand ancestor ownership
        # is an explicit OS double; staged directory modes/entries stay real.
        self.stack.enter_context(patch.object(platform,'_namespace_ancestors'))
        self.stack.enter_context(patch.object(platform.original,'CONTROL',self.control))
        self.stack.enter_context(patch.object(platform.original,'LEASE',self.lease))
        self.stack.enter_context(patch.object(platform.isolation,'CG',self.cg))
        self.stack.enter_context(patch.object(platform.isolation,'EVIDENCE',self.root/'isolation'))
        self.stack.enter_context(patch.object(platform.isolation,'_load_core',return_value=self.core))
        self.stack.enter_context(patch.object(platform.os,'sched_setaffinity'))
        self.stack.enter_context(patch.object(platform,'_membership',side_effect=lambda pid:'/'+platform.UNIT))
        self.stack.enter_context(patch.object(platform,'_unit',side_effect=self.unit))
        self.real_dependencies=platform._recovery_dependencies
        self.dependency_verifier=self.stack.enter_context(patch.object(platform,'_recovery_dependencies',return_value=([dict(
            path=str(self.script),size_bytes=self.image.size_bytes,sha256=self.image.sha256,
            file_epoch=list(platform.records.file_stamp(self.script.stat())))],[])))
        self.stack.enter_context(patch.object(platform.devices,'_open_msr',side_effect=self.open_msr))
        self.stack.enter_context(patch.object(platform.processes,'ProcfsIdentityModel',return_value=type('OSNamespaceDouble',(),{
            'verify_stable':lambda _:None,'direct_children':lambda _:{} })()))
        self.stack.enter_context(patch.object(platform,'_systemctl',side_effect=self.systemctl))

    def open_msr(self,cpu,writable=False):
        fd=os.open(self.files[cpu],os.O_RDWR if writable else os.O_RDONLY);s=os.fstat(fd)
        return fd,(s.st_dev,s.st_ino,s.st_rdev)

    def unit(self,*args):
        return dict(MainPID=str(os.getpid()),ControlPID='0',ControlGroup='/'+platform.UNIT,
            KillMode='control-group',SendSIGKILL='yes',NeedDaemonReload='no',
            TimeoutStopUSec='4min',EnvironmentFiles='',
            Environment=shlex.join(k+'='+os.environ[k] for k in ('PYTHONPATH','LD_LIBRARY_PATH','PYTHONHOME') if k in os.environ),
            ExecStopPost='{ path='+str(platform.PYTHON)+' ; argv[]='+str(platform.PYTHON)+' -B '+str(self.script)+' ; ignore_errors=no ; }')

    def systemctl(self,*args,deadline):
        if args==('stop',platform.isolation.UNIT):shutil.rmtree(self.cg.parent)
        return ''

    def restore_os(self,state):
        self.f.restores.append(state)
        if self.cg.parent.exists():shutil.rmtree(self.cg.parent)
        (self.core.Q/'restoration.json').write_text(json.dumps(dict(verified=True,errors=[],partition_absent=True,
            root_restoration_verified=True,maintenance_restoration_verified=True)))

    def prepare(self,images=None):
        environment=self.f.owner()
        supervision=platform.verify_supervision(recovery_script=self.image,deadline_ns=self.f.scope['window_end_monotonic_ns'])
        owned=platform.prepare(environment_owner=environment,supervision=supervision,family_input=self.family,
            images=images or {k:self.image for k in platform.ROLES})
        self.addCleanup(owned.guard.unlock);return owned

    def value(self,cpu):
        with self.files[cpu].open('rb') as f:f.seek(0x1a4);return int.from_bytes(f.read(8),'little')

    def set_value(self,cpu,value):
        with self.files[cpu].open('r+b') as f:f.seek(0x1a4);f.write(value.to_bytes(8,'little'))

    def test_owner_approval_is_exact_and_supplies_no_execution_or_measured_prestate(self):
        raw=platform._policy();self.assertEqual(hashlib.sha256(raw).hexdigest(),platform.POLICY_SHA)
        v=json.loads(raw);self.assertEqual(v['requested_control_value'],0);self.assertIsNone(v['actual_prestate'])
        for field in ('execution_authority','source_generation_authority','empirical_qualification_authority','automatic_retry'):
            self.assertFalse(v[field])

    def test_monitored_copy_preserves_science_and_refuses_duplicate_or_changed_controls(self):
        source=copy.deepcopy(self.family);source['ceiling_request']['captures'][0]['monitoring']['environment_sources']=[]
        out=platform.monitored_family(source);self.assertEqual(out,self.family)
        self.assertEqual(source['ceiling_request']['captures'][0]['monitoring']['environment_sources'],[])
        for changed in ('duplicate','size'):
            v=copy.deepcopy(self.family);rows=v['ceiling_request']['captures'][0]['monitoring']['environment_sources']
            if changed=='duplicate':rows.append(copy.deepcopy(rows[0]))
            else:rows[0]['byte_capacity']=64
            with self.assertRaisesRegex(platform.Error,'changed or duplicate'):platform.monitored_family(v)

    def test_durable_owner_intent_and_bound_lease_precede_actual_control_write(self):
        real=platform._Control.write;observed=[]
        def write(control,value):
            self.assertTrue((platform.ROOT/'owner.json').exists());self.assertTrue((platform.ROOT/'guard/intent.json').exists())
            lease=json.loads(self.lease.read_bytes());owner=(platform.ROOT/'owner.json').read_bytes()
            self.assertEqual(lease['owner_sha256'],hashlib.sha256(owner).hexdigest());observed.append(value);real(control,value)
        with patch.object(platform._Control,'write',write):owned=self.prepare()
        self.assertEqual(observed,[0]);self.assertEqual(self.control.read_text(),'0\n')
        self.assertEqual(owned.guard.intent['observed_prestate'],1);owned.restore()

    def test_exact_hardware_and_original_one_restore_then_durable_lease_clear(self):
        owned=self.prepare()
        for cpu in platform.CPUS:self.set_value(cpu,15)
        result=owned.restore()
        self.assertTrue(result['compaction_restoration_verified']);self.assertEqual(result['errors'],[])
        self.assertEqual([self.value(cpu) for cpu in platform.CPUS],[0,0,0])
        self.assertEqual(self.control.read_text(),'1\n');self.assertEqual(self.lease.read_bytes(),b'')
        self.assertTrue((platform.ROOT/'normal-platform.json').exists());self.assertTrue((platform.ROOT/'guard/restoration.json').exists())
        with self.assertRaisesRegex(platform.Error,'original live'):owned.restore()

    def test_observed_zero_prestate_never_becomes_one(self):
        self.control.write_text('0\n');owned=self.prepare();self.assertEqual(owned.owner['control_prestate'],0)
        owned.restore();self.assertEqual(self.control.read_text(),'0\n')

    def test_changed_control_latches_even_after_value_is_repaired(self):
        owned=self.prepare();self.control.write_text('1\n')
        with self.assertRaisesRegex(RuntimeError,'became enabled'):owned.check(boundary='AFTER_CAPTURE',ordinal=359)
        self.control.write_text('0\n')
        with self.assertRaisesRegex(platform.Error,'no automatic retry'):owned.check(boundary='BEFORE_ACK',ordinal=359)
        owned.restore()

    def test_unrelated_msr_change_never_overwritten_and_lease_stays_occupied(self):
        owned=self.prepare();self.set_value(8,0x10000|15);self.set_value(1,15)
        with self.assertRaisesRegex(platform.Error,'restoration failed'):owned.restore()
        self.assertEqual(self.value(8),0x10000|15);self.assertEqual(self.value(1),0)
        self.assertEqual(self.control.read_text(),'0\n');self.assertTrue(self.lease.read_bytes())
        self.assertFalse((platform.ROOT/'normal-platform.json').exists())

    def test_failed_os_restore_keeps_compaction_lease_and_original_error(self):
        owned=self.prepare()
        with patch.object(self.core,'restore',side_effect=RuntimeError('SOFTWARE OS failure')):
            with self.assertRaisesRegex(platform.Error,'restoration failed'):owned.restore()
        self.assertEqual(self.control.read_text(),'0\n');self.assertTrue(self.lease.read_bytes())
        self.assertIn('restoration',json.loads((platform.ROOT/'normal-restoration.json').read_bytes())['errors'][-1])

    def test_live_partition_prevents_any_msr_or_control_restoration(self):
        owned=self.prepare();(self.cg/'cgroup.procs').write_text('70009\n');self.set_value(0,15)
        with self.assertRaisesRegex(platform.Error,'restoration failed'):owned.restore()
        self.assertEqual(self.value(0),15);self.assertTrue(self.lease.read_bytes());self.assertEqual(self.f.restores,[])

    def test_tampered_owner_or_replaced_control_cannot_continue(self):
        owned=self.prepare();p=platform.ROOT/'owner.json';p.chmod(0o600);p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaisesRegex(platform.Error,'capsule changed'):owned.check(boundary='ADMISSION')
        self.assertTrue(self.lease.read_bytes())

    def test_replaced_lease_or_foreign_lease_never_overwritten(self):
        self.lease.write_bytes(b'foreign-occupied')
        with self.assertRaises(Exception):self.prepare()
        self.assertEqual(self.lease.read_bytes(),b'foreign-occupied');self.assertEqual(self.control.read_text(),'1\n')

    def test_lease_replaced_between_capsule_and_lock_rejects_before_control_mutation(self):
        lock=platform._Lease.lock
        def replaced(guard):
            self.lease.rename(self.root/'old-lease');self.lease.write_bytes(b'')
            return lock(guard)
        with patch.object(platform._Lease,'lock',replaced),self.assertRaisesRegex(platform.Error,'lease inode changed'):
            self.prepare()
        self.assertEqual(self.control.read_text(),'1\n');self.assertEqual(self.lease.read_bytes(),b'')
        self.assertFalse((platform.ROOT/'guard/intent.json').exists())

    def test_expired_guard_cannot_resume_but_mandatory_restore_can_complete(self):
        owned=self.prepare();owned.guard.deadline_ns=time.monotonic_ns()-1
        with self.assertRaisesRegex(RuntimeError,'finite deadline'):owned.check(boundary='FINAL')
        self.assertEqual(owned.guard.deadline_ns<time.monotonic_ns(),True)
        owned.restore();self.assertEqual(self.control.read_text(),'1\n')

    def test_missing_supervision_or_monitoring_rejected_before_control_changes(self):
        with self.assertRaisesRegex(platform.Error,'actual isolation'):
            platform.prepare(environment_owner={},supervision={},family_input=self.family,images={})
        supervision=platform.verify_supervision(recovery_script=self.image,deadline_ns=self.f.scope['window_end_monotonic_ns'])
        family=copy.deepcopy(self.family);family['ceiling_request']['captures'][0]['monitoring']['environment_sources']=[]
        with self.assertRaisesRegex(platform.Error,'matching exact family'):
            platform.prepare(environment_owner=self.f.owner(),supervision=supervision,family_input=family,images={})
        self.assertEqual(self.control.read_text(),'1\n');self.assertFalse(platform.ROOT.exists())

    def test_wrong_service_or_loaded_command_cannot_supply_supervision(self):
        props=self.unit();props['ExecStopPost']='{ argv[]=/bin/true ; }'
        with patch.object(platform,'_unit',return_value=props),self.assertRaisesRegex(platform.Error,'fixed loaded'):
            platform.verify_supervision(recovery_script=self.image,deadline_ns=self.f.scope['window_end_monotonic_ns'])

    def test_changed_script_rejects_before_activation(self):
        self.script.chmod(0o600);self.script.write_bytes(b'changed')
        with self.assertRaisesRegex(platform.Error,'exact recovery script'):self.prepare()
        self.assertEqual(self.control.read_text(),'1\n')

    def test_capture359_allowed_but360_stops_without_retry(self):
        owned=self.prepare();self.assertEqual(owned.check(boundary='AFTER_CAPTURE',ordinal=359)['execution_ordinal'],359)
        with self.assertRaisesRegex(platform.Error,'ordinal'):owned.check(boundary='AFTER_CAPTURE',ordinal=360)
        self.assertTrue(owned.failed);owned.restore()

    def test_live_owner_cannot_be_recovered(self):
        owned=self.prepare();owned.guard.unlock()
        with self.assertRaisesRegex(platform.Error,'owner remains live'):
            platform._recover(owned.owner,owned.raw,time.monotonic_ns()+10**9)
        self.assertTrue(self.lease.read_bytes());self.assertEqual(self.control.read_text(),'0\n')

    def test_actual_owner_process_death_recovers_exact_prestate_and_empty_lease(self):
        pid=os.fork()
        if pid==0:
            try:
                self.prepare()
                for cpu in platform.CPUS:self.set_value(cpu,15)
                os._exit(0) # deliberately no normal restoration or unlock
            except BaseException:os._exit(31)
        _,status=os.waitpid(pid,0);self.assertEqual(os.waitstatus_to_exitcode(status),0)
        self.assertEqual(self.control.read_text(),'0\n');self.assertTrue(self.lease.read_bytes())
        raw=(platform.ROOT/'owner.json').read_bytes();owner=platform.records.parse_json(raw)
        real_ticks=platform._ticks
        with patch.object(platform,'_ticks',side_effect=lambda p:17 if p==70002 else real_ticks(p)):
            result=platform._recover(owner,raw,time.monotonic_ns()+10*10**9)
        self.assertTrue(result['verified']);self.assertEqual(self.control.read_text(),'1\n');self.assertEqual(self.lease.read_bytes(),b'')
        self.assertEqual([self.value(cpu) for cpu in platform.CPUS],[0,0,0])
        self.assertTrue((platform.ROOT/'recovery/completion.json').exists())

    def test_unknown_task_blocks_recovery_without_stopping_unit_or_releasing_lease(self):
        owned=self.prepare();owned.guard.unlock();(self.cg/'cgroup.procs').write_text('70009\n')
        real_start=platform._live_start
        def ticks(pid):
            if pid==owned.owner['pid']:return None
            if pid==70002:return 17
            return real_start(pid)
        with patch.object(platform,'_live_start',side_effect=ticks),self.assertRaisesRegex(platform.Error,'unknown or reused'):
            platform._recover(owned.owner,owned.raw,time.monotonic_ns()+10**9)
        self.assertTrue(self.cg.exists());self.assertEqual(self.control.read_text(),'0\n');self.assertTrue(self.lease.read_bytes())

    def test_emitted_owner_observation_and_restoration_match_closed_schema(self):
        schema=json.loads((R/'config/schemas/stage18-demo-platform-v1.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
        owned=self.prepare();validator.validate(owned.owner);validator.validate(owned.check(boundary='BEFORE_RELEASE',ordinal=0))
        validator.validate(owned.restore())
        owner=copy.deepcopy(owned.owner);owner['execution_authority']=True
        self.assertFalse(validator.is_valid(owner))

    def test_replaced_control_inode_stops_guard_and_leaves_prior_evidence(self):
        owned=self.prepare();self.control.rename(self.root/'old-control');self.control.write_text('0\n')
        with self.assertRaisesRegex(platform.Error,'control identity'):owned.check(boundary='BEFORE_ACK',ordinal=0)
        self.assertTrue(self.lease.read_bytes());self.assertEqual((self.root/'old-control').read_text(),'0\n')

    def test_unrelated_stop_post_context_and_partial_isolation_are_rejected(self):
        with patch.object(platform,'_membership',return_value='/unrelated'),self.assertRaisesRegex(platform.Error,'fixed root stop-post'):
            platform.recover()
        props=self.unit();props.update(MainPID='0',ControlPID=str(os.getpid()))
        with patch.object(platform,'_unit',return_value=props),self.assertRaisesRegex(platform.Error,'partial isolation'):
            platform.recover()
        self.assertEqual(self.control.read_text(),'1\n');self.assertEqual(self.lease.read_bytes(),b'')

    def test_setup_receipt_failure_restores_whole_platform_before_clearing_lease(self):
        publish=platform.original.publish
        def fail(path,value):
            if path.name=='prepared.json':raise OSError('SOFTWARE setup receipt failure')
            if path.name=='restoration.json':self.assertFalse(self.cg.parent.exists())
            return publish(path,value)
        with patch.object(platform.original,'publish',fail),self.assertRaisesRegex(OSError,'setup receipt failure'):
            self.prepare()
        self.assertEqual(len(self.f.restores),1);self.assertFalse(self.cg.parent.exists())
        self.assertEqual(self.lease.read_bytes(),b'');self.assertEqual(self.control.read_text(),'1\n')

    def test_setup_failure_with_failed_os_cleanup_leaves_lease_occupied(self):
        publish=platform.original.publish
        def fail(path,value):
            if path.name=='prepared.json':raise OSError('SOFTWARE setup receipt failure')
            return publish(path,value)
        with patch.object(platform.original,'publish',fail),patch.object(self.core,'restore',side_effect=RuntimeError('OS failure')), \
             self.assertRaisesRegex(OSError,'setup receipt failure'):
            self.prepare()
        self.assertTrue(self.lease.read_bytes());self.assertEqual(self.control.read_text(),'0\n')

    def test_loaded_executable_ignore_errors_and_timeout_are_checked_before_activation(self):
        for kind in ('path','errors','timeout'):
            props=self.unit()
            if kind=='path':props['ExecStopPost']=props['ExecStopPost'].replace('path='+str(platform.PYTHON),'path=/bin/false')
            elif kind=='errors':props['ExecStopPost']=props['ExecStopPost'].replace('ignore_errors=no','ignore_errors=yes')
            else:props['TimeoutStopUSec']='30s'
            with self.subTest(kind=kind),patch.object(platform,'_unit',return_value=props),self.assertRaises(platform.Error):self.prepare()
        self.assertFalse(platform.ROOT.exists());self.assertEqual(self.control.read_text(),'1\n')

    def test_missing_recovery_implementation_is_rejected_before_activation(self):
        with patch.object(platform,'_recovery_dependencies',self.real_dependencies),self.assertRaises(FileNotFoundError):self.prepare()
        self.assertFalse(platform.ROOT.exists());self.assertEqual(self.control.read_text(),'1\n')

    def test_actual_staged_source_and_asset_closure_is_checked_and_pinned(self):
        for source in platform._dependency_sources():
            target=self.script.parent/source.relative_to(R);target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target);target.chmod(0o400)
        with patch.object(platform,'_recovery_dependencies',self.real_dependencies):owned=self.prepare()
        self.assertGreater(len(owned.supervision.bindings),5)
        self.assertTrue(any('/tools/stage18_demo_platform_v1.py' in r['path'] for r in owned.supervision.bindings))
        owned.restore()

    def test_import_shadow_packages_bytecode_and_writable_directories_block_activation(self):
        for source in platform._dependency_sources():
            target=self.script.parent/source.relative_to(R);target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target);target.chmod(0o400)
        tools=self.script.parent/'tools'
        for kind in ('package','bytecode','directory','root-module'):
            extra=None
            if kind=='package':
                extra=tools/'stage18_demo_platform_v1';extra.mkdir();(extra/'__init__.py').write_text('def recover(): pass\n')
            elif kind=='bytecode':extra=tools/'__pycache__';extra.mkdir()
            elif kind=='directory':tools.chmod(0o777)
            else:extra=self.script.parent/'json.py';extra.write_text('replacement = True\n')
            try:
                with self.subTest(kind=kind),patch.object(platform,'_recovery_dependencies',self.real_dependencies), \
                     self.assertRaisesRegex(platform.Error,'recovery import namespace'):
                    self.prepare()
            finally:
                tools.chmod(0o755)
                if extra is not None:
                    if extra.is_dir():shutil.rmtree(extra)
                    else:extra.unlink()
        self.assertFalse(platform.ROOT.exists());self.assertEqual(self.control.read_text(),'1\n')

    def test_failed_worker_registration_latches_platform_failure(self):
        owned=self.prepare()
        with self.assertRaisesRegex(platform.Error,'actual pinned'):owned.register_worker({},role='native')
        with self.assertRaisesRegex(platform.Error,'no automatic retry'):owned.check(boundary='ADMISSION')
        owned.restore()

    def child_fixture(self):
        image_path=Path(sys.executable).resolve();raw=image_path.read_bytes()
        image=platform.runtime.ImageBinding(image_path,len(raw),hashlib.sha256(raw).hexdigest())
        owned=self.prepare({k:image for k in platform.ROLES});r,w=os.pipe();ready,notify=os.pipe();pid=os.fork()
        if pid==0:
            os.close(w);os.close(ready);os.close(owned.guard.fd)
            os.write(notify,b'r');os.close(notify)
            try:os.read(r,1)
            finally:os._exit(0)
        os.close(r);os.close(notify);self.assertEqual(os.read(ready,1),b'r');os.close(ready)
        def cleanup():
            try:os.write(w,b'x')
            except BrokenPipeError:pass
            finally:os.close(w);os.waitpid(pid,0)
        self.addCleanup(cleanup)
        pin=platform.isolation.native.wire.PinnedWorker(pid);self.addCleanup(pin.close)
        real_membership=platform._membership
        with patch.object(platform,'_membership',side_effect=lambda p:'/'+platform.isolation.UNIT+'/reserved' if p==pid else real_membership(p)):
            owned.register_worker(pin,role='native')
        owned.guard.unlock();return owned,pid

    def test_escaped_recorded_worker_prevents_recovery_even_with_empty_partition(self):
        owned,pid=self.child_fixture();real_start=platform._live_start
        with patch.object(platform,'_live_start',side_effect=lambda p:None if p==owned.owner['pid'] else real_start(p)), \
             self.assertRaisesRegex(platform.Error,'escaped original partition'):
            platform._recover(owned.owner,owned.raw,time.monotonic_ns()+10**9)
        self.assertTrue(self.cg.exists());self.assertEqual(self.control.read_text(),'0\n');self.assertTrue(self.lease.read_bytes())

    def test_actual_pidfd_must_report_worker_exit_after_systemd_stop(self):
        owned,pid=self.child_fixture();(self.cg/'cgroup.procs').write_text(str(pid)+'\n')
        real_start=platform._live_start
        def start(p):
            if p==owned.owner['pid']:return None
            if p==70002:return 17
            return real_start(p)
        with patch.object(platform,'_live_start',side_effect=start), \
             patch.object(platform,'_membership',side_effect=lambda p:'/'+platform.isolation.UNIT+'/reserved'), \
             self.assertRaisesRegex(platform.Error,'still live after supervised stop'):
            platform._recover(owned.owner,owned.raw,time.monotonic_ns()+10**9)
        self.assertFalse(self.cg.exists());self.assertEqual(self.control.read_text(),'0\n');self.assertTrue(self.lease.read_bytes())

    def test_partial_normal_mask_removal_resumes_actual_frozen_core_without_repeating_completed_step(self):
        path=R/'tools/stage17_recovery_isolation_core_v1.py';raw=path.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),platform.isolation.CORE_SHA)
        core=types.ModuleType('SOFTWARE_frozen_recovery');core.__file__=str(path)
        exec(compile(raw,str(path),'exec'),core.__dict__)
        masks=self.root/'masks';masks.mkdir();name='apt-daily.timer';observations=[]
        core.CONFIG=dict(unit_name='cpu-prefetch-recovery-SOFTWARE.service');core.BOOT=platform.isolation._boot()
        core.CG=self.root/'absent-unit/reserved';core.Q=self.root/'actual-core-evidence';core.Q.mkdir()
        core.Path=lambda p: masks if str(p)=='/run/systemd/system' else Path(p)
        core.os=types.SimpleNamespace(geteuid=lambda:0)
        core.read=lambda p:core.BOOT if str(p)=='/proc/sys/kernel/random/boot_id' else Path(p).read_text().strip()
        core.root_state=lambda:dict(software_root='original')
        original_row=dict(UnitFileState='enabled',ActiveState='active',SubState='waiting')
        core.systemd_state=lambda _:dict(original_row);core.retain=lambda path,value:observations.append(value)
        core.command=lambda *args:''
        state=dict(operator_config=core.CONFIG,root=core.root_state(),owned_masks={name:[1,2]},
            maintenance_plan=dict(restart_timers=[]),maintenance_before={name:original_row},unit_file_created=False)
        with self.assertRaisesRegex(ValueError,'restoration incomplete'):core.restore(state)
        self.assertFalse(observations[-1]['verified'])
        with patch.object(platform,'MASK_ROOT',masks):remaining,completed=platform._remaining_os_restore(core,state)
        self.assertEqual(remaining['owned_masks'],{});self.assertIn(name,state['owned_masks']);self.assertEqual(completed[0]['unit'],name)
        core.restore(remaining);self.assertTrue(observations[-1]['verified'])

    def test_absent_mask_with_wrong_enablement_is_not_assumed_restored(self):
        state=dict(owned_masks={'apt-daily.timer':[1,2]},maintenance_before={'apt-daily.timer':dict(UnitFileState='enabled')})
        with patch.object(platform,'MASK_ROOT',self.root/'masks'),patch.object(self.core,'systemd_state',return_value=dict(UnitFileState='masked-runtime')), \
             self.assertRaisesRegex(platform.Error,'has not restored original enablement'):
            platform._remaining_os_restore(self.core,state)


if __name__=='__main__':unittest.main()
