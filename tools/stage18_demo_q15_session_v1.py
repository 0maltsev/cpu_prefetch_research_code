"""Owned demo persistent Q15-R/W; qualification subset, no launch issuer.

The qualified outer authenticates the exact package/profile, original-seven
replay, complete ETA and resources before entry. The signed carrier cannot
select a key, executable, source revision or dispatch policy. Mechanical native
v4 action identifiers and the accepted R/W method remain unchanged.
"""
import contextlib
import copy
from dataclasses import asdict
import hashlib
import os
from pathlib import Path
import resource
import selectors
import signal
import stat
import subprocess
import threading
import time

import stage18_demo_q15_authority_v1 as authority
import stage17_s180_q15_session_v1 as method

clocks=authority.clocks
platform=clocks.platform
isolation=platform.isolation
archive=clocks.records
runtime=clocks.runtime
supervisor=clocks.supervisor
bounded=clocks.bounded
ROOT=authority.ROOT
FILE_BYTES=method.FILE_BYTES
TOTAL_FILES=method.TOTAL_FILES
METADATA_BYTES=method.METADATA_BYTES
METADATA_INODES=method.METADATA_INODES
CONSOLE_BYTES=method.CONSOLE_BYTES
CLEANUP_NS=clocks.CLEANUP_NS
WRITE_NS=method.WRITE_NS
SCHEMA='cpu-prefetch-stage18-demo-q15-session/1'
FLAGS=clocks.FLAGS
_TOKEN=object()
ARTIFACTS=method.ARTIFACTS
SessionError=method.SessionError


def require(ok,message):
    if not ok:raise SessionError('Stage18 demo Q15: '+message)


def _before(deadline):require(time.monotonic_ns()<deadline,'original qualification/action deadline expired')


def _stop(owner,error):
    clocks._stop(owner)
    if not owner.closed:
        try:owner.restore()
        except BaseException as cleanup:error.add_note('mandatory Q15 platform restoration: '+str(cleanup))


def _binding(path):return clocks._binding(path,FILE_BYTES)


def _read(path):
    binding,raw=_binding(path);return archive.parse_json(raw),binding


def _save(path,value):
    raw=archive.canonical(value);require(len(raw)<=FILE_BYTES,'bounded Q15 metadata required')
    platform._save(path,value);return _binding(path)[0]


def _save_bytes(path,raw):
    method._save_bytes(path,raw);return _binding(path)[0]


# Accepted read/write semantics, schemas and actual pipe-wait observation only.
# No old owner, source/release/window, prepare or execute adapter is called.
_read_gate=method._read_gate
_write_gate=method._write_gate
_schemas=method._schemas
_fixed_action_definition=method._fixed_action_definition
_place=method._place
_waiting=method._waiting
_drain_console=method._drain_console
software_dependencies=method.software_dependencies


def _current_context(value,prepared):
    return authority._context(value,qualified_image=prepared.image,source_revision=prepared.revision,
                              operator_profile_sha256=prepared.profile)


def _hardware(prepared,worker=None):
    """Independent actual full MSR/device and live partition observations."""
    owner=prepared.owner;environment=owner.environment;context=archive.parse_json(prepared._context)
    owner.check(boundary='ADMISSION');pre=environment._guard()
    require(isolation._boot()==context['window_binding']['boot_id'],'original Q15 boot changed')
    require(environment._core.identity(isolation.CG)==pre['prestate']['partition_identity'],'Q15 partition replaced')
    members=environment._core.read(isolation.CG/'cgroup.procs')
    if worker is not None:
        worker.observe_quiescence()
        require(members==str(worker.pid) and platform._membership(worker.pid)=='/'+isolation.UNIT+'/reserved',
                'sealed Q15-R worker/partition membership differs')
    else:
        require(members=='' and not supervisor.ProcfsIdentityModel().direct_children(),
                'workers remain before Q15 hardware verification')
    observed=[]
    for row in owner.owner['hardware']:
        fd,identity=platform.devices._open_msr(row['cpu'])
        try:
            value=platform.devices._read_msr(fd)
            require(list(identity)==row['device'] and value==row['value'] and value&15==0,
                    'actual original Q15 H0/full MSR prestate differs')
            observed.append(dict(cpu=row['cpu'],complete_value_hex=f'{value:016x}'))
        finally:os.close(fd)
    if worker is not None:worker._alive()
    return observed


