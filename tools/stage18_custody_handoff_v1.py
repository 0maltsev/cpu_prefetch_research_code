"""One fixed owned custody-readback worker and durable parent acknowledgment.

No native capture, source-owner inheritance, release, scientific admission or
runtime job/backend selector. Files alone never attest a live observed exit.
"""
import ctypes
import hashlib
from functools import lru_cache
import json
import os
from pathlib import Path
import resource
import select
import signal
import stat
import threading
import time
from jsonschema import Draft202012Validator

import stage18_pilot_checkpoint_v1 as checkpoint
import stage18_cold_qualification_pool_v1 as pool

store=checkpoint.custody
archive=store.archive
BINDING='declaration_sha256 execution_ordinal run_id warmup_run_id prospective_capture_sha256 checkpoint_sha256 checkpoint_validation_sha256 source_bank_report_sha256'.split()
FALSE_FLAGS=(*checkpoint.FALSE_FLAGS,'native_capture_worker_exit_verified','release_authority')
FRAME=pool.FRAME
MAX_METADATA=4*1024**2


class Error(ValueError):
    def __init__(self,message,*,pid=None,unreaped=False):
        super().__init__('Stage18 custody handoff: '+str(message))
        self.audit=dict(status='FAILED_NO_HANDOFF',reason=str(message)[:2048],owned_worker_pid=pid,
            owned_worker_unreaped=unreaped,all_partial_evidence_must_be_retained=True,
            **{k:False for k in FALSE_FLAGS})


def need(ok,message):
    if not ok:raise Error(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def freeze(value,maximum,nodes,deadline):return checkpoint._snapshot(value,maximum,nodes,deadline)


@lru_cache(maxsize=5)
def _validator(kind):
    with (checkpoint.phase.ROOT/'config/schemas/stage18-custody-handoff-v1.schema.json').open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded handoff schema required')
    full=json.loads(raw);schema={'$schema':full['$schema'],'$defs':full['$defs'],'$ref':'#/$defs/'+kind}
    Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _validate(kind,value):need(next(_validator(kind).iter_errors(value),None) is None,'handoff '+kind+' schema differs')


def _json(raw,maximum,nodes,deadline,*,canonical=False):
    need(0<len(raw)<=maximum,'metadata byte limit')
    value=json.loads(raw.decode('utf-8'),object_pairs_hook=archive.prior._pairs)
    value=freeze(value,maximum,nodes,deadline)
    if canonical:need(archive.canonical(value)==raw,'canonical metadata required')
    return value


def _root(path,*,private=False):
    path=checkpoint._directory(path,'handoff namespace')
    if private:need(not path.stat().st_mode&0o077,'owner-only namespace required')
    return path


def _read(fd,name,ref,maximum,nodes,deadline):
    need(type(ref) is dict and set(ref)=={'file_name','size_bytes','sha256'} and ref['file_name']==name,'fixed record reference required')
    need(type(ref['size_bytes']) is int and 0<ref['size_bytes']<=maximum,'record byte bound')
    archive.sha(ref['sha256'])
    f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=fd)
    try:
        initial=os.fstat(f);epoch=store.stamp(initial)
        need(stat.S_ISREG(initial.st_mode) and initial.st_uid==os.geteuid() and initial.st_nlink==1
             and stat.S_IMODE(initial.st_mode)==0o400 and initial.st_size==ref['size_bytes'],'immutable owned record required')
        raw=os.read(f,maximum+1);need(len(raw)==ref['size_bytes'] and sha(raw)==ref['sha256'],'record bytes differ')
        need(store.stamp(os.fstat(f))==epoch,'record changed during read')
        current=os.stat(name,dir_fd=fd,follow_symlinks=False);need(store.stamp(current)==epoch,'record path replaced')
        value=_json(raw,maximum,nodes,deadline,canonical=True)
        _validate({'scope.json':'scope','worker-receipt.json':'worker','parent-completion.json':'completion'}[name],value)
        return value
    finally:os.close(f)


