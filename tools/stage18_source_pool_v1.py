"""Fixed bounded schedule-author / accepted-verifier processes, never admission.

One held-leader broker owns at most16 fixed workers. Parent readbacks precede
one-shot release; all children retire before any result is returned. The caller
still supplies authenticated namespace, scope, complete bank and resource plan.
"""
from dataclasses import asdict,dataclass
import contextlib
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import resource
import select
import selectors
import signal
import stat
import subprocess
import sys
import threading
import time

import stage17_process_group_supervisor_v3 as supervisor
import stage18_schedule_stream_v1 as stream

MAX_REQUEST=16*1024**2
MAX_REPORT=4*1024**2
MAX_ERROR=65536
SEALS=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL


class Error(ValueError):
    def __init__(self,message,*,audit=None):super().__init__('source pool: '+message);self.audit=audit


def need(value,message):
    if not value:raise Error(message)


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def parse(raw):
    def pairs(rows):
        value={}
        for k,v in rows:need(k not in value,'duplicate control key');value[k]=v
        return value
    value=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(Error('nonfinite JSON')))
    need(canonical(value)==raw,'canonical fixed control required');return value


def before(deadline):need(time.monotonic_ns()<deadline,'original phase deadline expired')


def write_all(fd,data):
    view=memoryview(data)
    while view:
        n=os.write(fd,view);need(n>0,'short source-pool write');view=view[n:]


def close_owned(fd,primary=None):
    try:os.close(fd)
    except BaseException as cleanup:
        if primary is None:raise
        primary.add_note('owned source descriptor close also failed: '+str(cleanup))


def send(fd,value):
    raw=canonical(value);need(0<len(raw)<MAX_REPORT,'bounded pool frame required');write_all(fd,raw+b'\n')


def _death(parent):
    libc=ctypes.CDLL(None,use_errno=True);libc.prctl.argtypes=(ctypes.c_int,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong);libc.prctl.restype=ctypes.c_int
    value=ctypes.c_int()
    need(libc.prctl(1,signal.SIGKILL,0,0,0)==0 and libc.prctl(2,ctypes.addressof(value),0,0,0)==0
         and value.value==signal.SIGKILL and os.getppid()==parent,'actual parent-death readback differs')


@dataclass(frozen=True)
class Limits:
    worker_address_space_bytes:int
    worker_cpu_seconds:int
    descriptor_limit:int
    broker_address_space_bytes:int
    cleanup_reserve_ns:int
    deadline_ns:int

    def check(self):
        need(all(type(v) is int and v>0 for v in asdict(self).values()),'positive exact process limits required')
        need(256*1024**2<=self.worker_address_space_bytes<=2*1024**3
             and self.worker_address_space_bytes<=self.broker_address_space_bytes<=2*1024**3,'bounded source-process AS required')
        need(1<=self.worker_cpu_seconds<=604800 and 32<=self.descriptor_limit<=1024
             and 10**9<=self.cleanup_reserve_ns<=120*10**9,'bounded CPU/descriptor/cleanup limits required')
        need(time.monotonic_ns()+self.cleanup_reserve_ns<self.deadline_ns,'phase lacks original cleanup reserve')


def _spec(value):
    need(type(value) is dict and set(value)==set(stream.generator.ScheduleSpec.__dataclass_fields__)-{'master_seed'}|{'master_seed_hex'},'exact fixed schedule specification required')
    d=dict(value);seed=d.pop('master_seed_hex');need(type(seed) is str and len(seed)==64,'256-bit source seed required')
    d['master_seed']=bytes.fromhex(seed);result=stream.generator.ScheduleSpec(**d);stream.generator.validate_spec(result);return result