class PreparedQ15:
    def __init__(self,token,*,owner,clock_owner,base,context,validators,preparation,image,revision,profile):
        require(token is _TOKEN,'only live demo preparation constructs Q15 ownership')
        self.owner=owner;self.clock_owner=clock_owner;self.base=copy.deepcopy(base)
        self._context=archive.canonical(context);self.validators=validators;self.preparation=preparation
        self.image=image;self.revision=revision;self.profile=profile;self.pid=os.getpid();self.thread=threading.get_ident()
        self.failed=False;self.used=False;self._completion=None
        self._seal=_seal(self)

    def _guard(self):
        try:return self._checked_guard()
        except BaseException:self.failed=True;clocks._stop(self.owner);raise

    def _checked_guard(self):
        require(self.pid==os.getpid() and self.thread==threading.get_ident() and not self.failed,
                'Q15 preparation failed or belongs to another process/thread')
        require(_seal(self)==self._seal,'original Q15 programme metadata changed')
        self.owner.check(boundary='ADMISSION');context=_current_context(archive.parse_json(self._context),self)
        proof=self.clock_owner.proof()
        require(self.clock_owner.owner is self.owner and self.owner.environment._roles in (['near','far'],['near','far','q15']),
                'same-owner ordered near/far qualification required')
        for k in ('binding_scope','platform_owner_sha256','qualification_started_monotonic_ns','qualification_deadline_monotonic_ns'):
            require(proof[k]==context[k],'original clock qualification scope/budget changed')
        _before(context['qualification_deadline_monotonic_ns']);_root(context)
        binding,_=_binding(ROOT/'preparation.json');require(binding==self.preparation,'original Q15 preparation changed')
        return context

    def _unsigned(self,context):
        self._guard();_current_context(context,self)
        rows=[authority.pilot.binding(self.base.resolutions[f'S17-EXT-{i:03d}']) for i in range(1,8)]
        epoch=time.time_ns()//10**9;remaining=context['qualification_deadline_monotonic_ns']-time.monotonic_ns()
        phase='R' if context['action_id']=='Q15-R' else 'W';prefix='DEMO-Q15-'+context['platform_owner_sha256']
        return dict(**{k:copy.deepcopy(context[k]) for k in authority.COMMON},schema_version=authority.SCHEMA,
            authorization_id=prefix+'-'+phase+'-AUTH',request_id=prefix+'-'+phase+'-REQUEST',attempt_id=prefix+'-'+phase+'-ATTEMPT',
            actor=self.base.resolutions['S17-EXT-003'].semantic_context['trust']['measurements']['principal'],
            trust_context=dict(ext002_resolution=rows[1],ext003_resolution=rows[2]),base_resolutions=rows,
            issued_at_epoch_seconds=epoch-1,expires_at_epoch_seconds=epoch+(remaining+10**9-1)//10**9+2,
            permission_scope=copy.deepcopy(authority.PERMISSIONS),synthetic_test_only=False,phase18_authority=False)

    def execute(self,*,signer):
        """Fixed qualified owner signer(path)->path.sig, never input-selected."""
        try:return _execute(self,signer=signer)
        except BaseException as error:self.failed=True;_stop(self.owner,error);raise

    def completed(self):
        require(type(self._completion) is CompletedQ15,'actual successful owned Q15 required')
        self._completion.proof();return self._completion


