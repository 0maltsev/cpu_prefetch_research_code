"""Cold-only exact byte permutation; not an admitted archive/container profile.

Input is column-major little-endian uint64 words (after existing moddelta).
Each column becomes eight byte lanes. Geometry/framing remain external.
There are no source dependencies, discarded bits, inferred observations or
measurement-loop calls. The Python inverse is independent of the native loop.
"""
import ctypes
import time

from stage17_archive_inverse_native_v1 import NativeInverse

MAX_BYTES = 4*1024**2
MAX_ROWS = 8192
PROFILE = 'CP18-CLOCKRESIDUAL-MODDELTA8192-BYTEPLANES8-v1'


def _check(data, row_bytes, inverse):
    if (type(data) is not bytes or type(row_bytes) is not int
            or row_bytes <= 0 or row_bytes % 8 or row_bytes > MAX_BYTES
            or len(data) > MAX_BYTES or len(data) % row_bytes
            or len(data)//row_bytes > MAX_ROWS or type(inverse) is not bool):
        raise ValueError('byteplanes geometry/direction')


def transform(data, *, row_bytes, inverse=False):
    _check(data, row_bytes, inverse)
    if not data:
        return b''
    rows = len(data)//row_bytes
    out = bytearray(len(data))
    for start in range(0, len(data), rows*8):
        if inverse:
            for lane in range(8):
                out[start+lane:start+rows*8:8] = data[start+lane*rows:start+(lane+1)*rows]
        else:
            for lane in range(8):
                out[start+lane*rows:start+(lane+1)*rows] = data[start+lane:start+rows*8:8]
    return bytes(out)


def _before(deadline):
    if type(deadline) is not int or time.monotonic_ns() >= deadline:
        raise ValueError('byteplanes deadline expired/invalid')


class NativeByteplanes:
    def __init__(self, image):
        if type(image) is not NativeInverse:
            raise ValueError('explicit sealed native image required')
        try:
            function = image.library.cpu_prefetch_stage18_byteplanes_v1
        except AttributeError as error:
            raise ValueError('native image lacks byteplanes ABI') from error
        function.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                             ctypes.c_size_t, ctypes.c_uint32)
        function.restype = ctypes.c_int
        self.image, self._transform = image, function

    def transform(self, data, *, row_bytes, inverse=False, deadline_ns):
        _check(data, row_bytes, inverse)
        _before(deadline_ns)
        out = ctypes.create_string_buffer(len(data))
        status = self._transform(data, out, len(data), row_bytes, int(inverse))
        _before(deadline_ns)
        if status != 0:
            raise ValueError('native byteplanes rejected block')
        return out.raw