def _prepare(operation,jobs,directory):
    need(operation in ('AUTHOR_SCHEDULES','VERIFY_SCHEDULES'),'fixed schedule operation required')
    need(type(jobs) is list and 1<=len(jobs)<=288,'bounded nonempty source job census required')
    result=parse(canonical(jobs));ordinals=[]
    for job in result:
        need(type(job) is dict,'source job object required')
        if operation=='AUTHOR_SCHEDULES':
            need(set(job)=={'source_ordinal','spec','maximum_count'},'exact author job required');_spec(job['spec'])
            count=job['maximum_count'];need(type(count) is int and 0<=count<=stream.generator.UINT64_MAX//8,'fixed author count ceiling required')
        else:
            need(set(job)=={'source_ordinal','expected','record'},'exact accepted-verifier job required')
            expected=job['expected'];record=job['record']
            need(type(expected) is dict and set(expected)==set('schedule_id schedule_kind namespace_id parent_namespace_id seed_id origin_ticks horizon_ticks offered_count master_seed_hex nominal_offered_rate source_artifact'.split()),'exact accepted source expectations required')
            need(type(record) is dict and set(record)=={'source_ordinal','offered_count','binary','envelope','derivation'},'exact original source record required')
            need(type(record['offered_count']) is int and record['offered_count']>=0
                 and record['source_ordinal']==job['source_ordinal'] and record['offered_count']==expected['offered_count'],'fixed verification count/ordinal differs')
            for name in ('binary','envelope','derivation'):
                need(type(record[name]) is dict and set(record[name])=={'artifact_id','path','size_bytes','sha256'},'exact original source file binding required')
        n=job['source_ordinal'];need(type(n) is int and 0<=n<288,'source ordinal out of range');ordinals.append(n)
    need(len(set(ordinals))==len(ordinals),'duplicate source job ordinal')
    if operation=='AUTHOR_SCHEDULES':
        p=Path(directory);s=p.stat(follow_symlinks=False)
        need(p.is_absolute() and p.resolve(strict=True)==p and not any(x.is_symlink() for x in (p,*p.parents))
             and stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o077
             and not list(p.iterdir()),'new empty private owned author directory required')
        return result,[s.st_dev,s.st_ino]
    need(directory is None,'verification cannot declare an output directory');return result,None


def _directory(root,identity):
    p=Path(root);s=p.stat(follow_symlinks=False)
    need(p.resolve(strict=True)==p and stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid()
         and not s.st_mode&0o077 and [s.st_dev,s.st_ino]==identity,'author directory changed')
    return p


def _author(job,request):
    root=_directory(request['directory'],request['directory_identity']);n=job['source_ordinal'];spec=_spec(job['spec'])
    path=root/f'source-{n:03d}.u64be'
    fd=os.open(path,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
    try:file=os.fdopen(fd,'w+b')
    except BaseException as error:close_owned(fd,error);raise
    primary=None
    try:
        generated=stream.generate(spec,file,maximum_count=job['maximum_count'],deadline_ns=request['work_deadline_ns'])
        os.fchmod(file.fileno(),0o400);os.fsync(file.fileno())
    except BaseException as error:primary=error;raise
    finally:
        try:file.close()
        except BaseException as cleanup:
            if primary is None:raise
            primary.add_note('source candidate close also failed: '+str(cleanup))
    record=dict(source_ordinal=n,offered_count=generated.offered_count,binary=dict(artifact_id=spec.artifact_id,path=str(path),size_bytes=generated.artifact_size_bytes,sha256=generated.artifact_sha256))
    for name,suffix,artifact,data in [('envelope','schedule.json',spec.schedule_id+':envelope',generated.envelope_bytes),('derivation','derivation.json',spec.derivation_record_id,generated.derivation_record_bytes)]:
        target=root/f'source-{n:03d}-{suffix}';handle=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
        primary=None
        try:write_all(handle,data);os.fchmod(handle,0o400);os.fsync(handle)
        except BaseException as error:primary=error;raise
        finally:close_owned(handle,primary)
        record[name]=dict(artifact_id=artifact,path=str(target),size_bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    parent=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
    primary=None
    try:os.fsync(parent)
    except BaseException as error:primary=error;raise
    finally:close_owned(parent,primary)
    _directory(request['directory'],request['directory_identity']);return record


def _verify(job,request):
    import stage18_pilot_sources_v1 as provenance
    files=provenance._Files(request['work_deadline_ns'])
    report=provenance.original._verify_one(job['expected'],job['record'],files)
    files.finish();return dict(source_ordinal=job['source_ordinal'],report=report)


def _worker(out,gate,result,jobs,cpu,request,parent):
    try:
        signal.pthread_sigmask(signal.SIG_SETMASK,set())
        for number in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP,signal.SIGCHLD):signal.signal(number,signal.SIG_DFL)
        _death(parent)
        for name in os.listdir('/proc/self/fd'):
            fd=int(name)
            if fd>2 and fd not in (out,gate,result):
                with contextlib.suppress(OSError):os.close(fd)
        limits=request['limits'];maximum=max([MAX_REPORT,*[8*j.get('maximum_count',0) for j in jobs]])
        for kind,value in ((resource.RLIMIT_AS,limits['worker_address_space_bytes']),(resource.RLIMIT_CPU,limits['worker_cpu_seconds']),
                           (resource.RLIMIT_NOFILE,limits['descriptor_limit']),(resource.RLIMIT_FSIZE,maximum),(resource.RLIMIT_CORE,0)):
            resource.setrlimit(kind,(value,value));need(resource.getrlimit(kind)==(value,value),'worker rlimit readback differs')
        os.sched_setaffinity(0,{cpu});need(os.sched_getaffinity(0)=={cpu},'worker CPU readback differs')
        send(out,dict(kind='READY',pid=os.getpid(),parent_pid=parent,cpu=cpu,cpus=sorted(os.sched_getaffinity(0)),limits={str(kind):list(resource.getrlimit(kind)) for kind in (resource.RLIMIT_AS,resource.RLIMIT_CPU,resource.RLIMIT_NOFILE)},pdeath=signal.SIGKILL))
        before(request['work_deadline_ns']);need(os.read(gate,1)==b'G','missing broker source grant');os.close(gate)
        rows=[]
        for job in jobs:
            before(request['work_deadline_ns']);rows.append((_author if request['operation']=='AUTHOR_SCHEDULES' else _verify)(job,request))
        raw=canonical(rows);need(len(raw)<MAX_REPORT,'source worker result bound');write_all(result,raw);os.close(result)
        send(out,dict(kind='DONE',pid=os.getpid(),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),jobs=len(rows)))
        os.close(out);os._exit(0)
    except BaseException as error:
        with contextlib.suppress(BaseException):send(out,dict(kind='FAILED',pid=os.getpid(),reason=type(error).__name__+': '+str(error)[:4096]))
        os._exit(1)


def _read_frame(fd,deadline,maximum=MAX_REPORT):
    data=bytearray()
    while True:
        before(deadline);ready=select.select([fd],[],[],min(.1,max(0,(deadline-time.monotonic_ns())/10**9)))[0]
        if not ready:continue
        block=os.read(fd,min(65536,maximum+1-len(data)));need(bool(block),'truncated source worker frame')
        data.extend(block);need(len(data)<=maximum,'worker frame bound')
        if b'\n' in data:
            need(data.endswith(b'\n') and data.count(b'\n')==1,'one fixed worker frame required');return parse(bytes(data[:-1]))


def _broker(request):
    parent=os.getpid();workers={};results=[];ready_rows=[];failure=None
    # Greedy fixed assignment balances the known source extents, without changing
    # source identities, draws, chronological run order or any scientific data.
    shards=[[] for _ in request['cpus']];loads=[0]*len(shards)
    def cost(job):return job.get('maximum_count',job.get('record',{}).get('offered_count',0))
    for job in sorted(request['jobs'],key=lambda j:(-cost(j),j['source_ordinal'])):
        i=min(range(len(shards)),key=lambda i:(loads[i],i));shards[i].append(job);loads[i]+=max(1,cost(job))
    try:
        for jobs,cpu in zip(shards,request['cpus'],strict=True):
            out,write=os.pipe2(os.O_CLOEXEC);gate,release=os.pipe2(os.O_CLOEXEC)
            result=os.memfd_create('stage18-source-result',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
            pid=os.fork()
            if pid==0:os.close(out);os.close(release);_worker(write,gate,result,jobs,cpu,request,parent);os._exit(1)
            workers[pid]=dict(pid=pid,out=out,release=release,result=result,status=None,jobs=jobs,cpu=cpu)
            os.close(write);os.close(gate)
        for pid,w in workers.items():
            ready=_read_frame(w['out'],request['work_deadline_ns'],8192)
            need(ready.get('kind')=='READY' and ready['pid']==pid and ready['parent_pid']==parent
                 and ready['cpu']==w['cpu'] and ready['cpus']==[w['cpu']] and ready['pdeath']==signal.SIGKILL,'source worker readiness differs')
            for kind,key in ((resource.RLIMIT_AS,'worker_address_space_bytes'),(resource.RLIMIT_CPU,'worker_cpu_seconds'),(resource.RLIMIT_NOFILE,'descriptor_limit')):
                need(resource.prlimit(pid,kind)==(request['limits'][key],)*2 and ready['limits'][str(kind)]==[request['limits'][key]]*2,'actual child resource readback differs')
            need(os.sched_getaffinity(pid)=={w['cpu']},'actual child affinity differs');ready_rows.append(ready)
        send(1,dict(kind='READY',pid=parent,parent_pid=os.getppid(),process_group=os.getpgrp(),cpus=sorted(os.sched_getaffinity(0)),workers=ready_rows,request_sha256=request['_wire_sha256']))
        need(_read_grant(request['work_deadline_ns']),'parent did not grant actual source workers')
        for w in workers.values():write_all(w['release'],b'G');os.close(w['release']);w['release']=None
        pending=set(workers);buffers={pid:bytearray() for pid in workers}
        while pending:
            before(request['work_deadline_ns'])
            readable=select.select([workers[pid]['out'] for pid in pending],[],[],.05)[0]
            for pid in tuple(pending):
                w=workers[pid]
                if w['out'] not in readable:continue
                block=os.read(w['out'],8192);need(bool(block),'source worker exited without completion')
                buffers[pid].extend(block);need(len(buffers[pid])<=8192,'source worker completion bound')
                if b'\n' not in buffers[pid]:continue
                data=bytes(buffers[pid]);need(data.endswith(b'\n') and data.count(b'\n')==1,'one worker completion frame required')
                done=parse(data[:-1]);need(done.get('kind')=='DONE' and done['pid']==pid,
                    'source worker failed: '+str(done.get('reason','incomplete DONE')))
                w['done']=done;pending.remove(pid)
        for pid,w in workers.items():
            done=w['done']
            while True:
                before(request['work_deadline_ns']);got,status=os.waitpid(pid,os.WNOHANG)
                if got:w['status']=status;break
                select.select([],[],[],.01)
            need(os.WIFEXITED(status) and os.WEXITSTATUS(status)==0,'source worker unsuccessful exit')
            fd=w['result'];size=os.fstat(fd).st_size
            need(size==done['size_bytes'] and 0<size<MAX_REPORT,'actual source result extent differs')
            fcntl.fcntl(fd,fcntl.F_ADD_SEALS,SEALS);raw=os.pread(fd,size+1,0)
            need(len(raw)==size and hashlib.sha256(raw).hexdigest()==done['sha256'],'source result bytes differ')
            rows=parse(raw);need(len(rows)==done['jobs']==len(w['jobs']) and {r['source_ordinal'] for r in rows}=={j['source_ordinal'] for j in w['jobs']},'source result job census differs')
            results.extend(rows)
        need(not Path(f'/proc/{parent}/task/{parent}/children').read_text().strip(),'source broker still owns a child')
        return dict(kind='DONE',pid=parent,operation=request['operation'],results=sorted(results,key=lambda r:r['source_ordinal']),workers=ready_rows,
                    actual_workers_reaped=True,scientific_execution_authority=False,request_sha256=request['_wire_sha256'])
    except BaseException as error:failure=error;raise
    finally:
        for w in workers.values():
            if w['status'] is None:
                with contextlib.suppress(ProcessLookupError):os.kill(w['pid'],signal.SIGKILL)
        for w in workers.values():
            if w['status'] is None:
                try:_,w['status']=os.waitpid(w['pid'],0)
                except BaseException as cleanup:
                    if failure is not None:failure.add_note('worker reap also failed: '+str(cleanup))
                    else:raise
            for key in ('out','release','result'):
                if w[key] is not None:
                    close_owned(w[key],failure)


def _read_grant(deadline):
    before(deadline)
    while not select.select([0],[],[],min(.1,max(0,(deadline-time.monotonic_ns())/10**9)))[0]:before(deadline)
    return os.read(0,1)==b'G'


def execute(operation,jobs,*,cpus,limits,directory=None):
    """Fixed computation only; no full-bank/freshness/experiment admission."""
    need(type(limits) is Limits,'exact pool limits required');limits.check()
    need(threading.current_thread() is threading.main_thread() and threading.active_count()==1 and len(os.listdir('/proc/self/task'))==1,'sole-threaded source parent required')
    need(type(cpus) is tuple and 1<=len(cpus)<=min(16,len(jobs)) and len(set(cpus))==len(cpus)
         and all(type(c) is int and c in os.sched_getaffinity(0) for c in cpus),'one to16 explicit available distinct source CPUs required')
    prepared,identity=_prepare(operation,jobs,directory)
    request=dict(operation=operation,jobs=prepared,cpus=list(cpus),limits=asdict(limits),directory=None if directory is None else str(directory),directory_identity=identity,
                 work_deadline_ns=limits.deadline_ns-limits.cleanup_reserve_ns,parent_pid=os.getpid())
    raw=canonical(request);need(len(raw)<=MAX_REQUEST,'source request bound')
    fd=os.memfd_create('stage18-source-request',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
    lease=supervisor.SupervisorLease();process=None;result=None;cleanup=None;primary=None
    try:
        write_all(fd,raw);fcntl.fcntl(fd,fcntl.F_ADD_SEALS,SEALS);lease.enter()
        parent=os.getpid()
        def child_setup():
            _death(parent)
            resource.setrlimit(resource.RLIMIT_AS,(limits.broker_address_space_bytes,)*2)
            resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.sched_setaffinity(0,set(cpus))
        process=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'--fixed-source-broker',str(fd)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            pass_fds=(fd,),close_fds=True,start_new_session=True,preexec_fn=child_setup)
        with selectors.DefaultSelector() as selector:
            buffers={'stdout':bytearray(),'stderr':bytearray()};selector.register(process.stdout,selectors.EVENT_READ,'stdout');selector.register(process.stderr,selectors.EVENT_READ,'stderr');ready_seen=False
            while True:
                before(request['work_deadline_ns'])
                for key,_ in selector.select(.05):
                    name=key.data;data=os.read(key.fileobj.fileno(),65536)
                    if not data:selector.unregister(key.fileobj);continue
                    buffers[name].extend(data);need(len(buffers[name])<=(2*MAX_REPORT if name=='stdout' else MAX_ERROR),'bounded source broker output required')
                    if name=='stdout':
                        while b'\n' in buffers[name]:
                            line,rest=buffers[name].split(b'\n',1);buffers[name]=bytearray(rest)
                            need(0<len(line)<MAX_REPORT,'bounded individual broker frame required');message=parse(bytes(line))
                            if message.get('kind')=='READY':
                                need(not ready_seen and message['pid']==process.pid and message['parent_pid']==parent and message['process_group']==process.pid
                                     and message['cpus']==sorted(cpus) and len(message['workers'])==len(cpus) and message['request_sha256']==hashlib.sha256(raw).hexdigest(),'exact actual broker readiness required')
                                need(os.sched_getaffinity(process.pid)==set(cpus) and resource.prlimit(process.pid,resource.RLIMIT_AS)==(limits.broker_address_space_bytes,)*2,'actual broker resources differ')
                                actual_children=set(map(int,Path(f'/proc/{process.pid}/task/{process.pid}/children').read_text().split()))
                                need(actual_children=={w['pid'] for w in message['workers']},'actual source worker census differs')
                                for w,cpu in zip(message['workers'],cpus,strict=True):
                                    need(w['cpu']==cpu and w['cpus']==[cpu] and os.sched_getaffinity(w['pid'])=={cpu},'parent-observed worker affinity differs')
                                    for kind,field in ((resource.RLIMIT_AS,'worker_address_space_bytes'),(resource.RLIMIT_CPU,'worker_cpu_seconds'),(resource.RLIMIT_NOFILE,'descriptor_limit')):
                                        need(resource.prlimit(w['pid'],kind)==(getattr(limits,field),)*2,'parent-observed worker limits differ')
                                before(request['work_deadline_ns']);process.stdin.write(b'G');process.stdin.flush();process.stdin.close();ready_seen=True
                            elif message.get('kind')=='DONE':
                                need(ready_seen and result is None and message['pid']==process.pid and message['operation']==operation
                                     and message['actual_workers_reaped'] is True and message['request_sha256']==hashlib.sha256(raw).hexdigest()
                                     and len(message['results'])==len(prepared) and {r['source_ordinal'] for r in message['results']}=={j['source_ordinal'] for j in prepared},'actual complete source result required');result=message
                            else:raise Error('broker failed: '+str(message.get('reason','unexpected frame')))
                status=os.waitid(os.P_PID,process.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT)
                if status is not None and not selector.get_map():break
            need(result is not None and not buffers['stdout'],'broker exited without complete source result')
    except BaseException as error:primary=error
    finally:
        if process is not None:
            try:
                cleanup=supervisor.cleanup_process_group(process,force_stop=primary is not None,
                    leader_wait_deadline_ns=limits.deadline_ns,global_deadline_ns=limits.deadline_ns,identity_model=lease.identity_model)
                process.returncode=cleanup.returncode
            except BaseException as error:
                if primary is None:primary=error
                else:primary.add_note('external source cleanup also failed: '+str(error))
            for file in (process.stdin,process.stdout,process.stderr):
                if file is not None:
                    with contextlib.suppress(OSError):file.close()
        try:lease.close(suppress=primary is not None)
        except BaseException as error:
            if primary is None:primary=error
            else:primary.add_note('source supervisor lease close also failed: '+str(error))
        close_owned(fd,primary)
    audit=None if cleanup is None else asdict(cleanup)
    if primary is not None:raise Error(str(primary),audit=audit) from primary
    need(cleanup is not None and cleanup.returncode==0 and cleanup.leader_reaped and cleanup.process_group_gone
         and not cleanup.descendants_detected_after_leader_exit and not cleanup.cleanup_deadline_overrun,'source broker cleanup failed')
    result['observed_cleanup']=audit;return result


def _main():
    need(len(sys.argv)==3 and sys.argv[1]=='--fixed-source-broker','fixed source broker dispatch required')
    fd=int(sys.argv[2]);need(fd>2 and fcntl.fcntl(fd,fcntl.F_GET_SEALS)&SEALS==SEALS,'sealed source request required')
    size=os.fstat(fd).st_size;need(0<size<=MAX_REQUEST,'source request extent');raw=os.pread(fd,size+1,0);os.close(fd);request=parse(raw);request['_wire_sha256']=hashlib.sha256(raw).hexdigest()
    need(request['parent_pid']==os.getppid(),'source broker parent differs');_death(request['parent_pid'])
    need(set(request)=={'operation','jobs','cpus','limits','directory','directory_identity','work_deadline_ns','parent_pid','_wire_sha256'},'exact broker request required')
    limits=Limits(**request['limits']);limits.check()
    need(type(request['work_deadline_ns']) is int and request['work_deadline_ns']==limits.deadline_ns-limits.cleanup_reserve_ns,'fixed work/cleanup partition differs')
    need(type(request['cpus']) is list and 1<=len(request['cpus'])<=min(16,len(request['jobs']))
         and len(set(request['cpus']))==len(request['cpus']) and all(type(cpu) is int for cpu in request['cpus']),'exact worker CPU census required')
    _,identity=_prepare(request['operation'],request['jobs'],request['directory'])
    need(identity==request['directory_identity'],'original author root identity differs');before(request['work_deadline_ns'])
    need(os.sched_getaffinity(0)==set(request['cpus']) and resource.getrlimit(resource.RLIMIT_AS)==(limits.broker_address_space_bytes,)*2,'actual fixed broker limits differ')
    send(1,_broker(request))


if __name__=='__main__':
    try:_main()
    except BaseException as error:
        with contextlib.suppress(BaseException):send(1,dict(kind='FAILED',pid=os.getpid(),reason=type(error).__name__+': '+str(error)[:4096]))
        sys.exit(1)
