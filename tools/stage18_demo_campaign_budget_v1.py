"""Engineering-only all-in demo budget and original-window custody.

``prepare(bindings=..., allowances_ns=...)`` accepts exactly BINDINGS/STAGES.
Every allowance is an explicit positive nanosecond upper bound supplied by the
qualified outer. The five SHA256s bind its frozen profile, declaration, source
revision evidence, original EXT001..007 trust evidence and measured-budget
evidence. This module does not verify those evidence contents or claim measured
performance. ``Budget.sha256`` additionally binds the actual allowance values.

``Window(root=..., budget=...)`` creates a NEW private directory and durable
start.json before the caller can begin source work. Each prepared Budget permits
only one start attempt, and there is no reopen/adopt/reset API. Its end is always
original monotonic start + the accepted four-day CAP_NS.
The named target is the conservative interpretation already recorded in
docs/evidence/stage18/DEMO-D464-ACCEPTED-20261201-01/owner-acceptance.json:
2026-12-10 00:00 Moscow = 2026-12-09 21:00 UTC. That earlier cutoff is separate
from the original four-day end and never moves on wall-clock rollback.

Stage deadlines are cumulative from the ORIGINAL start, never now + allowance.
Cleanup precedes collection sealing, matching D491; finalization includes D492's
complete setup/capture/finish pass. The last allowance includes actual external
controller exit and its evidence publication. Call deadline(stage) before work
and recheck it at the boundary; no stage sequencing or task is dispatched here.
Clock/boot/custody failures latch. Failed starts retain their directory/prefix.
The same PID/thread must close the owner even after failure or expiry.

These are engineering records and clocks, not admission capabilities. No source,
scientific, qualification, measurement or execution permission is minted. There
is no CLI, arbitrary JSON parser, hardware access, experiment or timing default.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import threading
import time
from weakref import WeakKeyDictionary

from stage18_demo_contract_v1 import CAP_NS

TARGET_UTC = '2026-12-09T21:00:00Z'
TARGET_REALTIME_NS = int(datetime(2026, 12, 9, 21, tzinfo=timezone.utc).timestamp()) * 10**9
STAGES = (
    'preflight', 'source_author', 'source_verify', 'exact_layout',
    'platform_prepare', 'clock_near', 'clock_far', 'q15', 'collection',
    'child_platform_cleanup', 'collection_sealing', 'finalization',
    'external_exit_publication',
)
BINDINGS = ('profile_sha256', 'declaration_sha256', 'source_revision_sha256',
            'original_seven_sha256', 'measured_budget_sha256')
PERMISSIONS = dict(execution_authority=False, source_generation_authority=False,
                   scientific_authority=False, measurement_authority=False,
                   physical_qualification_authority=False,
                   operational_window_reset_authority=False, automatic_retry_allowed=False)
MAX_RECORD_BYTES = 16384
_TOKEN = object()
_BUDGETS = WeakKeyDictionary()
_STARTS = WeakKeyDictionary()
_WINDOWS = WeakKeyDictionary()


class Error(ValueError):
    pass


def _need(value, message):
    if not value:
        raise Error('Stage18 campaign budget: ' + message)


def _canonical(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    _need(len(raw) <= MAX_RECORD_BYTES, 'bounded engineering record required')
    return raw


def _keys(value, keys, label):
    _need(type(value) is dict and len(value) == len(keys)
          and all(type(key) is str and key in keys for key in value), 'exact ' + label + ' fields required')


class Budget:
    def __init__(self, token, document):
        _need(token is _TOKEN, 'use the bounded prepare function')
        self._raw = _canonical(document)
        _BUDGETS[self] = self._raw

    def _check(self):
        _need(type(self._raw) is bytes and _BUDGETS.get(self) == self._raw,
              'original budget metadata changed')
        return self._raw

    @property
    def sha256(self):
        return hashlib.sha256(self._check()).hexdigest()

    @property
    def total_ns(self):
        return self.snapshot()['total_ns']

    def snapshot(self):
        return json.loads(self._check())


def prepare(*, bindings, allowances_ns):
    """Freeze bounded engineering inputs; SHA locators are not trust verification."""
    _keys(bindings, BINDINGS, 'binding')
    _keys(allowances_ns, STAGES, 'stage allowance')
    for value in bindings.values():
        _need(type(value) is str and len(value) == 64 and re.fullmatch('[0-9a-f]{64}', value),
              'explicit lowercase SHA256 bindings required')
    for value in allowances_ns.values():
        _need(type(value) is int and 0 < value <= CAP_NS, 'finite positive stage allowance required')
    total = sum(allowances_ns.values())
    _need(total <= CAP_NS, 'whole budget exceeds accepted four-day cap')
    return Budget(_TOKEN, dict(schema_version='cpu-prefetch-stage18-demo-campaign-budget/1',
        bindings={key: bindings[key] for key in BINDINGS},
        allowances_ns={key: allowances_ns[key] for key in STAGES}, stage_order=list(STAGES),
        total_ns=total, operational_cap_ns=CAP_NS, named_target_utc=TARGET_UTC,
        named_target_realtime_ns=TARGET_REALTIME_NS, permissions=dict(PERMISSIONS)))


def _boot():
    with open('/proc/sys/kernel/random/boot_id', 'rb') as stream:
        raw = stream.read(128)
    _need(re.fullmatch(rb'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\n?', raw),
          'actual bounded boot identity required')
    return raw.decode().strip()


def _sample_clock():
    boot = _boot()
    before = time.monotonic_ns()
    real = time.time_ns()
    after = time.monotonic_ns()
    _need(_boot() == boot, 'boot changed while reading clocks')
    return boot, before, real, after


def _clock_values(sample):
    boot, before, real, after = sample
    _need(type(boot) is str and re.fullmatch('[0-9a-f-]{36}', boot), 'boot identity required')
    _need(all(type(value) is int and value > 0 for value in (before, real, after))
          and after >= before, 'monotonic clock sample regressed or is invalid')
    return boot, before, real, after


def _stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _directory(info):
    _need(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
          and stat.S_IMODE(info.st_mode) == 0o700, 'protected private window directory required')
    return info.st_dev, info.st_ino


def _ancestor_info(path):
    return path.stat(follow_symlinks=False)


def _parent(root):
    _need(root.is_absolute() and root.name not in ('', '.', '..')
          and root.parent.resolve(strict=True) == root.parent, 'canonical original root path required')
    for ancestor in (root.parent, *root.parent.parents):
        info = _ancestor_info(ancestor)
        _need(stat.S_ISDIR(info.st_mode) and info.st_uid in (0, os.geteuid())
              and (not info.st_mode & 0o022 or info.st_uid == 0 and info.st_mode & stat.S_ISVTX),
              'protected or root-sticky window ancestors required')


def _close(fd, primary=None):
    try:
        os.close(fd)
    except BaseException as error:
        if primary is None:
            raise
        primary.add_note('window descriptor cleanup also failed: ' + str(error))


def _publish(fd, raw):
    writer = os.open('start.json', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                     0o400, dir_fd=fd)
    primary = None
    try:
        view = memoryview(raw)
        while view:
            count = os.write(writer, view)
            _need(count > 0, 'start record write made no progress')
            view = view[count:]
        os.fsync(writer)
    except BaseException as error:
        primary = error
        raise
    finally:
        _close(writer, primary)
    os.fsync(fd)


def _read(fd, root, raw):
    reader = os.open('start.json', os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
    primary = None
    try:
        info = os.fstat(reader)
        _need(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_nlink == 1
              and stat.S_IMODE(info.st_mode) == 0o400 and info.st_size == len(raw),
              'original protected start record changed')
        observed = bytearray()
        while len(observed) <= len(raw):
            block = os.read(reader, len(raw)+1-len(observed))
            if not block:
                break
            observed.extend(block)
        epoch = _stamp(info)
        _need(bytes(observed) == raw and _stamp(os.fstat(reader)) == epoch
              == _stamp(os.stat(root/'start.json', follow_symlinks=False)), 'original start record changed')
        return epoch
    except BaseException as error:
        primary = error
        raise
    finally:
        _close(reader, primary)


@dataclass
class _Owned:
    pid: int
    thread: int
    root: Path
    budget: Budget
    raw: bytes
    fd: int
    parent_fd: int
    identity: tuple
    parent_identity: tuple
    epoch: tuple
    boot: str
    start: int
    real: int
    end: int
    target: int
    stages: dict
    last_mono: int
    last_real: int
    closed: bool = False
    failed: bool = False


class Window:
    def __init__(self, *, root, budget):
        _need(type(budget) is Budget, 'actual prepared engineering Budget required')
        document = budget.snapshot()
        _need(budget not in _STARTS, 'prepared budget start attempt consumed; no reset')
        boot, start, real, after = _clock_values(_sample_clock())
        _need(real < TARGET_REALTIME_NS and real+document['total_ns'] <= TARGET_REALTIME_NS,
              'complete budget does not fit the original named UTC target')
        self.root = root = Path(root)
        self.budget = budget
        _parent(root)
        parent_fd = os.open(root.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        fd = None
        registered = False
        try:
            parent_info = os.fstat(parent_fd)
            _need((parent_info.st_dev, parent_info.st_ino) ==
                  (root.parent.stat().st_dev, root.parent.stat().st_ino), 'original window parent changed')
            _need(budget not in _STARTS, 'prepared budget start attempt consumed; no reset')
            _STARTS[budget] = str(root)
            try:
                os.mkdir(root.name, 0o700, dir_fd=parent_fd)
            except FileExistsError as error:
                raise Error('Stage18 campaign budget: window root already exists; no adoption or reset') from error
            os.fsync(parent_fd)
            fd = os.open(root.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=parent_fd)
            identity = _directory(os.fstat(fd))
            elapsed = 0
            stages = {}
            for stage in STAGES:
                elapsed += document['allowances_ns'][stage]
                stages[stage] = start+elapsed
            target = start+(TARGET_REALTIME_NS-real)
            self._raw = _canonical(dict(schema_version='cpu-prefetch-stage18-demo-campaign-window/1',
                budget=document, budget_sha256=budget.sha256, owner_pid=os.getpid(), owner_thread=threading.get_ident(),
                boot_id=boot, root=str(root), root_identity=list(identity), started_monotonic_ns=start,
                anchor_finished_monotonic_ns=after, started_realtime_ns=real, end_monotonic_ns=start+CAP_NS,
                target_monotonic_ns=target, campaign_deadline_monotonic_ns=min(start+CAP_NS, target),
                planned_finish_monotonic_ns=start+elapsed, stage_deadlines_ns=stages,
                permissions=dict(PERMISSIONS)))
            _publish(fd, self._raw)
            epoch = _read(fd, root, self._raw)
            _WINDOWS[self] = _Owned(os.getpid(), threading.get_ident(), root, budget, self._raw, fd, parent_fd,
                identity, (parent_info.st_dev, parent_info.st_ino), epoch, boot, start, real, start+CAP_NS,
                target, stages, after, real)
            registered = True
            self.deadline('preflight')
        except BaseException as error:
            if registered:
                try:
                    self.close()
                except BaseException as cleanup:
                    error.add_note('failed start cleanup also failed: ' + str(cleanup))
            else:
                if fd is not None:
                    _close(fd, error)
                _close(parent_fd, error)
            raise

    def _identity(self):
        owned = _WINDOWS.get(self)
        _need(owned is not None and owned.pid == os.getpid() and owned.thread == threading.get_ident(),
              'original window PID/thread required')
        return owned

    @property
    def closed(self):
        return self._identity().closed

    @property
    def failed(self):
        return self._identity().failed

    def check(self):
        """Return a fresh monotonic observation after custody and clock checks."""
        owned = self._identity()
        _need(not owned.closed, 'window is closed')
        try:
            _need(not owned.failed, 'window failed; no retry or clock reset')
            _need(self.root == owned.root and self.budget is owned.budget and self._raw == owned.raw,
                  'original window metadata changed')
            owned.budget._check()
            _parent(owned.root)
            _need(_directory(os.fstat(owned.fd)) == owned.identity == _directory(owned.root.stat(follow_symlinks=False)),
                  'original window directory changed')
            parent = owned.root.parent.stat(follow_symlinks=False)
            held_parent = os.fstat(owned.parent_fd)
            _need((parent.st_dev, parent.st_ino) == owned.parent_identity == (held_parent.st_dev, held_parent.st_ino),
                  'original window parent changed')
            _need(_read(owned.fd, owned.root, owned.raw) == owned.epoch, 'original start record epoch changed')
            boot, before, real, after = _clock_values(_sample_clock())
            _need(boot == owned.boot, 'original boot changed')
            _need(before >= owned.last_mono, 'original monotonic clock rollback')
            _need(real >= owned.last_real, 'original realtime clock rollback')
            _need(after < owned.end, 'original four-day window expired')
            _need(after < owned.target and max(real, owned.real+after-owned.start) < TARGET_REALTIME_NS,
                  'original named UTC target expired')
            owned.last_mono, owned.last_real = after, real
            return after
        except BaseException:
            owned.failed = True
            raise

    def deadline(self, stage):
        """An original cumulative cutoff, never a new duration or stage permission."""
        _need(type(stage) is str and stage in STAGES, 'known fixed stage required')
        now = self.check()
        owned = self._identity()
        end = owned.stages[stage]
        if now >= end:
            owned.failed = True
            raise Error('Stage18 campaign budget: original stage deadline expired')
        return end

    def remaining_ns(self, stage):
        end = self.deadline(stage)
        return end-self._identity().last_mono

    def snapshot(self):
        self.check()
        return json.loads(self._raw)

    def close(self):
        """Release only descriptors; retain every original directory/record."""
        owned = self._identity()
        if owned.closed:
            return
        owned.closed = True
        primary = None
        for fd in (owned.fd, owned.parent_fd):
            try:
                _close(fd)
            except BaseException as error:
                if primary is None:
                    primary = error
                else:
                    primary.add_note('window descriptor cleanup also failed: ' + str(error))
        if primary is not None:
            raise primary

    def __enter__(self):
        self.check()
        return self

    def __exit__(self, kind, error, traceback):
        try:
            self.close()
        except BaseException as cleanup:
            if error is None:
                raise
            error.add_note('window descriptor cleanup also failed: ' + str(cleanup))
        return False
