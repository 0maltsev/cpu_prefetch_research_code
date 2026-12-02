"""Owned demo OS isolation, using the unchanged recovery primitives.

No readiness, clock/Q15, compaction, MSR or start-grant authority is issued here.
Only the qualified outer may prepare this after the complete measured ETA and
resource gates, in the original four-day window. A failed owner cannot retry.
"""
from contextlib import contextmanager
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time
import types

from jsonschema import Draft202012Validator

import stage18_demo_contract_v1 as contract
import stage18_demo_native_process_v1 as native
import stage17_formal_archive_v1 as records

base=native.base
UNIT='cpu-prefetch-recovery-stage18-demo-01.service'
CG=Path('/sys/fs/cgroup')/UNIT/'reserved'
# The preserved core deliberately confines its records to this evidence parent.
# This fresh leaf has no relationship to any historical Stage17 attempt.
EVIDENCE=Path('/home/omaltsev/stage17-owner-evidence/stage18-demo-01/isolation')
CORE_SHA='49e20041be148142898e46bb6bc72d15cbb4b23859aee12403c5586594358a8a'
CORE_SIZE=23863
STOP_NS=120*10**9
PREPARE_NS=120*10**9
FLAGS=dict(execution_authority=False,measurement_authority=False,
           physical_qualification_verified=False,native_start_grant_sent=False)
_TOKEN=object()


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo isolation: '+message)


def _boot():return Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def _before(deadline):need(time.monotonic_ns()<deadline,'original operation deadline expired')


@lru_cache(maxsize=1)
def _restoration_schema():
    schema=json.loads((contract.ROOT/'config/schemas/stage18-demo-isolation-restoration-v1.schema.json').read_bytes())
    Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _scope(scope):
    base._fields(scope,base.SCOPE_FIELDS)
    for key in ('declaration_sha256','exact_request_sha256','source_bank_report_sha256','program_scope_sha256'):
        base.archive.sha(scope[key])
    need(type(scope['session_id']) is str and 0<len(scope['session_id'])<=256,
         'bounded explicit session identity required')
    start=records.uint(scope['window_start_monotonic_ns'],'window start',positive=True)
    end=records.uint(scope['window_end_monotonic_ns'],'window end',positive=True)
    need(end-start==contract.CAP_NS and start<=time.monotonic_ns()<end,'original four-day scope required')


def _load_core():
    path=Path(__file__).with_name('stage17_recovery_isolation_core_v1.py')
    with records.open_regular(path) as stream:
        st=os.fstat(stream.fileno());raw=stream.read(CORE_SIZE+1)
        need(st.st_uid==0 and st.st_nlink==1 and not st.st_mode&0o022 and len(raw)==CORE_SIZE
             and hashlib.sha256(raw).hexdigest()==CORE_SHA
             and records.file_stamp(os.fstat(stream.fileno()))==records.file_stamp(st)
             ==records.file_stamp(path.stat(follow_symlinks=False)),
             'unchanged root-owned recovery core required')
    core=types.ModuleType('_stage18_demo_original_isolation');core.__file__=str(path)
    exec(compile(raw,str(path),'exec'),core.__dict__)
    return core