def _publish(fd,name,value,maximum,nodes,quota,deadline,reserve):
    value=freeze(value,maximum,nodes,deadline);raw=archive.canonical(value)
    need(len(raw)<=maximum,'encoded metadata byte bound')
    names=os.listdir(fd);need(set(names)<={'scope.json','worker-receipt.json','parent-completion.json'},'unexpected handoff namespace entry')
    used=sum(os.stat(n,dir_fd=fd,follow_symlinks=False).st_size for n in names)
    need(used+len(raw)<=quota,'handoff metadata quota exceeded')
    free=os.fstatvfs(fd);need(free.f_bavail*free.f_frsize>=len(raw)+reserve,'active handoff free-space reserve exceeded')
    store._new(fd,name,raw);os.chmod(name,0o400,dir_fd=fd,follow_symlinks=False)
    ref=dict(file_name=name,size_bytes=len(raw),sha256=sha(raw))
    f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=fd)
    try:os.fsync(f)
    finally:os.close(f)
    os.fsync(fd);_read(fd,name,ref,maximum,nodes,deadline);return ref


def _guard(root,fd,identity,scope,maximum,nodes,deadline):
    checkpoint.before(deadline);_root(root,private=True)
    need((os.fstat(fd).st_dev,os.fstat(fd).st_ino)==identity
         and (root.stat().st_dev,root.stat().st_ino)==identity,'handoff root replaced')
    value=_read(fd,'scope.json',scope,maximum,nodes,deadline)
    need(value['root_identity']==list(identity) and value['handoff_root']==str(root),'recorded handoff namespace differs')
    return value


def _binding(value):
    need(type(value) is dict and set(value)==set(BINDING),'explicit complete capture binding required')
    checkpoint.family.uint(value['execution_ordinal'],'capture ordinal',maximum=1439)
    for k in ('run_id','warmup_run_id'):need(type(value[k]) is str and 0<len(value[k])<=4096,'bounded run identity required')
    need(value['run_id']!=value['warmup_run_id'],'distinct phase run identities required')
    for k in BINDING:
        if k not in ('execution_ordinal','run_id','warmup_run_id'):archive.sha(value[k])
    return value


def _refs(report,binding):
    need(next(checkpoint._validator('custody').iter_errors(report),None) is None,'complete D429 custody record required')
    need(report['checkpoint_validation_sha256']==binding['checkpoint_validation_sha256']
         and report['validation']['identity']['sha256']==binding['checkpoint_validation_sha256'],'validation binding differs')
    refs=[*report['originals'].values(),report['validation'],*report['joined'].values()]
    need(len({r['identity']['artifact_id'] for r in refs})==10,'ten distinct artifact identities required')
    need(all(r['scope_sha256']==report['scope_sha256'] for r in refs),'one original store scope required')
    need(all(r['kind']=='objects' for r in [*report['originals'].values(),report['validation']])
         and all(r['kind']=='recipes' for r in report['joined'].values()),'fixed original/validation/joined reference kinds required')
    need(report['validation']['identity']['artifact_id']==binding['run_id']+'/checkpoint-validation','validation artifact identity differs')
    for name,r in report['originals'].items():need(r['identity']['artifact_id']==binding['run_id']+'/original/'+name,'original role identity differs')
    checkpoints=[r for r in report['originals'].values() if r['identity'].get('canonical_format')==checkpoint.CHECKPOINT]
    need(len(checkpoints)==1 and checkpoints[0]['identity']['sha256']==binding['checkpoint_sha256'],'original checkpoint binding differs')
    return refs,checkpoints[0]


