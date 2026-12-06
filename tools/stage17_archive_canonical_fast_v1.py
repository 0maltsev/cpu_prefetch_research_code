"""Exact JCS-I64-v1 bytes with a guarded builtin JSON-tree fast path.

ASCII object keys have identical UTF-16 and Python sort order. With only
builtin integer/boolean/null/string leaves, the C JSON encoder emits the same
bytes as the original canonicalizer. Every other input uses the original
implementation, including its numeric formatting and error behavior.
"""
from __future__ import annotations

import json

import check_canonical as original

MAX_DEPTH = 128
MIN_INTEGER = -(1 << 63)
MAX_INTEGER = (1 << 64) - 1


def canonical(value) -> bytes:
    pending = [(value, 0)]
    seen = set()
    while pending:
        item, depth = pending.pop()
        kind = type(item)
        if kind is int:
            if not MIN_INTEGER <= item <= MAX_INTEGER:
                break
        elif kind is str or kind is bool or item is None:
            continue
        elif kind is list or kind is dict:
            # A container at depth zero is the first nesting level. Shared
            # containers fall back even when acyclic; no alias is inferred safe.
            if depth >= MAX_DEPTH or id(item) in seen:
                break
            seen.add(id(item))
            if kind is dict:
                if any(type(key) is not str or not key.isascii() for key in item):
                    break
                children = item.values()
            else:
                children = item
            # Validate leaves here instead of allocating a stack tuple and
            # visiting the outer dispatch for every scalar in every record.
            # Only containers need a depth and identity check. Do not omit
            # scalar bounds/types or forget a failure after valid siblings.
            for child in children:
                child_kind = type(child)
                if child_kind is str or child_kind is bool or child is None:
                    continue
                if child_kind is int:
                    if MIN_INTEGER <= child <= MAX_INTEGER:
                        continue
                    break
                if child_kind is list or child_kind is dict:
                    pending.append((child, depth + 1))
                    continue
                break
            else:
                continue
            break
        else:
            break
    else:
        return json.dumps(value, sort_keys=True, separators=(',', ':'),
                          ensure_ascii=False, allow_nan=False).encode('utf-8')
    return original.canonicalize(value).encode('utf-8')
