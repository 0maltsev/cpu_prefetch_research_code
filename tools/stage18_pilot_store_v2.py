"""D447 separate release-capable store scope. V1 stores remain append-only.

Only a completed owned release operation can credit live working space. Reopening
checks recorded consistency only; it creates no live release or continuation handle.
"""
import os
import re
import time
from contextlib import contextmanager
from dataclasses import replace

import stage18_pilot_store_v1 as base

SCOPE='cpu-prefetch-stage18-pilot-store/2'
RELEASE_INTENT='cpu-prefetch-stage18-pilot-release-intent/1'
RELEASE_RECEIPT='cpu-prefetch-stage18-pilot-release-receipt/1'
RELEASE_DIRS=('release-intents','release-hold','release-receipts')
need=base.need
_NAME=re.compile('[0-9a-f]{32}\\.json\\Z')


def reference(value):
    raw=base.archive.canonical(value)
    return dict(file_name=value['transaction_id']+'.json',size_bytes=len(raw),sha256=base.digest(raw))


def release_originals(manifest):
    ordinal=manifest['binding']['execution_ordinal'];prefix='s18-e'+str(ordinal)
    names=[prefix+'-checkpoint.json',*[prefix+'-'+p+'-'+w+'.bin' for p in ('warmup','measurement') for w in ('producer','consumer')],
           prefix+'-node-order.bin',prefix+'-control.json']
    result=[]
    for name in names:
        rows=[r for r in manifest['objects'] if r['original']['path'].endswith('/'+name)]
        need(len(rows)==1,'one fixed original archive required for release')
        row=rows[0];result.append(dict(row['original'],artifact_id=row['identity']['artifact_id'],sha256=row['identity']['sha256']))
    need(len({(r['device'],r['inode']) for r in result})==7,'seven distinct release originals required')
    return result


