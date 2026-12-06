"""Bounded local original-fsync evidence, guarded by fixed D436 live analysis.

No transport, backup, final cleanup, release or experiment authority. Historical
receipt bytes record local fsync evidence; they cannot create a live owner.
The caller keeps source/pair/replay/population alive until this owner is closed.
Qualified code in the creating Python process/thread is the trust boundary.
"""
from contextlib import ExitStack
from dataclasses import asdict, dataclass
import fcntl
import hashlib
import json
import os
import stat
import threading
import time

import stage18_session_archive_v1 as live

checkpoint = live.checkpoint
_TOKEN = object()
WINDOW_NS = 604800000000000
SCOPE_KEYS = frozenset(('session_id', 'declaration_sha256', 'exact_request_sha256',
    'program_scope_sha256', 'source_bank_report_sha256', 'window_start_monotonic_ns',
    'window_end_monotonic_ns'))
BINDING_KEYS = SCOPE_KEYS | {'execution_ordinal', 'run_id', 'warmup_run_id',
                            'prospective_capture_sha256', 'checkpoint_sha256'}
FALSE_FLAGS = tuple(dict.fromkeys((*live.FALSE_FLAGS, 'independent_backup_verified',
    'final_cleanup_verified', 'storage_policy_authorized', 'data_deletion_authorized',
    'raw_release_authority', 'experiment_authority', 'experiment_started')))


class Error(ValueError):
    def __init__(self, message):
        super().__init__('Stage18 local retention: ' + str(message))
        self.audit = dict(status='FAILED_NO_LIVE_RETENTION', reason=str(message)[:2048],
            partial_evidence_must_be_retained=True, **{k: False for k in FALSE_FLAGS})


def need(ok, message):
    if not ok:
        raise Error(message)


def _uint(value, label, minimum=0):
    return checkpoint.family.uint(value, label, minimum=minimum, maximum=2**63-1)


def _window(scope, deadline):
    start, end = scope['window_start_monotonic_ns'], scope['window_end_monotonic_ns']
    need(end - start == WINDOW_NS, 'fixed original seven-day window required')
    need(start <= time.monotonic_ns() < end, 'outside original window')
    need(deadline <= end, 'analysis deadline exceeds original end')
    checkpoint.before(deadline)


def _scope(value, maximum, nodes, deadline):
    need(type(value) is dict and set(value) == SCOPE_KEYS, 'exact scope keys required')
    value = checkpoint._snapshot(value, maximum, nodes, deadline)
    need(type(value['session_id']) is str and 0 < len(value['session_id']) <= 256,
         'bounded nonempty session identity required')
    for key in SCOPE_KEYS:
        if key.endswith('_sha256'):
            digest = value[key]
            need(type(digest) is str and len(digest) == 64
                 and all(c in '0123456789abcdef' for c in digest), 'lowercase SHA-256 required')
    for key in ('window_start_monotonic_ns', 'window_end_monotonic_ns'):
        _uint(value[key], key)
    _window(value, deadline)
    return value


def _encoded(value, maximum, nodes, deadline):
    value = checkpoint._snapshot(value, maximum, nodes, deadline)
    raw = json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                     separators=(',', ':')).encode('utf-8')
    need(0 < len(raw) <= maximum, 'encoded record byte quota exceeded')
    checkpoint.before(deadline)
    return raw


def _epoch(fd):
    s = os.fstat(fd)
    return (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns)


def _regular(fd):
    s = os.fstat(fd)
    need(stat.S_ISREG(s.st_mode) and s.st_uid == os.geteuid() and s.st_nlink == 1,
         'owned single-link regular file required')


def _directory_check(path, fd):
    checkpoint._directory(path, 'retention namespace')
    s = path.stat(follow_symlinks=False)
    need((s.st_dev, s.st_ino) == _epoch(fd)[:2], 'retention directory replaced')


def _usage(fd, maximum_entries, deadline):
    total = 0
    with os.scandir(fd) as entries:
        for count, entry in enumerate(entries, 1):
            checkpoint.before(deadline)
            need(count <= maximum_entries, 'metadata namespace entry quota exceeded')
            s = entry.stat(follow_symlinks=False)
            need(stat.S_ISREG(s.st_mode) and s.st_uid == os.geteuid() and s.st_nlink == 1,
                 'metadata namespace contains an unsafe entry')
            total += s.st_size
    return total