def _seal(prepared):
    require(type(prepared.validators) is dict and all(type(v) is tuple and len(v)==2
        and type(v[1]) is method.Draft202012Validator and v[1].schema is v[0]
        and type(v[1].format_checker) is method.FormatChecker for v in prepared.validators.values()),
        'original Q15 validation schema objects changed')
    return hashlib.sha256(archive.canonical(dict(context=archive.parse_json(prepared._context),
        preparation=prepared.preparation,image=dict(path=str(prepared.image.path),size_bytes=prepared.image.size_bytes,
        sha256=prepared.image.sha256),revision=prepared.revision,profile=prepared.profile,
        validators={k:dict(declared=v[0],active=v[1].schema) for k,v in prepared.validators.items()},
        base=[dict(binding=authority.pilot.binding(prepared.base.resolutions[f'S17-EXT-{i:03d}']),
            semantic_context=prepared.base.resolutions[f'S17-EXT-{i:03d}'].semantic_context) for i in range(1,8)]))).hexdigest()


def _root(context):
    s=ROOT.stat(follow_symlinks=False);expected=context['evidence_root_binding']
    require(str(ROOT)==expected['absolute_path'] and stat.S_ISDIR(s.st_mode) and s.st_uid==0
        and stat.S_IMODE(s.st_mode)==0o700 and [s.st_dev,s.st_ino]==[expected['device'],expected['inode']],
        'original Q15 output directory identity/protection changed')


def _completion_failure(context,receipt,error):
    """Preserve a stop even if terminal publication/binding was incomplete."""
    try:
        _root(context)
        _save(ROOT/'completion-failure.json',dict(schema_version=SCHEMA,status='Q15_COMPLETION_STOPPED',
            terminal=receipt,terminal_publication_fully_bound=receipt is not None,failure=str(error)[:4096],
            automatic_retries=0,qualification_deadline_monotonic_ns=context['qualification_deadline_monotonic_ns'],
            failed_monotonic_ns=time.monotonic_ns(),**FLAGS))
    except BaseException as publication:error.add_note('Q15 finalization failure publication: '+str(publication))


class CompletedQ15:
    """Actual completed subset; saved reports cannot mint this live owner."""
    def __init__(self,token,*,prepared,bindings):
        require(token is _TOKEN,'actual successful Q15 execution required')
        self.prepared=prepared;self.pid=os.getpid();self.thread=threading.get_ident();self.failed=False
        self._bindings=archive.canonical(dict(files=bindings));self._context=bytes(prepared._context)
        self._programme_seal=prepared._seal;self._directory=archive.file_stamp(ROOT.stat(follow_symlinks=False))
        self._seal=hashlib.sha256(self._bindings+self._context+archive.canonical(list(self._directory))).hexdigest()

    def proof(self):
        try:return self._proof()
        except BaseException:self.failed=True;self.prepared.failed=True;clocks._stop(self.prepared.owner);raise

    def _proof(self):
        p=self.prepared;context=archive.parse_json(self._context)
        require(self.pid==os.getpid() and self.thread==threading.get_ident() and not self.failed and p.used and not p.failed,
                'completed Q15 ownership failed; no retry')
        require(p._context==self._context and _seal(p)==self._programme_seal==p._seal
                and hashlib.sha256(self._bindings+self._context+archive.canonical(list(self._directory))).hexdigest()==self._seal,
                'completed Q15 original programme metadata changed')
        p.owner.check(boundary='ADMISSION');clock=p.clock_owner.proof()
        require(p.clock_owner.owner is p.owner and p.owner.environment._roles==['near','far','q15'],
                'completed Q15 original owner/order changed')
        for k in ('binding_scope','platform_owner_sha256','qualification_started_monotonic_ns','qualification_deadline_monotonic_ns'):
            require(clock[k]==context[k],'completed Q15 original clock scope/budget changed')
        _root(context);require(archive.file_stamp(ROOT.stat(follow_symlinks=False))==self._directory,'completed Q15 directory epoch changed')
        rows=archive.parse_json(self._bindings)['files'];observed={}
        require({str(path) for path in ROOT.iterdir()}=={r['path'] for r in rows},'completed Q15 inventory changed')
        for row in rows:
            path=Path(row['path']);require(path.parent==ROOT,'Q15 evidence escaped original namespace')
            actual,_=_binding(path);require(actual==row,'completed Q15 original evidence changed');observed[path.name]=row
        terminal,_=_read(ROOT/'terminal.json')
        require(terminal['status']=='Q15_RW_VERIFIED' and terminal['failure'] is None
            and terminal['clock_and_q15_evidence_complete'] is True
            and context['qualification_started_monotonic_ns']<=terminal['completed_monotonic_ns']<context['qualification_deadline_monotonic_ns'],
            'Q15 did not finish inside original qualification budget')
        require(archive.hash_file(p.image.path,max_bytes=p.image.size_bytes,
            deadline_ns=min(context['window_binding']['end_monotonic_ns'],time.monotonic_ns()+60*10**9))
            ==archive.PhysicalBinding(p.image.size_bytes,p.image.sha256),'completed Q15 original image changed')
        p.owner.check(boundary='ADMISSION')
        return dict(schema_version='cpu-prefetch-stage18-demo-q15-completed-proof/1',binding_scope=context['binding_scope'],
            platform_owner_sha256=context['platform_owner_sha256'],window_binding=context['window_binding'],
            session_id=context['session_id'],stand_id=context['stand_id'],qualification_id=context['qualification_id'],
            **{k:context[k] for k in ('qualification_started_monotonic_ns','qualification_deadline_monotonic_ns','runtime_binding','release_binding')},
            qualification_completed_monotonic_ns=terminal['completed_monotonic_ns'],original_msr_readbacks=terminal['original_msr_readbacks'],
            files=observed,clock_proof=clock,base_resolutions=[authority.pilot.binding(p.base.resolutions[f'S17-EXT-{i:03d}']) for i in range(1,8)],
            q15_verified=True,original_action_deadline_extended=False,**FLAGS,phase18_authority=False)


