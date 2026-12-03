"""Fresh ordered demo clock qualification; no execution/readiness issuer.

The qualified outer authenticates the complete release, actual helper provenance,
ETA and resources before entry. An image hash alone cannot qualify arbitrary code.
D518 selects the explicit exploratory policy and retains strict outcomes from
the same captured windows. Counts are unchanged; no saved evidence is adopted.
"""
import contextlib
from dataclasses import asdict
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import stat
import subprocess
import threading
import time

from jsonschema import Draft202012Validator

import stage18_demo_platform_v1 as platform
import stage18_demo_child_supervision_v1 as bounded
import stage17_s180_clock_qualification_v1 as method
import stage18_demo_clock_policy_v2 as policy

records=platform.records
runtime=platform.runtime
supervisor=platform.processes
ROOT=platform.isolation.EVIDENCE.parent/'clock-qualification'
SCHEMA='cpu-prefetch-stage18-demo-clock-pair/2'
PROOF='cpu-prefetch-stage18-demo-clock-proof/2'
QUALIFICATION_NS=1800*10**9
PAIR_NS=600*10**9
CLEANUP_NS=120*10**9
FILE_BYTES=8192
CONSOLE_BYTES=16384
METADATA_BYTES=512*1024
METADATA_INODES=16
RECORD_LIMITS={'attempt.json':4096,'intent.json':16384,'result.json':65536,'completion.json':8192,'failure.json':8192}
FLAGS=dict(full_qualification=False,execution_authority=False,source_generation_authority=False,
           physical_qualification_verified=False,operational_exit_verified=False)
_TOKEN=object()
# Strong references are intentional: uncertain children must not be reaped by
# Popen destruction or lose their subreaper lease/pidfd while the owner lives.
_QUARANTINED={}


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo clocks: '+message)


def _before(deadline):need(time.monotonic_ns()<deadline,'original clock capture deadline expired')


def _sha(value):return hashlib.sha256(records.canonical(value)).hexdigest()


@lru_cache(maxsize=1)
def _schema():
    value=json.loads((platform.isolation.contract.ROOT/'config/schemas/stage18-demo-clocks-v2.schema.json').read_bytes())
    Draft202012Validator.check_schema(value);return value


def _validate(kind,value):
    schema=_schema();selected={'$schema':schema['$schema'],'$defs':schema['$defs'],'$ref':'#/$defs/'+kind}
    need(next(Draft202012Validator(selected).iter_errors(value),None) is None,'strict '+kind+' grammar differs')


def _stop(owner):owner.failed=True;owner.environment._failed=True


def _transport_available():
    need(not _QUARANTINED and not supervisor._SUPERVISOR_LOCK.locked(),
         'qualification supervision already active or quarantined; no new transport')


def _spawn_identity(process,lease):
    bounded._peek(process.pid)
    leader=lease.identity_model.identity_for_local_pid(process.pid)
    need(leader.local_pgid==process.pid,'original spawned qualification group differs')
    bounded._peek(process.pid)
    return leader


def _secondary(primary,error,label):
    if primary is None:return error
    primary.add_note(label+str(error));return primary


def _quarantine(owner,lease,process,leader,worker,role,deadline):
    _QUARANTINED[lease]=(owner,process,leader,worker,role,deadline)
    _stop(owner)


def _mkdir(path):
    path.mkdir(mode=0o700)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(fd)
    finally:os.close(fd)


def _binding(path,maximum):
    epoch=records.file_stamp(path.stat(follow_symlinks=False))
    raw=platform._read(path,maximum)
    with records.open_regular(path) as stream:os.fsync(stream.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(fd)
    finally:os.close(fd)
    need(records.file_stamp(path.stat(follow_symlinks=False))==epoch,'clock evidence changed during durable binding')
    return dict(path=str(path),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                file_epoch=list(epoch)),raw


def _record(path,value):
    need(len(records.canonical(value))<=RECORD_LIMITS[path.name],'bounded clock metadata required')
    platform._save(path,value);return _binding(path,RECORD_LIMITS[path.name])[0]


def _image(owner,role):
    value=owner.owner['images'][role]
    return runtime.ImageBinding(Path(value['path']),value['size_bytes'],value['sha256'])


def _place(entry):
    # Pure inherited kernel placement/limit mechanics; no old owner or release.
    method._place(entry)


def _child_environment(image):
    path=image.path
    need(path.is_absolute() and path.parent.name=='bin' and path.resolve(strict=True)==path,
         'canonical qualified native bin image required')
    directory=path.parent.parent/'runtime'
    need(directory.resolve(strict=True)==directory,'canonical private qualification runtime required')
    platform._namespace_ancestors(directory/'qualification-loader')
    info=directory.stat(follow_symlinks=False)
    need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and not info.st_mode&0o022,
         'protected private qualification runtime required')
    for name in ('libstdc++.so.6','libgcc_s.so.1'):
        info=(directory/name).stat(follow_symlinks=False)
        need(stat.S_ISREG(info.st_mode) and info.st_uid==os.geteuid() and info.st_nlink==1
             and info.st_size>0 and not info.st_mode&0o022,'protected qualified runtime library required')
    return dict(PATH='/usr/bin:/bin',LC_ALL='C',LANG='C',TZ='UTC',LD_LIBRARY_PATH=str(directory))


