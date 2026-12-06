"""Independent bounded joined reconstruction from an explicit sealed image.

Output is provisional until the caller consumes both originals to EOF and checks
the complete joined size/hash. No source search, fallback, storage or admission.
"""
import base64
import ctypes
import fcntl
import hashlib
import os
import re
import struct
import threading
import time

from stage17_raw_stream_decoder_v1 import row_layout
from stage18_join_reconstruction_v1 import ReconstructionError as Error

PROFILE = 'STAGE18-JOINED-FROM-S180-PRIMARY-REFERENCE-v1'
MARKER = 0x5331385245464A31
MAX_IMAGE = 1024**2
MAX_BLOCK = 4 * 1024**2
MAX_ROWS = 8192
_END = object()


def _need(condition, reason):
    if not condition:
        raise Error('independent reference join: ' + reason)


def _before(deadline):
    _need(type(deadline) is int and time.monotonic_ns() < deadline,
          'deadline expired or invalid')


class _Batch(ctypes.Structure):
    _fields_ = [('producer', ctypes.c_void_p), ('producer_bytes', ctypes.c_size_t),
                ('consumer', ctypes.c_void_p), ('consumer_bytes', ctypes.c_size_t),
                ('prefix', ctypes.c_void_p), ('prefix_bytes', ctypes.c_size_t),
                ('output', ctypes.c_void_p), ('output_bytes', ctypes.c_size_t),
                ('first_offered', ctypes.c_uint64), ('first_accepted', ctypes.c_uint64),
                ('used_producer', ctypes.c_uint64), ('used_consumer', ctypes.c_uint64),
                ('written', ctypes.c_uint64)]


def _whole_blocks(blocks, width, expected, deadline):
    received = 0
    for data in blocks:
        _before(deadline)
        _need(type(data) is bytes and 0 < len(data) <= MAX_BLOCK
              and len(data) % width == 0 and len(data) // width <= MAX_ROWS,
              'bounded whole primary rows required')
        received += len(data) // width
        _need(received <= expected, 'primary stream exceeds declared count')
        yield data
    _before(deadline)
    _need(received == expected, 'primary stream incomplete')


