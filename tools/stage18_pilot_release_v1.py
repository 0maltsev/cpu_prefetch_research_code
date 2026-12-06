"""D447 fixed working-copy release mechanics; no admission issuer or ACK entry.

The later exact-admission owner alone may construct ExactReleaseAdmission. Tests
use its private constructor on temporary SOFTWARE fixtures. There is deliberately
no public JSON-to-admission factory, software-mode switch, or stand command.
"""
import ctypes
import os
from pathlib import Path
import stat
import threading
import time

import stage18_encoded_retention_v1 as encoded
import stage18_original_retirement_v1 as aliases
import stage18_pilot_store_v2 as storage

base=storage.base
_TOKEN=object()
_LIBC=ctypes.CDLL(None,use_errno=True)
_RENAME=_LIBC.renameat2
_RENAME.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint)
_RENAME.restype=ctypes.c_int


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 working release: '+str(message))
        self.audit=dict(status='FAILED_NO_RELEASE_COMPLETION',reason=str(message)[:2048],
            uncertain_prefix_must_be_retained=True,automatic_retry_allowed=False,
            execution_authority=False,checkpoint_ack_authority=False)


def need(ok,message):
    if not ok:raise Error(message)


class ExactReleaseAdmission:
    """Internal capability boundary for the future fixed exact-admission owner.

    Constructor inputs are bindings, not a verifier of readiness or checkpoint
    blocking. This module has no public issuer. Its caller must first establish
    the accepted D441/D442 namespace, exact code/resources/physical qualification,
    admission and authenticated pending native checkpoint. Saved JSON is not it.
    """
    def __init__(self,token,*,store,worker,binding,original_root,original_root_identity,
                 execution_admission_sha256,deadline_ns):
        need(token is _TOKEN,'only the fixed exact-admission owner constructs this capability')
        need(storage.is_release_store(store) and type(worker) is aliases.PinnedWorker,'actual release Store and pinned native required')
        store._guard();base.archive.sha(execution_admission_sha256);base.archive.uint(deadline_ns,'release deadline')
        base._fields(binding,base.BINDING)
        self._pid=os.getpid();self._thread=threading.get_ident();self._store=store;self._worker=worker
        self._binding=base._snapshot(binding,store.limits);self._root=base._path(original_root)
        self._root_identity=tuple(original_root_identity);self._deadline=deadline_ns
        self._admission_sha256=execution_admission_sha256;self._last=None;self._failed=False
        self._seal=base.digest(base.archive.canonical(self._state()));self._check()

    def _state(self):
        return dict(binding=self._binding,original_root=str(self._root),original_root_identity=list(self._root_identity),
            deadline_ns=self._deadline,execution_admission_sha256=self._admission_sha256,
            worker_pid=self._worker.pid,worker_start_ticks=self._worker.start_ticks,store_scope_sha256=self._store.scope_sha256)

    def _check(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'admission belongs to another PID/thread')
        need(not self._failed,'admission capability stopped')
        self._store._guard();now=time.monotonic_ns()
        need(self._last is None or now>=self._last,'release clock regressed');self._last=now
        need(self._binding['window_start_monotonic_ns']<=now<self._deadline<=self._binding['window_end_monotonic_ns'],
             'original release window/deadline unavailable')
        need(base.digest(base.archive.canonical(self._state()))==self._seal,'owned admission metadata changed')
        need({k:self._binding[k] for k in base.SCOPE_FIELDS}==self._store.scope['binding_scope'],'admission Store scope differs')
        s=base._path(self._root).stat(follow_symlinks=False)
        need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o022
             and (s.st_dev,s.st_ino)==self._root_identity and s.st_dev==self._store._root_identity[0],
             'admitted same-device original root changed')
        self._worker._alive()


def _move(source_fd,name,hold_fd,hold_name):
    """Same-device atomic no-overwrite rename. No link/unlink fallback."""
    if _RENAME(source_fd,os.fsencode(name),hold_fd,os.fsencode(hold_name),1)!=0:
        code=ctypes.get_errno();raise OSError(code,os.strerror(code))