@dataclass(frozen=True)
class Receipt:
    file_name: str
    size_bytes: int
    sha256: str


def _verify_record(directory_fd, held_fd, epoch, ref, deadline):
    checkpoint.before(deadline)
    _regular(held_fd)
    need(_epoch(held_fd) == epoch and stat.S_IMODE(epoch[2]) == 0o400,
         'immutable metadata descriptor changed')
    fd = os.open(ref.file_name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                 dir_fd=directory_fd)
    try:
        need(_epoch(fd) == epoch, 'immutable metadata pathname changed')
        for source in (held_fd, fd):
            digest = hashlib.sha256()
            offset = 0
            while offset < ref.size_bytes:
                checkpoint.before(deadline)
                data = os.pread(source, min(65536, ref.size_bytes - offset), offset)
                need(bool(data), 'short metadata read')
                offset += len(data)
                digest.update(data)
            need(digest.hexdigest() == ref.sha256 and _epoch(source) == epoch,
                 'immutable metadata bytes changed')
        need(_epoch(held_fd) == epoch, 'metadata changed during verification')
        s = os.stat(ref.file_name, dir_fd=directory_fd, follow_symlinks=False)
        need((s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_nlink, s.st_size,
              s.st_mtime_ns, s.st_ctime_ns) == epoch, 'metadata path changed during read')
    finally:
        os.close(fd)
    checkpoint.before(deadline)


def _publish(stack, directory_fd, name, raw, quota, nodes, reserve, deadline):
    used = _usage(directory_fd, nodes, deadline)
    need(used + len(raw) <= quota, 'total metadata quota exceeded')
    free = os.fstatvfs(directory_fd)
    need(free.f_bavail * free.f_frsize >= len(raw) + reserve, 'free-space reserve exceeded')
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                 0o600, dir_fd=directory_fd)
    try:
        _regular(fd)
        offset = 0
        while offset < len(raw):
            checkpoint.before(deadline)
            written = os.write(fd, memoryview(raw)[offset:])
            need(written > 0, 'short metadata write')
            offset += written
        os.fsync(fd)
        os.fchmod(fd, 0o400)
        os.fsync(fd)
        epoch = _epoch(fd)
    finally:
        os.close(fd)
    os.fsync(directory_fd)
    ref = Receipt(name, len(raw), hashlib.sha256(raw).hexdigest())
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                 dir_fd=directory_fd)
    stack.callback(os.close, fd)
    _verify_record(directory_fd, fd, epoch, ref, deadline)
    return fd, epoch, ref


@dataclass(frozen=True)
class RetentionSnapshot:
    binding: dict
    original_root: object
    original_root_identity: tuple
    deadline_ns: int
    outcome: object
    primary_gate: str
    receipt: Receipt


