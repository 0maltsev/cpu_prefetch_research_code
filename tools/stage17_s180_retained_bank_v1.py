"""D384 fixed original-bank custody; metadata checks never grant provenance.

The new process retains the original lease and epochs. Only the existing D323
accepted-generator verifier can establish source provenance and seal payloads.
No generation, report-to-owner reconstruction or old-window adoption exists.
"""
from __future__ import annotations
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import time

import stage17_s180_namespace_admission_v1 as namespaces

archive=namespaces.archive
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d310-1')
APPROVAL='docs/evidence/stage17/PILOT-D384-ACCEPTED-20261126-01/owner-acceptance.json'
APPROVAL_SHA='57915d3362ec16c01a2715014e74b9e53b0f5a83a5d4c928ecc251ef86fa054e'
ORIGINALS={
    'source-author/bank.json':(42141,'ac2e67a71a68c58522875ba8d8b6ec2e69c10f0946f72e1c3256e095cd145859'),
    'source-author/generation-result.json':(841,'0baaff852e19093a98d9f41be7707712f4f70a1e07c3bee0a75ec52b99846c6b'),
    'namespace/generation-intent.json':(648,'087e3bf42fcfee3056cce1e037fbb0e93e9d8f302cec8fd6842f000bf04d2ff9'),
    'namespace/failure.json':(335,'bbf172e775f00fcdd8eb005e1bebbc104978b722f1e597e306200cc23dd2d768'),
    'controller-failure.json':(421,'b39714b3b466a3157d8723822beead7bf978b3c68b5572b6409ee83448b92bd2'),
    'controller-intent.json':(377,'56442a94cbd63910ee0afe9ddaa0932be11a0e13066009f17c1e0fcce20397d9')}
FORBIDDEN=('isolation','compaction','clock-qualification','scoped-journal','pilot-authorization.json','controller-handoff.json')
VERIFY_NS=14400*10**9
_TOKEN=object()


class RetainedError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RetainedError('S180 retained bank: '+message)


def approval():
    p=Path(__file__).resolve().parents[1]/APPROVAL
    raw=p.read_bytes();require(hashlib.sha256(raw).hexdigest()==APPROVAL_SHA,'exact D384 acceptance required')
    v=json.loads(raw)
    require(v['approved'] is True and v['decision']=='D384' and v['additional_invocations']==1
        and v['source_generation_authorized'] is False and v['scientific_settings_changed'] is False and VERIFY_NS==14400*10**9,
        'D384 acceptance scope differs')
    return APPROVAL_SHA


def _epoch(path,*,directory=False):
    require(path.resolve(strict=True)==path,'canonical original path required')
    s=path.stat(follow_symlinks=False)
    require((stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode))
        and s.st_uid==0 and not s.st_mode&0o022 and (directory or s.st_nlink==1),'protected original required')
    return (*archive.file_stamp(s),s.st_mode,s.st_uid)