def prepare(*,platform_owner,clock_owner,base_validation,source_revision,operator_profile_sha256):
    """Fresh root-owned namespace only after outer package/ETA/resource gates."""
    require(type(platform_owner) is platform.Platform,'actual accepted demo platform required')
    try:
        owner=platform_owner
        require(type(clock_owner) is clocks.VerifiedClocks and clock_owner.owner is owner,'actual same-owner clocks required')
        proof=clock_owner.proof();owner.check(boundary='ADMISSION')
        require(owner.environment._roles==['near','far'],'fresh completed near/far order required')
        require(set(base_validation.resolutions)=={f'S17-EXT-{i:03d}' for i in range(1,8)},'authenticated original seven required')
        owner.environment.observe_idle();_before(proof['qualification_deadline_monotonic_ns']-CLEANUP_NS)
        image=clocks._image(owner,'q15');geometry,observed=method._platform();validators=_schemas()
        require(ROOT.parent.resolve(strict=True)==ROOT.parent and ROOT.parent==platform.ROOT.parent,'fixed demo Q15 namespace required')
        # Reject the actual non-H0 platform before signing/dispatching anything.
        for row in owner.owner['hardware']:require(row['value']&15==0,'Q15 requires observed original H0')
        clocks._mkdir(ROOT);st=ROOT.stat(follow_symlinks=False)
        scope=owner.owner['binding_scope'];capsule=hashlib.sha256(owner.raw).hexdigest();prefix='DEMO-Q15-'+capsule
        context=dict(schema_version=authority.CONTEXT,binding_scope=copy.deepcopy(scope),platform_owner_sha256=capsule,
            window_binding=dict(boot_id=owner.owner['boot_id'],start_monotonic_ns=scope['window_start_monotonic_ns'],end_monotonic_ns=scope['window_end_monotonic_ns']),
            **{k:proof[k] for k in ('qualification_started_monotonic_ns','qualification_deadline_monotonic_ns')},
            evidence_root_binding=dict(absolute_path=str(ROOT),device=st.st_dev,inode=st.st_ino,owner_uid=st.st_uid,mode=f'{stat.S_IMODE(st.st_mode):04o}'),
            runtime_binding=dict(role=authority.ROLE,profile=authority.PROFILE,sha256=image.sha256,size_bytes=image.size_bytes),
            release_binding=dict(source_resolution_id=authority.RELEASE_ID,source_resolution_sha256=operator_profile_sha256,
                artifact_role=authority.ROLE,runtime_profile=authority.PROFILE,worker_size_bytes=image.size_bytes,worker_sha256=image.sha256,source_revision=source_revision),
            session_id=prefix+'-SESSION',qualification_id=prefix+'-QUAL',stand_id=base_validation.resolutions['S17-EXT-002'].semantic_context['stand_id'],
            action_id='Q15-R',phase18_authority=False,action_inputs=dict(qualification_id=prefix+'-QUAL',attempt_id=prefix+'-R-ATTEMPT',
                session_id=prefix+'-SESSION',probe_platform_binding=geometry))
        authority._context(context,qualified_image=image,source_revision=source_revision,operator_profile_sha256=operator_profile_sha256)
        binding=_save(ROOT/'preparation.json',dict(schema_version=SCHEMA,context=context,clock_proof=proof,observed_cache=observed,
            operator_profile_sha256=operator_profile_sha256,package_qualification_performed_here=False,**FLAGS))
        p=PreparedQ15(_TOKEN,owner=owner,clock_owner=clock_owner,base=base_validation,context=context,
            validators=validators,preparation=binding,image=image,revision=source_revision,profile=operator_profile_sha256)
        p._guard();_hardware(p);return p
    except BaseException as error:_stop(platform_owner,error);raise