class RetainedCapture:
    """Live local lease, never reconstructible from historical receipt files."""
    def __init__(self, token, *, stack, root, root_fd, feedback, feedback_fd, guard,
                 arguments, scope, binding, outcome, primary_gate, records):
        need(token is _TOKEN, 'only retain_capture creates a live retention owner')
        self._pid = os.getpid()
        self._thread = threading.current_thread()
        self._stack = stack
        self._closed = False
        self._root, self._root_fd = root, root_fd
        self._feedback, self._feedback_fd = feedback, feedback_fd
        self._guard = guard
        self._deadline = arguments['deadline_ns']
        self._source, self._pair = arguments['owner'], arguments['pair']
        self._replay, self._population = arguments['replay'], arguments['population']
        self._scope, self._binding = scope, binding
        self._outcome, self._primary_gate, self._records = outcome, primary_gate, records

    def _identity(self):
        need(os.getpid() == self._pid and threading.current_thread() is self._thread,
             'retention owner belongs to another process/thread')

    def _check(self):
        try:
            self._identity()
            need(not self._closed, 'retention owner closed')
            _window(self._scope, self._deadline)
            self._source._check()
            self._pair._check()
            self._replay.check(self._deadline)
            self._population._check(self._deadline)
            need(self._source._declaration_sha == self._binding['declaration_sha256']
                 and self._source._report_sha == self._binding['source_bank_report_sha256']
                 and self._population._digest == self._binding['declaration_sha256'],
                 'live source/population binding changed')
            _directory_check(self._root, self._root_fd)
            _directory_check(self._feedback, self._feedback_fd)
            for index, stream in enumerate(self._guard.streams):
                _regular(stream.file.fileno())
                for _ in self._guard.blocks(index):
                    pass
            for fd, epoch, ref in self._records:
                _verify_record(self._feedback_fd, fd, epoch, ref, self._deadline)
            _directory_check(self._feedback, self._feedback_fd)
            _window(self._scope, self._deadline)
        except Error:
            raise
        except (ValueError, TypeError, KeyError, OSError, ArithmeticError, RuntimeError) as error:
            raise Error(str(error)) from error

    @property
    def binding(self):
        self._check()
        return dict(self._binding)

    def snapshot(self):
        """One full integrity check for a coherent set of handoff facts.

        Calling each convenience property separately repeats full original-byte
        verification. The fixed parent uses this snapshot, then rechecks once
        immediately before its acknowledgement.
        """
        self._check()
        return RetentionSnapshot(dict(self._binding), self._root,
            _epoch(self._root_fd)[:2], self._deadline, self._outcome,
            self._primary_gate, self._records[1][2])

    @property
    def original_root(self):
        self._check()
        return self._root

    @property
    def original_root_identity(self):
        self._check()
        return _epoch(self._root_fd)[:2]

    @property
    def deadline_ns(self):
        self._check()
        return self._deadline

    @property
    def outcome(self):
        self._check()
        return self._outcome

    @property
    def primary_gate(self):
        self._check()
        return self._primary_gate

    @property
    def receipt(self):
        self._check()
        return self._records[1][2]

    def close(self):
        self._identity()
        if not self._closed:
            self._closed = True
            self._guard.active = False
            self._stack.close()

    def __enter__(self):
        self._check()
        return self

    def __exit__(self, *exc):
        self.close()


