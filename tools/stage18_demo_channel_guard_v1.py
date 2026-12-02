"""Live D482 guard binding for demo channels, never an execution issuer.

The outer registers the actual admitted native image/PID before binding and keeps
supervision/reaping. These checks do not qualify that release or sign a start grant.
"""
import hashlib
import os
from pathlib import Path
import threading

import stage18_demo_platform_v1 as platform

records=platform.records
_TOKEN=object()


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo channel guard: '+message)


def _image(worker):
    with open(f'/proc/{worker.pid}/exe','rb') as stream:
        before=os.fstat(stream.fileno());stamp=records.file_stamp(before)
        need(0<before.st_size<=256*1024**2,'bounded native executable required')
        actual=records.PhysicalBinding(before.st_size,hashlib.file_digest(stream,'sha256').hexdigest())
        need(records.file_stamp(os.fstat(stream.fileno()))==stamp,'native executable changed during binding')
    worker._alive();return actual,stamp


class Binding:
    def __init__(self,token,*,owner,worker,scope):
        need(token is _TOKEN and type(owner) is platform.Platform
             and type(worker) is platform.isolation.native.wire.PinnedWorker,'actual guarded platform/native handle required')
        owner.check(boundary='ADMISSION');worker._alive()
        need(records.canonical(scope)==records.canonical(owner.owner['binding_scope']),'channel belongs to another programme')
        image=owner.owner['images']['native'];actual,stamp=_image(worker)
        need(actual==records.PhysicalBinding(image['size_bytes'],image['sha256']),'actual registered native image differs')
        self.owner=owner;self.worker=worker;self.scope=records.canonical(scope);self.capsule=hashlib.sha256(owner.raw).hexdigest()
        self._pid=os.getpid();self._thread=threading.get_ident();self._failed=False;self._exe_stamp=stamp
        self._witness=platform.ROOT/'worker-native.json'
        self._expected=dict(role='native',pid=worker.pid,start_ticks=worker.start_ticks,
            sha256=image['sha256'],size_bytes=image['size_bytes'],scope_sha256=self.capsule,boot_id=owner.owner['boot_id'])
        self._witness_raw=records.canonical(self._expected)
        need(platform._read(self._witness,4096)==self._witness_raw,'actual native registration required before channel binding')
        self._witness_stamp=records.file_stamp(self._witness.stat(follow_symlinks=False))
        self._seal=hashlib.sha256(self._state()).hexdigest();self.check(scope=scope,worker=worker,boundary='ADMISSION',ordinal=0)

    def _state(self):
        return records.canonical(dict(scope_sha256=hashlib.sha256(self.scope).hexdigest(),capsule=self.capsule,
            witness=str(self._witness),witness_sha256=hashlib.sha256(self._witness_raw).hexdigest(),
            witness_stamp=list(self._witness_stamp),exe_stamp=list(self._exe_stamp),
            pid=self.worker.pid,start_ticks=self.worker.start_ticks))

    def check(self,*,scope,worker,boundary,ordinal):
        try:
            need(not self._failed and self._pid==os.getpid() and self._thread==threading.get_ident(),
                 'original live guarded channel binding required')
            need(worker is self.worker and records.canonical(scope)==self.scope==records.canonical(self.owner.owner['binding_scope'])
                 and hashlib.sha256(self.owner.raw).hexdigest()==self.capsule
                 and hashlib.sha256(self._state()).hexdigest()==self._seal,'original guarded channel metadata changed')
            worker._alive()
            need(platform._membership(worker.pid)=='/'+platform.isolation.UNIT+'/reserved','native left guarded partition')
            need(platform._read(self._witness,4096)==self._witness_raw and
                 records.file_stamp(self._witness.stat(follow_symlinks=False))==self._witness_stamp,
                 'original native registration changed')
            need(records.file_stamp(Path(f'/proc/{worker.pid}/exe').stat())==self._exe_stamp,
                 'actual native executable identity changed')
            observation=self.owner.check(boundary=boundary,ordinal=ordinal);worker._alive();return observation
        except BaseException:
            self._failed=True;self.owner.failed=True;self.owner.environment._failed=True;raise


def bind(parent,owner):
    need(type(owner) is platform.Platform,'actual accepted platform owner required')
    return Binding(_TOKEN,owner=owner,worker=parent._worker,scope=parent._scope)
