"""One owned native-child lifetime, acquired before fork; no start/admission API.

This owner keeps the leader unreaped through descendant cleanup. A future admitted
controller may pump its bounded console while serving IPC; it must retain this
same owner until cleanup completes. Unknown ownership never becomes a kill fallback.
"""
from dataclasses import asdict
import os
import json
from pathlib import Path
import selectors
import signal
import subprocess
import threading
import time

import stage17_process_group_supervisor_v3 as processes

CONSOLE_BYTES=65536
WAIT_NS=20*10**9
CLEANUP_NS=10*10**9


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 native supervision: '+message)


class _ProcessView:
    """The caller may inspect exit without reaping the reserved leader PID."""
    def __init__(self,lifetime):self._owner=lifetime
    @property
    def pid(self):return self._owner._process.pid
    @property
    def returncode(self):return self._owner._process.returncode
    def poll(self):
        owner=self._owner
        if owner._closed:return self.returncode
        value=owner._peek()
        if value is None:return None
        return value.si_status if value.si_code==os.CLD_EXITED else -value.si_status


def _cleanup(process,model,*,leader,force_stop,deadline_ns):
    """Bounded ownership checks; uncertainty quarantines without fallback signals."""
    model.verify_stable();need(leader is not None,'original spawned leader identity unavailable; quarantine')
    _peek(process.pid) # Establish wait ownership BEFORE any potential signal.
    need(leader.local_pgid==process.pid,'original session leader required')
    start=time.monotonic_ns();term=force_stop;kill=False;timed=False;descendants=False;maximum=0
    next_signal=start+processes.predecessor.TERM_GRACE_NS
    def same(identity):
        actual=model.identity_for_local_pid(identity.local_pid)
        need((actual.local_pid,actual.visible_pid,actual.namespace_inode,actual.nspid,actual.start_time_ticks)
             ==(identity.local_pid,identity.visible_pid,identity.namespace_inode,identity.nspid,identity.start_time_ticks),
             'owned process identity changed; quarantine')
        return actual
    def group(number):
        _peek(process.pid)
        need(same(leader).local_pgid==process.pid,'original leader process group changed; quarantine')
        _peek(process.pid)
        try:os.killpg(process.pid,number)
        except ProcessLookupError:pass
    if force_stop:group(signal.SIGTERM)
    while True:
        exited=_peek(process.pid)
        if exited is not None:break
        now=time.monotonic_ns();need(now<deadline_ns,'native cleanup deadline expired; ownership retained')
        if now>=next_signal:
            timed=True
            if not term:group(signal.SIGTERM);term=True
            else:group(signal.SIGKILL);kill=True
            next_signal=now+processes.predecessor.TERM_GRACE_NS
        time.sleep(.01)
    term_until=time.monotonic_ns()+processes.predecessor.TERM_GRACE_NS
    while True:
        model.verify_stable();members=model.process_group_members(process.pid);members.pop(process.pid,None)
        direct=model.direct_children();direct.pop(process.pid,None);owned={**members,**direct}
        if not owned:break
        descendants=True;maximum=max(maximum,len(owned));now=time.monotonic_ns()
        need(now<deadline_ns,'native descendant cleanup deadline expired; ownership retained')
        number=signal.SIGTERM if now<term_until and not kill else signal.SIGKILL
        group(number);term=True;kill=kill or number==signal.SIGKILL
        for pid,identity in direct.items():
            same(identity)
            if pid not in members:
                try:os.kill(pid,number)
                except ProcessLookupError:continue
            try:os.waitpid(pid,os.WNOHANG)
            except ChildProcessError:raise Error('owned descendant wait ownership lost; quarantine')
        time.sleep(.01)
    # No signal may follow this final wait: the leader reserves PID and PGID until here.
    need(_peek(process.pid) is not None,'native leader exit proof changed')
    try:waited,status=os.waitpid(process.pid,os.WNOHANG)
    except (OSError,ChildProcessError) as error:raise Error('native leader wait ownership lost; quarantine') from error
    need(waited==process.pid,'native leader was not reaped; quarantine')
    process.returncode=os.waitstatus_to_exitcode(status)
    need(not model.direct_children(),'owned descendant appeared after cleanup; quarantine');model.verify_stable()
    return processes.CleanupResult(process.returncode,True,True,
        'SIGKILL_LEADER_REAPED_GROUP_QUIESCENT' if kill else 'SIGTERM_LEADER_REAPED_GROUP_QUIESCENT' if term else 'NORMAL_LEADER_REAPED_GROUP_QUIESCENT',
        descendants,maximum,timed,time.monotonic_ns()>=deadline_ns,(),model.snapshot)


def _peek(pid):
    try:return os.waitid(os.P_PID,pid,os.WEXITED|os.WNOHANG|os.WNOWAIT)
    except InterruptedError:return None
    except OSError as error:raise Error('native leader wait ownership lost; quarantine') from error


