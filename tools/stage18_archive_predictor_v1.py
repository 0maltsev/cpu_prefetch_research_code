"""Experimental cold-storage predictor, not an admitted codec or run authority.

Preserves arbitrary bytes, including invalid evidence and FULL sentinels. No
measurement, frame format, current encoder or existing archive is changed.
"""
from __future__ import annotations

import array
import sys

MASK = (1 << 64) - 1
MAX_BYTES = 4 * 1024**2
MAX_ROWS = 8192
PROFILE = 'STAGE18-PRIMARY-CLOCK-RESIDUAL-PREDICTOR-v1'
LAYOUTS = {'producer': (15, (3, 5, 7, 9, 11)), 'consumer': (10, (2, 4, 6, 8))}


class PredictorError(ValueError):
    pass


def _words(data, row_bytes, worker):
    if (type(data) is not bytes or type(row_bytes) is not int or row_bytes <= 0
            or row_bytes % 8 or not data or len(data) > MAX_BYTES
            or len(data) % row_bytes or len(data)//row_bytes > MAX_ROWS
            or type(worker) is not str or worker not in LAYOUTS):
        raise PredictorError('bounded whole primary rows and explicit worker required')
    logical, pairs = LAYOUTS[worker]
    columns = row_bytes // 8
    if columns < logical:
        raise PredictorError('primary row too short')
    values = array.array('Q')
    if values.itemsize != 8:
        raise PredictorError('uint64 array representation required')
    values.frombytes(data)
    if sys.byteorder != 'little':
        values.byteswap()
    return values, columns, tuple(columns-logical+i for i in pairs)


def _bytes(values):
    if sys.byteorder != 'little':
        values.byteswap()
    return values.tobytes()


def forward(data: bytes, *, row_bytes: int, worker: str) -> tuple[bytes, int]:
    values, columns, pairs = _words(data, row_bytes, worker)
    # An inferred prediction parameter, not a measured/verified hardware value.
    # Remainders and arbitrary inconsistent pairs are retained in XOR residuals.
    origin = (values[pairs[0]] - values[pairs[0]+1]//1000) & MASK
    for offset in range(0, len(values), columns):
        base = values[offset+pairs[0]]
        for position in pairs:
            raw = values[offset+position]
            values[offset+position+1] ^= ((raw-origin)*1000) & MASK
            if position != pairs[0]:
                values[offset+position] = (raw-base) & MASK
    return _bytes(values), origin


def inverse(data: bytes, *, row_bytes: int, worker: str, origin: int) -> bytes:
    if type(origin) is not int or not 0 <= origin <= MASK:
        raise PredictorError('exact uint64 predictor origin required')
    values, columns, pairs = _words(data, row_bytes, worker)
    for offset in range(0, len(values), columns):
        base = values[offset+pairs[0]]
        for position in pairs:
            if position != pairs[0]:
                values[offset+position] = (values[offset+position]+base) & MASK
            raw = values[offset+position]
            values[offset+position+1] ^= ((raw-origin)*1000) & MASK
    return _bytes(values)
