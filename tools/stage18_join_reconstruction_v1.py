"""Provisional canonical joined bytes from retained primary streams.

This is a reconstruction codec, not independent run validation or admission.
Callers must authenticate all sources, consume both streams to EOF and verify
the complete expected joined size/hash before accepting any yielded bytes.
No file is opened, published, released or deleted here.
"""
import struct
import time

from stage17_raw_stream_decoder_v1 import ACCEPTED_FLAGS, FULL_FLAGS, row_layout

PROFILE = 'STAGE18-JOINED-FROM-S180-PRIMARY-v1'
MAX_BLOCK = 4 * 1024**2
MAX_ROWS = 8192
U64 = (1 << 64) - 1
_END = object()


class ReconstructionError(ValueError):
    pass


def _need(value, message):
    if not value:
        raise ReconstructionError(message)


def _before(deadline):
    _need(type(deadline) is int and time.monotonic_ns() < deadline,
          'joined reconstruction deadline expired/invalid')


def _rows(blocks, run, words, expected, deadline):
    prefix_size, _, _, _ = row_layout(run)
    width = prefix_size + words*8
    encoded = run.encode('utf-8')
    prefix = struct.pack('<I', len(encoded))+encoded+bytes(prefix_size-4-len(encoded))
    decoder = struct.Struct('<'+'Q'*words)
    seen = 0
    for block in blocks:
        _before(deadline)
        _need(type(block) is bytes and 0 < len(block) <= MAX_BLOCK
              and len(block) % width == 0 and len(block)//width <= MAX_ROWS,
              'bounded whole primary rows required')
        for offset in range(0, len(block), width):
            if seen % 256 == 0:
                _before(deadline)
            _need(seen < expected and block[offset:offset+prefix_size] == prefix,
                  'primary row count/run identity differs')
            seen += 1
            yield decoder.unpack_from(block, offset+prefix_size)
    _need(seen == expected, 'primary stream incomplete')
    _before(deadline)


def reconstruct(producer_blocks, consumer_blocks, *, run_id, offered_count,
                accepted_count, deadline_ns):
    _before(deadline_ns)
    _need(type(run_id) is str and 0 < len(run_id) <= 4096,
          'bounded run identity required')
    encoded = run_id.encode('utf-8')
    _need(len(encoded) <= 4096, 'run identity byte bound')
    for count in (offered_count, accepted_count):
        _need(type(count) is int and 0 <= count <= U64, 'exact uint64 count required')
    _need(accepted_count <= offered_count, 'accepted exceeds offered')
    prefix_size, _, _, _ = row_layout(run_id)
    prefix = struct.pack('<I', len(encoded))+encoded+bytes(prefix_size-4-len(encoded))
    producers = _rows(producer_blocks, run_id, 15, offered_count, deadline_ns)
    consumers = _rows(consumer_blocks, run_id, 10, accepted_count, deadline_ns)
    pack = struct.Struct('<24Q').pack
    accepted = 0
    buffer = bytearray()
    for logical in range(offered_count):
        p = next(producers, _END)
        _need(p is not _END and p[0] == logical, 'producer logical sequence differs')
        _need(p[14] in (ACCEPTED_FLAGS, FULL_FLAGS), 'unknown producer flags')
        if p[14] == FULL_FLAGS:
            _need(p[9] == p[10] == p[13] == 0, 'FULL accepted-only fields differ')
            continue
        q = next(consumers, _END)
        _need(q is not _END and p[13] == q[0] == accepted and p[1] == q[1],
              'accepted ordinal/record reconciliation differs')
        joined = (accepted, p[0], p[1], logical, accepted,
                  p[2], p[4], p[6], p[8], p[10], p[12], q[3], q[5], q[7], q[9],
                  p[4]-p[2], p[6]-p[4], p[12]-p[8], p[10]-p[2], q[5]-p[10],
                  q[7]-q[3], q[9]-q[5], q[9]-q[7], q[9]-p[2])
        try:
            row = pack(*joined)
        except struct.error as error:
            raise ReconstructionError('timestamps cannot reproduce uint64 joined rows') from error
        buffer.extend(prefix)
        buffer.extend(row)
        accepted += 1
        if accepted % 4096 == 0:
            yield bytes(buffer)
            buffer.clear()
    _need(next(producers, _END) is _END and next(consumers, _END) is _END
          and accepted == accepted_count, 'unmatched/incomplete primary streams')
    _before(deadline_ns)
    if buffer:
        yield bytes(buffer)
