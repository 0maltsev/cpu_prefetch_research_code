"""Versioned cold archive candidate; no experiment or working-copy release.

Readers yield provisional bytes. Only complete external physical/canonical
hash verification at EOF establishes successful reconstruction.
"""
import ctypes
import fcntl
import hashlib
import os
import struct
import time

import stage17_formal_archive_v1 as prior
import stage18_archive_predictor_v1 as reference
from stage18_archive_predictor_native_v1 import NativePredictor

Error = prior.ArchiveError
MAGIC = b'CP18AR01'
END = b'CP18END1'
SCHEMA = 'cpu-prefetch-stage18-cold-archive/1'
MAX_BLOCK = 4*1024**2
MAX_HEADER = 65536
FRAME = struct.Struct('<5Q')
PROFILE = 'CP18-CLOCKRESIDUAL-MODDELTA8192-ZSTD157-L3-W22-v1'
COMPRESSION_LEVELS = (3, 5, 7, 9)


def _checked_compression_level(value):
    need(type(value) is int and value in COMPRESSION_LEVELS,
         'explicit supported compression level required')
    return value


def need(value, message):
    if not value:
        raise Error('Stage18 archive: '+message)


def before(deadline):
    need(type(deadline) is int and time.monotonic_ns() < deadline, 'deadline expired/invalid')


def uint(value, label):
    need(type(value) is int and 0 <= value < (1 << 63), label+' requires bounded integer')
    return value


def sha(value):
    return prior.sha(value, 'SHA256')


def canonical(value):
    return prior.canonical(value)


def parse(raw):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_HEADER, 'metadata byte limit')
    return prior.parse_json(raw)


def identity(*, artifact_id, size_bytes, sha256, worker=None, run_id=None, phase=None,
             canonical_format='OPAQUE-BYTES-v1', byte_fallback_reason=None):
    need(type(artifact_id) is str and 0 < len(artifact_id) <= 4096
         and len(artifact_id.encode('utf-8')) <= 4096,
         'bounded artifact identity required')
    uint(size_bytes, 'canonical size');sha(sha256)
    if worker is None:
        need(run_id is None and phase is None and byte_fallback_reason is None
             and type(canonical_format) is str and 0 < len(canonical_format) <= 256, 'opaque byte identity')
        width = rows = None
    else:
        need(worker in ('producer', 'consumer') and type(run_id) is str
             and 0 < len(run_id) <= 4096 and len(run_id.encode('utf-8')) <= 4096
             and phase in ('warmup', 'measurement'), 'primary identity')
        canonical_format = 'RAW-OBS-U64LE-LP-RUNID-v1'
        layout = prior.row_layout(run_id)
        width = layout[1 if worker == 'producer' else 2]
        need(width <= MAX_BLOCK, 'bounded primary row')
        if byte_fallback_reason is None:
            need(size_bytes % width == 0, 'whole canonical primary rows');rows=size_bytes//width
        else:
            need(type(byte_fallback_reason) is str and 0<len(byte_fallback_reason)<=256,
                 'explicit byte fallback reason');rows=None
    return dict(artifact_id=artifact_id, size_bytes=size_bytes, sha256=sha256,
                worker=worker, run_id=run_id, phase=phase, canonical_format=canonical_format,
                row_bytes=width, row_count=rows, byte_fallback_reason=byte_fallback_reason,
                encoding='primary' if worker is not None and byte_fallback_reason is None else 'bytes')


def check_identity(value):
    need(type(value) is dict and set(value) == {'artifact_id','size_bytes','sha256','worker',
         'run_id','phase','canonical_format','row_bytes','row_count','encoding','byte_fallback_reason'}, 'identity fields')
    expected = identity(**{k:v for k,v in value.items() if k not in ('row_bytes','row_count','encoding')})
    need(canonical(expected) == canonical(value), 'identity geometry/types differ')
    return expected