def _capture(owner,*,pair,started,deadline,pair_deadline=None):
    operation_end=deadline if pair_deadline is None else pair_deadline
    if pair_deadline is not None:_before(operation_end)
    owner.check(boundary='FAMILY_ENTRY');environment=owner.environment;image=_image(owner,pair)
    if pair_deadline is not None:_before(operation_end)
    now=time.monotonic_ns();end=min(operation_end-CLEANUP_NS,now+PAIR_NS)
    need(end>now,'original qualification budget omits cleanup')
    directory=ROOT/pair;_mkdir(directory);raw_path=directory/'clock-raw.json'
    before=environment.observe_idle()
    intent=_record(directory/'intent.json',dict(pair=pair,binding_scope=owner.owner['binding_scope'],
        platform_owner_sha256=hashlib.sha256(owner.raw).hexdigest(),worker_sha256=image.sha256,worker_size_bytes=image.size_bytes,
        started_monotonic_ns=now,capture_deadline_monotonic_ns=end,qualification_started_monotonic_ns=started,
        qualification_deadline_monotonic_ns=deadline,environment_before=before,automatic_retries=0,clock_policy=policy.contract(),**FLAGS))
    process=None;worker=None;leader=None;cleanup=None;failure=None;raw_binding=None;after=None;quiescent=False
    console=bytearray();lease=supervisor.SupervisorLease();previous={};cleanup_end=operation_end;outcomes=None
    def interrupted(number,frame):raise Error('clock qualification interrupted by signal '+str(number))
    with contextlib.ExitStack() as stack:
        selector=selectors.DefaultSelector();stack.callback(selector.close)
        try:
            executable=runtime._pin_image(image,end,stack)
            child_environment=_child_environment(image)
            _transport_available()
            lease.enter()
            for number in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):previous[number]=signal.signal(number,interrupted)
            with environment.qualification_entry(role=pair) as entry:
                try:
                    if pair_deadline is not None:_before(end)
                    process=subprocess.Popen([f'/proc/self/fd/{executable}','--qualify-pair',pair,'--output',str(raw_path),
                        '--clock-policy',policy.POLICY_ID],
                        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                        close_fds=True,pass_fds=(executable,entry['descriptor']),start_new_session=True,
                        preexec_fn=lambda:_place(entry),env=child_environment)
                    leader=_spawn_identity(process,lease)
                    worker=platform.isolation.native.wire.PinnedWorker(process.pid);owner.register_worker(worker,role=pair)
                    for stream in (process.stdout,process.stderr):
                        os.set_blocking(stream.fileno(),False);selector.register(stream,selectors.EVENT_READ)
                    exited=False
                    while not exited or selector.get_map():
                        _before(end);exited=bounded._peek(process.pid) is not None
                        for key,_ in selector.select(timeout=.05):
                            block=os.read(key.fd,min(4096,CONSOLE_BYTES-len(console)+1))
                            if block:
                                console.extend(block);need(len(console)<=CONSOLE_BYTES,'clock console bound exceeded')
                            else:selector.unregister(key.fileobj)
                except BaseException as error:failure=error
                finally:
                    def cleanup_interrupted(number,frame):
                        nonlocal failure
                        failure=failure or Error('signal during mandatory clock cleanup '+str(number))
                    for number in previous:signal.signal(number,cleanup_interrupted)
                    if process is not None:
                        try:
                            cleanup_end=min(operation_end,time.monotonic_ns()+CLEANUP_NS)
                            cleanup=bounded._cleanup(process,lease.identity_model,leader=leader,
                                force_stop=failure is not None,deadline_ns=cleanup_end)
                            quiescent=cleanup.leader_reaped and cleanup.process_group_gone
                            need(quiescent,'clock cleanup incomplete')
                            need(cleanup.returncode==0 and not cleanup.descendants_detected_after_leader_exit
                                 and not cleanup.cleanup_deadline_overrun and not cleanup.leader_wait_timed_out,
                                 'clock helper failed or required abnormal cleanup')
                        except BaseException as error:failure=_secondary(failure,error,'clock cleanup also failed: ')
                        if quiescent:
                            for stream in (process.stdout,process.stderr):
                                if stream:
                                    try:stream.close()
                                    except BaseException as error:failure=_secondary(failure,error,'clock console close also failed: ')
                    if worker is not None and quiescent:
                        try:worker.close()
                        except BaseException as error:failure=_secondary(failure,error,'clock pin close also failed: ')
                if failure is not None:raise failure
                _before(operation_end);raw_binding,raw=_binding(raw_path,FILE_BYTES)
                outcomes=policy.verify_raw(policy.parse_raw(raw),pair)
            after=environment.observe_idle();owner.check(boundary='FINAL');_before(operation_end)
        except BaseException as error:failure=failure or error
        finally:
            for number,handler in previous.items():signal.signal(number,handler)
            if process is not None and not quiescent:
                _quarantine(owner,lease,process,leader,worker,pair,cleanup_end)
            else:
                try:lease.close()
                except BaseException as error:failure=_secondary(failure,error,'clock lease close also failed: ')
        if raw_binding is None and raw_path.exists():
            try:
                raw_binding,raw=_binding(raw_path,FILE_BYTES)
                outcomes=policy.verify_raw(policy.parse_raw(raw),pair,require_pass=False)
            except BaseException as error:failure=failure or error
        if failure is None:
            try:_before(operation_end)
            except BaseException as error:failure=error
        result=dict(schema_version=SCHEMA,pair=pair,binding_scope=owner.owner['binding_scope'],
            platform_owner_sha256=hashlib.sha256(owner.raw).hexdigest(),started_monotonic_ns=now,
            completed_monotonic_ns=time.monotonic_ns(),capture_deadline_monotonic_ns=end,qualification_deadline_monotonic_ns=deadline,
            worker_sha256=image.sha256,worker_size_bytes=image.size_bytes,raw=raw_binding,
            native_pid=None if process is None else process.pid,native_start_ticks=None if worker is None else worker.start_ticks,
            cleanup=None if cleanup is None else runtime._jsonable(asdict(cleanup)),console_hex=console.hex(),
            status='CLOCK_PAIR_QUALIFIED' if failure is None else 'STOPPED',failure=None if failure is None else str(failure)[:4096],
            environment_after=after if failure is None else None,clock_policy=policy.contract(),outcomes=outcomes,**FLAGS)
        try:
            _validate('pair',result);binding=_record(directory/'result.json',result)
            if failure is None:_before(operation_end)
        except BaseException as error:
            if failure is not None:
                failure.add_note('clock result publication failed: '+str(error));raise failure from error
            raise
        if failure is not None:raise failure
        return intent,binding,raw_binding