def _result(verified,validators):
    request=verified.request();action=request['action_id']
    result,binding=_read(ROOT/('stage17-q15-'+('r' if action=='Q15-R' else 'w')+'-result-v4.json'))
    validators['stage17-phase-action-result-v4.schema.json'][1].validate(result)
    for key in ('request_id','action_id','stand_id','authorization_id','attempt_id','runtime_binding',
        'release_binding','predecessor_resolutions','synthetic_test_only','phase18_authority'):
        require(result[key]==request[key] and type(result[key]) is type(request[key]),'native result lineage differs: '+key)
    require(result['request_sha256']==authority.pilot.sha(verified.request_bytes)
        and result['authorization_sha256']==authority.pilot.sha(verified.authorization_bytes)
        and result['result_id']==request['attempt_id']+':result'
        and result['quarantined'] is False,'native result request/authority identity differs')
    require(result['terminal_state']==('Q15_R_READ_ONLY_COMPLETE' if action=='Q15-R' else 'Q15_W_RESTORED_COMPLETE')
        and result['restoration_verified'] is (action=='Q15-W'),'native terminal state differs')
    entries=ARTIFACTS[action];observed=result['artifacts']
    require(len(observed)==len(entries) and len({r['file_name'] for r in observed})==len(entries),'native output family expanded/duplicated')
    documents={};bindings=[binding]
    for role,name,schema in entries:
        rows=[r for r in observed if r['role']==role and r['file_name']==name]
        require(len(rows)==1 and rows[0]['media_type']=='application/json','fixed Q15 artifact identity differs')
        document,bound=_read(ROOT/name);row=rows[0]
        require(row['sha256']==bound['sha256'] and row['size_bytes']==bound['size_bytes']
            and row['schema_identity']==document['schema_version'],'Q15 original artifact bytes differ')
        validators[schema][1].validate(document);documents[role]=document;bindings.append(bound)
    return result,documents,bindings

def _signed(prepared,context,signer):
    prepared._guard();phase='r' if context['action_id']=='Q15-R' else 'w'
    path=ROOT/f'q15-{phase}-authorization.json'
    require(not os.path.lexists(str(path)+'.sig'),'Q15 signature path already occupied; no adoption')
    raw=archive.canonical(prepared._unsigned(context));_save_bytes(path,raw)
    deadline=context['qualification_deadline_monotonic_ns'];_before(deadline)
    require(signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0),'foreign active signing timer; do not replace')
    previous=signal.getsignal(signal.SIGALRM)
    def expired(number,frame):raise SessionError('owner signing exceeded original qualification deadline')
    signal.signal(signal.SIGALRM,expired)
    try:
        remaining=deadline-time.monotonic_ns();require(remaining>0,'owner signing deadline already expired')
        signal.setitimer(signal.ITIMER_REAL,remaining/10**9)
        signature=Path(signer(path))
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)
    _before(deadline);prepared._guard()
    require(signature==Path(str(path)+'.sig'),'fixed Q15 signature publication path required')
    platform._read(signature,FILE_BYTES)
    verified=authority.verify_authorization(authorization_bytes=raw,signature_path=signature,
        qualification_context=context,base_validation=prepared.base,qualified_image=prepared.image,
        source_revision=prepared.revision,operator_profile_sha256=prepared.profile)
    _save_bytes(ROOT/f'q15-{phase}-request.json',verified.request_bytes)
    digest=_fixed_action_definition()['sha256']
    native=verified.native_context(fixed_action_definition_sha256=digest)
    _save_bytes(ROOT/f'q15-{phase}-context.json',authority.carrier.canonical(native))
    attempt=_save(ROOT/f'q15-{phase}-attempt.json',dict(schema_version=SCHEMA,action_id=context['action_id'],
        attempt_id=verified.request()['attempt_id'],authorization_sha256=authority.pilot.sha(raw),
        request_sha256=authority.pilot.sha(verified.request_bytes),one_attempt=True,automatic_retries=0,execution_authority=False))
    return verified,native,attempt