class Lifetime:
    def __init__(self):
        need(threading.current_thread() is threading.main_thread() and threading.active_count()==1
             and len(list(Path('/proc/self/task').iterdir()))==1,'single-threaded main owner required')
        need(signal.getsignal(signal.SIGCHLD)==signal.SIG_DFL,'default SIGCHLD ownership required')
        need(not processes._SUPERVISOR_LOCK.locked(),'another supervised owner is active')
        self._pid=os.getpid();self._thread=threading.get_ident();self._closed=False;self._failed=False
        self._lease=processes.SupervisorLease();self._selector=selectors.DefaultSelector()
        self._process=None;self._view=None;self._leader=None;self._spawn_used=False;self._diagnostics=[];self._out=bytearray();self._err=bytearray();self._result=None
        try:self._lease.enter()
        except BaseException:self._lease.close(suppress=True);self._selector.close();raise

    @property
    def process(self):return self._view

    def _peek(self):
        self._identity();need(self._process is not None,'native child not spawned')
        return _peek(self._process.pid)

    def _identity(self):
        need(self._pid==os.getpid() and self._thread==threading.get_ident(),'original PID/thread required')
        need(not self._closed and self._lease._active,'original active child lifetime required')
        self._lease.identity_model.verify_stable()

    def spawn(self,argv,*,pass_fds,environment):
        self._identity();need(not self._spawn_used,'one native child only; no retry');self._spawn_used=True
        self._process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            close_fds=True,pass_fds=pass_fds,start_new_session=True,env=environment)
        _peek(self._process.pid)
        self._leader=self._lease.identity_model.identity_for_local_pid(self._process.pid)
        need(self._leader.local_pgid==self._process.pid,'spawned process group differs')
        _peek(self._process.pid)
        for stream,kind in ((self._process.stdout,'out'),(self._process.stderr,'err')):
            os.set_blocking(stream.fileno(),False);self._selector.register(stream,selectors.EVENT_READ,kind)
        self._view=_ProcessView(self);return self._view

    def drain(self):
        self._identity();need(self._process is not None,'native child not spawned')
        try:
            for key,_ in self._selector.select(0):
                available=CONSOLE_BYTES-len(self._out)-len(self._err)
                need(available>=0,'native console bound exceeded')
                try:block=os.read(key.fd,min(4096,available+1))
                except BlockingIOError:continue
                if block:
                    (self._out if key.data=='out' else self._err).extend(block)
                    need(len(self._out)+len(self._err)<=CONSOLE_BYTES,'native console bound exceeded')
                else:self._selector.unregister(key.fileobj)
        except BaseException:self._failed=True;raise

    def exited(self):
        self._identity();need(self._process is not None,'native child not spawned')
        return self._peek() is not None

    def close(self,*,force_stop=False):
        """Finite ordinary grace; mandatory owned reap before subreaper restore."""
        if self._closed:return self._result
        self._identity();cleanup=None;primary=None;handlers={};process=self._process;console_complete=process is None
        def interrupted(number,frame):
            nonlocal primary
            primary=primary or Error('signal during mandatory native cleanup '+str(number))
        try:
            for number in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):handlers[number]=signal.signal(number,interrupted)
            if process is not None:
                force_stop=force_stop or self._failed;end=time.monotonic_ns()+WAIT_NS
                if not force_stop:
                    try:
                        while not self.exited() or self._selector.get_map():
                            self.drain()
                            if primary is not None:force_stop=True;break
                            if time.monotonic_ns()>=end:
                                primary=primary or Error('native graceful-close deadline expired');force_stop=True;break
                            time.sleep(.01)
                    except BaseException as error:primary=primary or error;force_stop=True
                cleanup=_cleanup(process,self._lease.identity_model,leader=self._leader,force_stop=force_stop,
                    deadline_ns=time.monotonic_ns()+CLEANUP_NS)
                need(cleanup.leader_reaped and cleanup.process_group_gone,'native cleanup is incomplete')
                try:
                    console_end=time.monotonic_ns()+CLEANUP_NS
                    while self._selector.get_map():
                        self.drain();need(time.monotonic_ns()<console_end,'native console drain incomplete')
                    console_complete=True
                except BaseException as error:primary=primary or error
                if cleanup.descendants_detected_after_leader_exit or cleanup.cleanup_deadline_overrun or cleanup.leader_wait_timed_out:
                    primary=primary or Error('native required abnormal process-family cleanup')
            else:need(not self._lease.identity_model.direct_children(),'unattached child remains; retain ownership')
            # Never restore subreaper state until all owned children are proven gone.
            self._lease.close();self._closed=True
        except BaseException as error:
            if primary is None:
                primary=error if isinstance(error,(Error,KeyboardInterrupt,SystemExit)) else Error('cleanup ownership uncertain: '+str(error))
                if primary is not error:primary.__cause__=error
            self._failed=True
        finally:
            for number,handler in handlers.items():signal.signal(number,handler)
            if self._closed:
                for stream in (() if process is None else (process.stdout,process.stderr)):
                    if stream:
                        try:stream.close()
                        except BaseException as error:primary=primary or error
                try:self._selector.close()
                except BaseException as error:primary=primary or error
        self._result=dict(returncode=None if process is None else process.returncode,
            stdout=bytes(self._out).decode(errors='replace'),stderr=bytes(self._err).decode(errors='replace'),
            cleanup=None if cleanup is None else json.loads(json.dumps(asdict(cleanup))),supervisor_released=self._closed,
            failure=None if primary is None else str(primary)[:4096],
            console_complete=console_complete,
            execution_authority=False)
        if primary is not None:raise primary
        return self._result
