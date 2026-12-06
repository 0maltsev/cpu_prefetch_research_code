"""Explicitly sealed independent cold inverse; no search, fallback or admission."""
import base64
import ctypes
import fcntl
import hashlib
import os
import re
import time

MAX_IMAGE=1024**2
MAX_BLOCK=4*1024**2


class ReferenceDecoder:
    def __init__(self,encoded,size_bytes,sha256):
        if (type(encoded) is not bytes or len(encoded)>(MAX_IMAGE*5+3)//4
                or type(size_bytes) is not int or not 0<size_bytes<=MAX_IMAGE
                or type(sha256) is not str or not re.fullmatch('[0-9a-f]{64}',sha256)):
            raise ValueError('independent image binding')
        raw=base64.b85decode(encoded)
        if len(raw)!=size_bytes or raw[:4]!=b'\x7fELF' or hashlib.sha256(raw).hexdigest()!=sha256:
            raise ValueError('independent image bytes differ')
        fd=os.memfd_create('stage18-independent-inverse',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
        library=None
        try:
            view=memoryview(raw)
            while view:
                count=os.write(fd,view)
                if count<=0:raise ValueError('independent image short write')
                view=view[count:]
            os.fchmod(fd,0o500)
            seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
            fcntl.fcntl(fd,fcntl.F_ADD_SEALS,seals)
            if fcntl.fcntl(fd,fcntl.F_GET_SEALS)&seals!=seals:
                raise ValueError('independent image not sealed')
            library=ctypes.CDLL(f'/proc/self/fd/{fd}',mode=os.RTLD_LOCAL|os.RTLD_NOW)
            function=library.cpu_prefetch_stage18_reference_decode_v1
            function.argtypes=(ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,
                              ctypes.c_size_t,ctypes.c_uint32,ctypes.c_uint64)
            function.restype=ctypes.c_int
        except BaseException as error:
            if library is not None:
                import _ctypes
                _ctypes.dlclose(library._handle)
            os.close(fd)
            if isinstance(error,AttributeError):
                raise ValueError('independent image lacks decode ABI') from error
            raise
        self.descriptor,self.library,self._decode=fd,library,function
        self.image_sha256=sha256

    def decode(self,data,*,row_bytes,worker,origin,deadline_ns):
        if (type(data) is not bytes or type(row_bytes) is not int or row_bytes<=0
                or row_bytes%8 or row_bytes>MAX_BLOCK or len(data)>MAX_BLOCK
                or len(data)%row_bytes or len(data)//row_bytes>8192
                or type(worker) is not str or worker not in ('producer','consumer')
                or row_bytes<(120 if worker=='producer' else 80)
                or type(origin) is not int or not 0<=origin<1<<64):
            raise ValueError('independent inverse geometry/metadata')
        if type(deadline_ns) is not int or time.monotonic_ns()>=deadline_ns:
            raise ValueError('independent inverse deadline expired/invalid')
        out=ctypes.create_string_buffer(len(data))
        status=self._decode(data,out,len(data),row_bytes,0 if worker=='producer' else 1,origin)
        if time.monotonic_ns()>=deadline_ns:raise ValueError('independent inverse deadline expired')
        if status!=0:raise ValueError('independent inverse rejected block')
        return out.raw