def prospective_config(*,scope,operator_revision,remaining_work_ns,cleanup_ns):
    """Explicit prospective bounds, never evidence that those bounds qualify."""
    _scope(scope)
    need(type(operator_revision) is str and re.fullmatch('[0-9a-f]{40}',operator_revision),'exact operator revision required')
    for name,value in (('remaining work',remaining_work_ns),('cleanup',cleanup_ns)):
        records.uint(value,name,positive=True)
    now=time.monotonic_ns();lifetime=(scope['window_end_monotonic_ns']-now-PREPARE_NS)//10**9-2
    need(remaining_work_ns+cleanup_ns+STOP_NS<lifetime*10**9,'original window cannot cover work and restoration')
    return dict(unit_name=UNIT,source_revision=operator_revision,boot_id=_boot(),lifecycle_seconds=lifetime,
                stop_seconds=STOP_NS//10**9,protected_work_ns=remaining_work_ns+cleanup_ns,evidence_root=str(EVIDENCE))


class Isolation:
    """Same-process owner of an actual prepared partition; no JSON adoption."""
    def __init__(self,token,*,scope,core,preparation,affinity,commands,remaining_work_ns,cleanup_ns):
        need(token is _TOKEN,'only actual preparation constructs an isolation owner')
        self._scope_raw=base.archive.canonical(scope);self._seal=base.digest(self._scope_raw)
        self._pre_raw=base.archive.canonical(preparation);self._pre_seal=base.digest(self._pre_raw)
        self._core=core;self._affinity=set(affinity);self._commands=commands
        self._pid=os.getpid();self._thread=threading.get_ident();self._boot=preparation['boot_id']
        self._end=scope['window_end_monotonic_ns'];self._last=0;self._closed=False;self._failed=False
        self._work=remaining_work_ns;self._cleanup=cleanup_ns;self._roles=[];self._placement=None
        self._native=None;self._native_used=False;self._result=None

    def _guard(self,*,cleanup=False):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'isolation belongs to another PID/thread')
        need(not self._closed and (cleanup or not self._failed),'isolation stopped; restoration only')
        need(base.digest(self._scope_raw)==self._seal and base.digest(self._pre_raw)==self._pre_seal,
             'owned isolation metadata changed')
        now=time.monotonic_ns();need(self._last<=now,'isolation clock regressed');self._last=now
        need(_boot()==self._boot,'actual boot changed')
        if not cleanup:_before(self._end)
        return json.loads(self._pre_raw)

    def _empty(self,pre):
        need(self._core.identity(CG)==pre['prestate']['partition_identity']
             and self._core.read(CG/'cgroup.procs')==''
             and 'populated 0' in self._core.read(CG/'cgroup.events').splitlines(),
             'original owned partition is not empty')

    def observe_idle(self):
        try:
            pre=self._guard();self._empty(pre)
            self._core.verify_remaining_lifetime(pre['prestate'],self._work,self._cleanup)
            state=self._core.isolated_state();self._guard()
            return dict(binding_scope=json.loads(self._scope_raw),boot_id=self._boot,
                        partition_identity=pre['prestate']['partition_identity'],isolation=state,**FLAGS)
        except BaseException:self._failed=True;raise

    @contextmanager
    def qualification_entry(self,*,role):
        """Once-only near/far/Q15 placement FD; not a qualification result."""
        try:
            self.observe_idle()
            need(not self._native_used and self._placement is None,'placement active or native entry consumed')
            roles=('near','far','q15')
            need(len(self._roles)<3 and role==roles[len(self._roles)],'qualification placement order or reuse differs')
            self._roles.append(role)
            fd=os.open(CG/'cgroup.procs',os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC);self._placement=fd
            try:
                self._empty(self._guard())
                yield dict(descriptor=fd,relative_path='/'+UNIT+'/reserved',controller_cpu=2)
                self.observe_idle()
            finally:self._placement=None;os.close(fd)
        except BaseException:self._failed=True;raise

    def place_waiting(self,worker):
        """Place the actual sealed no-grant child; never send a start grant."""
        try:
            self.observe_idle()
            need(not self._native_used and self._placement is None,'native placement already consumed or active')
            self._native_used=True
            need(type(worker) is native.WaitingWorker,'actual owned waiting production child required')
            report=worker.observe_waiting()
            need(worker._pid==self._pid and worker._preparation.scope==json.loads(self._scope_raw),
                 'waiting child belongs to another programme/controller')
            need(self._roles==['near','far','q15'],'ordered placement entries required; qualification results remain separate')
            self._native=worker
            pid=worker.process.pid;root=Path('/proc')/str(pid)
            need({p.name for p in (root/'task').iterdir()}=={str(pid)},'single waiting native thread required')
            fd=os.open(CG/'cgroup.procs',os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
            try:need(os.write(fd,(str(pid)+'\n').encode())==len(str(pid))+1,'complete native placement write required')
            finally:os.close(fd)
            os.sched_setaffinity(pid,{2})
            worker._worker._alive()
            need((root/'cgroup').read_text().strip()=='0::/'+UNIT+'/reserved'
                 and os.sched_getaffinity(pid)=={2},'actual native cgroup/affinity differs')
            need(self._core.read(CG/'cgroup.procs')==str(pid),'unexpected native partition tasks')
            need(self._core.identity(CG)==json.loads(self._pre_raw)['prestate']['partition_identity'],
                 'native partition replaced during placement')
            self._core.isolated_state();worker.observe_waiting();self._guard()
            return dict(binding_scope=json.loads(self._scope_raw),boot_id=self._boot,native_pid=pid,
                        relative_cgroup='/'+UNIT+'/reserved',controller_cpu=2,
                        waiting_entry_sha256=native.sha(report['entry']),**FLAGS)
        except BaseException:self._failed=True;raise

    def restore(self):
        """Once-only OS cleanup; no MSR/compaction or operational-exit claim."""
        pre=self._guard(cleanup=True);self._closed=True
        now=time.monotonic_ns();overrun=now>=self._end
        self._commands['deadline']=min(self._end,now+STOP_NS) if not overrun else now+STOP_NS
        errors=[]
        if overrun:errors.append('original operational deadline exhausted; emergency unwind grants no extension')
        isolated=False;maintenance=False;affinity=False
        try:
            need(self._placement is None,'placement context still active; do not restore')
            need(self._native is None or (getattr(self._native,'_closed',False)
                and self._native._lifetime._closed and self._native.process.returncode is not None
                and self._native.output['cleanup']['leader_reaped'] is True
                and self._native.output['cleanup']['process_group_gone'] is True),
                'native is still live or owned; cleanup must precede restoration')
            self._empty(pre)
            self._core.restore(pre['prestate'])
            path=self._core.Q/'restoration.json'
            with records.open_regular(path) as stream:
                before=os.fstat(stream.fileno());epoch=records.file_stamp(before);raw=stream.read(1024**2+1)
                need(len(raw)<=1024**2 and before.st_nlink==1 and not before.st_mode&0o022
                     and records.file_stamp(os.fstat(stream.fileno()))==epoch
                     ==records.file_stamp(path.stat(follow_symlinks=False)),
                     'bounded stable restoration report required')
            # The frozen core writes sorted JSON with spaces and a newline,
            # rather than the canonical archive metadata representation.
            report=json.loads(raw,object_pairs_hook=records._pairs)
            isolated=report.get('partition_absent') is True and report.get('root_restoration_verified') is True
            maintenance=report.get('maintenance_restoration_verified') is True
            need(report.get('verified') is True and not report.get('errors'),'OS restoration was not verified')
        except BaseException as error:errors.append(str(error))
        try:
            os.sched_setaffinity(0,self._affinity)
            affinity=set(os.sched_getaffinity(0))==self._affinity;need(affinity,'controller affinity restore differs')
        except BaseException as error:errors.append(str(error))
        finished=time.monotonic_ns()
        if finished<now:errors.append('restoration clock regressed')
        if finished>=self._commands['deadline']:errors.append('finite restoration deadline exhausted')
        if finished>=self._end and not overrun:
            overrun=True;errors.append('original operational deadline exhausted during cleanup; no collection extension')
        result=dict(schema_version='cpu-prefetch-stage18-demo-isolation-restoration/1',binding_scope=json.loads(self._scope_raw),
                    boot_id=self._boot,started_monotonic_ns=now,finished_monotonic_ns=finished,
                    cleanup_deadline_monotonic_ns=self._commands['deadline'],
                    cpu_isolation_restoration_verified=isolated,maintenance_restoration_verified=maintenance,
                    controller_affinity_restoration_verified=affinity,operational_deadline_overrun=overrun,
                    errors=errors,hardware_restoration_verified=False,compaction_restoration_verified=False,
                    operational_exit_verified=False,**FLAGS)
        self._result=base.archive.canonical(result)
        self._core.retain(self._core.Q/'demo-isolation-restoration.json',result)
        need(next(_restoration_schema().iter_errors(result),None) is None,'strict OS restoration grammar differs')
        need(not errors and isolated and maintenance and affinity,'OS restoration incomplete; inspect retained evidence')
        return result

    def __enter__(self):self._guard();return self
    def __exit__(self,*exception):
        if not self._closed:self.restore()
        return False


def prepare(*,scope,operator_revision,remaining_work_ns,cleanup_ns):
    """Actual OS changes, only after outer ETA/admission and window gates."""
    config=prospective_config(scope=scope,operator_revision=operator_revision,
                              remaining_work_ns=remaining_work_ns,cleanup_ns=cleanup_ns)
    need(os.geteuid()==0,'root operator required')
    need({p.name for p in Path('/proc/self/task').iterdir()}=={str(os.getpid())},
         'single controller thread required before OS preparation')
    from stage17_process_group_supervisor_v3 import ProcfsIdentityModel
    process_model=ProcfsIdentityModel();process_model.verify_stable()
    need(not process_model.direct_children(),'source/qualification children remain before OS preparation')
    core=_load_core();affinity=set(os.sched_getaffinity(0));pre=None
    commands=dict(deadline=min(scope['window_end_monotonic_ns'],time.monotonic_ns()+PREPARE_NS),preparing=True)
    def command(*args):
        need(args and args[0]=='systemctl','only fixed systemd operations allowed')
        _before(commands['deadline'])
        result=subprocess.run(['/usr/bin/systemctl',*args[1:]],stdin=subprocess.DEVNULL,capture_output=True,
            timeout=min(120,(commands['deadline']-time.monotonic_ns())/10**9),check=False,
            env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
        _before(commands['deadline'])
        need(result.returncode==0 and len(result.stdout)<=65536 and len(result.stderr)<=65536,
             'fixed bounded systemd operation failed')
        return result.stdout.decode().strip()
    core.command=command;original_restore=core.restore
    def restore(state):
        if commands['preparing']:
            now=time.monotonic_ns();end=scope['window_end_monotonic_ns']
            commands['deadline']=min(end,now+STOP_NS) if now<end else now+STOP_NS
        return original_restore(state)
    core.restore=restore
    try:
        pre=core.prepare(config)
        need(pre['partition_path']==str(CG) and pre['boot_id']==config['boot_id'] and pre['operator_config']==config
             and pre['operator_script_sha256']==CORE_SHA
             and pre['prestate']['keeper_deadline_monotonic_ns']<=scope['window_end_monotonic_ns'],
             'actual keeper/boot/partition differs from original programme')
        commands['preparing']=False;commands['deadline']=scope['window_end_monotonic_ns']
        owner=Isolation(_TOKEN,scope=scope,core=core,preparation=pre,affinity=affinity,commands=commands,
                        remaining_work_ns=remaining_work_ns,cleanup_ns=cleanup_ns)
        owner.observe_idle();return owner
    except BaseException as error:
        if pre is not None:
            commands['preparing']=True
            try:restore(pre['prestate'])
            except BaseException as cleanup:error.add_note('preparation OS cleanup failed: '+str(cleanup))
        try:
            os.sched_setaffinity(0,affinity)
            need(set(os.sched_getaffinity(0))==affinity,'preparation affinity cleanup differs')
        except BaseException as cleanup:error.add_note('preparation affinity cleanup failed: '+str(cleanup))
        raise
