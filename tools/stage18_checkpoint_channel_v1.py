"""Fixed parent-side Stage18 checkpoint transport; no dispatch or admission.

Only a live owned retention result may produce an ACK. The qualified caller owns
the native process, source-pair lifetime, supervisor/watchdog, storage policy and
exact release/window authority. This channel never kills/reaps a native process,
transfers source descriptors, deletes evidence or attests final custody/exit.
"""
import array
from dataclasses import asdict, dataclass
from functools import lru_cache
import json
import os
from pathlib import Path
import select
import socket
import struct
import time

from jsonschema import Draft202012Validator
import stage18_session_archive_v1 as live
from stage17_formal_checkpoint_v1 import PinnedWorker
from stage17_output_registry_v11 import _bound_report

PACKET_LIMIT=8192
REQUEST='cpu-prefetch-stage18-live-checkpoint-request/1'
ACK='cpu-prefetch-stage18-live-checkpoint-ack/1'
SCOPE_FIELDS=tuple('session_id declaration_sha256 exact_request_sha256 program_scope_sha256 '
    'source_bank_report_sha256 window_start_monotonic_ns window_end_monotonic_ns'.split())
CAP_NS=604800000000000


class Error(ValueError):
    def __init__(self,message):
        super().__init__(str(message))
        self.audit=dict(status='FAILED_NO_CHECKPOINT_ACK',reason=str(message)[:2048],
            original_and_partial_evidence_must_be_retained=True,execution_authority=False,
            final_custody_verified=False,raw_release_authority=False)


def need(ok,message):
    if not ok:raise Error('Stage18 checkpoint channel: '+message)


@lru_cache(maxsize=3)
def _validator(kind):
    path=Path(__file__).resolve().parents[1]/'config/schemas/stage18-checkpoint-channel-v1.schema.json'
    with path.open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded wire schema required')
    schema=json.loads(raw);selected={'$schema':schema['$schema'],'$defs':schema['$defs'],'$ref':'#/$defs/'+kind}
    Draft202012Validator.check_schema(selected);return Draft202012Validator(selected)


def _validate(kind,value):need(next(_validator(kind).iter_errors(value),None) is None,'wire '+kind+' differs')


def _copy(value,maximum_bytes,deadline):
    return live.checkpoint._snapshot(value,maximum_bytes,maximum_bytes,deadline)


def create_channel():
    parent,worker=socket.socketpair(socket.AF_UNIX,socket.SOCK_SEQPACKET|socket.SOCK_CLOEXEC)
    try:
        parent.setsockopt(socket.SOL_SOCKET,socket.SO_PASSCRED,1)
        parent.setblocking(False);parent.set_inheritable(False);worker.set_inheritable(False)
        return parent,worker
    except BaseException:
        parent.close();worker.close();raise


@dataclass(frozen=True)
class PendingCheckpoint:
    ordinal: int
    binding: dict
    checkpoint: dict
    native_outcome: dict
    document: dict
    deadline_ns: int
    native_observation: dict