def _metadata(validation,original,report,binding):
    need(next(checkpoint._validator('validation').iter_errors(validation),None) is None,'archived D429 validation differs')
    need(next(checkpoint._validator().iter_errors(original),None) is None,'archived D428 checkpoint differs')
    need(original['native_complete'] is True and original['native_returned'] is True and original['native_exception'] is False
         and original['callback_invocations']==1 and original['callback_succeeded'] is True and original['publication_write_attempts']==6
         and original['unconfirmed_capture_write_may_exist'] is False,'incomplete/uncertain original checkpoint cannot complete custody')
    c=validation['capture_report'];row=original['prospective_capture']
    for key in ('execution_ordinal','declaration_sha256'):
        need(validation[key]==original[key]==binding[key],'archived capture identity differs')
    need(c['run_id']==row['run_id']==binding['run_id'] and row['warmup_run_id']==binding['warmup_run_id']
         and checkpoint.family.sha(row)==binding['prospective_capture_sha256'],'archived prospective run binding differs')
    need(c['controls_report']['source_bank_report_sha256']==binding['source_bank_report_sha256'],'original source bank binding differs')
    need(validation['original_checkpoint_artifact']['sha256']==binding['checkpoint_sha256'],'checkpoint/validation identity differs')
    need(c['measurement_estimability_gate']==report['measurement_estimability_gate'],'retained measurement gate differs')
    originals=report['originals'];expected=[validation['original_checkpoint_artifact'],*original['verified_capture_artifacts']]
    need(len(expected)==7 and {r['file_name'] for r in expected}==set(originals),'exact seven original membership differs')
    for ref in expected:
        target=originals[ref['file_name']]['identity']
        need(target['size_bytes']==ref['size_bytes'] and target['sha256']==ref['sha256']
             and target['canonical_format']==ref['schema_identity'],'checkpoint/archive original bytes differ')
    phases=c['arena_report']['publication_report']['lifecycle_report']['phase_reports']
    for i,phase in enumerate(('warmup','measurement')):
        run=binding['warmup_run_id' if i==0 else 'run_id'];audit=phases[i]['reconciliation']
        selected=[r['identity'] for r in originals.values() if r['identity'].get('phase')==phase]
        need(len(selected)==2 and {r['worker'] for r in selected}=={'producer','consumer'},'both original primary roles required')
        for r in selected:need(r['run_id']==run and r['row_count']==audit['offered_count' if r['worker']=='producer' else 'accepted_count'],'original primary count/run differs')
        target=report['joined'][phase]['identity']
        need(target['run_id']==run and target['phase']==phase and target['size_bytes']==audit['joined_size_bytes']
             and target['sha256']==audit['joined_sha256'],'original joined identity differs')


def _ready(cpu,address_space,cpu_seconds,parent):
    return dict(kind='READY',pid=os.getpid(),parent_pid=parent,session=os.getsid(0),process_group=os.getpgrp(),
        requested_cpu=cpu,verified_cpus=sorted(os.sched_getaffinity(0)),requested_address_space_bytes=address_space,
        verified_address_space_bytes=list(resource.getrlimit(resource.RLIMIT_AS)),requested_cpu_seconds=cpu_seconds,
        verified_cpu_seconds=list(resource.getrlimit(resource.RLIMIT_CPU)),parent_death_signal=int(signal.SIGKILL))