def retain_capture(original_root, *, feedback_root, scope, analysis_arguments,
                   maximum_record_bytes, maximum_record_nodes,
                   maximum_total_metadata_bytes, reserve_bytes):
    """Publish two fresh fixed records in an existing owned feedback directory.

    The nonblocking directory flock lasts until close. All failure prefixes stay
    in place, including partially written records. There is no retry or unlink.
    """
    try:
        for value, label in ((maximum_record_bytes, 'record bytes'),
                             (maximum_record_nodes, 'record nodes'),
                             (maximum_total_metadata_bytes, 'total metadata bytes')):
            _uint(value, label, 1)
        _uint(reserve_bytes, 'free reserve')
        need(type(analysis_arguments) is dict, 'explicit fixed live analysis arguments required')
        arguments = dict(analysis_arguments)
        deadline = _uint(arguments['deadline_ns'], 'analysis deadline', 1)
        scope = _scope(scope, maximum_record_bytes, maximum_record_nodes, deadline)
        root = checkpoint._directory(original_root, 'original root')
        feedback = checkpoint._directory(feedback_root, 'feedback root')
        scratch = checkpoint._directory(arguments['scratch_parent'], 'scratch root')
        source = arguments['owner']
        need(type(source) is live.phase.sources._Owner, 'live original source owner required')
        source._check()
        protected = {root, scratch, *(p.parent for p in source._originals)}
        for path in protected:
            need(not feedback.is_relative_to(path) and not path.is_relative_to(feedback),
                 'feedback aliases original/scratch/source-bank namespace')
            s, t = path.stat(), feedback.stat()
            need((s.st_dev, s.st_ino) != (t.st_dev, t.st_ino), 'feedback directory identity alias')
        ordinal = checkpoint.family.uint(arguments['execution_ordinal'], 'capture ordinal', maximum=1439)
        analysis_name = f's18-e{ordinal}-live-analysis.json'
        receipt_name = f's18-e{ordinal}-live-retention.json'
        with ExitStack() as stack:
            fd = os.open(feedback, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
            stack.callback(os.close, fd)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _directory_check(feedback, fd)
            used = _usage(fd, maximum_record_nodes, deadline)
            need(used <= maximum_total_metadata_bytes, 'total metadata quota exceeded')
            free = os.fstatvfs(fd)
            need(free.f_bavail * free.f_frsize >= maximum_total_metadata_bytes - used + reserve_bytes,
                 'free-space reserve exceeded')
            for name in (analysis_name, receipt_name):
                try:
                    os.stat(name, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                raise Error('fixed record already exists; no retry')
            original_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
            stack.callback(os.close, original_fd)
            _directory_check(root, original_fd)
            with live.validated_capture(root, **arguments) as result:
                _window(scope, deadline)
                binding = {key: result.binding[key] for key in BINDING_KEYS - SCOPE_KEYS}
                for key in ('declaration_sha256', 'source_bank_report_sha256'):
                    need(result.binding[key] == scope[key], 'original-derived scope binding differs')
                binding.update(scope)
                refs = checkpoint._snapshot(list(result.originals), maximum_record_bytes,
                                            maximum_record_nodes, deadline)
                need(len(refs) == 7, 'seven original references required')
                streams = []
                for ref in refs:
                    stream = live.phase.kernel.raw._open_stream(stack, original_fd,
                        checkpoint._artifact({k: v for k, v in ref.items() if k not in ('device', 'inode')}),
                        'retained original')
                    _regular(stream.file.fileno())
                    need(_epoch(stream.file.fileno())[:2] == (ref['device'], ref['inode']),
                         'original-derived file identity differs')
                    streams.append(stream)
                guard = checkpoint._Guard(root, original_fd, streams, deadline)
                guard.directories = checkpoint.capture.lifecycle._directories(stack, original_fd, streams)
                need(len({e[:2] for e in guard.epochs}) == 7, 'seven distinct originals required')
                for index, stream in enumerate(streams):
                    _window(scope, deadline)
                    for _ in guard.blocks(index):
                        pass
                    os.fsync(stream.file.fileno())
                os.fsync(original_fd)
                guard.check()
                document = dict(schema_version='cpu-prefetch-stage18-live-analysis/1',
                    binding=binding, live_binding=result.binding,
                    outcome=asdict(result.outcome), primary_gate=result.primary_gate,
                    originals=refs, arena_report=result.arena_report, claims=result.claims)
                raw = _encoded(document, maximum_record_bytes, maximum_record_nodes, deadline)
                _directory_check(feedback, fd)
                analysis_record = _publish(stack, fd, analysis_name, raw, maximum_total_metadata_bytes,
                                           maximum_record_nodes, reserve_bytes, deadline)
                _window(scope, deadline)
            # Successful D436 context exit is a prerequisite for the receipt.
            for index in range(7):
                for _ in guard.blocks(index):
                    pass
            _window(scope, deadline)
            _verify_record(fd, *analysis_record, deadline)
            receipt = dict(schema_version='cpu-prefetch-stage18-live-retention/1',
                binding=binding, analysis=asdict(analysis_record[2]), originals=refs,
                outcome=asdict(result.outcome), primary_gate=result.primary_gate,
                local_original_fsync_completed=True, **{k: False for k in FALSE_FLAGS})
            raw = _encoded(receipt, maximum_record_bytes, maximum_record_nodes, deadline)
            _directory_check(feedback, fd)
            receipt_record = _publish(stack, fd, receipt_name, raw, maximum_total_metadata_bytes,
                                      maximum_record_nodes, reserve_bytes, deadline)
            retained = RetainedCapture(_TOKEN, stack=stack, root=root, root_fd=original_fd,
                feedback=feedback, feedback_fd=fd, guard=guard, arguments=arguments, scope=scope,
                binding=binding, outcome=result.outcome, primary_gate=result.primary_gate,
                records=(analysis_record, receipt_record))
            retained._check()
            retained._stack = stack.pop_all()
            return retained
    except Error:
        raise
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError, RuntimeError, IndexError) as error:
        raise Error(str(error)) from error