class _RetainedBank:
    def __init__(self,*,token,lease,documents,epochs,directories,started_ns=None):
        require(token is _TOKEN,'actual original metadata and lease required')
        self.lease=lease;self.documents=documents;self.epochs=epochs;self.directories=directories
        self.pid=os.getpid();self.ticks=namespaces._ticks();self.closed=False;self.failed=False
        self.lease_identity=archive.file_stamp(os.fstat(lease))
        require(type(started_ns) is int and started_ns>0,'actual retained verification start required')
        self.verification_deadline_ns=started_ns+VERIFY_NS

    @property
    def source_directory(self):return ROOT/'namespace/sources'

    @property
    def bank(self):
        self.check();return archive.parse_json(archive.canonical(self.documents['source-author/bank.json']))

    def check(self):
        require(not self.closed and not self.failed and self.pid==os.getpid() and self.ticks==namespaces._ticks(),
            'retained owner closed, failed or belongs to another process')
        try:
            require(archive.file_stamp(os.fstat(self.lease))==self.lease_identity
                ==archive.file_stamp((ROOT/'namespace/owner.lock').stat(follow_symlinks=False)),
                'original retained lease changed')
            fcntl.flock(self.lease,fcntl.LOCK_EX|fcntl.LOCK_NB)
            for p,e in self.directories.items():require(_epoch(p,directory=True)==e,'original directory changed')
            for p,e in self.epochs.items():require(_epoch(p)==e,'original retained file changed')
            require(set(self.source_directory.iterdir())=={p for p in self.epochs if p.parent==self.source_directory},
                'original retained bank inventory changed')
            for name,(size,digest) in ORIGINALS.items():
                raw=namespaces._protected(ROOT/name,1024**2)
                require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original receipt/bank changed')
            require(not any(os.path.lexists(ROOT/name) for name in FORBIDDEN),'old attempt progressed beyond source planning')
        except BaseException:self.failed=True;raise

    def proof(self):
        self.check()
        return dict(schema_version='cpu-prefetch-stage17-s180-retained-bank/1',approval_sha256=APPROVAL_SHA,
            original_root=str(ROOT),original_bank_sha256=ORIGINALS['source-author/bank.json'][1],
            original_generation_receipt_sha256=ORIGINALS['source-author/generation-result.json'][1],
            original_generation_passes=1,source_jobs=36,source_files=108,original_epochs_unchanged=True,
            old_namespace_status='FAILED_NO_RETRY',old_window_adopted=False,source_generation_repeated=False,
            source_provenance_verified=False,execution_authority=False,phase18_authority=False)

    def close(self):
        if self.closed:return
        self.closed=True
        require(archive.file_stamp(os.fstat(self.lease))==self.lease_identity,'retained lease descriptor replaced')
        if self.pid==os.getpid():fcntl.flock(self.lease,fcntl.LOCK_UN)
        os.close(self.lease)


@contextlib.contextmanager
def own_retained_bank():
    """No writes to original evidence; no payload reads or provenance claim."""
    started=time.monotonic_ns()
    approval();require(os.getresuid()==(0,0,0),'full-root retained owner required')
    directories={p:_epoch(p,directory=True) for p in (ROOT,ROOT/'namespace',ROOT/'namespace/sources',ROOT/'source-author')}
    lease=os.open(ROOT/'namespace/owner.lock',os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC)
    owner=None
    try:
        fcntl.flock(lease,fcntl.LOCK_EX|fcntl.LOCK_NB)
        s=os.fstat(lease)
        require(s.st_uid==0 and s.st_nlink==1 and stat.S_ISREG(s.st_mode) and s.st_size==0
            and stat.S_IMODE(s.st_mode)==0o600,'empty protected original namespace lease required')
        documents={};epochs={}
        for name,(size,digest) in ORIGINALS.items():
            path=ROOT/name;epochs[path]=_epoch(path);raw=namespaces._protected(path,1024**2)
            require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original receipt/bank changed')
            documents[name]=archive.parse_json(raw)
        result=documents['source-author/generation-result.json'];cleanup=result['cleanup']
        require(result['failure'] is None and result['source_child_returncode']==0
            and cleanup['leader_reaped'] is True and cleanup['process_group_gone'] is True
            and cleanup['returncode']==0 and not cleanup['cleanup_deadline_overrun'],'original generation not successful/quiescent')
        require(documents['namespace/failure.json']['status']=='FAILED_NO_RETRY'
            and documents['namespace/generation-intent.json']['kind']=='ONE_SOURCE_GENERATION_CONSUMED'
            and documents['controller-failure.json']['stage17_complete'] is False,'original failed-attempt scope differs')
        bank=documents['source-author/bank.json']
        require(bank['source_count']==36 and len(bank['sources'])==36 and bank['independent_verification_performed'] is False,
            'complete originally unverified bank required')
        for row in bank['sources']:
            for kind in ('binary','envelope','derivation'):
                p=Path(row['record'][kind]['path'])
                require(p.parent==ROOT/'namespace/sources' and p not in epochs,'original bank path differs or duplicated')
                epochs[p]=_epoch(p)
        owner=_RetainedBank(token=_TOKEN,lease=lease,documents=documents,epochs=epochs,directories=directories,started_ns=started)
        owner.check();yield owner
    finally:
        if owner is None:os.close(lease)
        else:owner.close()