class Store(base.Store):
    SCOPE=SCOPE
    DIRECTORIES=(*base.DIRECTORIES,*RELEASE_DIRS)

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._unreleased=set();self._released_paths=set()
        self._campaign_limits=self.limits;self._operation_limits=None

    def _stream_guard(self):
        expected=self._campaign_limits if self._operation_limits is None else self._operation_limits
        need(self.limits is expected and self._bound_limits is expected,'owned operation limits changed')
        super()._stream_guard()

    @contextmanager
    def bounded_operation(self,deadline_ns):
        """Narrow cold work before ACK; preserve every original capture deadline.

        Finish/exit this context before sending native ACK. Exit performs the
        final inventory checks and restores only the owner's longer lifetime.
        Existing capture/release handles retain their own unchanged deadlines.
        """
        self._identity()
        try:
            self._guard()
            need(self._operation_limits is None and not self._busy and self._pending is None
                 and not self._unreleased,'another operation or unfinished capture exists')
            base.archive.uint(deadline_ns,'bounded operation deadline')
            now=time.monotonic_ns()
            need(self.scope['binding_scope']['window_start_monotonic_ns']<=now<deadline_ns
                 <=min(self._campaign_limits.deadline_ns,self.scope['binding_scope']['window_end_monotonic_ns']),
                 'operation extends original owner/window or is expired')
            effective=replace(self._campaign_limits,deadline_ns=deadline_ns)
            self._operation_limits=effective;self.limits=self._bound_limits=effective
            self._guard();yield self
            self._guard()
            need(not self._busy and self._pending is None and not self._unreleased,
                 'capture release must finish before operation exit/ACK')
        except BaseException:self.failed=True;raise
        finally:
            self.limits=self._bound_limits=self._campaign_limits;self._operation_limits=None

    def _account_original(self,original,identity):
        need(original['path'] not in self._released_paths,'released original pathname cannot be reused')
        super()._account_original(original,identity)

    def _transaction_order(self,names):
        need(all(_NAME.fullmatch(n) for n in names),'invalid transaction name')
        ordered=[(self._record('manifests',n)['binding']['execution_ordinal'],n) for n in names]
        return [n for _,n in sorted(ordered)]

    def _recover_inventory(self):
        intents=self._names(self._fds['release-intents']);receipts=self._names(self._fds['release-receipts'])
        need(intents==receipts and all(_NAME.fullmatch(n) for n in intents),
             'incomplete release retained; no retry or space credit')
        need(not self._names(self._fds['release-hold']),'uncertain held originals retained; no retry')
        need(intents<=self._names(self._fds['manifests']),'release references unknown capture')
        super()._recover_inventory()

    def _after_restore_transaction(self,name,manifest,verification):
        need(not self._unreleased,'later capture follows unreleased predecessor')
        self._unreleased.add(manifest['transaction_id'])
        if name in self._names(self._fds['release-receipts']):
            intent=self._record('release-intents',name);receipt=self._record('release-receipts',name)
            self._credit(manifest,verification,intent,receipt)

    def publish(self,**kwargs):
        self._identity()
        try:
            need(not self._unreleased,'previous capture release must complete before publication')
            result=super().publish(**kwargs);self._unreleased.add(result._manifest['transaction_id']);return result
        except BaseException:self.failed=True;raise

    def _accept_removed(self,kind,name):
        current,_,_=self._scan()
        expected={k:v for k,v in self._inventory.items() if k!=(kind,name)}
        need((kind,name) in self._inventory and current==expected,'release changed another stored object')
        self._inventory=current

    def _credit(self,manifest,verification,intent,receipt):
        """Fixed lineage/consistency check; never a JSON-to-live-handle factory."""
        base._fields(intent,('schema_version','scope_sha256','transaction_id','binding','manifest','verification',
            'execution_admission_sha256','original_root','original_root_identity','originals','original_epochs',
            'before_aliases','failure_outcome',*base.FLAGS))
        base._fields(receipt,('schema_version','scope_sha256','transaction_id','binding','intent','manifest','verification',
            'execution_admission_sha256','originals','release_completed','original_directory_fsync_completed',
            'hold_directory_fsync_completed','after_aliases',*base.FLAGS))
        tx=manifest['transaction_id'];expected=release_originals(manifest)
        need(tx in self._unreleased and intent['schema_version']==RELEASE_INTENT and receipt['schema_version']==RELEASE_RECEIPT,
             'release state/schema differs')
        need(intent['scope_sha256']==receipt['scope_sha256']==self.scope_sha256 and intent['transaction_id']==receipt['transaction_id']==tx
             and intent['binding']==receipt['binding']==manifest['binding'],'release scope/capture lineage differs')
        need(intent['manifest']==receipt['manifest']==reference(manifest) and
             intent['verification']==receipt['verification']==reference(verification) and receipt['intent']==reference(intent),
             'release archive/verification/intent lineage differs')
        need(intent['originals']==receipt['originals']==expected,'released original identities differ from archives')
        need(intent['failure_outcome']=='UNCERTAIN_UNTIL_DURABLE_RECEIPT' and len(intent['original_epochs'])==7,
             'release uncertainty/epoch record differs')
        for row,epoch in zip(expected,intent['original_epochs'],strict=True):
            need(type(epoch) is list and len(epoch)==8 and (epoch[0],epoch[1],epoch[5])==(row['device'],row['inode'],row['size_bytes']),
                 'release original epoch differs')
            need(os.path.dirname(row['path'])==intent['original_root'],'release original root differs')
            try:os.stat(row['path'],follow_symlinks=False)
            except FileNotFoundError:pass
            else:raise base.Error('completed release original path still exists')
        base.archive.sha(intent['execution_admission_sha256'])
        need(intent['execution_admission_sha256']==receipt['execution_admission_sha256'],'release admission binding differs')
        need(receipt['release_completed'] is receipt['original_directory_fsync_completed'] is receipt['hold_directory_fsync_completed'] is True,
             'release durability incomplete')
        need(all(v[k] is False for v in (intent,receipt) for k in base.FLAGS),'release record grants authority')
        targets={ (r['device'],r['inode']) for r in expected }
        before=intent['before_aliases'];after=receipt['after_aliases']
        for observed in (before,after):
            need(observed['schema_version']=='cpu-prefetch-stage18-original-retirement/1'
                 and observed['checkpoint_binding']==manifest['binding'] and observed['transaction_id']==tx
                 and observed['both_processes_original_aliases_clear'] is True
                 and {(r['device'],r['inode']) for r in observed['targets']}==targets
                 and observed['parent']['original_aliases_observed']==observed['native']['original_aliases_observed']==0,
                 'release alias lineage differs')
            for flag in ('execution_authority','storage_release_authority','checkpoint_ack_authority',
                         'native_waiting_for_checkpoint_verified','original_content_hash_rechecked','process_exit_verified'):
                need(observed[flag] is False,'alias observation grants authority')
        need(before['observed_monotonic_ns']<=after['observed_monotonic_ns']<manifest['binding']['window_end_monotonic_ns'],
             'release observation chronology differs')
        need(before['parent']['pid']==after['parent']['pid'] and before['parent']['start_ticks']==after['parent']['start_ticks']
             and before['native']['pid']==after['native']['pid'] and before['native']['start_ticks']==after['native']['start_ticks'],
             'release process identity differs')
        credits={key:self._workspace_originals[key] for key in targets}
        need(sum(credits.values())<=self._workspace_bytes,'release workspace accounting differs')
        for key in credits:del self._workspace_originals[key]
        self._workspace_bytes-=sum(credits.values());self._unreleased.remove(tx)
        self._released_paths.update(r['path'] for r in expected)


def is_release_store(value):
    # Closed exact types only. Arbitrary subclasses cannot supply a new policy.
    from stage18_demo_store_v1 import Store as DemoStore
    return type(value) in (Store,DemoStore)