def _worker(out,gate,fd,root,identity,scope_ref,scope,report,binding,codec,limits,cpu,address_space,cpu_seconds,maximum,nodes,quota,mask):
    try:
        os.setsid();signal.pthread_sigmask(signal.SIG_SETMASK,mask)
        for number in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP,signal.SIGCHLD):signal.signal(number,signal.SIG_DFL)
        libc=ctypes.CDLL(None,use_errno=True);libc.prctl.argtypes=(ctypes.c_int,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong);libc.prctl.restype=ctypes.c_int
        observed=ctypes.c_int()
        need(libc.prctl(1,signal.SIGKILL,0,0,0)==0 and libc.prctl(2,ctypes.addressof(observed),0,0,0)==0
             and observed.value==signal.SIGKILL and os.getppid()==scope['parent_pid'],'parent-death/readback differs')
        for kind,values in ((resource.RLIMIT_AS,(address_space,)*2),(resource.RLIMIT_CPU,(cpu_seconds,)*2),
                            (resource.RLIMIT_CORE,(0,0)),(resource.RLIMIT_FSIZE,(maximum,)*2)):
            resource.setrlimit(kind,values);need(resource.getrlimit(kind)==values,'child resource readback differs')
        os.sched_setaffinity(0,{cpu});ready=_ready(cpu,address_space,cpu_seconds,scope['parent_pid'])
        pool._send(out,ready);need(os.read(gate,1)==b'G','parent did not release custody worker');os.close(gate)
        _guard(root,fd,identity,scope_ref,maximum,nodes,limits.deadline_ns)
        refs,original_ref=_refs(report,binding);readbacks=[];documents={};metadata_verified=False
        refs=[report['validation'],original_ref,*[r for r in refs if r not in (report['validation'],original_ref)]]
        with store.Store(scope['store_root'],scope_sha256=report['scope_sha256'],codec=codec,limits=limits) as opened:
            for ref in refs:
                for backend in ('native','reference'):
                    _guard(root,fd,identity,scope_ref,maximum,nodes,limits.deadline_ns)
                    digest=hashlib.sha256();count=0;parts=[];metadata=backend=='native' and ref in (original_ref,report['validation'])
                    for block in (opened.read_archive(ref,backend=backend) if ref['kind']=='objects' else opened.read_recipe(ref,backend=backend)):
                        checkpoint.before(limits.deadline_ns);count+=len(block);digest.update(block)
                        if metadata:need(count<=maximum,'archived metadata bound');parts.append(block)
                    need(count==ref['identity']['size_bytes'] and digest.hexdigest()==ref['identity']['sha256'],'complete custody readback differs')
                    readbacks.append(dict(artifact_id=ref['identity']['artifact_id'],backend=backend,size_bytes=count,sha256=digest.hexdigest()))
                    if metadata:documents[ref['identity']['sha256']]=_json(b''.join(parts),maximum,nodes,limits.deadline_ns)
                if not metadata_verified and len(documents)==2:
                    _metadata(documents[report['validation']['identity']['sha256']],documents[original_ref['identity']['sha256']],report,binding)
                    metadata_verified=True
        need(metadata_verified,'complete archived capture metadata required')
        _guard(root,fd,identity,scope_ref,maximum,nodes,limits.deadline_ns)
        record=dict(schema_version='cpu-prefetch-stage18-custody-worker-completion/1',nonce=scope['nonce'],binding=binding,
            scope_sha256=scope_ref['sha256'],
            custody_report_sha256=scope['custody_report_sha256'],custody_report=report,ready=ready,readbacks=readbacks,
            submitted_custody_metadata_durably_recorded=True,worker_exit_verified=False,**{k:False for k in FALSE_FLAGS})
        ref=_publish(fd,'worker-receipt.json',record,maximum,nodes,quota,limits.deadline_ns,scope['reserve_bytes'])
        _guard(root,fd,identity,scope_ref,maximum,nodes,limits.deadline_ns)
        pool._send(out,dict(kind='DONE',pid=os.getpid(),nonce=scope['nonce'],receipt=ref));os.close(out);os._exit(0)
    except BaseException as error:
        try:pool._send(out,dict(kind='FAILED',pid=os.getpid(),reason=type(error).__name__+': '+str(error)[:2048]))
        except BaseException:pass
        os._exit(1)


