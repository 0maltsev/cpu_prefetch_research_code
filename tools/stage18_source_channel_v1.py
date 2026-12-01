"""D438 sealed source loans; cold preparation only, with no execution authority.

The observer is borrowed. The caller retains process supervision, termination
and reaping. This separate channel never carries D437 checkpoints.
"""
import array
import hashlib
import os
from pathlib import Path
import select
import socket
import struct
import time

import stage18_checkpoint_channel_v1 as checkpoint
import stage18_pilot_owned_sources_v1 as sources
from stage17_formal_checkpoint_v1 import PinnedWorker

PACKET_LIMIT=16384
REQUEST='cpu-prefetch-stage18-source-request/1'
OFFER='cpu-prefetch-stage18-source-offer/1'
LOADED='cpu-prefetch-stage18-source-loaded/1'
RELEASED='cpu-prefetch-stage18-source-released/1'
SCOPE_FIELDS=checkpoint.SCOPE_FIELDS
IDENTITY_FIELDS=('execution_ordinal','run_id','warmup_run_id','prospective_capture_sha256')
CAP_NS=checkpoint.CAP_NS
archive=sources.archive


class Error(ValueError):
    def __init__(self,message):
        super().__init__(str(message))
        self.audit=dict(status='FAILED_NO_SOURCE_RELEASE',reason=str(message)[:2048],
            original_and_partial_evidence_must_be_retained=True,execution_authority=False,
            measurement_authority=False,hardware_access_performed=False,native_exit_verified=False)


def need(ok,message):
    if not ok:raise Error('Stage18 source channel: '+message)


def _fields(value,fields):
    need(type(value) is dict and set(value)==set(fields),'exact wire fields required')


def _uint(value,label,minimum=0):
    need(type(value) is int and minimum<=value<=2**64-1,label+' requires bounded integer')
    return value


create_channel=checkpoint.create_channel