def _inventory():
    rows=list(ROOT.iterdir());require(len(rows)<=TOTAL_FILES,'bounded Q15 file family exceeded')
    total=0
    for path in rows:
        raw=platform._read(path,FILE_BYTES);total+=len(raw)+4096
    require(total<=METADATA_BYTES,'complete Q15 metadata reservation exceeded')

def _execute(prepared,*,signer):
    require(type(prepared) is PreparedQ15 and not prepared.used,'original Q15 attempt already consumed')
    clocks._transport_available()
    context=prepared._guard();window=context['window_binding'];deadline=context['qualification_deadline_monotonic_ns']
    native_image=prepared.image
    require(callable(signer) and threading.current_thread() is threading.main_thread() and threading.active_count()==1
        and len(list(Path('/proc/self/task').iterdir()))==1,'fixed single-threaded owner signer required')
    prepared.used=True;process=None;worker=None;leader=None;cleanup=None;failure=None;read_result=None;write_result=None;quiescent=False
    read_binding=None;write_binding=None;hardware=None;bindings=[];console=bytearray();previous={};write_fd=None
    lease=supervisor.SupervisorLease();guard=prepared.owner;write_sent=False;cleanup_end=deadline
    read_barrier=None;write_barrier=None
    def interrupted(number,frame):raise SessionError('Q15 interrupted by signal '+str(number))
    with contextlib.ExitStack() as stack:
        try:
            executable=runtime._pin_image(native_image,deadline,stack)
            child_environment=clocks._child_environment(native_image)
            _hardware(prepared)
            read,native,attempt=_signed(prepared,context,signer)
            request_fd=runtime._sealed_input(read.request_bytes,'demo-Q15-R-request');stack.callback(os.close,request_fd)
            context_fd=runtime._sealed_input(authority.carrier.canonical(native),'demo-Q15-R-context');stack.callback(os.close,context_fd)
            output_fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,output_fd)
            read_fd,write_fd=os.pipe2(os.O_CLOEXEC);stack.callback(os.close,read_fd)
            selector=selectors.DefaultSelector();stack.callback(selector.close)
            clocks._transport_available();lease.enter()
            for number in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):previous[number]=signal.signal(number,interrupted)
            with prepared.owner.environment.qualification_entry(role='q15') as entry:
                try:
                    _before(deadline-CLEANUP_NS);guard.check(boundary='FAMILY_ENTRY');_hardware(prepared)
                    inherited=(executable,request_fd,context_fd,read_fd,output_fd,entry['descriptor'])
                    require(max(inherited)<128,'Q15 inherited descriptors exceed original child limit')
                    argv=[f'/proc/self/fd/{executable}','--execute-stage17-q15-session-v1','--q15-r-request-fd',str(request_fd),
                        '--q15-r-context-fd',str(context_fd),'--q15-w-control-fd',str(read_fd),'--output-dir-fd',str(output_fd),'--fixed-dispatch-end']
                    process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                        close_fds=True,pass_fds=inherited,start_new_session=True,preexec_fn=lambda:_place(entry),
                        env=child_environment)
                    leader=clocks._spawn_identity(process,lease)
                    worker=isolation.native.wire.PinnedWorker(process.pid);guard.register_worker(worker,role='q15')
                    for stream in (process.stdout,process.stderr):
                        os.set_blocking(stream.fileno(),False);selector.register(stream,selectors.EVENT_READ,'console')
                    os.set_blocking(write_fd,False);queue=b'';offset=0;stage_end=deadline-CLEANUP_NS
                    while True:
                        _before(stage_end)
                        if read_result is None and (waiting:=_waiting(worker,read_fd)):
                            _drain_console(process,selector,console)
                            read_result,documents,read_bindings=_result(read,prepared.validators)
                            value=_read_gate(documents,context,authority.pilot.sha(read.authorization_bytes))
                            prestate=_hardware(prepared,worker)
                            read_barrier=dict(waiting,quiescence=worker.observe_quiescence(),msr_readbacks=prestate)
                            require(value['prestate']==prestate,'sealed Q15-R full prestate differs from live hardware')
                            ready,ready_binding=_read(ROOT/'stage17-q15-session-waiting-v1.json')
                            require(ready==dict(schema_version='cpu-prefetch-stage17-q15-session-waiting/1',session_id=context['session_id'],
                                q15_r_request_sha256=authority.pilot.sha(read.request_bytes),q15_r_result_sha256=read_bindings[0]['sha256'],
                                state='H0_SEALED_WAITING_FOR_Q15_W',same_buffer_retained=True,phase18_authority=False),
                                'actual same-buffer Q15-R barrier differs')
                            bindings.extend((*read_bindings,ready_binding));read_binding=read_bindings[0]
                            write_context=copy.deepcopy(context);write_context['action_id']='Q15-W'
                            write_context['action_inputs']=dict(q15_r_attempt_sha256=attempt['sha256'],
                                q15_r_result_sha256=read_binding['sha256'],session_id=context['session_id'],prestate=prestate)
                            guard.check(boundary='FAMILY_ENTRY');write,write_native,_=_signed(prepared,write_context,signer)
                            live_prestate=_hardware(prepared,worker);waiting=_waiting(worker,read_fd)
                            require(waiting,'sealed Q15-R pipe barrier changed')
                            write_barrier=dict(waiting,quiescence=worker.observe_quiescence(),msr_readbacks=live_prestate)
                            _drain_console(process,selector,console);_before(stage_end)
                            packets=(write.request_bytes,authority.carrier.canonical(write_native))
                            require(all(0<len(p)<=FILE_BYTES for p in packets),'Q15-W control packet bound')
                            guard.check(boundary='FAMILY_ENTRY');queue=b''.join(len(p).to_bytes(4,'big')+p for p in packets)
                            selector.register(write_fd,selectors.EVENT_WRITE,'control');stage_end=min(stage_end,time.monotonic_ns()+WRITE_NS)
                        exited=bounded._peek(process.pid) is not None
                        if exited and not selector.get_map():break
                        if exited and read_result is None:raise SessionError('Q15 worker exited before its sealed read barrier')
                        for key,_ in selector.select(timeout=.02):
                            if key.data=='control':
                                try:offset+=os.write(write_fd,queue[offset:])
                                except BlockingIOError:continue
                                if offset==len(queue):
                                    selector.unregister(write_fd);os.close(write_fd);write_fd=None;write_sent=True
                            else:
                                block=os.read(key.fd,min(4096,CONSOLE_BYTES-len(console)+1))
                                if block:
                                    console.extend(block);require(len(console)<=CONSOLE_BYTES,'Q15 console bound exceeded')
                                else:selector.unregister(key.fileobj)
                except BaseException as error:failure=error
                finally:
                    def cleanup_interrupted(number,frame):
                        nonlocal failure
                        failure=failure or SessionError('signal during mandatory Q15 cleanup '+str(number))
                    for number in previous:signal.signal(number,cleanup_interrupted)
                    if process is not None:
                        try:
                            cleanup_end=min(deadline,time.monotonic_ns()+CLEANUP_NS)
                            cleanup=bounded._cleanup(process,lease.identity_model,leader=leader,
                                force_stop=failure is not None,deadline_ns=cleanup_end)
                            quiescent=cleanup.leader_reaped and cleanup.process_group_gone
                            require(quiescent,'Q15 worker quiescence is incomplete')
                            require(cleanup.returncode==0 and not cleanup.descendants_detected_after_leader_exit
                                and not cleanup.cleanup_deadline_overrun and not cleanup.leader_wait_timed_out,
                                'Q15 worker failed or required abnormal cleanup')
                        except BaseException as error:failure=clocks._secondary(failure,error,'Q15 cleanup also failed: ')
                        if quiescent:
                            for stream in (process.stdout,process.stderr):
                                if stream:
                                    try:stream.close()
                                    except BaseException as error:failure=clocks._secondary(failure,error,'Q15 console close also failed: ')
                    if worker is not None and quiescent:
                        try:worker.close()
                        except BaseException as error:failure=clocks._secondary(failure,error,'Q15 pin close also failed: ')
                if failure is not None:raise failure
                require(write_sent,'separate Q15-W control was not fully delivered')
                write_result,documents,write_bindings=_result(write,prepared.validators)
                _write_gate(documents['Q15_W_TRANSACTION'],write_context,authority.pilot.sha(write.authorization_bytes))
                bindings.extend(write_bindings);write_binding=write_bindings[0]
                hardware=_hardware(prepared);guard.check(boundary='FINAL');_inventory();_before(deadline)
        except BaseException as error:failure=failure or error
        finally:
            if write_fd is not None:os.close(write_fd)
            for number,handler in previous.items():signal.signal(number,handler)
            if process is not None and not quiescent:
                clocks._quarantine(guard,lease,process,leader,worker,'q15',cleanup_end)
            else:
                try:lease.close()
                except BaseException as error:failure=clocks._secondary(failure,error,'Q15 lease close also failed: ')
        prepared.failed=failure is not None
        if failure is not None:clocks._stop(prepared.owner)
        terminal=dict(schema_version=SCHEMA,binding_scope=context['binding_scope'],platform_owner_sha256=context['platform_owner_sha256'],window_binding=window,
            qualification_deadline_monotonic_ns=deadline,completed_monotonic_ns=time.monotonic_ns(),
            status='Q15_RW_VERIFIED' if failure is None else 'STOPPED',
            native_pid=None if process is None else process.pid,native_start_ticks=None if worker is None else worker.start_ticks,
            cleanup=None if cleanup is None else runtime._jsonable(asdict(cleanup)),read_result=read_binding,write_result=write_binding,
            read_barrier=read_barrier,write_barrier=write_barrier,
            original_msr_readbacks=hardware,console_hex=console.hex(),
            failure=None if failure is None else str(failure)[:4096],automatic_retries=0,
            clock_and_q15_evidence_complete=failure is None,execution_authority=False,phase18_authority=False)
        receipt=None
        try:
            receipt=_save(ROOT/'terminal.json',terminal)
            if failure is None:_before(deadline)
        except BaseException as error:
            prepared.failed=True;clocks._stop(prepared.owner)
            primary=failure if failure is not None else error
            _completion_failure(context,receipt,primary)
            if failure is not None:
                failure.add_note('Q15 terminal publication failed: '+str(error));raise failure from error
            raise
        if failure is not None:raise failure
        # Only this actual successful dispatch can construct a completed owner.
        # Bind signed inputs, attempts, barriers/results and original raw files,
        # including the durable terminal receipt, before the original deadline.
        try:
            held=[]
            for path in sorted(ROOT.iterdir()):
                bound,_=_binding(path);held.append(bound)
            require(len(held)==21,'closed successful Q15 file family differs')
            _before(deadline)
            completed=CompletedQ15(_TOKEN,prepared=prepared,bindings=held)
            completed.proof();_before(deadline)
            prepared._completion=completed
        except BaseException as error:
            prepared.failed=True;clocks._stop(prepared.owner)
            _completion_failure(context,receipt,error)
            raise
        return dict(terminal=receipt,document=terminal,raw_bindings=bindings,execution_authority=False)