def complete_custody(*,handoff_root,protected_roots,custody_report,binding,codec,store_root,store_limits,
                      child_cpu,child_address_space_bytes,child_cpu_seconds,maximum_metadata_bytes,
                      maximum_metadata_nodes,metadata_quota_bytes,reserve_bytes):
    """Fixed custody-readback child only; never launches a scientific/native run."""
    fd=None;pid=None;out=write=gate=release=None;status=None;ready=None
    try:
        need(type(codec) is checkpoint.codec_v4.Codec and type(store_limits) is store.Limits,'explicit v4 codec/limits required')
        store_limits.check();deadline=store_limits.deadline_ns;maximum=maximum_metadata_bytes;nodes=maximum_metadata_nodes
        need(0<deadline-time.monotonic_ns()<=604800000000000,'finite at-most-seven-day custody deadline required')
        for n in (maximum,nodes,metadata_quota_bytes,reserve_bytes,child_address_space_bytes,child_cpu_seconds):archive.uint(n,'explicit custody resource bound')
        need(0<maximum<=MAX_METADATA and nodes>0 and metadata_quota_bytes>=3*maximum,'finite custody metadata quota required')
        need(128*1024**2<=child_address_space_bytes<=8*1024**3 and 1<=child_cpu_seconds<=3600,'finite child AS/CPU bounds required')
        need(threading.current_thread() is threading.main_thread() and threading.active_count()==1 and len(os.listdir('/proc/self/task'))==1,'sole-threaded main parent required')
        need(signal.getsignal(signal.SIGCHLD)==signal.SIG_DFL,'waitable default SIGCHLD required')
        need(type(child_cpu) is int and child_cpu in os.sched_getaffinity(0),'explicit available custody CPU required')
        report=freeze(custody_report,maximum,nodes,deadline);binding=_binding(freeze(binding,maximum,nodes,deadline));refs,_=_refs(report,binding)
        store_root=_root(store_root,private=True)
        with store.Store(store_root,scope_sha256=report['scope_sha256'],codec=codec,limits=store_limits) as opened:
            for ref in refs:opened._admitted_ref(ref)
        root=Path(handoff_root);parent=_root(root.parent,private=True)
        need(root.is_absolute() and not root.exists() and not root.is_symlink() and root.name not in ('.','..'),'new handoff root required')
        need(type(protected_roots) in (list,tuple) and 1<=len(protected_roots)<=16,'explicit protected original/source namespaces required')
        protected=[store_root,*[_root(p) for p in protected_roots]]
        need(all(not root.is_relative_to(p) and not p.is_relative_to(root) for p in protected),'handoff aliases protected namespace')
        free=os.statvfs(parent);need(free.f_bavail*free.f_frsize>=metadata_quota_bytes+reserve_bytes,'handoff free-space reserve exceeded')
        scope=dict(schema_version='cpu-prefetch-stage18-custody-handoff-scope/1',nonce=os.urandom(16).hex(),parent_pid=os.getpid(),
            binding=binding,custody_report_sha256=sha(archive.canonical(report)),store_root=str(store_root),store_scope_sha256=report['scope_sha256'],
            deadline_ns=deadline,requested_cpu=child_cpu,requested_address_space_bytes=child_address_space_bytes,requested_cpu_seconds=child_cpu_seconds,
            maximum_metadata_bytes=maximum,maximum_metadata_nodes=nodes,metadata_quota_bytes=metadata_quota_bytes,reserve_bytes=reserve_bytes,**{k:False for k in FALSE_FLAGS})
        root.mkdir(mode=0o700);fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);identity=(os.fstat(fd).st_dev,os.fstat(fd).st_ino)
        scope.update(root_identity=list(identity),handoff_root=str(root))
        parent_fd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:os.fsync(parent_fd)
        finally:os.close(parent_fd)
        scope_ref=_publish(fd,'scope.json',scope,maximum,nodes,metadata_quota_bytes,deadline,reserve_bytes)
        out,write=os.pipe2(os.O_CLOEXEC);gate,release=os.pipe2(os.O_CLOEXEC)
        mask=signal.pthread_sigmask(signal.SIG_BLOCK,{signal.SIGINT,signal.SIGTERM,signal.SIGHUP,signal.SIGALRM,signal.SIGCHLD})
        try:
            pid=os.fork()
            if pid==0:
                # No child exception may unwind into inherited parent cleanup.
                try:
                    os.close(out);os.close(release)
                    _worker(write,gate,fd,root,identity,scope_ref,scope,report,binding,codec,store_limits,child_cpu,child_address_space_bytes,child_cpu_seconds,maximum,nodes,metadata_quota_bytes,mask)
                finally:os._exit(1)
            os.close(write);write=None;os.close(gate);gate=None;os.set_blocking(out,False)
        finally:
            if pid!=0:signal.pthread_sigmask(signal.SIG_SETMASK,mask)
        buffer=b'';eof=False;done=None
        while not (eof and status is not None):
            _guard(root,fd,identity,scope_ref,maximum,nodes,deadline)
            if status is None:
                got,observed=os.waitpid(pid,os.WNOHANG)
                if got:status=observed
            if status is not None:need(os.WIFEXITED(status) and os.WEXITSTATUS(status)==0,'owned custody worker exited unsuccessfully')
            readable=select.select([] if eof else [out],[],[],min(.05,max(0,(deadline-time.monotonic_ns())/10**9)))[0]
            if out not in readable:continue
            block=os.read(out,FRAME+1)
            if not block:eof=True;need(not buffer and done is not None,'missing/truncated custody completion');continue
            buffer+=block;need(len(buffer)<=2*FRAME,'bounded custody transport exceeded')
            while b'\n' in buffer:
                raw,buffer=buffer.split(b'\n',1);need(0<len(raw)<FRAME,'custody frame bound')
                value=archive.parse(raw);need(value.get('pid')==pid,'owned worker PID differs')
                if value.get('kind')=='READY':
                    need(ready is None and done is None and value==dict(kind='READY',pid=pid,parent_pid=os.getpid(),session=pid,process_group=pid,
                        requested_cpu=child_cpu,verified_cpus=[child_cpu],requested_address_space_bytes=child_address_space_bytes,
                        verified_address_space_bytes=[child_address_space_bytes]*2,requested_cpu_seconds=child_cpu_seconds,
                        verified_cpu_seconds=[child_cpu_seconds]*2,parent_death_signal=int(signal.SIGKILL)),'worker READY readback differs')
                    need(os.getsid(pid)==os.getpgid(pid)==pid and os.sched_getaffinity(pid)=={child_cpu}
                         and resource.prlimit(pid,resource.RLIMIT_AS)==(child_address_space_bytes,)*2
                         and resource.prlimit(pid,resource.RLIMIT_CPU)==(child_cpu_seconds,)*2
                         and resource.prlimit(pid,resource.RLIMIT_FSIZE)==(maximum,)*2
                         and resource.prlimit(pid,resource.RLIMIT_CORE)==(0,0),'independent parent resource readbacks differ')
                    ready=value;need(os.write(release,b'G')==1,'custody gate release failed');os.close(release);release=None
                elif value.get('kind')=='DONE':
                    need(ready is not None and done is None and set(value)=={'kind','pid','nonce','receipt'} and value['nonce']==scope['nonce'],'worker DONE binding differs');done=value
                else:need(False,'owned custody worker failed: '+str(value.get('reason','unexpected frame')))
        need(ready is not None and done is not None and status==0,'completion and reaped successful exit required')
        _guard(root,fd,identity,scope_ref,maximum,nodes,deadline)
        worker=_read(fd,'worker-receipt.json',done['receipt'],maximum,nodes,deadline)
        _records(scope,worker,binding,report,ready)
        completion=dict(schema_version='cpu-prefetch-stage18-custody-parent-completion/1',nonce=scope['nonce'],binding=binding,
            scope=scope_ref,
            custody_report_sha256=scope['custody_report_sha256'],worker_receipt=done['receipt'],ready=ready,
            observed_child_wait_status=status,observed_child_exit_code=0,owned_custody_worker_exit_observed=True,
            worker_receipt_hash_verified=True,parent_worker_exit_verified=False,**{k:False for k in FALSE_FLAGS})
        # Reacquire the original store after the child has exited, and keep its
        # committed object/receipt identities guarded through parent publication.
        with store.Store(store_root,scope_sha256=report['scope_sha256'],codec=codec,limits=store_limits) as opened:
            for ref in refs:opened._admitted_ref(ref)
            parent_ref=_publish(fd,'parent-completion.json',completion,maximum,nodes,metadata_quota_bytes,deadline,reserve_bytes)
            _guard(root,fd,identity,scope_ref,maximum,nodes,deadline);_read(fd,'worker-receipt.json',done['receipt'],maximum,nodes,deadline)
            for ref in refs:opened._admitted_ref(ref)
        result=dict(schema_version='cpu-prefetch-stage18-live-custody-handoff/1',scope=scope_ref,worker_receipt=done['receipt'],parent_completion=parent_ref,
            owned_worker_pid=pid,owned_custody_worker_exit_observed=True,measurement_estimability_gate=report['measurement_estimability_gate'],**{k:False for k in FALSE_FLAGS})
        _validate('live',result);return result
    except BaseException as error:
        unreaped=False
        if pid is not None and pid>0 and status is None:
            workers={pid:dict(status=None)}
            try:unreaped=bool(pool._terminate(workers))
            except BaseException:unreaped=True
        if isinstance(error,(KeyboardInterrupt,SystemExit)):raise
        raise Error(str(error),pid=pid,unreaped=unreaped) from error
    finally:
        for descriptor in (out,write,gate,release,fd):
            if descriptor is not None:
                try:os.close(descriptor)
                except OSError:pass