class SourceParent:
    _DEMO=False
    def __init__(self,channel,*,worker,owner,declaration,scope,maximum_loading_ns):
        self._channel=None;self._stopped=False;self._failed=False;self._ordinal=0
        self._last=None;self._serving=False;self._diagnostics=[]
        try:
            need(type(channel) is socket.socket and type(worker) is PinnedWorker
                 and type(owner) is sources._Owner,'actual socket, pinned worker and source owner required')
            checkpoint._validate('scope',scope)
            self._scope=checkpoint._copy(scope,PACKET_LIMIT,scope['window_end_monotonic_ns'])
            need(self._scope['window_end_monotonic_ns']-self._scope['window_start_monotonic_ns']==(345600000000000 if self._DEMO else CAP_NS),
                 'original closed-profile window required')
            self._maximum_loading_ns=_uint(maximum_loading_ns,'finite loading limit',1)
            self._window(self._scope['window_end_monotonic_ns'])
            self._declaration=sources.inputs.verify(declaration,deadline_ns=self._scope['window_end_monotonic_ns'])
            need(sources.layouts._demo(self._declaration) is self._DEMO and owner._demo is self._DEMO,'source entry profile differs')
            need(sources.layouts.sha(self._declaration)==self._scope['declaration_sha256']==owner._declaration_sha
                 and self._scope['source_bank_report_sha256']==owner._report_sha,'original owner/declaration/bank differs')
            need(channel.family==socket.AF_UNIX
                 and channel.getsockopt(socket.SOL_SOCKET,socket.SO_TYPE)==socket.SOCK_SEQPACKET
                 and channel.getsockopt(socket.SOL_SOCKET,socket.SO_PASSCRED)==1,
                 'local credential-bearing seqpacket required')
            # socket(fileno=...) does not own the original, even on failure.
            fd=os.dup(channel.fileno())
            try:self._channel=socket.socket(fileno=fd)
            except BaseException:os.close(fd);raise
            self._channel.set_inheritable(False)
            self._worker=worker;self._owner=owner
            self._scope_seal=sources.layouts.sha(self._scope)
            self._declaration_seal=sources.layouts.sha(self._declaration)
            self._guard(self._scope['window_end_monotonic_ns'])
        except BaseException:
            self._stop();raise

    @property
    def stopped(self):return self._stopped
    @property
    def failed(self):return self._failed
    @property
    def ordinal(self):return self._ordinal
    @property
    def diagnostics(self):return tuple(self._diagnostics)

    def _diagnostic(self,error):
        if len(self._diagnostics)<8:self._diagnostics.append(str(error)[:2048])

    def _window(self,deadline):
        now=time.monotonic_ns()
        need(type(deadline) is int and (self._last is None or now>=self._last)
             and self._scope['window_start_monotonic_ns']<=now<deadline<=self._scope['window_end_monotonic_ns'],
             'original window/deadline unavailable or expired')
        self._last=now;return now

    def _guard(self,deadline):
        self._window(deadline)
        need(sources.layouts.sha(self._scope)==self._scope_seal
             and sources.layouts.sha(self._declaration)==self._declaration_seal,'frozen parent metadata changed')
        self._owner._check();self._worker._alive()

    def _wait(self,event,deadline):
        remaining=deadline-self._window(deadline)
        poll=select.poll();poll.register(self._channel,event)
        events=poll.poll(min((remaining+999999)//1000000,2**31-1))
        need(len(events)==1 and events[0][0]==self._channel.fileno() and events[0][1]&event
             and not events[0][1]&(select.POLLERR|select.POLLHUP|select.POLLNVAL),
             'channel closed, interrupted or timed out')
        self._window(deadline)

    def _receive(self,deadline):
        self._wait(select.POLLIN,deadline)
        raw,controls,flags,_=self._channel.recvmsg(PACKET_LIMIT,socket.CMSG_SPACE(256),
            socket.MSG_DONTWAIT|socket.MSG_CMSG_CLOEXEC)
        credentials=[];unexpected=False
        for level,kind,data in controls:
            if level==socket.SOL_SOCKET and kind==socket.SCM_CREDENTIALS and len(data)==12:
                credentials.append(struct.unpack('3i',data))
            else:
                unexpected=True
                if level==socket.SOL_SOCKET and kind==socket.SCM_RIGHTS:
                    descriptors=array.array('i')
                    descriptors.frombytes(data[:len(data)//descriptors.itemsize*descriptors.itemsize])
                    for fd in descriptors:
                        try:os.close(fd)
                        except OSError as error:self._diagnostic(error)
        need(raw and not flags&(socket.MSG_TRUNC|socket.MSG_CTRUNC) and not unexpected
             and credentials==[(self._worker.pid,os.geteuid(),os.getegid())],
             'wrong worker credentials or ancillary data')
        message=archive.parse_json(raw)
        need(archive.canonical(message)==raw,'canonical source packet required')
        return message

    def _send(self,packet,deadline,descriptors=()):
        raw=archive.canonical(packet)
        need(len(raw)<=PACKET_LIMIT,'packet exceeds fixed bound')
        self._wait(select.POLLOUT,deadline)
        controls=[(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array('i',descriptors))] if descriptors else []
        need(self._channel.sendmsg([raw],controls,socket.MSG_DONTWAIT|socket.MSG_NOSIGNAL)==len(raw),
             'packet not sent atomically')
        self._window(deadline)
        return raw

    def _remote_release(self,rows,deadline):
        self._guard(deadline)
        observation=self._worker.observe_quiescence()
        physical={(r['device'],r['inode']) for r in rows}
        # Fail closed on unreadable/racing entries; a packet's closed assertion
        # cannot establish the pinned process's actual descriptor lifetime.
        for path in Path(f'/proc/{self._worker.pid}/fd').iterdir():
            self._window(deadline)
            info=path.stat()
            need((info.st_dev,info.st_ino) not in physical,'worker retains a transferred source descriptor alias')
        need(self._worker.observe_quiescence()==observation,'worker changed during descriptor observation')
        self._guard(deadline)
        return observation

    def _pair_offer(self,pair,binding,maximum,deadline):
        native,fds=pair.native_input(deadline_ns=deadline)
        need(type(pair) is sources._Pair and pair._owner is self._owner and len(fds)==2,
             'actual original source pair required')
        maximum=min(maximum,self._owner._vector)
        rows=[];loaded=[]
        for phase,row,fd in zip(('warmup','measurement'),native['sources'],fds,strict=True):
            need(row['phase']==phase and row['descriptor']==fd,'source phase/order differs')
            info=os.fstat(fd);offset=os.lseek(fd,0,os.SEEK_CUR)
            count=_uint(row['offered_count'],'original offered count')
            need(info.st_size==count*8,'actual source count/extent differs')
            first=last=None
            if count:
                first=struct.unpack('>Q',os.pread(fd,8,0))[0]
                last=struct.unpack('>Q',os.pread(fd,8,(count-1)*8))[0]
                need(row['origin_ticks']<=first<=last<row['horizon_ticks'],'actual source endpoints outside window')
            copied={k:v for k,v in row.items() if k!='descriptor'}
            copied.update(device=info.st_dev,inode=info.st_ino,size_bytes=info.st_size,offset_bytes=offset)
            rows.append(copied)
            loaded.append(dict(copied,loaded_count=count,first_deadline=first,last_deadline=last,descriptor_closed=True))
        w,m=(r['offered_count'] for r in rows)
        need(max(16*w,8*w+16*m)<=maximum,'actual peak vector loading exceeds selected budget')
        offer=dict(schema_version=OFFER,binding=binding,maximum_vector_bytes=maximum,
            deadline_monotonic_ns=deadline,block_ordinal=native['block_ordinal'],context_ordinal=native['context_ordinal'],
            sources=rows,execution_authority=False)
        pair._check();self._guard(deadline)
        return offer,loaded,fds

    def serve(self,*,deadline_ns):
        lease=None;pair=None;attempted=False;remote_released=False
        try:
            need(not self._stopped and not self._serving and self._ordinal<len(self._declaration['captures']),'stream stopped, busy or exhausted')
            self._serving=True;self._guard(deadline_ns)
            need(self._owner._active is None and not self._owner._held,'original owner already has an active pair')
            request=self._receive(deadline_ns)
            _fields(request,('schema_version','binding','maximum_vector_bytes','deadline_monotonic_ns','execution_authority'))
            need(request['schema_version']==REQUEST and request['execution_authority'] is False,'source request scope differs')
            binding=request['binding'];_fields(binding,(*SCOPE_FIELDS,*IDENTITY_FIELDS))
            row=self._declaration['captures'][self._ordinal]
            expected=dict(self._scope,execution_ordinal=self._ordinal,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],
                prospective_capture_sha256=sources.layouts.sha(row))
            need(archive.canonical(binding)==archive.canonical(expected),'scope/order/prospective capture differs')
            maximum=_uint(request['maximum_vector_bytes'],'native vector budget',1)
            deadline=_uint(request['deadline_monotonic_ns'],'original loading deadline',1)
            now=self._window(deadline)
            need(deadline<=deadline_ns and deadline-now<=self._maximum_loading_ns,'requested loading budget exceeds parent limit')
            self._guard(deadline)
            lease=self._owner.pair_for_capture(self._ordinal,deadline_ns=deadline)
            pair=lease.__enter__()
            offer,loaded,fds=self._pair_offer(pair,binding,maximum,deadline)
            # A failed/short sendmsg can already have delivered remote handles.
            attempted=True
            raw=self._send(offer,deadline,fds)
            transfer=hashlib.sha256(raw).hexdigest()
            message=self._receive(deadline)
            expected_loaded=dict(schema_version=LOADED,binding=binding,deadline_monotonic_ns=deadline,
                transfer_sha256=transfer,sources=loaded,execution_authority=False)
            need(archive.canonical(message)==archive.canonical(expected_loaded),'loaded source fields/counts/endpoints differ')
            pair._check()
            for fd,source in zip(fds,offer['sources'],strict=True):
                need(os.lseek(fd,0,os.SEEK_CUR)==source['offset_bytes'],'worker changed original source offsets')
            observation=self._remote_release(offer['sources'],deadline)
            pair._check()
            for fd,source in zip(fds,offer['sources'],strict=True):
                need(os.lseek(fd,0,os.SEEK_CUR)==source['offset_bytes'],'worker changed original source offsets')
            remote_released=True
            # Retire the context exactly once, including when __exit__ fails.
            closing,lease=lease,None
            closing.__exit__(None,None,None)
            self._guard(deadline)
            need(self._owner._active is None and not self._owner._held,'source owner did not release its pair')
            released=dict(schema_version=RELEASED,binding=binding,deadline_monotonic_ns=deadline,
                transfer_sha256=transfer,source_pair_released=True,execution_authority=False)
            self._send(released,deadline)
            proof=dict(schema_version='cpu-prefetch-stage18-source-transfer-proof/1',binding=binding,
                deadline_monotonic_ns=deadline,transfer_sha256=transfer,maximum_vector_bytes=offer['maximum_vector_bytes'],
                sources=loaded,source_pair_released=True,remote_descriptor_release_verified=True,
                native_observation=observation,execution_authority=False,phase18_authority=False,
                hardware_access_performed=False,hardware_state_verified=False,measurement_authority=False,
                native_capture_executed=False,native_exit_verified=False,resource_admission_performed=False)
            need(len(archive.canonical(proof))<=PACKET_LIMIT,'bounded transfer proof required')
            self._ordinal+=1;self._stopped=self._ordinal==len(self._declaration['captures'])
            return proof
        except BaseException as error:
            self._diagnostic(error)
            if pair is not None and attempted and not remote_released:
                try:self._owner._invalidate_remote_transfer(pair)
                except BaseException as secondary:self._diagnostic(secondary)
            if lease is not None and pair is not None:
                try:lease.__exit__(type(error),error,error.__traceback__)
                except BaseException as secondary:
                    if secondary is not error:self._diagnostic(secondary)
            self._stop()
            if isinstance(error,(KeyboardInterrupt,SystemExit,GeneratorExit,Error)):raise
            raise Error(str(error)) from error
        finally:self._serving=False

    def _stop(self):
        self._stopped=self._failed=True
        if self._channel is not None:
            try:self._channel.shutdown(socket.SHUT_RDWR)
            except OSError:pass
        self.close()

    def close(self):
        self._stopped=True
        channel,self._channel=self._channel,None
        if channel is not None:
            try:channel.close()
            except OSError as error:self._failed=True;self._diagnostic(error)

    def __enter__(self):return self
    def __exit__(self,*unused):self.close()