def _read_original(directory,name,original,deadline,expected_epoch=None,*,moved=False):
    before=time.monotonic_ns();need(before<deadline,'original hash deadline expired')
    with aliases._descriptor(os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=directory)) as fd:
        info=os.fstat(fd);base._regular(info);epoch=base.stamp(info)
        need((info.st_dev,info.st_ino,info.st_size)==(original['device'],original['inode'],original['size_bytes']),
             'exact original path/inode/size differs')
        if expected_epoch is not None:
            if moved:need(epoch[:7]==tuple(expected_epoch)[:7],'moved original identity/mtime differs')
            else:need(epoch==tuple(expected_epoch),'original epoch changed')
        hashed=base.hashlib.sha256();offset=0
        while offset<info.st_size:
            need(time.monotonic_ns()<deadline,'original hash deadline expired')
            data=os.pread(fd,min(base.archive.MAX_BLOCK,info.st_size-offset),offset)
            need(data,'short original hash read');hashed.update(data);offset+=len(data)
        need(hashed.hexdigest()==original['sha256'],'exact original hash differs')
        need(base.stamp(os.fstat(fd))==epoch==base.stamp(os.stat(name,dir_fd=directory,follow_symlinks=False)),
             'original changed during hashing')
    need(time.monotonic_ns()<deadline,'original hash deadline expired')
    return epoch


def _guard(admission,capture,probe,snapshot):
    admission._check()
    need(type(capture) is encoded.EncodedCapture and type(probe) is aliases.RetirementProbe,
         'actual owned encoded capture and retirement probe required')
    need(capture._store is admission._store and probe._capture is capture and probe._worker is admission._worker,
         'release capability/capture/probe owner differs')
    facts=capture.snapshot()
    need(facts==snapshot and facts['checkpoint_binding']==admission._binding
         and facts['original_root']==str(admission._root) and tuple(facts['original_root_identity'])==admission._root_identity
         and facts['deadline_monotonic_ns']==admission._deadline,'exact admitted checkpoint/root/deadline differs')


class ReleasedCapture:
    """Live completion only, constructed after unlink/fsync/receipt/credit."""
    def __init__(self,token,*,admission,capture,probe,facts,receipt_ref,receipt):
        need(token is _TOKEN,'only completed release constructs a live completion')
        self._admission=admission;self._capture=capture;self._probe=probe;self._facts=facts
        self._store=admission._store;self._receipt_ref=receipt_ref;self._receipt=receipt
        self._failed=False;self._seal=base.digest(base.archive.canonical(receipt))

    def snapshot(self):
        need(os.getpid()==self._admission._pid and threading.get_ident()==self._admission._thread,
             'release completion belongs to another PID/thread')
        try:
            need(not self._failed,'release completion stopped')
            _guard(self._admission,self._capture,self._probe,self._facts)
            actual=self._store._record('release-receipts',self._receipt_ref['file_name'],self._receipt_ref)
            need(base.digest(base.archive.canonical(actual))==self._seal and actual==self._receipt,
                 'owned release receipt changed')
            need(not self._store._names(self._store._fds['release-hold']),'held prefix remains after release')
            for row in actual['originals']:
                try:os.stat(row['path'],follow_symlinks=False)
                except FileNotFoundError:continue
                raise Error('released original path reappeared')
            self._probe.observe();self._admission._check()
            return base._snapshot(dict(schema_version='cpu-prefetch-stage18-live-released-capture/1',
                binding=actual['binding'],execution_admission_sha256=actual['execution_admission_sha256'],
                transaction_id=actual['transaction_id'],store_scope_sha256=self._store.scope_sha256,
                release_receipt=self._receipt_ref,original_root=self._facts['original_root'],
                original_root_identity=self._facts['original_root_identity'],deadline_monotonic_ns=self._admission._deadline,
                outcome=self._facts['outcome'],primary_gate=self._facts['primary_gate'],
                working_copy_release_completed=True,workspace_credit_committed=True,
                execution_authority=False,checkpoint_ack_authority=False),self._store.limits)
        except BaseException:self._failed=True;raise


