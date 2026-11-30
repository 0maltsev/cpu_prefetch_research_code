"""Bounded cold joined stream; provisional until both sources/target verify fully."""
import base64
import ctypes
import fcntl
import hashlib
import os
import re
import struct

import stage18_join_reconstruction_v1 as original

PROFILE='STAGE18-JOINED-FROM-S180-PRIMARY-NATIVE-v1'
Error=original.ReconstructionError
MAX_BLOCK=4*1024**2


def need(value,message):
    if not value:raise Error(message)


class _Batch(ctypes.Structure):
    _fields_=[('producer',ctypes.c_void_p),('producer_bytes',ctypes.c_size_t),
        ('consumer',ctypes.c_void_p),('consumer_bytes',ctypes.c_size_t),
        ('prefix',ctypes.c_void_p),('prefix_bytes',ctypes.c_size_t),
        ('output',ctypes.c_void_p),('output_bytes',ctypes.c_size_t),
        ('first_offered',ctypes.c_uint64),('first_accepted',ctypes.c_uint64),
        ('used_producer',ctypes.c_uint64),('used_consumer',ctypes.c_uint64),('written',ctypes.c_uint64)]


class _Cursor:
    def __init__(self,blocks,width,expected):
        self.blocks=iter(blocks);self.width=width;self.expected=expected
        self.data=b'';self.offset=0;self.received=self.consumed=0;self.finished=False
        self.owner=None;self.pointer=None

    def ensure(self,deadline):
        original._before(deadline)
        if self.offset<len(self.data):return True
        if self.finished:return False
        try:data=next(self.blocks)
        except StopIteration:
            self.finished=True
            need(self.received==self.expected,'primary stream incomplete')
            self.data=b'';self.offset=0;self.owner=None;self.pointer=None
            return False
        need(type(data) is bytes and 0<len(data)<=MAX_BLOCK and len(data)%self.width==0
             and len(data)//self.width<=8192,'bounded whole primary rows required')
        self.received+=len(data)//self.width
        need(self.received<=self.expected,'primary stream exceeds expected count')
        self.data=data;self.offset=0;self.owner=ctypes.c_char_p(data)
        self.pointer=ctypes.cast(self.owner,ctypes.c_void_p).value
        return True

    def size(self):return len(self.data)-self.offset
    def address(self):return self.pointer+self.offset if self.pointer is not None else None
    def advance(self,rows):
        need(0<=rows<=self.size()//self.width,'native progress exceeds input')
        self.offset+=rows*self.width;self.consumed+=rows


class NativeJoiner:
    PROFILE=PROFILE

    def __init__(self,encoded,size_bytes,sha256):
        need(type(encoded) is bytes and len(encoded)<=(1024**2*5+3)//4
             and type(size_bytes) is int and 0<size_bytes<=1024**2
             and type(sha256) is str and re.fullmatch('[0-9a-f]{64}',sha256),'join image binding')
        raw=base64.b85decode(encoded)
        need(len(raw)==size_bytes and raw[:4]==b'\x7fELF' and hashlib.sha256(raw).hexdigest()==sha256,'join image bytes differ')
        fd=os.memfd_create('stage18-cold-join',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING);library=None
        try:
            view=memoryview(raw)
            while view:
                n=os.write(fd,view);need(n>0,'join image short write');view=view[n:]
            os.fchmod(fd,0o500)
            seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
            fcntl.fcntl(fd,fcntl.F_ADD_SEALS,seals)
            need(fcntl.fcntl(fd,fcntl.F_GET_SEALS)&seals==seals,'join image not sealed')
            library=ctypes.CDLL(f'/proc/self/fd/{fd}',mode=os.RTLD_LOCAL|os.RTLD_NOW)
            layout=library.cpu_prefetch_stage18_join_abi_v1
            layout.argtypes=(ctypes.c_size_t,);layout.restype=ctypes.c_size_t
            expected=[ctypes.sizeof(_Batch)]+[getattr(_Batch,name).offset for name,_ in _Batch._fields_]
            need(all(layout(i)==v for i,v in enumerate(expected)),'join ABI layout differs')
            function=library.cpu_prefetch_stage18_join_v1
            function.argtypes=(ctypes.POINTER(_Batch),);function.restype=ctypes.c_int
        except BaseException as error:
            if library is not None:
                import _ctypes
                _ctypes.dlclose(library._handle)
            os.close(fd)
            if isinstance(error,AttributeError):raise Error('join image lacks ABI') from error
            raise
        self.descriptor,self.library,self._join=fd,library,function
        self.image_sha256=sha256

    def reconstruct(self,producer_blocks,consumer_blocks,*,run_id,offered_count,accepted_count,deadline_ns):
        original._before(deadline_ns)
        need(type(run_id) is str and 0<len(run_id)<=4096,'bounded run identity required')
        encoded=run_id.encode('utf-8');need(len(encoded)<=4096,'run identity byte bound')
        for count in (offered_count,accepted_count):
            need(type(count) is int and 0<=count<(1<<64),'exact uint64 count required')
        need(accepted_count<=offered_count,'accepted exceeds offered')
        prefix_size,pw,cw,jw=original.row_layout(run_id)
        prefix=struct.pack('<I',len(encoded))+encoded+bytes(prefix_size-4-len(encoded))
        prefix_owner=ctypes.c_char_p(prefix);prefix_pointer=ctypes.cast(prefix_owner,ctypes.c_void_p).value
        p=_Cursor(producer_blocks,pw,offered_count);c=_Cursor(consumer_blocks,cw,accepted_count)
        capacity=min(4096,MAX_BLOCK//jw)*jw;output=ctypes.create_string_buffer(capacity);used=0
        while p.ensure(deadline_ns):
            c.ensure(deadline_ns)
            batch=_Batch(p.address(),p.size(),c.address(),c.size(),prefix_pointer,prefix_size,
                ctypes.addressof(output)+used,capacity-used,p.consumed,c.consumed,0,0,0)
            status=self._join(ctypes.byref(batch));original._before(deadline_ns)
            need(status==0,'native joined record/geometry reconciliation failed')
            need(batch.used_consumer==batch.written and batch.used_producer>=batch.used_consumer
                 and batch.written<=(capacity-used)//jw,'native joined progress differs')
            need(batch.used_producer>0,'unmatched/incomplete primary streams')
            p.advance(batch.used_producer);c.advance(batch.used_consumer);used+=batch.written*jw
            if used==capacity:
                yield output.raw
                used=0
        need(not c.ensure(deadline_ns) and p.consumed==offered_count and c.consumed==accepted_count,
             'unmatched/incomplete primary streams')
        original._before(deadline_ns)
        if used:yield ctypes.string_at(ctypes.addressof(output),used)
