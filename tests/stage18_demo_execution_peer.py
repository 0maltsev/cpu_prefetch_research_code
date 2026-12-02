"""Test-only constructed first capture, no hardware or measurement operations.

This separate Python image emulates the native entry/source/checkpoint wire
boundary. Its production-shaped carrier fields are not physical evidence.
"""
import array
import fcntl
import hashlib
import json
import os
from pathlib import Path
import select
import socket
import struct
import sys
import time


def canonical(value):return json.dumps(value,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def need(ok):
    if not ok:raise ValueError('SOFTWARE peer protocol mismatch')


def receive(channel,parent):
    raw,ancillary,flags,_=channel.recvmsg(16384,socket.CMSG_SPACE(256),socket.MSG_CMSG_CLOEXEC)
    need(raw and not flags&(socket.MSG_TRUNC|socket.MSG_CTRUNC))
    credentials=[];fds=[]
    for level,kind,data in ancillary:
        need(level==socket.SOL_SOCKET)
        if kind==socket.SCM_CREDENTIALS:credentials.append(struct.unpack('3i',data))
        elif kind==socket.SCM_RIGHTS:
            a=array.array('i');a.frombytes(data);fds.extend(a)
        else:need(False)
    need(credentials==[(parent,os.geteuid(),os.getegid())])
    value=json.loads(raw);need(canonical(value)==raw);return value,fds


def publish(root,name,raw):
    fd=os.open(root/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o400)
    try:
        view=memoryview(raw)
        while view:
            n=os.write(fd,view);need(n>0);view=view[n:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def main():
    fixture=json.loads(Path(sys.argv[1]).read_bytes())
    request=json.loads(os.pread(int(sys.argv[2]),64*1024**2,0));context=json.loads(os.pread(int(sys.argv[3]),1024**2,0))
    root=Path(fixture['output']);parent=context['channels']['controller_pid']
    channels={k:socket.socket(fileno=context['channels'][k+'_descriptor']) for k in ('source','checkpoint','start')}
    for channel in channels.values():channel.setsockopt(socket.SOL_SOCKET,socket.SO_PASSCRED,1)
    entry=dict(fixture['entry'],observed_native_pid=os.getpid())
    publish(root,'s18-native-worker-entry.json',canonical(entry))
    time.sleep(.05) # Exercise the native POLLIN|POLLHUP acceptance boundary.
    poll=select.poll();poll.register(channels['start'],select.POLLIN)
    events=poll.poll(max(1,(context['startup_deadline_monotonic_ns']-time.monotonic_ns())//1000000));need(len(events)==1 and events[0][1]&select.POLLIN
        and not events[0][1]&(select.POLLERR|select.POLLHUP|select.POLLNVAL))
    grant,fds=receive(channels['start'],parent);need(not fds)
    need(grant==dict(schema_version='cpu-prefetch-stage18-native-start-grant/1',program_scope_sha256=digest(context['program_scope']),
        native_pid=os.getpid(),deadline_monotonic_ns=context['startup_deadline_monotonic_ns'],execution_admitted=True))
    need(time.monotonic_ns()<grant['deadline_monotonic_ns'])
    if fixture['mode']=='exit_after_grant':return 1
    scope=request['session']['scope'];row=request['session']['declaration']['captures'][0]
    def source_transfer(row,ordinal):
        identity=dict(execution_ordinal=ordinal,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],prospective_capture_sha256=digest(row))
        binding=dict(scope,**identity);budgets=request['session']['budgets'];deadline=time.monotonic_ns()+budgets['source_loading_ns']
        packet=dict(schema_version='cpu-prefetch-stage18-source-request/1',binding=binding,
            maximum_vector_bytes=budgets['maximum_vector_bytes'],deadline_monotonic_ns=deadline,execution_authority=False)
        channels['source'].send(canonical(packet));offer,fds=receive(channels['source'],parent);need(len(fds)==2)
        loaded=[]
        for fd,source in zip(fds,offer['sources'],strict=True):
            info=os.fstat(fd);need(info.st_size==source['size_bytes']==8*source['offered_count'])
            seals=fcntl.fcntl(fd,fcntl.F_GET_SEALS);need(seals&15==15)
            raw=os.pread(fd,info.st_size,0);count=source['offered_count']
            loaded.append(dict(source,loaded_count=count,first_deadline=struct.unpack('>Q',raw[:8])[0] if count else None,
                last_deadline=struct.unpack('>Q',raw[-8:])[0] if count else None,descriptor_closed=True))
            os.close(fd)
        transfer=digest(offer)
        channels['source'].send(canonical(dict(schema_version='cpu-prefetch-stage18-source-loaded/1',binding=binding,
            deadline_monotonic_ns=deadline,transfer_sha256=transfer,sources=loaded,execution_authority=False)))
        released,fds=receive(channels['source'],parent);need(not fds and released['source_pair_released'] is True)
        return binding,deadline
    budgets=request['session']['budgets']
    binding,deadline=source_transfer(row,0)
    for source in Path(fixture['originals']).iterdir():publish(root,source.name,source.read_bytes())
    until=deadline+sum(budgets[k] for k in ('worker_ns','checkpoint_ns','feedback_ns'))
    binding['checkpoint_sha256']=fixture['checkpoint']['sha256']
    packet=dict(schema_version='cpu-prefetch-stage18-live-checkpoint-request/1',binding=binding,
        checkpoint={k:fixture['checkpoint'][k] for k in ('file_name','size_bytes','sha256')},native_outcome=fixture['native_outcome'],deadline_monotonic_ns=until,
        execution_authority=False)
    channels['checkpoint'].send(canonical(packet));ack,fds=receive(channels['checkpoint'],parent)
    need(not fds and ack['working_copy_release_completed'] is ack['workspace_credit_committed'] is True)
    need(all(not (root/name).exists() for name in fixture['original_names']))
    if fixture['mode']=='delayed_second_source':
        time.sleep(.2)
        source_transfer(request['session']['declaration']['captures'][1],1)
        return 1
    full=fixture['native_outcome']['measurement_full']!=0
    summary=dict(schema_version='cpu-prefetch-stage18-native-worker-return/1',stop=8 if full else 1,
        attempted=1,completed=0 if full else 1,retained=1,analyzed=1,restoration_verified=True,cleanup_verified=True,
        final_publication_succeeded=True,synthetic_test_only=False,native_process_exit_verified=False,
        final_custody_verified=False,execution_authority=False)
    print(canonical(summary).decode(),flush=True)
    return 1 if full else 0


if __name__=='__main__':
    try:sys.exit(main())
    except Exception as error:
        print('SOFTWARE execution peer: '+str(error),file=sys.stderr);sys.exit(2)