class CheckpointParent:
    _DEMO=False
    def __init__(self,channel,*,worker,original_root,directory_fd,scope,declaration,
                 maximum_checkpoint_bytes,maximum_retention_ns):
        self._channel=None;self._directory_fd=None;self._pending=None
        self._stopped=False;self._failed=False;self._ordinal=0;self._last=None
        try:
            need(type(channel) is socket.socket and type(worker) is PinnedWorker,'actual socket and pinned native required')
            _validate('scope',scope)
            self._scope=_copy(scope,PACKET_LIMIT,scope['window_end_monotonic_ns'])
            need(self._scope['window_end_monotonic_ns']-self._scope['window_start_monotonic_ns']==(345600000000000 if self._DEMO else CAP_NS),'original closed-profile window required')
            for value in (maximum_checkpoint_bytes,maximum_retention_ns):
                live.checkpoint.family.uint(value,'finite channel limit',minimum=1,maximum=2**63-1)
            self._maximum_checkpoint_bytes=maximum_checkpoint_bytes;self._maximum_retention_ns=maximum_retention_ns
            self._window(self._scope['window_end_monotonic_ns'])
            self._declaration=live.phase.tail.inputs.verify(declaration,deadline_ns=self._scope['window_end_monotonic_ns'])
            need(live.checkpoint.family.sha(self._declaration)==self._scope['declaration_sha256'],'exact declaration differs')
            need((self._declaration['schema_version']=='cpu-prefetch-stage18-demo-input-declaration/1') is self._DEMO,'checkpoint entry profile differs')
            need(channel.family==socket.AF_UNIX and channel.getsockopt(socket.SOL_SOCKET,socket.SO_TYPE)==socket.SOCK_SEQPACKET
                 and channel.getsockopt(socket.SOL_SOCKET,socket.SO_PASSCRED)==1,'local credential-bearing seqpacket required')
            self._channel=socket.socket(fileno=os.dup(channel.fileno()));self._channel.set_inheritable(False)
            self._directory_fd=os.dup(directory_fd);os.set_inheritable(self._directory_fd,False)
            self._original_root=live.checkpoint._directory(original_root,'checkpoint root')
            st=os.fstat(self._directory_fd);self._root_identity=(st.st_dev,st.st_ino)
            self._worker=worker
            self._scope_seal=live.checkpoint.family.sha(self._scope)
            self._declaration_seal=live.checkpoint.family.sha(self._declaration)
            self._guard(self._scope['window_end_monotonic_ns'],quiescent=False)
        except BaseException:
            self._stop();self.close();raise

    @property
    def stopped(self):return self._stopped
    @property
    def failed(self):return self._failed
    @property
    def ordinal(self):return self._ordinal
    @property
    def pending(self):
        need(self._pending is not None,'no pending checkpoint')
        p=self._pending
        return PendingCheckpoint(p.ordinal,_copy(p.binding,PACKET_LIMIT,p.deadline_ns),
            _copy(p.checkpoint,PACKET_LIMIT,p.deadline_ns),_copy(p.native_outcome,PACKET_LIMIT,p.deadline_ns),
            _copy(p.document,self._maximum_checkpoint_bytes,p.deadline_ns),p.deadline_ns,
            _copy(p.native_observation,PACKET_LIMIT,p.deadline_ns))

    def _window(self,deadline):
        now=time.monotonic_ns()
        need(type(deadline) is int and (self._last is None or now>=self._last)
             and self._scope['window_start_monotonic_ns']<=now<deadline<=self._scope['window_end_monotonic_ns'],
             'original window/deadline unavailable or expired')
        self._last=now;return now

    def _wait(self,event,deadline):
        remaining=deadline-self._window(deadline);poll=select.poll();poll.register(self._channel,event)
        events=poll.poll(min((remaining+999999)//1000000,2**31-1))
        need(len(events)==1 and events[0][0]==self._channel.fileno() and events[0][1]&event
             and not events[0][1]&(select.POLLERR|select.POLLHUP|select.POLLNVAL),'channel closed, interrupted or timed out')
        self._window(deadline)

    def _guard(self,deadline,*,quiescent=True):
        self._window(deadline)
        need(live.checkpoint.family.sha(self._scope)==self._scope_seal and
             live.checkpoint.family.sha(self._declaration)==self._declaration_seal,'frozen parent metadata changed')
        root=live.checkpoint._directory(self._original_root,'original checkpoint root')
        a=os.fstat(self._directory_fd);b=root.stat(follow_symlinks=False)
        need((a.st_dev,a.st_ino)==(b.st_dev,b.st_ino)==self._root_identity,'original checkpoint directory replaced')
        if quiescent:return self._worker.observe_quiescence()
        self._worker._alive()

    def _stop(self):
        self._stopped=self._failed=True
        if self._channel is not None:
            try:self._channel.shutdown(socket.SHUT_RDWR)
            except OSError:pass

    def close(self):
        self._stopped=True
        channel,fd=self._channel,self._directory_fd
        self._channel=None;self._directory_fd=None
        if channel is not None:
            try:channel.close()
            except OSError:self._failed=True
        if fd is not None:
            try:os.close(fd)
            except OSError:self._failed=True

    def __enter__(self):return self
    def __exit__(self,*unused):self.close()

    def receive(self,*,deadline_ns):
        try:
            need(not self._stopped and self._pending is None and self._ordinal<len(self._declaration['captures']),'stream stopped, pending or exhausted')
            self._guard(deadline_ns,quiescent=False);self._wait(select.POLLIN,deadline_ns)
            raw,controls,flags,_=self._channel.recvmsg(PACKET_LIMIT,socket.CMSG_SPACE(256),socket.MSG_DONTWAIT|socket.MSG_CMSG_CLOEXEC)
            credentials=[];unexpected=False
            for level,kind,data in controls:
                if level==socket.SOL_SOCKET and kind==socket.SCM_CREDENTIALS and len(data)==12:
                    credentials.append(struct.unpack('3i',data))
                else:
                    unexpected=True
                    if level==socket.SOL_SOCKET and kind==socket.SCM_RIGHTS:
                        descriptors=array.array('i');descriptors.frombytes(data[:len(data)//descriptors.itemsize*descriptors.itemsize])
                        for fd in descriptors:os.close(fd)
            need(raw and not flags&(socket.MSG_TRUNC|socket.MSG_CTRUNC) and not unexpected
                 and credentials==[(self._worker.pid,os.geteuid(),os.getegid())],'wrong worker credentials or ancillary data')
            message=live.checkpoint.custody.archive.parse(raw)
            need(live.checkpoint.custody.archive.canonical(message)==raw,'canonical request required');_validate('request',message)
            binding=message['binding'];scope={k:binding[k] for k in SCOPE_FIELDS}
            need(scope==self._scope and binding['execution_ordinal']==self._ordinal,'scope/order differs')
            deadline=message['deadline_monotonic_ns'];now=self._window(deadline)
            need(deadline<=deadline_ns and deadline-now<=self._maximum_retention_ns,'requested retention budget exceeds parent limit')
            row=self._declaration['captures'][self._ordinal]
            need(binding['run_id']==row['run_id'] and binding['warmup_run_id']==row['warmup_run_id']
                 and binding['prospective_capture_sha256']==live.checkpoint.family.sha(row),'prospective capture differs')
            ref=message['checkpoint']
            need(ref['file_name']==f's18-e{self._ordinal}-checkpoint.json' and ref['sha256']==binding['checkpoint_sha256'],'checkpoint binding differs')
            document=_bound_report(self._directory_fd,ref,self._maximum_checkpoint_bytes)
            need(next(live.checkpoint._original_validator(self._declaration).iter_errors(document),None) is None,'original checkpoint differs')
            need(document['execution_ordinal']==self._ordinal and document['declaration_sha256']==self._scope['declaration_sha256']
                 and document['prospective_capture']==row,'original checkpoint/capture identity differs')
            native=message['native_outcome'];need(native['native_complete']==document['native_complete'],'native completion differs')
            if document['native_complete']:
                producer=document['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][1]['producer']
                need(native==dict(native_complete=True,measurement_offered=producer['attempted'],measurement_accepted=producer['accepted'],measurement_full=producer['full']),'native original counts differ')
            observation=self._guard(deadline)
            self._pending=PendingCheckpoint(self._ordinal,_copy(binding,PACKET_LIMIT,deadline),
                _copy(ref,PACKET_LIMIT,deadline),_copy(native,PACKET_LIMIT,deadline),
                _copy(document,self._maximum_checkpoint_bytes,deadline),deadline,observation)
            self._pending_seal=self._seal_pending()
            return self.pending
        except BaseException as error:
            self._stop()
            if isinstance(error,(KeyboardInterrupt,SystemExit,GeneratorExit,Error)):raise
            raise Error(str(error)) from error

    def _seal_pending(self):
        p=self._pending
        return live.checkpoint.family.sha(dict(ordinal=p.ordinal,binding=p.binding,checkpoint=p.checkpoint,
            native_outcome=p.native_outcome,document=p.document,deadline_ns=p.deadline_ns,native_observation=p.native_observation))

    def acknowledge(self,retained,*,deadline_ns):
        try:
            import stage18_live_retention_v1 as retention
            need(not self._stopped and self._pending is not None,'no live pending checkpoint')
            p=self._pending;need(self._seal_pending()==self._pending_seal,'pending checkpoint mutated')
            need(type(retained) is retention.RetainedCapture,'actual owned local-retention result required')
            need(deadline_ns==p.deadline_ns,'original retention deadline cannot change')
            self._guard(deadline_ns);facts=retained.snapshot()
            need(facts.binding==p.binding and facts.deadline_ns==p.deadline_ns
                 and facts.original_root==self._original_root and tuple(facts.original_root_identity)==self._root_identity,
                 'retention belongs to a different checkpoint/root/deadline')
            outcome=asdict(facts.outcome)
            need(outcome==p.native_outcome,'independent raw/native facts differ')
            need(facts.primary_gate in ('PASS','FAIL','UNRESOLVED'),'missing primary gate')
            ref=asdict(facts.receipt)
            need(ref['file_name']==f's18-e{p.ordinal}-live-retention.json','retention receipt ordinal differs')
            packet=dict(schema_version=ACK,binding=p.binding,deadline_monotonic_ns=p.deadline_ns,status='RETAINED_AND_ANALYZED',
                receipt=ref,analyzed_capture=outcome,primary_gate=facts.primary_gate,execution_authority=False,
                final_custody_verified=False,raw_release_authority=False)
            _validate('ack',packet);raw=live.checkpoint.custody.archive.canonical(packet)
            need(len(raw)<=PACKET_LIMIT,'acknowledgement exceeds fixed bound')
            retained._check();self._guard(deadline_ns);self._wait(select.POLLOUT,deadline_ns)
            need(self._channel.send(raw,socket.MSG_DONTWAIT|socket.MSG_NOSIGNAL)==len(raw),'acknowledgement not sent atomically')
            self._ordinal+=1;self._pending=None
            self._stopped=self._ordinal==len(self._declaration['captures']) or outcome['measurement_full']!=0 or (facts.primary_gate=='FAIL' and self._declaration['schema_version']!='cpu-prefetch-stage18-demo-input-declaration/1')
            return packet
        except BaseException as error:
            self._stop()
            if isinstance(error,(KeyboardInterrupt,SystemExit,GeneratorExit,Error)):raise
            raise Error(str(error)) from error
