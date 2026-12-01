"""D449 release-backed ACK; no production admission issuer or native dispatch.

Receive the unchanged authenticated v1 request while its originals still exist.
Only an actual owned D447 release completion can answer with the separate v2 ACK.
Finish bounded Store work and source/replay cleanup before acknowledgement.
"""
from functools import lru_cache
import json
from pathlib import Path
import select
import socket

from jsonschema import Draft202012Validator
import stage18_checkpoint_channel_v1 as prior
import stage18_pilot_release_v1 as release

ACK='cpu-prefetch-stage18-live-checkpoint-ack/2'
need=prior.need
Error=prior.Error


@lru_cache(maxsize=1)
def _validator():
    raw=(Path(__file__).resolve().parents[1]/'config/schemas/stage18-checkpoint-channel-v2.schema.json').read_bytes()
    need(len(raw)<=1024**2,'bounded v2 wire schema required')
    schema=json.loads(raw);selected=dict(schema,**{'$ref':'#/$defs/ack'})
    selected.pop('oneOf');Draft202012Validator.check_schema(selected)
    return Draft202012Validator(selected)


class CheckpointParent(prior.CheckpointParent):
    def __init__(self,channel,*,store,execution_admission_sha256,**kwargs):
        # Set the base's cleanup state before any validation can fail.
        self._channel=None;self._directory_fd=None;self._pending=None
        self._stopped=self._failed=False
        try:
            need(release.storage.is_release_store(store),'actual release-capable Store required')
            store._guard();release.base.archive.sha(execution_admission_sha256)
            self._store=store;self._store_scope_sha256=store.scope_sha256
            self._execution_admission_sha256=execution_admission_sha256
            super().__init__(channel,**kwargs)
            need(self._scope==store.scope['binding_scope'],'Store/checkpoint scope differs')
        except BaseException:self._stop();self.close();raise

    def _released(self,completed,deadline):
        need(not self._stopped and self._pending is not None,'no live pending checkpoint')
        p=self._pending
        need(self._seal_pending()==self._pending_seal,'pending checkpoint mutated')
        need(type(completed) is release.ReleasedCapture,'actual owned release completion required')
        need(completed._store is self._store and completed._admission._worker is self._worker,
             'release Store or pinned native owner differs')
        need(self._store._operation_limits is None and not self._store._busy
             and self._store._pending is None and not self._store._unreleased,
             'finish bounded Store operation before ACK')
        need(deadline==p.deadline_ns,'original retention deadline cannot change')
        self._guard(deadline);facts=completed.snapshot()
        need(facts['binding']==p.binding and facts['deadline_monotonic_ns']==p.deadline_ns
             and facts['original_root']==str(self._original_root)
             and tuple(facts['original_root_identity'])==self._root_identity,
             'release belongs to a different checkpoint/root/deadline')
        need(facts['store_scope_sha256']==self._store_scope_sha256==self._store.scope_sha256
             and facts['execution_admission_sha256']==self._execution_admission_sha256,
             'release Store/admission binding differs')
        need(facts['outcome']==p.native_outcome,'independent raw/native facts differ')
        need(facts['primary_gate'] in ('PASS','FAIL','UNRESOLVED'),'missing primary gate')
        need(facts['working_copy_release_completed'] is facts['workspace_credit_committed'] is True,
             'release/credit incomplete')
        return facts

    def acknowledge(self,completed,*,deadline_ns):
        try:
            facts=self._released(completed,deadline_ns);p=self._pending
            packet=dict(schema_version=ACK,binding=p.binding,deadline_monotonic_ns=p.deadline_ns,
                status='ENCODED_ANALYZED_AND_RELEASED',receipt=facts['release_receipt'],
                analyzed_capture=facts['outcome'],primary_gate=facts['primary_gate'],
                transaction_id=facts['transaction_id'],store_scope_sha256=facts['store_scope_sha256'],
                execution_admission_sha256=facts['execution_admission_sha256'],
                working_copy_release_completed=True,workspace_credit_committed=True,
                execution_authority=False,final_custody_verified=False,raw_release_authority=False)
            need(next(_validator().iter_errors(packet),None) is None,'wire v2 acknowledgement differs')
            raw=release.base.archive.canonical(packet);need(len(raw)<=prior.PACKET_LIMIT,'ACK exceeds fixed bound')
            self._wait(select.POLLOUT,deadline_ns)
            need(self._released(completed,deadline_ns)==facts,'live completion changed before ACK')
            need(self._channel.send(raw,socket.MSG_DONTWAIT|socket.MSG_NOSIGNAL)==len(raw),
                 'acknowledgement not sent atomically')
            self._ordinal+=1;self._pending=None
            self._stopped=self._ordinal==len(self._declaration['captures']) or facts['outcome']['measurement_full']!=0 or (facts['primary_gate']=='FAIL' and self._declaration['schema_version']!='cpu-prefetch-stage18-demo-input-declaration/1')
            return packet
        except BaseException as error:
            self._stop()
            if isinstance(error,(KeyboardInterrupt,SystemExit,GeneratorExit,Error)):raise
            raise Error(str(error)) from error