class PinnedZstd:
    """Retain the sealed descriptor and loaded image together for process lifetime."""
    def __init__(self, image, expected_sha256):
        need(type(image) is bytes and 0 < len(image) <= 8*1024**2
             and image[:4] == b'\x7fELF' and hashlib.sha256(image).hexdigest() == sha(expected_sha256),
             'zstd image binding')
        fd = os.memfd_create('stage18-zstd-'+expected_sha256[:16], os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
        lib = None
        try:
            view = memoryview(image)
            while view:
                count = os.write(fd, view);need(count > 0, 'zstd image short write');view = view[count:]
            os.fchmod(fd,0o500)
            seals = fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
            fcntl.fcntl(fd,fcntl.F_ADD_SEALS,seals)
            need(fcntl.fcntl(fd,fcntl.F_GET_SEALS)&seals == seals, 'zstd image not sealed')
            lib = ctypes.CDLL(f'/proc/self/fd/{fd}', mode=os.RTLD_LOCAL|os.RTLD_NOW)
            signatures = {
                'ZSTD_versionNumber':(ctypes.c_uint,[]),
                'ZSTD_isError':(ctypes.c_uint,[ctypes.c_size_t]),
                'ZSTD_getErrorName':(ctypes.c_char_p,[ctypes.c_size_t]),
                'ZSTD_compressBound':(ctypes.c_size_t,[ctypes.c_size_t]),
                'ZSTD_createCCtx':(ctypes.c_void_p,[]),'ZSTD_freeCCtx':(ctypes.c_size_t,[ctypes.c_void_p]),
                'ZSTD_CCtx_setParameter':(ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_int,ctypes.c_int]),
                'ZSTD_compress2':(ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t]),
                'ZSTD_createDCtx':(ctypes.c_void_p,[]),'ZSTD_freeDCtx':(ctypes.c_size_t,[ctypes.c_void_p]),
                'ZSTD_DCtx_setParameter':(ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_int,ctypes.c_int]),
                'ZSTD_decompressDCtx':(ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t]),
                'ZSTD_getFrameHeader':(ctypes.c_size_t,[ctypes.POINTER(prior._FrameHeader),ctypes.c_void_p,ctypes.c_size_t]),
                'ZSTD_findFrameCompressedSize':(ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_size_t])}
            for name,(result,args) in signatures.items():
                function = getattr(lib,name);function.restype=result;function.argtypes=args
            need(lib.ZSTD_versionNumber() == 10507, 'zstd version must be 1.5.7')
        except BaseException:
            if lib is not None:
                import _ctypes
                _ctypes.dlclose(lib._handle)
            os.close(fd)
            raise
        self.descriptor, self.lib, self.sha256 = fd, lib, expected_sha256

    def checked(self, value):
        need(not self.lib.ZSTD_isError(value), 'zstd error: '+self.lib.ZSTD_getErrorName(value).decode())
        return value

    def compress(self, data, deadline, *, level=3):
        before(deadline);need(type(data) is bytes and 0 < len(data) <= MAX_BLOCK, 'compression bound')
        level = _checked_compression_level(level)
        context = self.lib.ZSTD_createCCtx();need(context, 'compression context')
        try:
            for key,value in ((100,level),(101,22),(400,0),(200,1),(201,1),(202,0)):
                self.checked(self.lib.ZSTD_CCtx_setParameter(context,key,value))
            capacity = self.lib.ZSTD_compressBound(len(data));out = ctypes.create_string_buffer(capacity)
            size = self.checked(self.lib.ZSTD_compress2(context,out,capacity,data,len(data)))
            before(deadline);return out.raw[:size]
        finally:self.checked(self.lib.ZSTD_freeCCtx(context))

    def decompress(self, data, length, deadline):
        before(deadline)
        need(type(data) is bytes and type(length) is int and 0 < length <= MAX_BLOCK
             and 0 < len(data) <= self.lib.ZSTD_compressBound(length), 'frame byte bound')
        info = prior._FrameHeader()
        need(self.checked(self.lib.ZSTD_getFrameHeader(ctypes.byref(info),data,len(data))) == 0,
             'incomplete frame header')
        need(info.frame_type == 0 and info.content_size == length and info.dict_id == 0
             and info.checksum == 1 and info.window_size <= (1 << 22) and not data[4]&3,
             'frame profile differs')
        need(self.checked(self.lib.ZSTD_findFrameCompressedSize(data,len(data))) == len(data),
             'concatenated/trailing frame')
        context = self.lib.ZSTD_createDCtx();need(context, 'decode context')
        try:
            self.checked(self.lib.ZSTD_DCtx_setParameter(context,100,22))
            out = ctypes.create_string_buffer(length)
            need(self.checked(self.lib.ZSTD_decompressDCtx(context,out,length,data,len(data))) == length,
                 'decoded size differs')
            before(deadline);return out.raw
        finally:self.checked(self.lib.ZSTD_freeDCtx(context))


