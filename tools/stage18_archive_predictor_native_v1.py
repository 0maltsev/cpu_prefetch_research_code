"""Bounded cold transform over an explicitly loaded, sealed native image.

The caller supplies the existing NativeInverse image owner, with its exact
byte/hash binding. No image search, path loading, fallback or admission occurs.
"""
import ctypes
import time

from stage17_archive_inverse_native_v1 import NativeInverse
from stage18_archive_predictor_v1 import MAX_BYTES, MAX_ROWS, LAYOUTS, MASK


def _before(deadline):
    if type(deadline) is not int or time.monotonic_ns() >= deadline:
        raise ValueError('native predictor deadline expired/invalid')


def _geometry(data, width):
    if (type(data) is not bytes or type(width) is not int or width <= 0
            or width % 8 or width > MAX_BYTES or len(data) > MAX_BYTES
            or len(data) % width or len(data)//width > MAX_ROWS):
        raise ValueError('native predictor row geometry')


class NativePredictor:
    def __init__(self, image):
        if type(image) is not NativeInverse:
            raise ValueError('explicit sealed native image owner required')
        try:
            predictor = image.library.cpu_prefetch_stage18_predictor_v1
            columns = image.library.cpu_prefetch_stage18_columns_forward_v1
        except AttributeError as error:
            raise ValueError('native image lacks the predictor ABI') from error
        predictor.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
            ctypes.c_size_t, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint64))
        predictor.restype = ctypes.c_int
        columns.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t)
        columns.restype = ctypes.c_int
        self.image, self._predict, self._columns = image, predictor, columns

    def _block(self, data, row_bytes, worker, origin, inverse, deadline_ns):
        _geometry(data, row_bytes)
        if (not data or type(worker) is not str or worker not in LAYOUTS
                or row_bytes//8 < LAYOUTS[worker][0]
                or type(origin) is not int or not 0 <= origin <= MASK):
            raise ValueError('native predictor worker/metadata geometry')
        _before(deadline_ns)
        metadata = ctypes.c_uint64(origin)
        output = ctypes.create_string_buffer(len(data))
        status = self._predict(data, output, len(data), row_bytes,
            0 if worker == 'producer' else 1, int(inverse), ctypes.byref(metadata))
        _before(deadline_ns)
        if status != 0:
            raise ValueError('native predictor rejected block')
        return output.raw, metadata.value

    def forward(self, data, *, row_bytes, worker, deadline_ns):
        return self._block(data, row_bytes, worker, 0, False, deadline_ns)

    def inverse(self, data, *, row_bytes, worker, origin, deadline_ns):
        return self._block(data, row_bytes, worker, origin, True, deadline_ns)[0]

    def columns(self, data, *, row_bytes, inverse, deadline_ns):
        _geometry(data, row_bytes)
        if type(inverse) is not bool:
            raise ValueError('explicit column direction required')
        _before(deadline_ns)
        if inverse:
            return self.image.inverse(data, row_bytes, deadline_ns=deadline_ns)
        output = ctypes.create_string_buffer(len(data))
        status = self._columns(data, output, len(data), row_bytes)
        _before(deadline_ns)
        if status != 0:
            raise ValueError('native column transform rejected block')
        return output.raw
