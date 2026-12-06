"""At most two isolated complete-capture SOFTWARE qualification workers.

No scientific measurements, admission, source creation, sharing or retry API.
The caller owns the sole-threaded parent, codecs and authenticated source inputs.
"""
import contextlib
import ctypes
import os
from pathlib import Path
import resource
import select
import signal
import threading
import time

import stage18_capture_cold_lifecycle_v1 as capture

archive=capture.archive
need=capture.need
FRAME=16384
CLEANUP_NS=5*10**9
EXTRA_BYTES=capture.MAX_MANIFEST+1024**2


class Failure(archive.Error):
    def __init__(self,message,*,workers,unreaped):
        super().__init__(message);self.workers=workers;self.unreaped=unreaped


def _send(fd,value):
    raw=archive.canonical(value);need(len(raw)<FRAME,'worker report bound')
    view=memoryview(raw+b'\n')
    while view:
        n=os.write(fd,view);need(n>0,'worker pipe made no progress');view=view[n:]


def _worker(out,gate,job,cpu,address_space,cpu_seconds,parent,deadline,parent_identity,signal_mask):
    try:
        os.setsid()
        signal.pthread_sigmask(signal.SIG_SETMASK,signal_mask)
        for number in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP,signal.SIGCHLD):signal.signal(number,signal.SIG_DFL)
        libc=ctypes.CDLL(None,use_errno=True)
        libc.prctl.argtypes=(ctypes.c_int,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong)
        libc.prctl.restype=ctypes.c_int
        death=ctypes.c_int()
        need(libc.prctl(1,signal.SIGKILL,0,0,0)==0
             and libc.prctl(2,ctypes.addressof(death),0,0,0)==0 and death.value==signal.SIGKILL
             and os.getppid()==parent,'worker parent-death signal/readback differs')
        for kind,values in ((resource.RLIMIT_AS,(address_space,address_space)),
                (resource.RLIMIT_CPU,(cpu_seconds,cpu_seconds)),(resource.RLIMIT_CORE,(0,0)),
                (resource.RLIMIT_FSIZE,(max(job['limits'].max_object_bytes,capture.MAX_MANIFEST),)*2)):
            resource.setrlimit(kind,values);need(resource.getrlimit(kind)==values,'worker limits readback differs')
        os.sched_setaffinity(0,{cpu});need(os.sched_getaffinity(0)=={cpu},'worker affinity readback differs')
        _send(out,dict(kind='READY',pid=os.getpid(),parent_pid=parent,session=os.getsid(0),
            process_group=os.getpgrp(),requested_cpu=cpu,verified_cpus=sorted(os.sched_getaffinity(0)),
            requested_address_space_bytes=address_space,verified_address_space_bytes=list(resource.getrlimit(resource.RLIMIT_AS)),
            requested_cpu_seconds=cpu_seconds,verified_cpu_seconds=list(resource.getrlimit(resource.RLIMIT_CPU)),parent_death_signal=death.value))
        need(os.read(gate,1)==b'G' and os.getppid()==parent,'parent did not release worker')
        os.close(gate);archive.before(deadline);start=time.monotonic_ns()
        st=Path(job['root']).parent.stat()
        need((st.st_dev,st.st_ino)==parent_identity,'worker pool directory replaced')
        result=capture.qualify(**job)
        archive.before(deadline)
        path=Path(job['root'])/'capture-bytes.json';raw=path.read_bytes()
        need(len(raw)<=capture.MAX_MANIFEST and raw==archive.canonical(result),'worker durable manifest differs')
        _send(out,dict(kind='DONE',pid=os.getpid(),root=str(job['root']),capture_id=job['capture_id'],
            elapsed_ns=time.monotonic_ns()-start,manifest=dict(size_bytes=len(raw),sha256=capture.sha(raw)),
            store_allocated_charge_bytes=result['store_allocated_charge_bytes'],
            store_entry_count=result['store_entry_count'],maximum_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        os.close(out);os._exit(0)
    except BaseException as error:
        with contextlib.suppress(BaseException):_send(out,dict(kind='FAILED',pid=os.getpid(),reason=type(error).__name__+': '+str(error)[:4096]))
        os._exit(1)


def _terminate(workers):
    for pid,w in workers.items():
        if w['status'] is None:
            with contextlib.suppress(ProcessLookupError):os.kill(pid,signal.SIGKILL)
    end=time.monotonic_ns()+CLEANUP_NS
    while any(w['status'] is None for w in workers.values()) and time.monotonic_ns()<end:
        for pid,w in workers.items():
            if w['status'] is None:
                got,status=os.waitpid(pid,os.WNOHANG)
                if got:w['status']=status
        if any(w['status'] is None for w in workers.values()):time.sleep(.01)
    return [pid for pid,w in workers.items() if w['status'] is None]


def qualify(jobs,*,cpus,child_address_space_bytes,child_cpu_seconds,parent_address_space_cap_bytes,
            aggregate_quota_bytes,reserve_bytes,deadline_ns):
    """One fixed batch; sum shard quotas before fork, gate both READY reports.

    Reservations are conservative preflight arithmetic, not filesystem/cgroup
    reservations. Per-store quota/free-space checks remain active. No production
    or scientific aggregate-resource admission is established by this test pool.
    """
    start=time.monotonic_ns();archive.before(deadline_ns)
    need(signal.getsignal(signal.SIGCHLD)==signal.SIG_DFL,'waitable default SIGCHLD disposition required')
    need(threading.current_thread() is threading.main_thread() and threading.active_count()==1
         and len(os.listdir('/proc/self/task'))==1,'sole-threaded main parent required before fork')
    need(type(jobs) in (tuple,list) and 1<=len(jobs)<=2 and type(cpus) in (tuple,list)
         and len(cpus)==len(jobs) and len(set(cpus))==len(cpus),'one or two isolated jobs/CPUs required')
    need(all(type(c) is int and c in os.sched_getaffinity(0) for c in cpus),'explicit available worker CPUs required')
    for n in (child_address_space_bytes,child_cpu_seconds,parent_address_space_cap_bytes,aggregate_quota_bytes,reserve_bytes):
        archive.uint(n,'pool resource input')
    need(128*1024**2<=child_address_space_bytes<=8*1024**3 and 1<=child_cpu_seconds<=3600,'bounded worker memory/CPU required')
    need(resource.getrlimit(resource.RLIMIT_AS)==(parent_address_space_cap_bytes,)*2
         and 128*1024**2<=parent_address_space_cap_bytes<=8*1024**3,'actual finite parent AS cap required')
    jobs=[dict(job) for job in jobs]
    roots=[Path(j['root']) for j in jobs]
    need(all(r.is_absolute() and not r.exists() and not r.is_symlink()
             and r.parent.resolve(strict=True)==r.parent
             and not any(x.is_symlink() for x in (r.parent,*r.parent.parents)) for r in roots)
         and len(set(roots))==len(roots) and len({r.parent for r in roots})==1,'distinct new proof roots in one protected parent required')
    parent_stat=roots[0].parent.stat()
    need(parent_stat.st_uid==os.geteuid() and not parent_stat.st_mode&0o077,'private owned pool parent required')
    for job in jobs:
        need(type(job['limits']) is capture.custody.Limits and job['limits'].deadline_ns<=deadline_ns
             and job['limits'].reserve_bytes>=reserve_bytes,'worker deadline/reserve differs')
        job['limits'].check()
    reserved=sum(j['limits'].quota_bytes+EXTRA_BYTES for j in jobs)
    need(reserved<=aggregate_quota_bytes,'aggregate shard quota and manifest bound exceeded')
    fs=os.statvfs(roots[0].parent)
    need(fs.f_bavail*fs.f_frsize>=reserved+reserve_bytes,'aggregate disk preflight failed')
    need(fs.f_favail>=sum(j['limits'].max_files+16 for j in jobs),'aggregate inode preflight failed')
    parent_identity=(parent_stat.st_dev,parent_stat.st_ino)
    def guard_parent():
        st=roots[0].parent.stat(follow_symlinks=False)
        need(roots[0].parent.resolve(strict=True)==roots[0].parent and (st.st_dev,st.st_ino)==parent_identity
             and st.st_uid==os.geteuid() and not st.st_mode&0o077,'pool directory replaced/permissions changed')
    workers={};parent=os.getpid();released=False
    try:
        for job,cpu in zip(jobs,cpus,strict=True):
            out,write=os.pipe2(os.O_CLOEXEC)
            try:gate,release=os.pipe2(os.O_CLOEXEC)
            except BaseException:
                os.close(out);os.close(write);raise
            mask=signal.pthread_sigmask(signal.SIG_BLOCK,{signal.SIGINT,signal.SIGTERM,signal.SIGHUP,signal.SIGALRM,signal.SIGCHLD})
            pid=None
            try:
                try:pid=os.fork()
                except BaseException:
                    for fd in (out,write,gate,release):os.close(fd)
                    raise
                if pid==0:
                    os.close(out);os.close(release)
                    for w in workers.values():
                        for key in ('out','release','extra_write','extra_gate'):
                            if w[key] is not None:os.close(w[key])
                    _worker(write,gate,job,cpu,child_address_space_bytes,child_cpu_seconds,parent,deadline_ns,parent_identity,mask)
                    os._exit(1)
                # Register ownership before any fallible descriptor operation.
                # Signals remain blocked until registration and setup complete.
                workers[pid]=dict(out=out,release=release,extra_write=write,extra_gate=gate,
                    buffer=b'',eof=False,status=None,ready=None,done=None,job=job,cpu=cpu)
                os.close(write);workers[pid]['extra_write']=None
                os.close(gate);workers[pid]['extra_gate']=None
                os.set_blocking(out,False)
            finally:
                if pid!=0:signal.pthread_sigmask(signal.SIG_SETMASK,mask)
        while True:
            archive.before(deadline_ns);guard_parent()
            for pid,w in workers.items():
                if w['status'] is None:
                    got,status=os.waitpid(pid,os.WNOHANG)
                    if got:
                        w['status']=status
            pending=[w for w in workers.values() if not (w['status']==0 and w['done'] is not None)]
            for w in pending:w['job']['limits'].check()
            active=[w['out'] for w in workers.values() if not w['eof']]
            readable=select.select(active,[],[],min(.05,max(0,(min([deadline_ns,*(w['job']['limits'].deadline_ns for w in pending)])-time.monotonic_ns())/10**9)))[0] if active else []
            if not active:time.sleep(.005)
            for pid,w in workers.items():
                if w['out'] not in readable:continue
                block=os.read(w['out'],FRAME+1)
                if not block:
                    w['eof']=True;need(not w['buffer'] and w['done'] is not None,'worker incomplete/truncated report');continue
                w['buffer']+=block;need(len(w['buffer'])<=2*FRAME,'bounded worker transport exceeded')
                while b'\n' in w['buffer']:
                    raw,w['buffer']=w['buffer'].split(b'\n',1)
                    need(0<len(raw)<FRAME,'worker frame bound')
                    value=archive.parse(raw);need(archive.canonical(value)==raw and value.get('pid')==pid,'worker report binding differs')
                    if value.get('kind')=='READY':
                        need(w['ready'] is None and not released and value['parent_pid']==parent
                             and value['session']==value['process_group']==pid and value['requested_cpu']==w['cpu']
                             and value['verified_cpus']==[w['cpu']] and value['parent_death_signal']==signal.SIGKILL
                             and value['requested_address_space_bytes']==child_address_space_bytes
                             and value['verified_address_space_bytes']==[child_address_space_bytes]*2
                             and value['requested_cpu_seconds']==child_cpu_seconds
                             and value['verified_cpu_seconds']==[child_cpu_seconds]*2,'worker READY contract differs')
                        w['ready']=value
                    elif value.get('kind')=='DONE':
                        need(released and w['ready'] is not None and w['done'] is None
                             and value['root']==str(w['job']['root']) and value['capture_id']==w['job']['capture_id'],'worker DONE contract differs')
                        w['done']=value
                    else:need(False,'qualification worker failed: '+str(value.get('reason','unexpected report')))
            for w in workers.values():
                if w['status'] is not None:
                    need(os.WIFEXITED(w['status']) and os.WEXITSTATUS(w['status'])==0,'qualification worker exited unsuccessfully')
            if not released and all(w['ready'] is not None for w in workers.values()):
                for w in workers.values():
                    need(os.write(w['release'],b'G')==1,'worker gate release failed');os.close(w['release']);w['release']=None
                released=True
            if all(w['eof'] and w['status'] is not None for w in workers.values()):break
        guard_parent();reports=[]
        for w in workers.values():
            done=w['done'];path=Path(done['root'])/'capture-bytes.json'
            st=path.stat(follow_symlinks=False)
            need(path.resolve(strict=True)==path and st.st_uid==os.geteuid() and st.st_nlink==1
                 and st.st_mode&0o777==0o400 and st.st_size==done['manifest']['size_bytes']<=capture.MAX_MANIFEST,'actual complete manifest file differs')
            raw=path.read_bytes();need(capture.sha(raw)==done['manifest']['sha256'],'actual complete manifest hash differs')
            result=archive.prior.parse_json(raw)
            need(archive.canonical(result)==raw and result['schema_version']==capture.SCHEMA and result['status']=='VERIFIED_BYTES' and result['owned_worker_completion_and_successful_exit_required'] is True
                 and result['capture_id']==done['capture_id'] and result['store_allocated_charge_bytes']==done['store_allocated_charge_bytes']
                 and result['store_entry_count']==done['store_entry_count']
                 and all(result[k] is False for k in ('execution_authority','release_authority','phase18_authority','scientific_validation_performed','d402_diagnostics_performed')),'actual complete manifest contract differs')
            reports.append(dict(ready=w['ready'],completion=done,exit_code=0))
        return dict(schema_version='cpu-prefetch-stage18-cold-qualification-pool/1',status='PASSED',elapsed_ns=time.monotonic_ns()-start,
            workers=reports,aggregate_quota_preflight_bytes=reserved,aggregate_quota_limit_bytes=aggregate_quota_bytes,
            requested_parent_address_space_bytes=parent_address_space_cap_bytes,
            verified_parent_address_space_bytes=list(resource.getrlimit(resource.RLIMIT_AS)),
            sum_parent_and_worker_address_space_caps_bytes=parent_address_space_cap_bytes+len(jobs)*child_address_space_bytes,
            filesystem_reservation_performed=False,cgroup_memory_reservation_performed=False,
            production_pool_admitted=False,scientific_validation_performed=False,new_research_measurements=0,
            execution_authority=False,release_authority=False,phase18_authority=False)
    except BaseException as error:
        unreaped=_terminate(workers)
        raise Failure(type(error).__name__+': '+str(error),workers=[dict(pid=pid,ready=w['ready'],done=w['done'],wait_status=w['status']) for pid,w in workers.items()],unreaped=unreaped) from error
    finally:
        for w in workers.values():
            for key in ('out','release','extra_write','extra_gate'):
                if w[key] is not None:os.close(w[key])
