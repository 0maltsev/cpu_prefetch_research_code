"""Owned joined-file readback proofs during one guarded native capture.

Reuse only the exact native readback and unchanged live file epoch at internal
handoffs. A second complete readback after pending retention is mandatory before
this context succeeds. No original-file check, archive sweep or authority changes.
"""
import hashlib
import json
import os
import threading
import time


class Error(ValueError):pass


def _stamp(file):
    s=os.fstat(file.fileno())
    return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


def _audit(value):
    if type(value) is not dict or value.get('schema_version') not in (
        'cpu-prefetch-stage17-s180-primary-join/1','cpu-prefetch-stage18-primary-reconciliation/1'):
        raise Error('explicit original joined audit required')
    return json.dumps({k:v for k,v in value.items() if k!='schema_version'},sort_keys=True,separators=(',',':'),allow_nan=False).encode()


class CandidateGuard:
    def __init__(self,backend,deadline_ns):
        from stage18_reconcile_native_v1 import NativeReconciler
        if type(backend) is not NativeReconciler or type(deadline_ns) is not int or deadline_ns<=0:
            raise Error('actual native backend and fixed candidate deadline required')
        self.backend=backend;self.deadline=deadline_ns;self.pid=os.getpid();self.thread=threading.get_ident()
        self.active=False;self.used=False;self.failed=False;self.last=0;self.proofs=[];self.final_readbacks=0

    def _need(self,value,message):
        if not value:self.failed=True;raise Error('joined proof: '+message)

    def _check(self):
        self._need(self.pid==os.getpid() and self.thread==threading.get_ident(),'owner process/thread differs')
        self._need(self.active and not self.failed and self.backend._candidate_guard is self,'expired or failed guard')
        self._need(threading.current_thread() is threading.main_thread() and threading.active_count()==1
                   and len(os.listdir('/proc/self/task'))==1,'single-threaded candidate owner required')
        now=time.monotonic_ns();self._need(self.last<=now<self.deadline,'original clock/deadline differs');self.last=now

    def __enter__(self):
        existing=getattr(self.backend,'_candidate_guard',None)
        if type(existing) is CandidateGuard:existing.failed=True
        self._need(not self.used and getattr(self.backend,'_candidate_guard',None) is None,'guard reentry/reuse forbidden')
        self.used=True;self.active=True;self.backend._candidate_guard=self
        try:self._check();return self
        except BaseException:
            self.active=False;self.backend._candidate_guard=None;raise

    def remember(self,candidate,audit,epoch,deadline_ns):
        try:
            self._check();self._need(deadline_ns==self.deadline,'native readback deadline differs')
            self._need(len(self.proofs)<2 and all(p['file'] is not candidate for p in self.proofs),'exactly two distinct candidates; no retry')
            self._need(_stamp(candidate)==epoch,'candidate changed after actual native readback')
            self._need(epoch[4]==1 and not epoch[2]&0o022 and epoch[5]==audit['joined_size_bytes'],'readback extent/mode differs')
            self.proofs.append(dict(file=candidate,fd=candidate.fileno(),epoch=epoch,audit=_audit(audit),
                                    size=audit['joined_size_bytes'],sha256=audit['joined_sha256']))
            self._check()
        except BaseException:self.failed=True;raise

    def verify(self,candidate,audit,original,deadline_ns):
        try:
            self._check();self._need(deadline_ns==self.deadline,'handoff deadline differs')
            proofs=[p for p in self.proofs if p['file'] is candidate]
            self._need(len(proofs)==1,'no actual native readback for this candidate')
            p=proofs[0];self._need(candidate.fileno()==p['fd'] and _stamp(candidate)==p['epoch']
                and tuple(original[:2])==p['epoch'][:2],'candidate identity/epoch changed at handoff')
            self._need(_audit(audit)==p['audit'],'original native audit changed at handoff')
            self._check();return p['epoch']
        except BaseException:self.failed=True;raise

    def _finish(self,p):
        self._check();file=p['file'];self._need(file.fileno()==p['fd'] and _stamp(file)==p['epoch'],'candidate changed before final full readback')
        position=file.tell();file.seek(0);digest=hashlib.sha256();left=p['size'];primary=None
        try:
            while left:
                self._check();data=file.read(min(1024**2,left));self._need(bool(data),'short final joined readback')
                digest.update(data);left-=len(data)
            self._need(not file.read(1) and digest.hexdigest()==p['sha256'],'final complete joined bytes differ')
            self._need(_stamp(file)==p['epoch'],'candidate changed during final full readback');self._check()
        except BaseException as error:primary=error;raise
        finally:
            try:file.seek(position)
            except BaseException as cleanup:
                self.failed=True
                if primary is None:raise
                primary.add_note('candidate position restoration also failed: '+str(cleanup))
        self.final_readbacks+=1

    def __exit__(self,kind,error,traceback):
        try:
            if kind is None:
                self._check();self._need(len(self.proofs)==2,'complete warmup and measurement readbacks required')
                for proof in self.proofs:self._finish(proof)
                self._check();self._need(self.final_readbacks==2,'missing final full readback')
            else:self.failed=True
        except BaseException:self.failed=True;raise
        finally:
            self.active=False
            if getattr(self.backend,'_candidate_guard',None) is self:self.backend._candidate_guard=None
            self.proofs.clear()
        return False
