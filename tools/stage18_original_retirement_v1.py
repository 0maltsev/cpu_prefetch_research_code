"""D445 live parent/native FD and mapping observations. No deletion or ACK.

The caller owns the authenticated checkpoint handshake and must keep native
blocked throughout observation/consumption. Procfs cannot establish that state.
Only the two qualified processes are observed; arbitrary root processes are not
within this ownership boundary. Observations cannot mint execution admission.
"""
from dataclasses import dataclass
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import sys
import threading
import time

import stage18_encoded_retention_v1 as encoded
from stage17_formal_checkpoint_v1 import PinnedWorker, _identity

SCHEMA='cpu-prefetch-stage18-original-retirement/1'
FALSE_FLAGS=('execution_authority','storage_release_authority','checkpoint_ack_authority',
    'native_waiting_for_checkpoint_verified','original_content_hash_rechecked','process_exit_verified')
_HEX=re.compile(rb'[0-9a-fA-F]+\Z')
_PERMS=re.compile(rb'[r-][w-][x-][ps]\Z')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 original retirement: '+str(message))
        self.audit=dict(status='FAILED_NO_RETIREMENT_PROOF',reason=str(message)[:2048],
            evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(ok,message):
    if not ok:raise Error(message)


@contextmanager
def _descriptor(fd):
    try:yield fd
    finally:
        primary=sys.exception()
        try:os.close(fd)
        except OSError as cleanup:
            if primary is None:raise
            diagnostic=('observation descriptor close failed: '+str(cleanup))[:2048]
            primary.add_note(diagnostic)
            if isinstance(primary,Error):primary.audit.setdefault('cleanup_errors',[]).append(diagnostic)


@dataclass(frozen=True)
class Limits:
    maximum_fd_entries: int
    maximum_maps_bytes: int
    deadline_ns: int

    def check(self):
        for key,value in vars(self).items():encoded.archive.uint(value,key)
        need(0<self.maximum_fd_entries<=1048576 and 0<self.maximum_maps_bytes<=64*1024**2
             and time.monotonic_ns()<self.deadline_ns,'finite unexpired observation limits required')


def _process_identity(pid,children,limits):
    limits.check();state,start=_identity(pid)
    need(state not in ('Z','X','x'),'observed process exited')
    tasks=Path(f'/proc/{pid}/task')
    with os.scandir(tasks) as entries:
        first=next(entries,None);extra=next(entries,None)
        need(first is not None and first.name==str(pid) and extra is None,'unexpected process threads')
    maximum=(len(children)+1)*32
    with (tasks/str(pid)/'children').open('rb') as stream:raw=stream.read(maximum+1)
    need(len(raw)<=maximum,'unexpected process children')
    child_ids=sorted(int(v) for v in raw.split())
    need(child_ids==list(children),'unexpected process children')
    limits.check()
    return dict(pid=pid,start_ticks=start,task_ids=[pid],child_pids=child_ids)


def _fd_rows(directory,targets,limits):
    rows=[]
    # Keep scandir's own directory descriptor alive while resolving self/fd.
    # Closing it before stat would manufacture a disappearing descriptor race.
    with os.scandir(directory) as entries:
        for entry in entries:
            limits.check();need(len(rows)<limits.maximum_fd_entries,'FD census exceeds bound')
            need(entry.name.isascii() and entry.name.isdecimal(),'invalid proc descriptor name')
            info=os.stat(entry.name,dir_fd=directory,follow_symlinks=True)
            need((info.st_dev,info.st_ino) not in targets,'surviving original descriptor alias')
            rows.append([int(entry.name),info.st_dev,info.st_ino,info.st_mode])
    return sorted(rows)


def _maps(pid,targets,limits):
    raw=bytearray()
    with _descriptor(os.open(f'/proc/{pid}/maps',os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)) as fd:
        while True:
            limits.check()
            block=os.read(fd,min(16384,limits.maximum_maps_bytes+1-len(raw)))
            if not block:break
            raw.extend(block);need(len(raw)<=limits.maximum_maps_bytes,'mapping census exceeds byte bound')
    need(raw and raw[-1:]==b'\n','incomplete mapping census')
    rows=0
    for line in raw.splitlines():
        limits.check();parts=line.split(None,5)
        need(len(parts)>=5,'invalid mapping record')
        address,perms,offset,device,inode=parts[:5]
        addresses=address.split(b'-');devices=device.split(b':')
        need(len(addresses)==len(devices)==2 and all(_HEX.fullmatch(v) for v in (*addresses,*devices,offset))
             and _PERMS.fullmatch(perms) is not None and inode.isdigit(),'invalid mapping geometry')
        start,end=(int(v,16) for v in addresses)
        need(0<=start<end<=2**64-1 and int(offset,16)<=2**64-1,'mapping range exceeds uint64')
        major,minor=(int(v,16) for v in devices);number=int(inode)
        need(major<=2**32-1 and minor<=2**32-1 and number<=2**64-1,'mapping device/inode exceeds bound')
        need((os.makedev(major,minor),number) not in targets,'surviving original mapping alias')
        rows+=1
    return dict(map_bytes=len(raw),map_rows=rows,maps_sha256=hashlib.sha256(raw).hexdigest())


def observe_process(pid,*,targets,expected_start_ticks,allowed_children,limits):
    """Read-only bounded kernel census, not an authenticated checkpoint proof."""
    need(type(limits) is Limits,'actual observation limits required');limits.check()
    need(type(pid) is int and pid>0 and type(expected_start_ticks) is int and expected_start_ticks>=0,
         'actual process identity required')
    need(type(targets) in (frozenset,set,tuple,list) and 0<len(targets)<=7,'bounded physical originals required')
    need(all(type(v) is tuple and len(v)==2 and all(type(n) is int and 0<=n<=2**64-1 for n in v)
         and v[1]>0 for v in targets),'explicit physical original identities required')
    targets=frozenset(targets)
    need(type(allowed_children) is tuple and len(allowed_children)<=1,'bounded exact child identities required')
    children=allowed_children
    need(children==tuple(sorted(set(children))) and all(type(v) is int and v>0 for v in children),
         'exact sorted child identities required')
    before=_process_identity(pid,children,limits)
    need(before['start_ticks']==expected_start_ticks,'process identity changed')
    with _descriptor(os.open(f'/proc/{pid}/fd',os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)) as directory:
        first=_fd_rows(directory,targets,limits)
        mappings=_maps(pid,targets,limits)
        need(_fd_rows(directory,targets,limits)==first,'descriptor table changed during observation')
    need(_process_identity(pid,children,limits)==before,'process task/child identity changed')
    limits.check()
    return dict(before,fd_count=len(first),fd_table_sha256=encoded.pilot.digest(encoded.archive.canonical(first)),
        **mappings,original_aliases_observed=0)


class RetirementProbe:
    """An owned recheckable observer, never reconstructible from saved reports.

    Each observe call rescans both live processes; an old JSON result alone is
    not a guard at the later quarantine/unlink boundary. No raw FD is retained.
    """
    def __init__(self,capture,*,worker,limits):
        need(type(capture) is encoded.EncodedCapture and type(worker) is PinnedWorker
             and type(limits) is Limits,'actual live encoded capture, pinned worker and limits required')
        self._pid=os.getpid();self._thread=threading.get_ident();self._failed=False
        self._capture=capture;self._worker=worker;self._limits=limits;self._last=None
        try:
            facts=capture.snapshot();limits.check()
            need(limits.deadline_ns<=facts['deadline_monotonic_ns'],'observation extends capture deadline')
            need(facts['original_guards_retired'] is facts['validated_capture_context_exit_succeeded'] is True,
                 'original guard retirement unavailable')
            self._facts=encoded.archive.canonical(facts)
            self._targets=frozenset((r['device'],r['inode']) for r in facts['originals'])
            need(len(self._targets)==7 and worker.pid!=self._pid,'seven originals and a separate native process required')
            self._parent_start=_identity(self._pid)[1]
            self._worker_pid=worker.pid;self._worker_start=worker.start_ticks
            stat_fields=Path(f'/proc/{worker.pid}/stat').read_text(encoding='ascii')
            need(int(stat_fields[stat_fields.rfind(')')+2:].split()[1])==self._pid,
                 'native process must be an owned immediate child')
            self._seal=encoded.pilot.digest(encoded.archive.canonical(self._state()))
            self._guard()
        except BaseException:self._failed=True;raise

    def _state(self):
        return dict(parent_pid=self._pid,parent_start=self._parent_start,worker_pid=self._worker_pid,
            worker_start=self._worker_start,limits=vars(self._limits),targets=[list(v) for v in sorted(self._targets)],
            encoded_snapshot_sha256=encoded.pilot.digest(self._facts))

    def _guard(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'probe belongs to another PID/thread')
        need(not self._failed,'retirement probe is stopped');self._limits.check()
        now=time.monotonic_ns();need(self._last is None or now>=self._last,'observation clock regressed');self._last=now
        need(encoded.pilot.digest(encoded.archive.canonical(self._state()))==self._seal,'owned observation metadata changed')
        need(self._worker.pid==self._worker_pid and self._worker.start_ticks==self._worker_start,'pinned native identity changed')
        need(encoded.archive.canonical(self._capture.snapshot())==self._facts,'encoded capture changed')
        self._worker._alive()

    def observe(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'probe belongs to another PID/thread')
        try:
            self._guard();quiescent=self._worker.observe_quiescence()
            parent=observe_process(self._pid,targets=self._targets,expected_start_ticks=self._parent_start,
                allowed_children=(self._worker_pid,),limits=self._limits)
            native=observe_process(self._worker_pid,targets=self._targets,expected_start_ticks=self._worker_start,
                allowed_children=(),limits=self._limits)
            need(self._worker.observe_quiescence()==quiescent,'native task state changed')
            self._guard();facts=encoded.archive.prior.parse_json(self._facts)
            return dict(schema_version=SCHEMA,checkpoint_binding=facts['checkpoint_binding'],
                encoded_snapshot_sha256=encoded.pilot.digest(self._facts),transaction_id=facts['transaction_id'],
                targets=[dict(device=d,inode=i) for d,i in sorted(self._targets)],limits=vars(self._limits).copy(),
                parent=parent,native=native,observed_monotonic_ns=self._last,
                both_processes_original_aliases_clear=True,**{k:False for k in FALSE_FLAGS})
        except BaseException as error:
            self._failed=True
            if isinstance(error,(KeyboardInterrupt,SystemExit,Error)):raise
            raise Error(str(error)) from error
