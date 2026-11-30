"""Explicit v3 software profile: two separately implemented native inverses.

Python's complete inverse remains available for qualification. V1/v2 are
unchanged. No format detection, fallback, release or run admission occurs.
"""
import hashlib
import struct

import stage18_cold_archive_v2 as version2
import stage18_zigzag_byteplanes_v1 as zigzag_reference
from stage18_reference_decoder_v1 import ReferenceDecoder

Error=version2.Error
PinnedZstd=version2.PinnedZstd
identity=version2.identity
check_identity=version2.check_identity
canonical=version2.canonical
parse=version2.parse
sha=version2.sha
need=version2.need
before=version2.before
uint=version2.uint
prior=version2.prior
reference=version2.reference
MAX_BLOCK=version2.MAX_BLOCK
MAX_HEADER=version2.MAX_HEADER
FRAME=version2.FRAME
MAGIC=b'CP18AR03'
END=b'CP18END3'
SCHEMA='cpu-prefetch-stage18-cold-archive/3'
PROFILE='CP18-CLOCKRESIDUAL-MODDELTA8192-ZIGZAG-BYTEPLANES8-ZSTD157-L3-W22-REFNATIVE-v3'


class Codec(version2.Codec):
    def __init__(self,native,zstd,implementation_sha256,*,zigzag,zigzag_implementation_sha256,
                 independent,independent_implementation_sha256,compression_level=3):
        super().__init__(native,zstd,implementation_sha256,zigzag=zigzag,
            zigzag_implementation_sha256=zigzag_implementation_sha256,compression_level=compression_level)
        need(type(independent) is ReferenceDecoder,'explicit independent decoder required')
        self.independent=independent
        self.independent_implementation=sha(independent_implementation_sha256)

    def profile(self):
        result=super().profile()
        result.update(codec_id=PROFILE.replace('-L3-',f'-L{self.compression_level}-'),
            reference_image_sha256=self.independent.image_sha256,
            reference_implementation_sha256=self.independent_implementation,
            reference_backend='SEPARATE-COLUMN-SUM-CLOCK-INVERSE-v1')
        return result

    def header(self,ident):
        result=super().header(ident);result['schema_version']=SCHEMA
        return result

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
                payload=self.zigzag.transform(payload,row_bytes=ident['row_bytes'],deadline_ns=deadline)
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
        need(backend in ('native','reference','python-reference'), 'explicit inverse backend')
        need(set(physical)=={'size_bytes','sha256'} and uint(physical['size_bytes'],'physical size') <= max_bytes,
             'physical byte limit');sha(physical['sha256'])
        digest=hashlib.sha256();content=hashlib.sha256();count=position=0
        def read(n):
            nonlocal count
            before(deadline);need(0 <= n <= 8*1024**2 and count+n <= physical['size_bytes'], 'truncated/bounded archive')
            data=stream.read(n);need(len(data)==n, 'truncated archive');digest.update(data);count+=n;return data
        need(read(8)==MAGIC, 'header/profile magic differs')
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
                if backend=='reference':
                    data=self.independent.decode(data,row_bytes=ident['row_bytes'],worker=ident['worker'],origin=origin,deadline_ns=deadline)
                else:
                    if backend=='native':
                        data=self.zigzag.transform(data,row_bytes=ident['row_bytes'],inverse=True,deadline_ns=deadline)
                        data=self.native.columns(data,row_bytes=ident['row_bytes'],inverse=True,deadline_ns=deadline)
                        data=self.native.inverse(data,row_bytes=ident['row_bytes'],worker=ident['worker'],origin=origin,deadline_ns=deadline)
                    else:
                        data=zigzag_reference.transform(data,row_bytes=ident['row_bytes'],inverse=True)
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