class VerifiedClocks:
    def __init__(self,token,*,owner,completion,bindings,started,deadline,pair_deadlines=None):
        need(token is _TOKEN,'only fresh ordered collection constructs live clocks')
        self._owner=owner;self._owner_sha=hashlib.sha256(owner.raw).hexdigest()
        self._completion=records.canonical(completion);self._bindings=records.canonical(dict(files=bindings))
        self._pid=os.getpid();self._thread=threading.get_ident();self._failed=False;self._started=started;self._deadline=deadline
        self._pair_deadlines=None if pair_deadlines is None else tuple((role,pair_deadlines[role]) for role in ('near','far'))
        self._directories={str(p):records.file_stamp(p.stat(follow_symlinks=False)) for p in (ROOT,ROOT/'near',ROOT/'far')}
        self._seal=_sha(self._state())

    @property
    def owner(self):return self._owner

    def _state(self):
        return dict(owner_sha256=self._owner_sha,completion=records.parse_json(self._completion),
            bindings=records.parse_json(self._bindings),started=self._started,deadline=self._deadline,
            pair_deadlines=None if self._pair_deadlines is None else dict(self._pair_deadlines),
            directories={k:list(v) for k,v in self._directories.items()})

    def proof(self):
        try:return self._proof()
        except BaseException:self._failed=True;_stop(self.owner);raise

    def _proof(self):
        need(not self._failed,'clock proof failed; no retry')
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'clock proof belongs to another PID/thread')
        need(_sha(self._state())==self._seal and type(self.owner) is platform.Platform
             and hashlib.sha256(self.owner.raw).hexdigest()==self._owner_sha,'original owned clock programme metadata changed')
        self.owner.check(boundary='ADMISSION');files=records.parse_json(self._bindings)['files'];completion=records.parse_json(self._completion)
        for path,epoch in self._directories.items():
            need(records.file_stamp(Path(path).stat(follow_symlinks=False))==epoch,'clock directory identity/epoch changed')
        expected={Path(r['path']) for r in (*files,completion)}
        need(set(ROOT.iterdir())=={ROOT/'near',ROOT/'far',ROOT/'attempt.json',ROOT/'completion.json'} and
             set((ROOT/'near').iterdir())|set((ROOT/'far').iterdir())|{ROOT/'attempt.json',ROOT/'completion.json'}==expected,
             'clock evidence inventory changed')
        observed={}
        for row in (*files,completion):
            path=Path(row['path']);raw=platform._read(path,65536)
            need(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
                 and list(records.file_stamp(path.stat(follow_symlinks=False)))==row['file_epoch'],'original clock evidence changed')
            observed[path]=raw
        finished=records.parse_json(observed[Path(completion['path'])])
        need(self._started<=finished['completed_monotonic_ns']<self._deadline
             and finished['binding_scope']==self.owner.owner['binding_scope']
             and finished['qualification_deadline_monotonic_ns']==self._deadline
             and finished['clock_pairs_qualified'] is True,'clock completion/programme differs from original deadline')
        need(finished['clock_policy']==policy.contract(),'clock completion policy differs')
        attempt=records.parse_json(observed[ROOT/'attempt.json'])
        need(attempt['clock_policy']==policy.contract(),'clock attempt policy differs')
        if self._pair_deadlines is not None:
            cutoffs=dict(self._pair_deadlines)
            attempt=records.parse_json(observed[ROOT/'attempt.json'])
            need(attempt.get('pair_deadlines_monotonic_ns')==finished.get('pair_deadlines_monotonic_ns')==cutoffs
                 and finished['completed_monotonic_ns']<cutoffs['far'],'original cumulative clock cutoffs changed')
            for role,end in self._pair_deadlines:
                result=records.parse_json(observed[ROOT/role/'result.json'])
                need(result['status']=='CLOCK_PAIR_QUALIFIED' and result['pair']==role
                     and result['started_monotonic_ns']<=result['completed_monotonic_ns']<end
                     and result['capture_deadline_monotonic_ns']<=end-CLEANUP_NS
                     and result['qualification_deadline_monotonic_ns']==self._deadline,
                     'clock endpoint did not finish inside its original cumulative cutoff')
        pair_outcomes={}
        for role in ('near','far'):
            result=records.parse_json(observed[ROOT/role/'result.json'])
            intent=records.parse_json(observed[ROOT/role/'intent.json'])
            outcome=policy.verify_raw(policy.parse_raw(observed[ROOT/role/'clock-raw.json']),role)
            need(result['clock_policy']==intent['clock_policy']==policy.contract()
                 and result['outcomes']==outcome and result['status']=='CLOCK_PAIR_QUALIFIED',
                 'clock receipt policy or recomputed outcomes differ')
            pair_outcomes[role]=outcome
            image=_image(self.owner,role)
            need(records.hash_file(image.path,max_bytes=image.size_bytes,deadline_ns=min(time.monotonic_ns()+60*10**9,
                 self.owner.owner['binding_scope']['window_end_monotonic_ns']))==records.PhysicalBinding(image.size_bytes,image.sha256),
                 'original clock helper image changed')
        proof=dict(schema_version=PROOF,binding_scope=records.parse_json(records.canonical(self.owner.owner['binding_scope'])),
            platform_owner_sha256=hashlib.sha256(self.owner.raw).hexdigest(),completion=completion,selected_pairs=['near','far'],
            clock_pairs_qualified=True,qualification_started_monotonic_ns=self._started,qualification_deadline_monotonic_ns=self._deadline,
            clocks_completed_monotonic_ns=finished['completed_monotonic_ns'],clock_policy=policy.contract(),
            pair_outcomes=pair_outcomes,**FLAGS)
        _validate('proof',proof);return proof