def _records(scope,worker,binding,report,ready):
    need(worker['schema_version']=='cpu-prefetch-stage18-custody-worker-completion/1' and worker['nonce']==scope['nonce']
         and worker['scope_sha256']==sha(archive.canonical(scope))
         and worker['binding']==binding and worker['ready']==ready and worker['custody_report']==report
         and worker['custody_report_sha256']==scope['custody_report_sha256']==sha(archive.canonical(report)), 'worker durable completion differs')
    need(worker['submitted_custody_metadata_durably_recorded'] is True and worker['worker_exit_verified'] is False,'worker cannot attest its own exit')
    need(all(worker[k] is False for k in FALSE_FLAGS),'worker grants no authority/physical/native exit claim')
    refs,_=_refs(report,binding);rows=worker['readbacks'];need(type(rows) is list and len(rows)==20,'twenty complete owned-worker readbacks required')
    for ref in refs:
        values=[r for r in rows if r['artifact_id']==ref['identity']['artifact_id']]
        need(len(values)==2 and {r['backend'] for r in values}=={'native','reference'}
             and all(r['size_bytes']==ref['identity']['size_bytes'] and r['sha256']==ref['identity']['sha256'] for r in values),'worker complete readback identities differ')


def inspect_handoff(root,*,parent_completion,binding,custody_report_sha256,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns):
    """Read-only recorded consistency; never enroll files as live exit authority."""
    fd=None
    try:
        root=_root(root,private=True);binding=_binding(freeze(binding,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns));archive.sha(custody_report_sha256)
        fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        parent=_read(fd,'parent-completion.json',parent_completion,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        need(parent['schema_version']=='cpu-prefetch-stage18-custody-parent-completion/1' and parent['binding']==binding
             and parent['custody_report_sha256']==custody_report_sha256 and parent['observed_child_wait_status']==parent['observed_child_exit_code']==0
             and parent['owned_custody_worker_exit_observed'] is True and parent['worker_receipt_hash_verified'] is True
             and parent['parent_worker_exit_verified'] is False and all(parent[k] is False for k in FALSE_FLAGS),'recorded parent completion differs')
        worker=_read(fd,'worker-receipt.json',parent['worker_receipt'],maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        scope=_read(fd,'scope.json',parent['scope'],maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        need(scope['schema_version']=='cpu-prefetch-stage18-custody-handoff-scope/1' and scope['binding']==binding
             and scope['nonce']==parent['nonce'] and scope['custody_report_sha256']==custody_report_sha256
             and all(scope[k] is False for k in FALSE_FLAGS),'recorded scope differs')
        identity=(os.fstat(fd).st_dev,os.fstat(fd).st_ino)
        need(scope['root_identity']==list(identity) and scope['handoff_root']==str(root),'recorded original handoff namespace differs')
        _records(scope,worker,binding,worker['custody_report'],parent['ready'])
        need(worker['ready']['pid']==worker['ready']['session']==worker['ready']['process_group'] and worker['ready']['parent_pid']>0,'recorded worker ownership differs')
        need(parent['ready']['parent_pid']==scope['parent_pid'] and parent['ready']['requested_cpu']==scope['requested_cpu']
             and parent['ready']['verified_cpus']==[scope['requested_cpu']]
             and parent['ready']['requested_address_space_bytes']==scope['requested_address_space_bytes']
             and parent['ready']['verified_address_space_bytes']==[scope['requested_address_space_bytes']]*2
             and parent['ready']['requested_cpu_seconds']==scope['requested_cpu_seconds']
             and parent['ready']['verified_cpu_seconds']==[scope['requested_cpu_seconds']]*2,'recorded resource bindings differ')
        _guard(root,fd,identity,parent['scope'],maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        _read(fd,'parent-completion.json',parent_completion,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        _read(fd,'worker-receipt.json',parent['worker_receipt'],maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        result=dict(schema_version='cpu-prefetch-stage18-recorded-custody-handoff/1',recorded_handoff_consistency_verified=True,
            live_worker_exit_observed=False,binding=binding,parent_completion=parent_completion,**{k:False for k in FALSE_FLAGS})
        _validate('inspection',result);return result
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
    finally:
        if fd is not None:os.close(fd)
