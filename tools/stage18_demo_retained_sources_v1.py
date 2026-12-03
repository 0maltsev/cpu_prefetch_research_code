"""Bounded D507 byte custody, exclusively for a qualified outer admission.

RetainedBank(root, declaration, expected_author_sha256, deadline_ns) takes the
predecessor's *sources* directory, an externally authenticated author snapshot
hash and the already qualified frozen declaration. It grants no authority and
performs no RNG, schedule replay, execution, admission or Window operation.
check(deadline_ns) checks captured epochs/censuses without reading payloads.
copy_into(destination, deadline_ns) requires an existing empty private bank;
partial copies remain on failure. The outer must independently replay all72
copied sources into a fresh live owner before use. Attempt01 is read only.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from functools import wraps
import hashlib
import os
from pathlib import Path
import stat
import time
from weakref import WeakKeyDictionary

import stage17_formal_archive_v1 as archive

MAX_PAYLOAD = 4 * 1024**3
MAX_METADATA = 32 * 1024**2
MAX_FILE = 4 * 1024**3
CHUNK = 1024**2
SCHEMA = 'cpu-prefetch-stage18-demo-source-preparation/1'
DECLARATION_SCHEMA = 'cpu-prefetch-stage18-demo-input-declaration/1'
KINDS = (('binary', '.u64be'), ('envelope', '-schedule.json'),
         ('derivation', '-derivation.json'))
ROW_KEYS = frozenset(('source_ordinal', 'offered_count', 'binary', 'envelope', 'derivation'))
COORDINATES = ('block_id', 'context_id', 'phase')
FILE_KEYS = frozenset(('artifact_id', 'path', 'size_bytes', 'sha256'))
ROOT_RECORDS = frozenset(('declaration.json', 'author-complete.json', 'preparation.json',
                          'author-jobs.json', 'author-attempt.json', 'verified-bank.json',
                          'failure.json', 'bank-closed.json'))
BANK_NAMES = frozenset(f'source-{ordinal:03d}{suffix}' for ordinal in range(72) for _, suffix in KINDS)
_STATES = WeakKeyDictionary()


class Error(ValueError):
    pass


def _need(condition, message):
    if not condition:
        raise Error('Stage18 retained sources: ' + message)


def _public(function):
    @wraps(function)
    def call(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except Error:
            raise
        except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError) as error:
            raise Error('Stage18 retained sources: ' + str(error)) from error
    return call


def _before(deadline_ns):
    _need(type(deadline_ns) is int and 0 < deadline_ns <= (1 << 64)-1,
          'finite positive caller deadline required')
    _need(time.monotonic_ns() < deadline_ns, 'caller deadline expired')


def _epoch(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _identity(info):
    return _epoch(info)[:5]


def _path(value):
    path = Path(value)
    _need(path.is_absolute() and '..' not in path.parts and path != Path('/'),
          'absolute canonical path required')
    return path


@contextmanager
def _directory(path, deadline_ns):
    """Walk using anchored descriptors; never follow a substituted ancestor."""
    _before(deadline_ns)
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        for component in ('', *path.parts[1:]):
            _before(deadline_ns)
            if component:
                child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
                                | os.O_CLOEXEC, dir_fd=fd)
                old, fd = fd, child
                os.close(old)
            info = os.fstat(fd)
            _need(stat.S_ISDIR(info.st_mode) and info.st_uid == 0
                  and (not info.st_mode & 0o022 or info.st_mode & stat.S_ISVTX),
                  'root-owned protected directory/ancestor required')
        yield fd
        _before(deadline_ns)
    finally:
        os.close(fd)


def _private(info):
    _need(stat.S_ISDIR(info.st_mode) and info.st_uid == 0
          and stat.S_IMODE(info.st_mode) == 0o700, 'root-owned private directory required')


def _regular(info):
    _need(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and info.st_nlink == 1
          and stat.S_IMODE(info.st_mode) == 0o400, 'root-owned singly-linked protected file required')
    _need(0 <= info.st_size <= MAX_FILE, 'per-file byte limit exceeded')


def _census(fd, allowed, deadline_ns):
    names = set()
    with os.scandir(fd) as entries:
        for entry in entries:
            _before(deadline_ns)
            _need(entry.name in allowed and entry.name not in names, 'extra or unowned file in census')
            names.add(entry.name)
    return frozenset(names)


@dataclass(frozen=True)
class _File:
    path: Path
    epoch: tuple
    size: int
    sha256: str


@contextmanager
def _reader(file, deadline_ns):
    with _directory(file.path.parent, deadline_ns) as parent:
        fd = os.open(file.path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                     | os.O_CLOEXEC, dir_fd=parent)
        try:
            _regular(os.fstat(fd))
            _need(_epoch(os.fstat(fd)) == file.epoch, 'original file epoch changed')
            yield fd
            _need(_epoch(os.fstat(fd)) == file.epoch
                  == _epoch(os.stat(file.path.name, dir_fd=parent, follow_symlinks=False)),
                  'original file epoch changed during read')
            _before(deadline_ns)
        finally:
            os.close(fd)


def _read(fd, file, deadline_ns, *, collect=False, writer=None):
    digest, total, parts = hashlib.sha256(), 0, []
    while True:
        _before(deadline_ns)
        _need(_epoch(os.fstat(fd)) == file.epoch, 'file epoch changed during read')
        block = os.read(fd, min(CHUNK, file.size-total+1))
        if not block:
            break
        total += len(block)
        _need(total <= file.size, 'file exceeded original extent')
        digest.update(block)
        if collect:
            parts.append(block)
        if writer is not None:
            view = memoryview(block)
            while view:
                _before(deadline_ns)
                count = os.write(writer, view)
                _need(count > 0, 'copy write made no progress')
                view = view[count:]
    _need(total == file.size and digest.hexdigest() == file.sha256, 'file size/hash mismatch')
    _before(deadline_ns)
    return b''.join(parts) if collect else None


class RetainedBank:
    @_public
    def __init__(self, root, declaration, expected_author_sha256, deadline_ns):
        _before(deadline_ns)
        archive.sha(expected_author_sha256, 'externally authenticated author SHA256')
        self._root = _path(root)
        self._bank = self._root/'bank'
        self._directories = {}
        self._ancestors = {}
        for path in reversed(self._root.parents):
            with _directory(path, deadline_ns) as fd:
                self._ancestors[path] = _identity(os.fstat(fd))
        for path in (self._root, self._bank):
            with _directory(path, deadline_ns) as fd:
                _private(os.fstat(fd))
                self._directories[path] = _epoch(os.fstat(fd))
        with _directory(self._root, deadline_ns) as fd:
            self._root_names = _census(fd, ROOT_RECORDS | {'bank'}, deadline_ns)
        _need({'bank', 'author-complete.json', 'declaration.json'} <= self._root_names,
              'incomplete original source metadata census')
        with _directory(self._bank, deadline_ns) as fd:
            _need(_census(fd, BANK_NAMES, deadline_ns) == BANK_NAMES, 'complete216-file bank required')

        self._files = {}
        metadata_total = 0
        documents = {}
        for name in sorted(self._root_names - {'bank'}):
            path = self._root/name
            info = path.stat(follow_symlinks=False)
            _regular(info)
            metadata_total += info.st_size
            _need(0 < info.st_size and metadata_total <= MAX_METADATA, 'metadata byte limit exceeded')
            file = _File(path, _epoch(info), info.st_size, '')
            with _reader(file, deadline_ns) as fd:
                digest, parts, total = hashlib.sha256(), [], 0
                while True:
                    _before(deadline_ns)
                    block = os.read(fd, min(CHUNK, file.size-total+1))
                    if not block:
                        break
                    total += len(block)
                    _need(total <= file.size, 'metadata exceeded original extent')
                    parts.append(block)
                    digest.update(block)
                _need(total == file.size, 'metadata extent changed')
            raw = b''.join(parts)
            file = _File(path, file.epoch, file.size, digest.hexdigest())
            self._files[path] = file
            if name == 'author-complete.json':
                _need(file.sha256 == expected_author_sha256, 'authenticated author SHA256 mismatch')
            if name == 'author-jobs.json':
                archive.parse_json(b'{"jobs":' + raw + b'}')
            else:
                documents[name] = archive.parse_json(raw)
            _before(deadline_ns)

        saved = documents['declaration.json']
        _need(type(declaration) is dict and saved == declaration
              and archive.canonical(declaration) == archive.canonical(saved),
              'frozen declaration differs from actual declaration bytes/hash')
        schedules = saved.get('schedules')
        _need(saved.get('schema_version') == DECLARATION_SCHEMA and type(schedules) is list
              and len(schedules) == 72 and len(saved.get('source_limits', ())) == 72
              and len(saved.get('block_inputs', ())) == 2 and len(saved.get('captures', ())) == 360,
              'incomplete frozen demo declaration')
        author = documents['author-complete.json']
        rows = author.get('authored')
        _need(author.get('schema_version') == SCHEMA and type(rows) is list and len(rows) == 72,
              'complete72 authored rows required')
        result_rows, artifacts = [], set()
        payload_total = 0
        for ordinal, (row, schedule) in enumerate(zip(rows, schedules, strict=True)):
            _before(deadline_ns)
            _need(type(row) is dict and set(row) == ROW_KEYS | set(COORDINATES)
                  and type(row['source_ordinal']) is int and row['source_ordinal'] == ordinal
                  and type(schedule) is dict and type(schedule.get('source_ordinal')) is int
                  and schedule['source_ordinal'] == ordinal
                  and all(row[key] == schedule[key] for key in COORDINATES),
                  'original authored row/declaration coordinates differ')
            count, maximum = row['offered_count'], schedule['maximum_offered_count']
            _need(type(count) is int and type(maximum) is int and 0 <= count <= maximum,
                  'original offered count differs from frozen limit')
            for kind, suffix in KINDS:
                binding = row[kind]
                _need(type(binding) is dict and set(binding) == FILE_KEYS, 'incomplete artifact metadata')
                path = self._bank/f'source-{ordinal:03d}{suffix}'
                _need(binding['path'] == str(path), 'artifact path escaped original bank')
                artifact, size = binding['artifact_id'], binding['size_bytes']
                _need(type(artifact) is str and 0 < len(artifact.encode()) <= 256
                      and artifact not in artifacts, 'artifact identity missing/aliased')
                artifacts.add(artifact)
                archive.sha(binding['sha256'], 'original artifact SHA256')
                _need(type(size) is int and 0 <= size <= MAX_FILE, 'per-file byte limit exceeded')
                if kind == 'binary':
                    _need(artifact == schedule['artifact_id'] and size == count*8,
                          'binary identity/count/extent differs')
                    payload_total += size
                else:
                    _need(size > 0, 'nonempty artifact metadata required')
                    metadata_total += size
                _need(payload_total <= MAX_PAYLOAD and metadata_total <= MAX_METADATA,
                      'whole-bank payload/metadata byte limit exceeded')
                info = path.stat(follow_symlinks=False)
                _regular(info)
                _need(info.st_size == size, 'original artifact extent differs')
                self._files[path] = _File(path, _epoch(info), size, binding['sha256'])
            result_rows.append({key: row[key] for key in ROW_KEYS})
        _need(author.get('actual_process_observation', {}).get('results') == result_rows,
              'authored metadata differs from original process results')
        self._result_raw = archive.canonical({'results': result_rows})
        for path, file in self._files.items():
            if path.parent == self._bank:
                with _reader(file, deadline_ns) as fd:
                    raw = _read(fd, file, deadline_ns, collect=path.suffix == '.json')
                if raw is not None:
                    archive.parse_json(raw)
        _STATES[self] = self._state()
        self.check(deadline_ns)

    def _state(self):
        return (self._root, self._bank, tuple(self._directories.items()), tuple(self._ancestors.items()),
                tuple(self._files.items()), self._root_names, self._result_raw)

    @_public
    def check(self, deadline_ns):
        """Fresh bounded census/epoch checks; never read or rehash payloads."""
        _before(deadline_ns)
        _need(_STATES.get(self) == self._state(), 'original retained-bank object state changed')
        for path, identity in self._ancestors.items():
            with _directory(path, deadline_ns) as fd:
                _need(_identity(os.fstat(fd)) == identity, 'original ancestor identity changed')
        for path, epoch in self._directories.items():
            with _directory(path, deadline_ns) as fd:
                _need(_epoch(os.fstat(fd)) == epoch, 'original directory epoch changed')
                allowed = self._root_names if path == self._root else BANK_NAMES
                _need(_census(fd, allowed, deadline_ns) == allowed, 'original complete census changed')
                for file in self._files.values():
                    if file.path.parent == path:
                        _before(deadline_ns)
                        info = os.stat(file.path.name, dir_fd=fd, follow_symlinks=False)
                        _regular(info)
                        _need(_epoch(info) == file.epoch, 'original file epoch changed')
                _need(_epoch(os.fstat(fd)) == epoch, 'directory changed during census')
        _before(deadline_ns)

    @_public
    def copy_into(self, destination, deadline_ns):
        """Copy216 originals into an existing empty private bank; return rows.

        All artifact metadata is preserved except paths. Every new file uses
        O_EXCL, is fsynced and independently reopened for full hash readback.
        No failure deletes originals or partial destination evidence.
        """
        self.check(deadline_ns)
        destination = _path(destination)
        _need(destination != self._root and self._root not in destination.parents
              and destination not in self._root.parents, 'destination overlaps original prefix')
        copies = []
        with _directory(destination, deadline_ns) as target:
            _private(os.fstat(target))
            identity = _identity(os.fstat(target))
            _need(not _census(target, frozenset(), deadline_ns), 'empty destination required')
            rows = archive.parse_json(self._result_raw)['results']
            for row in rows:
                for kind, _ in KINDS:
                    _before(deadline_ns)
                    binding = row[kind]
                    source = self._files[Path(binding['path'])]
                    with _reader(source, deadline_ns) as reader:
                        writer = os.open(source.path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                                         | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=target)
                        try:
                            _read(reader, source, deadline_ns, writer=writer)
                            os.fchmod(writer, 0o400)
                            os.fsync(writer)
                            info = os.fstat(writer)
                            _regular(info)
                            copied = _File(destination/source.path.name, _epoch(info), source.size, source.sha256)
                        finally:
                            os.close(writer)
                    with _reader(copied, deadline_ns) as reader:
                        _read(reader, copied, deadline_ns)
                    copies.append(copied)
                    binding['path'] = str(copied.path)
            os.fsync(target)
            self.check(deadline_ns)
            with _directory(destination, deadline_ns) as current:
                _need(_identity(os.fstat(current)) == identity == _identity(os.fstat(target)),
                      'destination directory identity changed')
                epoch = _epoch(os.fstat(current))
                _need(_census(current, BANK_NAMES, deadline_ns) == BANK_NAMES, 'copied census differs')
                for file in copies:
                    _before(deadline_ns)
                    _need(_epoch(os.stat(file.path.name, dir_fd=current, follow_symlinks=False)) == file.epoch,
                          'copied artifact epoch changed')
                _need(_epoch(os.fstat(current)) == epoch, 'destination changed during final census')
        _before(deadline_ns)
        return {'results': rows}