def qualify_clocks(*,platform_owner,deadline_ns,near_deadline_ns=None,far_deadline_ns=None):
    """One near/far family, optionally bounded by original cumulative cutoffs.

    Supply both absolute pair cutoffs or neither. They include endpoint cleanup
    and publication; deadline_ns remains the shared clock/Q15 qualification end.
    First failure stops, reaps and attempts restoration without a new window.
    """
    need(type(platform_owner) is platform.Platform,'actual accepted demo platform owner required')
    owner=platform_owner;started=time.monotonic_ns();created_identity=None
    try:
        _transport_available()
        owner.check(boundary='ADMISSION');scope=owner.owner['binding_scope']
        need(type(deadline_ns) is int and started+CLEANUP_NS<deadline_ns<=scope['window_end_monotonic_ns']
             and deadline_ns-started<=QUALIFICATION_NS,'original qualification budget/window required')
        pair_deadlines=None
        if near_deadline_ns is not None or far_deadline_ns is not None:
            need(type(near_deadline_ns) is int and type(far_deadline_ns) is int
                 and started+CLEANUP_NS<near_deadline_ns<far_deadline_ns<deadline_ns,
                 'ordered original near/far cutoffs before shared qualification deadline required')
            pair_deadlines=dict(near=near_deadline_ns,far=far_deadline_ns)
        need(threading.current_thread() is threading.main_thread() and threading.active_count()==1
             and len(list(Path('/proc/self/task').iterdir()))==1,'single-threaded owned qualifier required')
        need(owner.environment._roles==[],'fresh ordered qualification roles required')
        near=_image(owner,'near');far=_image(owner,'far')
        need((near.sha256,near.size_bytes)==(far.sha256,far.size_bytes),'one exact accepted clock evaluator required')
        need(ROOT.parent.resolve(strict=True)==ROOT.parent and ROOT.parent==platform.ROOT.parent,'fixed clock evidence namespace required')
        _mkdir(ROOT);created_identity=platform._identity(ROOT)
        extra={} if pair_deadlines is None else dict(pair_deadlines_monotonic_ns=pair_deadlines)
        attempt=_record(ROOT/'attempt.json',dict(binding_scope=scope,platform_owner_sha256=hashlib.sha256(owner.raw).hexdigest(),
            started_monotonic_ns=started,deadline_monotonic_ns=deadline_ns,automatic_retries=0,
            clock_policy=policy.contract(),**extra,**FLAGS))
        bindings=[attempt]
        for pair in ('near','far'):
            end=deadline_ns if pair_deadlines is None else pair_deadlines[pair]
            if pair_deadlines is not None:_before(end)
            intent,result,raw=_capture(owner,pair=pair,started=started,deadline=deadline_ns,
                                       pair_deadline=None if pair_deadlines is None else end)
            if pair_deadlines is not None:_before(end)
            bindings.extend((intent,result,raw))
        clock_end=deadline_ns if pair_deadlines is None else pair_deadlines['far']
        _before(clock_end)
        completion=_record(ROOT/'completion.json',dict(clock_pairs_qualified=True,completed_monotonic_ns=time.monotonic_ns(),
            pair_results=bindings[1:],binding_scope=scope,qualification_deadline_monotonic_ns=deadline_ns,
            clock_policy=policy.contract(),**extra,**FLAGS))
        live=VerifiedClocks(_TOKEN,owner=owner,completion=completion,bindings=bindings,started=started,deadline=deadline_ns,
                            pair_deadlines=pair_deadlines)
        live.proof();_before(clock_end);_before(deadline_ns);return live
    except BaseException as error:
        _stop(owner)
        if created_identity is not None and not ROOT.is_symlink() and ROOT.is_dir() and platform._identity(ROOT)==created_identity:
            try:_record(ROOT/'failure.json',dict(error=str(error)[:4096],automatic_retry=False,**FLAGS))
            except BaseException as evidence:error.add_note('clock failure evidence: '+str(evidence))
        try:owner.restore()
        except BaseException as cleanup:error.add_note('mandatory platform restoration: '+str(cleanup))
        raise