class ReferenceJoiner:
    PROFILE = PROFILE

    def __init__(self, encoded_base85, size_bytes, sha256):
        self._lock = threading.Lock()
        self.descriptor = self.library = self._merge = None
        _need(type(size_bytes) is int and 0 < size_bytes <= MAX_IMAGE
              and type(encoded_base85) is bytes
              and len(encoded_base85) == (size_bytes * 5 + 3) // 4
              and type(sha256) is str and re.fullmatch('[0-9a-f]{64}', sha256),
              'explicit bounded image binding required')
        try:
            raw = base64.b85decode(encoded_base85)
        except ValueError as error:
            raise Error('independent reference join: malformed base85 image') from error
        _need(len(raw) == size_bytes and raw[:4] == b'\x7fELF'
              and hashlib.sha256(raw).hexdigest() == sha256
              and base64.b85encode(raw) == encoded_base85, 'sealed image bytes differ')
        fd = os.memfd_create('stage18-independent-reference-join',
                             os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
        library = None
        try:
            pending = memoryview(raw)
            while pending:
                written = os.write(fd, pending)
                _need(written > 0, 'short image write')
                pending = pending[written:]
            os.fchmod(fd, 0o500)
            seals = fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_SEAL
            fcntl.fcntl(fd, fcntl.F_ADD_SEALS, seals)
            _need(fcntl.fcntl(fd, fcntl.F_GET_SEALS) & seals == seals, 'image sealing failed')
            library = ctypes.CDLL(f'/proc/self/fd/{fd}', mode=os.RTLD_LOCAL | os.RTLD_NOW)
            marker = library.cpu_prefetch_stage18_reference_join_marker_v1
            marker.argtypes = ()
            marker.restype = ctypes.c_uint64
            _need(marker() == MARKER, 'independent reference marker differs')
            layout = library.cpu_prefetch_stage18_reference_join_abi_v1
            layout.argtypes = (ctypes.c_size_t,)
            layout.restype = ctypes.c_size_t
            expected = [ctypes.sizeof(_Batch)] + [getattr(_Batch, key).offset for key, _ in _Batch._fields_]
            _need(all(layout(i) == value for i, value in enumerate(expected)), 'reference ABI layout differs')
            merge = library.cpu_prefetch_stage18_reference_join_v1
            merge.argtypes = (ctypes.POINTER(_Batch),)
            merge.restype = ctypes.c_int
        except BaseException as error:
            if library is not None:
                import _ctypes
                _ctypes.dlclose(library._handle)
            os.close(fd)
            if isinstance(error, (KeyboardInterrupt, SystemExit, GeneratorExit, Error)):
                raise
            raise Error('independent reference join: image lacks reference ABI or cannot load') from error
        self.descriptor, self.library, self._merge = fd, library, merge
        self.image_sha256 = sha256

    def close(self):
        with self._lock:
            library, descriptor = self.library, self.descriptor
            self.library = self.descriptor = self._merge = None
            try:
                if library is not None:
                    import _ctypes
                    _ctypes.dlclose(library._handle)
            finally:
                if descriptor is not None:
                    os.close(descriptor)

    def __del__(self):
        try:
            self.close()
        except (AttributeError, OSError, ImportError):
            pass

    def reconstruct(self, producer_blocks, consumer_blocks, *, run_id, offered_count,
                    accepted_count, deadline_ns):
        _before(deadline_ns)
        with self._lock:
            _need(self._merge is not None, 'reference image owner is closed')
        _need(type(run_id) is str and 0 < len(run_id) <= 4096, 'bounded run identity required')
        try:
            encoded = run_id.encode('utf-8')
        except UnicodeError as error:
            raise Error('independent reference join: invalid run identity') from error
        _need(len(encoded) <= 4096, 'run identity byte bound exceeded')
        for value in (offered_count, accepted_count):
            _need(type(value) is int and 0 <= value < 1 << 64, 'exact uint64 count required')
        _need(accepted_count <= offered_count, 'accepted exceeds offered')
        prefix_bytes, producer_width, consumer_width, joined_width = row_layout(run_id)
        prefix = struct.pack('<I', len(encoded)) + encoded + bytes(prefix_bytes - 4 - len(encoded))
        prefix_owner = ctypes.c_char_p(prefix)
        prefix_pointer = ctypes.cast(prefix_owner, ctypes.c_void_p).value
        producers = _whole_blocks(producer_blocks, producer_width, offered_count, deadline_ns)
        consumers = iter(_whole_blocks(consumer_blocks, consumer_width, accepted_count, deadline_ns))
        capacity = min(4096, MAX_BLOCK // joined_width) * joined_width
        output = ctypes.create_string_buffer(capacity)
        output_used = offered = accepted = consumer_offset = 0
        consumer = b''
        consumer_owner = None
        consumer_pointer = None
        consumer_eof = False
        for producer in producers:
            producer_owner = ctypes.c_char_p(producer)
            producer_pointer = ctypes.cast(producer_owner, ctypes.c_void_p).value
            producer_offset = 0
            while producer_offset < len(producer):
                _before(deadline_ns)
                producer_rows = (len(producer) - producer_offset) // producer_width
                consumer_rows = (len(consumer) - consumer_offset) // consumer_width
                room = (capacity - output_used) // joined_width
                batch = _Batch(producer_pointer + producer_offset, len(producer) - producer_offset,
                    consumer_pointer + consumer_offset if consumer_pointer is not None else None,
                    len(consumer) - consumer_offset, prefix_pointer, prefix_bytes,
                    ctypes.addressof(output) + output_used, capacity - output_used,
                    offered, accepted, 0, 0, 0)
                with self._lock:
                    _need(self._merge is not None, 'reference image owner is closed')
                    status = self._merge(ctypes.byref(batch))
                _before(deadline_ns)
                _need(status == 0, 'primary identity/flags/clock reconciliation failed')
                _need(batch.used_producer <= producer_rows and batch.used_consumer <= consumer_rows
                      and batch.written == batch.used_consumer and batch.written <= room
                      and batch.used_consumer <= batch.used_producer,
                      'reference progress exceeds supplied rows/output')
                if batch.used_producer == 0:
                    # Consumers are demanded only when the producer-position
                    # merge reaches an accepted row; FULL-only blocks need none.
                    if consumer_offset == len(consumer) and not consumer_eof:
                        following = next(consumers, _END)
                        if following is _END:
                            consumer_eof = True
                            consumer = b''
                            consumer_owner = consumer_pointer = None
                        else:
                            consumer = following
                            consumer_owner = ctypes.c_char_p(consumer)
                            consumer_pointer = ctypes.cast(consumer_owner, ctypes.c_void_p).value
                        consumer_offset = 0
                        continue
                    raise Error('independent reference join: unmatched primary rows or no progress')
                producer_offset += batch.used_producer * producer_width
                consumer_offset += batch.used_consumer * consumer_width
                offered += batch.used_producer
                accepted += batch.used_consumer
                output_used += batch.written * joined_width
                if output_used == capacity:
                    yield ctypes.string_at(output, output_used)
                    output_used = 0
        _need(consumer_offset == len(consumer), 'unmatched buffered consumer rows')
        _need(next(consumers, _END) is _END, 'unmatched consumer tail')
        _need(offered == offered_count and accepted == accepted_count, 'primary stream totals differ')
        _before(deadline_ns)
        if output_used:
            yield ctypes.string_at(output, output_used)
