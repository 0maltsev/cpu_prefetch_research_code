"""Cold reversible uint64 zigzag plus byte planes; no archive admission.

The scalar mapping is u=(v<<1) XOR -(v>>63), modulo2**64. This is a
bijection on arbitrary words, not an assumption that observations are signed.
Independent Python reference uses packed-byte integer arithmetic across rows.
No source-defined observations, rounding, truncation or discarded bits occur.
"""
import ctypes
import time

from stage17_archive_inverse_native_v1 import NativeInverse
import stage18_byteplanes_v1 as planes


def transform(data, *, row_bytes, inverse=False):
    if (type(data) is not bytes or type(row_bytes) is not int
            or row_bytes <= 0 or row_bytes % 8 or row_bytes > planes.MAX_BYTES
            or len(data) > planes.MAX_BYTES or len(data) % row_bytes
            or len(data)//row_bytes > planes.MAX_ROWS or type(inverse) is not bool):
        raise ValueError('zigzag byteplanes geometry/direction')
    if not data:
        return b''
    rows = len(data)//row_bytes
    source = data if inverse else planes.transform(data,row_bytes=row_bytes)
    result = bytearray(len(source))
    ones = int.from_bytes(b'\x01'*rows,'little')
    for base in range(0,len(data),8*rows):
        lanes = [int.from_bytes(source[base+i*rows:base+(i+1)*rows],'little')
                 for i in range(8)]
        mask = ((lanes[0]&ones) if inverse else ((lanes[7]>>7)&ones))*255
        for i,value in enumerate(lanes):
            if inverse:
                shifted = (value>>1)&(ones*127)
                if i < 7:
                    shifted |= (lanes[i+1]&ones)<<7
            else:
                shifted = (value<<1)&(ones*254)
                if i:
                    shifted |= (lanes[i-1]>>7)&ones
            result[base+i*rows:base+(i+1)*rows] = (shifted^mask).to_bytes(rows,'little')
    out = bytes(result)
    return planes.transform(out,row_bytes=row_bytes,inverse=True) if inverse else out


class NativeZigzagByteplanes:
    def __init__(self, image):
        if type(image) is not NativeInverse:
            raise ValueError('explicit sealed zigzag native image required')
        try:
            function = image.library.cpu_prefetch_stage18_zigzag_byteplanes_v1
        except AttributeError as error:
            raise ValueError('native image lacks zigzag byteplanes ABI') from error
        function.argtypes = (ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,
                             ctypes.c_size_t,ctypes.c_uint32)
        function.restype = ctypes.c_int
        self.image,self._transform = image,function

    def transform(self, data, *, row_bytes, inverse=False, deadline_ns):
        if (type(data) is not bytes or type(row_bytes) is not int
                or row_bytes <= 0 or row_bytes % 8 or row_bytes > planes.MAX_BYTES
                or len(data) > planes.MAX_BYTES or len(data) % row_bytes
                or len(data)//row_bytes > planes.MAX_ROWS or type(inverse) is not bool):
            raise ValueError('native zigzag byteplanes geometry/direction')
        if type(deadline_ns) is not int or time.monotonic_ns() >= deadline_ns:
            raise ValueError('zigzag byteplanes deadline expired/invalid')
        out = ctypes.create_string_buffer(len(data))
        status = self._transform(data,out,len(data),row_bytes,int(inverse))
        if time.monotonic_ns() >= deadline_ns:
            raise ValueError('zigzag byteplanes deadline expired')
        if status != 0:
            raise ValueError('native zigzag byteplanes rejected block')
        return out.raw