def release_capture(capture,*,admission,probe):
    """Fixed release sequence; no public admission issuer and no automatic retry."""
    need(type(admission) is ExactReleaseAdmission,'actual exact release admission required')
    store=admission._store;store._identity()
    root_fd=None;primary=None
    try:
        admission._check()
        need(not store._busy and store._pending is None,'release owner busy/unverified')
        store._busy=True
        need(type(capture) is encoded.EncodedCapture,'actual live encoded capture required')
        facts=capture.snapshot();_guard(admission,capture,probe,facts)
        retained=capture._retained.snapshot();manifest=retained['manifest'];verification=retained['verification']
        originals=storage.release_originals(manifest);tx=manifest['transaction_id'];name=tx+'.json'
        need(store._unreleased=={tx},'capture release is repeated or out of order')
        need(not store._names(store._fds['release-hold']),'uncertain held prefix blocks release')
        need(name not in store._names(store._fds['release-intents']) and name not in store._names(store._fds['release-receipts']),
             'release was already attempted; no retry')
        root_fd=os.open(admission._root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        need((os.fstat(root_fd).st_dev,os.fstat(root_fd).st_ino)==admission._root_identity,'original directory FD differs')
        epochs=[]
        for row in originals:
            _guard(admission,capture,probe,facts)
            path=Path(row['path']);need(path.parent==admission._root,'original escapes admitted root')
            epochs.append(list(_read_original(root_fd,path.name,row,admission._deadline)))
        before=probe.observe();_guard(admission,capture,probe,facts)
        intent=dict(schema_version=storage.RELEASE_INTENT,scope_sha256=store.scope_sha256,transaction_id=tx,
            binding=manifest['binding'],manifest=retained['manifest_ref'],verification=retained['verification_ref'],
            execution_admission_sha256=admission._admission_sha256,original_root=str(admission._root),
            original_root_identity=list(admission._root_identity),originals=originals,original_epochs=epochs,
            before_aliases=before,failure_outcome='UNCERTAIN_UNTIL_DURABLE_RECEIPT',**base.FLAGS)
        intent_ref=store._write_record('release-intents',name,intent)
        hold=store._fds['release-hold']
        for index,(row,epoch) in enumerate(zip(originals,epochs,strict=True)):
            _guard(admission,capture,probe,facts);leaf=Path(row['path']).name;held=tx+'-'+str(index)+'.held'
            need(base.stamp(os.stat(leaf,dir_fd=root_fd,follow_symlinks=False))==tuple(epoch),'original changed after release intent')
            # A rename adds only directory metadata to the physical free-space
            # requirement. Held plaintext still counts against the archive quota.
            _,charge,count=store._scan();fs=os.fstatvfs(store.fd);unit=max(4096,fs.f_frsize)
            need(charge+max(row['size_bytes'],row['allocated_bytes'])+unit<=store.limits.quota_bytes
                 and count+1<=store.limits.max_files,'release hold quota exceeded')
            need(fs.f_bavail*fs.f_frsize>=store.limits.reserve_bytes+2*unit,'release directory reserve unavailable')
            _guard(admission,capture,probe,facts)
            need(base.stamp(os.stat(leaf,dir_fd=root_fd,follow_symlinks=False))==tuple(epoch),'original changed before quarantine move')
            _move(root_fd,leaf,hold,held);os.fsync(hold);os.fsync(root_fd)
            store._accept_new('release-hold',held)
            moved=_read_original(hold,held,row,admission._deadline,epoch,moved=True)
            _guard(admission,capture,probe,facts);probe.observe();_guard(admission,capture,probe,facts)
            need(base.stamp(os.stat(held,dir_fd=hold,follow_symlinks=False))==moved,'held original changed before unlink')
            os.unlink(held,dir_fd=hold);os.fsync(hold);store._accept_removed('release-hold',held)
        os.fsync(root_fd);os.fsync(hold)
        closing=root_fd;root_fd=None;os.close(closing)
        after=probe.observe();_guard(admission,capture,probe,facts)
        receipt=dict(schema_version=storage.RELEASE_RECEIPT,scope_sha256=store.scope_sha256,transaction_id=tx,
            binding=manifest['binding'],intent=intent_ref,manifest=retained['manifest_ref'],verification=retained['verification_ref'],
            execution_admission_sha256=admission._admission_sha256,originals=originals,release_completed=True,
            original_directory_fsync_completed=True,hold_directory_fsync_completed=True,after_aliases=after,**base.FLAGS)
        receipt_ref=store._write_record('release-receipts',name,receipt)
        store._credit(manifest,verification,intent,receipt);store._guard()
        result=ReleasedCapture(_TOKEN,admission=admission,capture=capture,probe=probe,facts=facts,
            receipt_ref=receipt_ref,receipt=receipt)
        result.snapshot();return result
    except BaseException as error:
        store.failed=admission._failed=True;primary=error
        if isinstance(error,(KeyboardInterrupt,SystemExit,Error)):raise
        primary=Error(str(error));raise primary from error
    finally:
        store._busy=False
        if root_fd is not None:
            try:os.close(root_fd)
            except OSError as cleanup:
                store.failed=admission._failed=True
                if primary is None:raise Error(str(cleanup)) from cleanup
                primary.add_note(('release original-directory cleanup failed: '+str(cleanup))[:2048])