class Codec:
    def __init__(self, native, zstd, implementation_sha256, *, compression_level=3):
        need(type(native) is NativePredictor and type(zstd) is PinnedZstd, 'explicit codec contexts')
        self.native,self.zstd,self.implementation = native,zstd,sha(implementation_sha256)
        self._compression_level = _checked_compression_level(compression_level)

    @property
    def compression_level(self):
        return self._compression_level

    def profile(self):
        return dict(codec_id=PROFILE.replace('-L3-',f'-L{self.compression_level}-'),native_image_sha256=self.native.image.image_sha256,
                    zstd_image_sha256=self.zstd.sha256,implementation_sha256=self.implementation,
                    zstd_version='1.5.7',level=self.compression_level,window_log=22,checksum=1,content_size=1,
                    dictionary_id=0,worker_threads=1)

    def header(self, ident):
        ident = check_identity(ident)
        width = ident['row_bytes'] if ident['encoding']=='primary' else None
        block = MAX_BLOCK if width is None else min(8192,MAX_BLOCK//width)*width
        count = (ident['size_bytes']+block-1)//block
        return dict(schema_version=SCHEMA,identity=ident,profile=self.profile(),block_bytes=block,blocks=count)

    def maximum_size(self, ident):
        h = self.header(ident);size=ident['size_bytes'];block=h['block_bytes']
        full,tail=divmod(size,block)
        return 16+len(canonical(h))+full*(104+self.zstd.lib.ZSTD_compressBound(block))+(
            104+self.zstd.lib.ZSTD_compressBound(tail) if tail else 0)+56

    def write(self, stream, blocks, ident, *, max_bytes, deadline):
        header=self.header(ident);ident=header['identity'];raw=canonical(header)
        need(len(raw) <= MAX_HEADER and self.maximum_size(ident) <= max_bytes, 'archive capacity bound')
        physical=hashlib.sha256();content=hashlib.sha256();written=position=index=0
        def emit(data):
            nonlocal written
            before(deadline);need(written+len(data) <= max_bytes, 'archive size limit')
            need(stream.write(data) == len(data), 'short archive write')
            physical.update(data);written+=len(data)
        emit(MAGIC+struct.pack('<Q',len(raw))+raw)
        buffer=bytearray();received=0
        def frame(data):
            nonlocal position,index
            origin=0;payload=data
            if ident['encoding']=='primary':
                payload,origin=self.native.forward(data,row_bytes=ident['row_bytes'],worker=ident['worker'],deadline_ns=deadline)
                payload=self.native.columns(payload,row_bytes=ident['row_bytes'],inverse=False,deadline_ns=deadline)
            encoded=self.zstd.compress(payload,deadline,level=self.compression_level)
            prefix=FRAME.pack(index,position,len(data),len(encoded),origin)
            emit(prefix+hashlib.sha256(prefix+encoded).digest()+hashlib.sha256(data).digest()+encoded)
            content.update(data);position+=len(data);index+=1
        for part in blocks:
            before(deadline);need(type(part) is bytes and 0 < len(part) <= MAX_BLOCK, 'bounded source chunk')
            received+=len(part);need(received <= ident['size_bytes'], 'source exceeds identity')
            buffer.extend(part)
            while len(buffer) >= header['block_bytes']:
                frame(bytes(buffer[:header['block_bytes']]));del buffer[:header['block_bytes']]
        need(received==ident['size_bytes'],'source length differs')
        if buffer:frame(bytes(buffer))
        need(position == ident['size_bytes'] and content.hexdigest() == ident['sha256']
             and index == header['blocks'], 'source canonical binding differs')
        emit(END+struct.pack('<2Q',index,position)+content.digest())
        before(deadline)
        return dict(size_bytes=written,sha256=physical.hexdigest())

    def read(self, stream, physical, ident, *, backend, max_bytes, deadline):
        ident=check_identity(ident)
        need(backend in ('native','reference'), 'explicit inverse backend')
        need(set(physical)=={'size_bytes','sha256'} and uint(physical['size_bytes'],'physical size') <= max_bytes,
             'physical byte limit');sha(physical['sha256'])
        digest=hashlib.sha256();content=hashlib.sha256();count=position=0
        def read(n):
            nonlocal count
            before(deadline);need(0 <= n <= 8*1024**2 and count+n <= physical['size_bytes'], 'truncated/bounded archive')
            data=stream.read(n);need(len(data)==n, 'truncated archive');digest.update(data);count+=n;return data
        need(read(8)==MAGIC, 'unknown archive magic')
        length,=struct.unpack('<Q',read(8));need(0 < length <= MAX_HEADER,'header bound')
        header=parse(read(length));need(canonical(header)==canonical(self.header(ident)), 'header/profile binding differs')
        for index in range(header['blocks']):
            prefix=read(FRAME.size);ordinal,offset,decoded,encoded,origin=FRAME.unpack(prefix)
            expected=min(header['block_bytes'],ident['size_bytes']-position)
            need(ordinal==index and offset==position and decoded==expected
                 and 0 < decoded <= MAX_BLOCK and 0 < encoded <= self.zstd.lib.ZSTD_compressBound(decoded),
                 'frame order/geometry differs')
            frame_hash=read(32);canonical_hash=read(32);frame=read(encoded)
            need(hashlib.sha256(prefix+frame).digest()==frame_hash,'frame metadata/payload hash differs')
            data=self.zstd.decompress(frame,decoded,deadline)
            if ident['encoding']=='primary':
                if backend=='native':
                    data=self.native.columns(data,row_bytes=ident['row_bytes'],inverse=True,deadline_ns=deadline)
                    data=self.native.inverse(data,row_bytes=ident['row_bytes'],worker=ident['worker'],origin=origin,deadline_ns=deadline)
                else:
                    data=prior.inverse_columns(data,ident['row_bytes'],deadline_ns=deadline)
                    data=reference.inverse(data,row_bytes=ident['row_bytes'],worker=ident['worker'],origin=origin)
            else:need(origin==0,'opaque frame has predictor metadata')
            need(hashlib.sha256(data).digest()==canonical_hash,'canonical frame hash differs')
            content.update(data);position+=len(data);yield data
        need(read(8)==END,'archive footer missing')
        blocks,size=struct.unpack('<2Q',read(16));canonical_hash=read(32)
        need(blocks==header['blocks'] and size==position==ident['size_bytes']
             and canonical_hash.hex()==content.hexdigest()==ident['sha256'],'complete canonical binding differs')
        need(count==physical['size_bytes'] and not stream.read(1)
             and digest.hexdigest()==physical['sha256'],'complete physical binding differs')
        before(deadline)
