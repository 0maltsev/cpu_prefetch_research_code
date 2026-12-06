"""Offline candidate: exact input hash, bounded metadata and disk-backed arrays.

All limits are explicit engineering inputs. Scratch bytes bound logical spool
payload, not filesystem metadata/allocation overhead or process RSS. This does
not validate a scientific control schema, qualify a writer or authorize a run.
Scratch is ephemeral; original authoritative bytes must remain retained.
The legacy resident-node ceiling remains the default; a qualified caller may
freeze a different explicit resident_nodes quota without changing wire bytes.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import tempfile
import time

BLOCK=65536
MAX_NODES=10_000_000
MAX_TEXT=256*1024**2
MAX_TOKEN=1024**2
DELIMITER=re.compile(r'[,\]\s]')
INTEGER=re.compile(r'-?(?:0|[1-9][0-9]*)\Z')


class Error(ValueError):pass


def need(condition,message):
    if not condition:raise Error('Stage18 control reader: '+message)


def bounded(value,label,minimum=0):
    need(type(value) is int and minimum<=value<(1<<63),label+' requires explicit bounded integer')


@dataclass(frozen=True)
class Limits:
    input_bytes:int
    scratch_bytes:int
    page_arrays:int
    drain_row_bytes:int
    deadline_ns:int
    resident_nodes:int=MAX_NODES

    def __post_init__(self):
        for key in ('input_bytes','scratch_bytes','page_arrays','drain_row_bytes','deadline_ns'):
            bounded(getattr(self,key),key,0 if key in ('scratch_bytes','page_arrays') else 1)
        bounded(self.resident_nodes,'resident metadata nodes',1)

    def before(self):need(time.monotonic_ns()<self.deadline_ns,'deadline expired')


def stamp(file):
    s=os.fstat(file.fileno())
    return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


class _Store:
    def __init__(self,file,limits):
        self.file,self.limits=file,limits
        self.used=0;self.active=True;self.sealed=None

    def append(self,data):
        self.limits.before();need(self.active and self.sealed is None,'scratch not writable')
        need(self.used+len(data)<=self.limits.scratch_bytes,'scratch payload quota exceeded')
        need(self.file.write(data)==len(data),'short scratch write')
        self.used+=len(data)

    def seal(self):
        self.sealed=stamp(self.file);need(self.sealed[2]==self.used,'scratch extent differs')

    def check(self):
        self.limits.before();need(self.active and self.sealed is not None,'scratch context expired/unsealed')
        need(stamp(self.file)==self.sealed,'scratch file changed')

    def chunks(self,offset,size,digest):
        self.check();h=hashlib.sha256();remaining=size
        while remaining:
            self.limits.before();data=os.pread(self.file.fileno(),min(BLOCK,remaining),offset)
            need(len(data)==min(BLOCK,remaining),'short scratch read')
            h.update(data);offset+=len(data);remaining-=len(data);yield data
        need(h.hexdigest()==digest,'scratch content hash differs');self.check()


@dataclass(frozen=True)
class PageValues:
    _store:object
    _offset:int
    _count:int
    _signed:bool
    _sha256:str

    def __len__(self):self._store.check();return self._count

    def __iter__(self):
        for data in self._store.chunks(self._offset,self._count*8,self._sha256):
            for value, in struct.iter_unpack('<q' if self._signed else '<Q',data):yield value


@dataclass(frozen=True)
class DrainRows:
    _store:object
    _offset:int
    _bytes:int
    _count:int
    _sha256:str

    def __len__(self):self._store.check();return self._count

    def __iter__(self):
        pending=b'';count=0
        for data in self._store.chunks(self._offset,self._bytes,self._sha256):
            pending+=data
            while b'\n' in pending:
                line,pending=pending.split(b'\n',1);count+=1;yield json.loads(line)
            need(len(pending)<=self._store.limits.drain_row_bytes,'scratch drain row too large')
        need(not pending and count==self._count,'scratch drain extent/count differs')


class _Input(io.RawIOBase):
    def __init__(self,source,size,limits):
        super().__init__();self.source,self.size,self.limits=source,size,limits
        self.count=0;self.digest=hashlib.sha256()

    def readable(self):return True

    def readinto(self,buffer):
        self.limits.before();wanted=min(len(buffer),self.size-self.count+1)
        data=self.source.read(wanted)
        need(type(data) is bytes and len(data)<=wanted,'invalid binary source read')
        need(self.count+len(data)<=self.size,'source exceeds declared extent')
        buffer[:len(data)]=data;self.count+=len(data);self.digest.update(data);return len(data)


class _Reader:
    def __init__(self,stream,store):
        self.stream,self.store=stream,store
        self.buffer='';self.pos=0;self.nodes=0;self.text=0;self.arrays=0;self.in_drain=False

    def peek(self):
        if self.pos==len(self.buffer):
            self.store.limits.before();self.buffer=self.stream.read(BLOCK);self.pos=0
        return self.buffer[self.pos:self.pos+1]

    def take(self):
        value=self.peek();self.pos+=bool(value);return value

    def ws(self):
        while self.peek() and self.peek() in ' \r\n\t':self.take()

    def pages(self,key,depth):
        need(not self.in_drain,'page arrays inside drain records unsupported')
        self.arrays+=1;need(self.arrays<=self.store.limits.page_arrays,'page-array quota exceeded')
        signed=key=='page_status';low,high=(-(1<<63),(1<<63)-1) if signed else (0,(1<<64)-1)
        offset=self.store.used;count=0;buffer=bytearray();digest=hashlib.sha256()
        self.ws()
        if self.peek()==']':self.take();return PageValues(self.store,offset,0,signed,digest.hexdigest())
        need(depth+1<64,'JSON depth exceeded')
        while True:
            self.ws();token=''
            while self.peek():
                delimiter=DELIMITER.search(self.buffer,self.pos)
                end=delimiter.start() if delimiter else len(self.buffer)
                token+=self.buffer[self.pos:end];self.pos=end
                need(len(token)<=20,'page integer token too large')
                if delimiter:break
            need(INTEGER.fullmatch(token) is not None,'page value must be a JSON integer')
            value=int(token);need(low<=value<=high,'page integer out of range')
            need(self.store.used+len(buffer)+8<=self.store.limits.scratch_bytes,'scratch payload quota exceeded')
            buffer.extend(struct.pack('<q' if signed else '<Q',value));count+=1
            if len(buffer)==BLOCK:
                self.store.append(buffer);digest.update(buffer);buffer.clear()
            self.ws();end=self.take()
            if end==']':break
            need(end==',','page array delimiter')
        if buffer:self.store.append(buffer);digest.update(buffer)
        return PageValues(self.store,offset,count,signed,digest.hexdigest())

    def drains(self,depth):
        need(not self.in_drain,'nested drain spools unsupported');self.in_drain=True
        offset=self.store.used;count=0;digest=hashlib.sha256();self.ws()
        if self.peek()==']':self.take();self.in_drain=False;return DrainRows(self.store,offset,0,0,digest.hexdigest())
        while True:
            nodes,text=self.nodes,self.text;row=self.value(depth=depth+1)
            encoded=json.dumps(row,separators=(',',':'),ensure_ascii=True).encode()+b'\n'
            need(len(encoded)<=self.store.limits.drain_row_bytes,'drain row byte limit exceeded')
            self.store.append(encoded);digest.update(encoded);count+=1;self.nodes,self.text=nodes,text
            self.ws();end=self.take()
            if end==']':break
            need(end==',','drain array delimiter')
        self.in_drain=False
        return DrainRows(self.store,offset,self.store.used-offset,count,digest.hexdigest())

    def value(self,key='',depth=0):
        self.nodes+=1;need(self.nodes<=self.store.limits.resident_nodes and depth<64,'resident metadata node/depth limit')
        self.ws();char=self.take();need(bool(char),'unexpected JSON EOF')
        if char=='{':
            result={};self.ws()
            if self.peek()=='}':self.take();return result
            while True:
                name=self.value(depth=depth+1);need(type(name) is str and name not in result,'duplicate/nonstring JSON key')
                self.ws();need(self.take()==':','JSON colon missing');result[name]=self.value(name,depth+1)
                self.ws();end=self.take()
                if end=='}':return result
                need(end==',','JSON object delimiter')
        if char=='[':
            if key in ('page_addresses','page_status'):return self.pages(key,depth)
            if key=='drain_rows':return self.drains(depth)
            result=[];self.ws()
            if self.peek()==']':self.take();return result
            while True:
                result.append(self.value(depth=depth+1));self.ws();end=self.take()
                if end==']':return result
                need(end==',','JSON array delimiter')
        token=[char]
        if char=='"':
            escaped=False
            while True:
                ch=self.take();need(bool(ch),'unfinished JSON string');token.append(ch)
                need(len(token)<=MAX_TOKEN,'JSON token size exceeded')
                if ch=='"' and not escaped:break
                escaped=ch=='\\' and not escaped
        else:
            while self.peek() and self.peek() not in ',]} \r\n\t':
                token.append(self.take());need(len(token)<=MAX_TOKEN,'JSON token size exceeded')
        self.text+=len(token)*4;need(self.text<=MAX_TEXT,'resident metadata text limit')
        value=json.loads(''.join(token));need(not isinstance(value,float),'noninteger/nonfinite JSON evidence')
        return value

    def document(self):
        value=self.value();self.ws();need(not self.peek(),'JSON trailing data');return value


@dataclass(frozen=True)
class Parsed:
    document:object
    usage:dict


@contextmanager
def open_control(source,*,expected_size,expected_sha256,limits,scratch_parent):
    """Yield only after complete source EOF/size/SHA verification; never close source.

    Array iterators must be fully consumed; they check scratch hashes at EOF.
    All returned file-backed values expire when this context closes.
    """
    need(type(limits) is Limits,'explicit Limits required');limits.before()
    bounded(expected_size,'expected input size',1);need(expected_size<=limits.input_bytes,'input extent exceeds profile')
    need(type(expected_sha256) is str and re.fullmatch('[0-9a-f]{64}',expected_sha256) is not None,'expected SHA256 required')
    parent=Path(scratch_parent);need(parent.is_absolute() and parent.is_dir(),'absolute existing scratch parent required')
    with tempfile.TemporaryDirectory(prefix='stage18-control-',dir=parent) as directory:
        with tempfile.TemporaryFile(mode='w+b',buffering=0,dir=directory) as file:
            store=_Store(file,limits)
            try:
                incoming=_Input(source,expected_size,limits)
                with io.TextIOWrapper(io.BufferedReader(incoming,buffer_size=BLOCK),encoding='utf-8',errors='strict') as text:
                    parser=_Reader(text,store);document=parser.document()
                need(incoming.count==expected_size and incoming.digest.hexdigest()==expected_sha256,'source extent/hash differs')
                store.seal();store.check()
                yield Parsed(document,dict(input_bytes=incoming.count,scratch_bytes=store.used,page_arrays=parser.arrays,
                    scratch_payload_quota_bytes=limits.scratch_bytes,scratch_allocated_bytes_observed=os.fstat(file.fileno()).st_blocks*512,
                    original_hash_verified=True,execution_authority=False))
            finally:store.active=False
