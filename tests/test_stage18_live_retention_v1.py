"""Local fsync evidence on seven-original tiny SOFTWARE captures only."""
import argparse
from contextlib import contextmanager
from dataclasses import FrozenInstanceError, asdict
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import threading
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tests')]
import test_stage18_session_archive_v1 as fixtures
import stage18_live_retention_v1 as retention


class RetentionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.LiveAnalysisTests.setUpClass.__func__(cls)

    def setUp(self):
        self.case = fixtures.LiveAnalysisTests('test_original_unresolved_without_final_cleanup_or_custody')
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.feedback = self.case.base / 'feedback'
        self.feedback.mkdir(mode=0o700)
        self.analysis_name = 's18-e0-live-analysis.json'
        self.receipt_name = 's18-e0-live-retention.json'

    def args(self, pair, **changes):
        scope = dict(session_id='SOFTWARE-local-retention',
            declaration_sha256=self.case.fixture.case.owner._declaration_sha,
            exact_request_sha256='1' * 64, program_scope_sha256='2' * 64,
            source_bank_report_sha256=self.case.fixture.case.owner._report_sha,
            window_start_monotonic_ns=time.monotonic_ns() - 10**9)
        scope['window_end_monotonic_ns'] = scope['window_start_monotonic_ns'] + 604800000000000
        result = dict(feedback_root=self.feedback, scope=scope,
            analysis_arguments=self.case.args(pair), maximum_record_bytes=8*1024**2,
            maximum_record_nodes=500000, maximum_total_metadata_bytes=32*1024**2,
            reserve_bytes=0)
        result.update(changes)
        return result

    def retain(self, pair, **changes):
        return retention.retain_capture(self.case.root, **self.args(pair, **changes))

    def assert_originals(self):
        self.assertEqual(len(list(self.case.root.iterdir())), 7)

    def test_snapshot_uses_one_integrity_check_and_copies_binding(self):
        with self.case.fixture.pair() as pair:
            with self.retain(pair) as result:
                with patch.object(result,'_check',wraps=result._check) as check:
                    snapshot=result.snapshot()
                    self.assertEqual(check.call_count,1)
                self.assertEqual(snapshot.original_root,self.case.root)
                self.assertEqual(snapshot.outcome.measurement_offered,42)
                snapshot.binding['checkpoint_sha256']='0'*64
                self.assertNotEqual(snapshot.binding,result.binding)

    def assert_unlocked(self, root=None):
        fd = os.open(root or self.feedback, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            os.close(fd)

    def test_normal_durable_immutable_records_and_owned_result(self):
        with self.case.fixture.pair() as pair:
            args = self.args(pair)
            with retention.retain_capture(self.case.root, **args) as result:
                self.assertIs(type(result), retention.RetainedCapture)
                self.assertIs(type(result.outcome), retention.live.CaptureOutcome)
                self.assertEqual(result.original_root, self.case.root.resolve())
                info = self.case.root.stat()
                self.assertEqual(result.original_root_identity, (info.st_dev, info.st_ino))
                self.assertEqual(result.deadline_ns, args['analysis_arguments']['deadline_ns'])
                self.assertEqual(set(result.binding), set(args['scope']) | {
                    'execution_ordinal', 'run_id', 'warmup_run_id',
                    'prospective_capture_sha256', 'checkpoint_sha256'})
                self.assertEqual(result.primary_gate, 'UNRESOLVED')
                self.assertEqual(asdict(result.outcome), dict(native_complete=True,
                    measurement_offered=42, measurement_accepted=42, measurement_full=0))
                result._check()
                receipt_raw = (self.feedback / self.receipt_name).read_bytes()
                self.assertEqual(asdict(result.receipt), dict(file_name=self.receipt_name,
                    size_bytes=len(receipt_raw), sha256=hashlib.sha256(receipt_raw).hexdigest()))
                receipt = json.loads(receipt_raw)
                self.assertEqual(receipt['binding'], result.binding)
                for key, value in args['scope'].items():
                    self.assertEqual(result.binding[key], value)
                self.assertEqual(result.binding['checkpoint_sha256'], self.case.checkpoint_ref['sha256'])
                self.assertTrue(receipt['local_original_fsync_completed'])
                for flag in retention.FALSE_FLAGS:
                    self.assertIs(receipt[flag], False)
                analysis_raw = (self.feedback / self.analysis_name).read_bytes()
                self.assertEqual(receipt['analysis'], dict(file_name=self.analysis_name,
                    size_bytes=len(analysis_raw), sha256=hashlib.sha256(analysis_raw).hexdigest()))
                analysis = json.loads(analysis_raw)
                self.assertIn('publication_report', analysis['arena_report'])
                self.assertEqual(analysis['outcome'], asdict(result.outcome))
                self.assertEqual(analysis['primary_gate'], 'UNRESOLVED')
                self.assertEqual(analysis['binding'], result.binding)
                self.assertEqual(analysis['originals'], receipt['originals'])
                self.assertEqual(len(receipt['originals']), 7)
                for ref in receipt['originals']:
                    path = self.case.root / ref['file_name']
                    self.assertEqual(ref['sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
                    self.assertEqual((ref['device'], ref['inode']), (path.stat().st_dev, path.stat().st_ino))
                for path in self.feedback.iterdir():
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o400)
                copied = result.binding
                copied['session_id'] = 'changed'
                args['scope']['window_end_monotonic_ns'] += 1
                self.assertEqual(result.binding['session_id'], 'SOFTWARE-local-retention')
                result._check()
                with self.assertRaises(FrozenInstanceError):
                    result.receipt.sha256 = '0' * 64
            result.close()
            with self.assertRaises(retention.Error):
                result._check()
        self.assert_originals()
        self.assertEqual(len(list(self.feedback.iterdir())), 2)
        self.assert_unlocked()

    def test_full_with_primary_unresolved_is_retained(self):
        self.case.load_capture(full=True)
        with self.case.fixture.pair() as pair, self.retain(pair) as result:
            self.assertEqual(asdict(result.outcome), dict(native_complete=True,
                measurement_offered=42, measurement_accepted=41, measurement_full=1))
            self.assertEqual(result.primary_gate, 'UNRESOLVED')
            analysis = json.loads((self.feedback / self.analysis_name).read_bytes())
            self.assertEqual(analysis['arena_report']['measurement_estimability_gate'], 'FAIL')
        self.assert_originals()

    def test_original_fsyncs_and_guard_exit_precede_receipt(self):
        events = []
        real_sync = os.fsync
        guarded = retention.live.validated_capture

        def sync(fd):
            info = os.fstat(fd)
            events.append(('fsync', (info.st_dev, info.st_ino),
                           os.readlink(f'/proc/self/fd/{fd}')))
            return real_sync(fd)

        @contextmanager
        def capture(*args, **kwargs):
            with guarded(*args, **kwargs) as result:
                yield result
            events.append(('guard_exit',))

        with self.case.fixture.pair() as pair:
            with patch.object(os, 'fsync', side_effect=sync), \
                 patch.object(retention.live, 'validated_capture', capture), self.retain(pair):
                pass
        first_analysis = next(i for i, e in enumerate(events)
            if e[0] == 'fsync' and e[2].endswith(self.analysis_name))
        first_receipt = next(i for i, e in enumerate(events)
            if e[0] == 'fsync' and e[2].endswith(self.receipt_name))
        originals = {(p.stat().st_dev, p.stat().st_ino) for p in self.case.root.iterdir()}
        synced = {e[1] for e in events[:first_analysis] if e[0] == 'fsync'}
        self.assertTrue(originals <= synced)
        s = self.case.root.stat()
        self.assertIn((s.st_dev, s.st_ino), synced)
        self.assertLess(events.index(('guard_exit',)), first_receipt)

    def test_original_fsync_failure_releases_handles_preserves_originals(self):
        real_sync = os.fsync
        def fail(fd):
            if Path(os.readlink(f'/proc/self/fd/{fd}')).parent == self.case.root:
                raise OSError('injected original fsync failure')
            return real_sync(fd)
        with self.case.fixture.pair() as pair:
            args = self.args(pair)
            before = len(os.listdir('/proc/self/fd'))
            with patch.object(os, 'fsync', side_effect=fail), self.assertRaises(retention.Error):
                retention.retain_capture(self.case.root, **args)
            self.assertEqual(len(os.listdir('/proc/self/fd')), before)
        self.assert_originals()
        self.assertEqual(list(self.feedback.iterdir()), [])
        self.assert_unlocked()

    def test_directory_fsync_and_publish_failures_preserve_prefix_and_no_fd_leaks(self):
        real_sync, real_write = os.fsync, os.write
        for fault in ('original_dir', 'feedback_dir', 'analysis_write', 'receipt_write'):
            feedback = self.case.base / ('feedback-' + fault)
            feedback.mkdir()
            def sync(fd):
                path = Path(os.readlink(f'/proc/self/fd/{fd}'))
                if path == (self.case.root if fault == 'original_dir' else feedback) \
                        and fault in ('original_dir', 'feedback_dir'):
                    raise OSError('injected directory fsync failure')
                return real_sync(fd)
            def write(fd, raw):
                name = Path(os.readlink(f'/proc/self/fd/{fd}')).name
                target = self.analysis_name if fault == 'analysis_write' else self.receipt_name
                if fault.endswith('_write') and name == target:
                    real_write(fd, raw[:17])
                    raise OSError('injected partial publication failure')
                return real_write(fd, raw)
            with self.subTest(fault=fault), self.case.fixture.pair() as pair:
                args = self.args(pair, feedback_root=feedback)
                before = len(os.listdir('/proc/self/fd'))
                with patch.object(os, 'fsync', side_effect=sync), \
                     patch.object(os, 'write', side_effect=write), self.assertRaises(retention.Error):
                    retention.retain_capture(self.case.root, **args)
                self.assertEqual(len(os.listdir('/proc/self/fd')), before)
            names = {p.name for p in feedback.iterdir()}
            expected = set() if fault == 'original_dir' else {self.analysis_name}
            if fault == 'receipt_write':
                expected.add(self.receipt_name)
                self.assertEqual((feedback / self.receipt_name).stat().st_size, 17)
            self.assertEqual(names, expected)
            self.assert_unlocked(feedback)
            self.assert_originals()

    def test_guard_failure_after_analysis_never_publishes_receipt(self):
        guarded = retention.live.validated_capture
        @contextmanager
        def capture(*args, **kwargs):
            with guarded(*args, **kwargs) as result:
                yield result
                path = self.case.root / self.case.checkpoint_ref['file_name']
                path.write_bytes(path.read_bytes() + b' ')
        with self.case.fixture.pair() as pair:
            with patch.object(retention.live, 'validated_capture', capture), self.assertRaises(retention.Error):
                self.retain(pair)
        self.assertEqual({p.name for p in self.feedback.iterdir()}, {self.analysis_name})
        self.assert_originals()
        self.assert_unlocked()

    def test_quotas_reserve_and_existing_namespace_charge(self):
        for change in (dict(maximum_record_bytes=1), dict(maximum_record_nodes=1),
                       dict(maximum_total_metadata_bytes=1), dict(reserve_bytes=2**62)):
            with self.subTest(change=change), self.case.fixture.pair() as pair:
                with self.assertRaises(retention.Error):
                    self.retain(pair, **change)
            self.assertEqual(list(self.feedback.iterdir()), [])
            self.assert_unlocked()
        (self.feedback / 'prior-evidence').write_bytes(b'x' * 1024)
        with self.case.fixture.pair() as pair, self.assertRaises(retention.Error):
            self.retain(pair, maximum_total_metadata_bytes=1024)
        self.assertEqual((self.feedback / 'prior-evidence').read_bytes(), b'x' * 1024)
        self.assert_originals()

    def test_namespace_aliases_and_symlinks_reject_before_analysis(self):
        bank = self.case.fixture.case.bank_root
        alias = self.case.base / 'feedback-alias'
        alias.symlink_to(self.feedback, target_is_directory=True)
        for path in (self.case.root, self.case.scratch, bank, self.case.base, alias):
            with self.subTest(path=path), self.case.fixture.pair() as pair:
                with patch.object(retention.live, 'validated_capture', side_effect=AssertionError('analysis forbidden')), \
                     self.assertRaises(retention.Error):
                    self.retain(pair, feedback_root=path)
        self.assert_originals()

    def test_existing_names_have_no_retry_or_overwrite(self):
        for name in (self.analysis_name, self.receipt_name):
            feedback = self.case.base / ('existing-' + name)
            feedback.mkdir()
            (feedback / name).write_bytes(b'prior evidence')
            with self.case.fixture.pair() as pair:
                with patch.object(retention.live, 'validated_capture', side_effect=AssertionError('analysis forbidden')), \
                     self.assertRaises(retention.Error):
                    self.retain(pair, feedback_root=feedback)
            self.assertEqual((feedback / name).read_bytes(), b'prior evidence')
            self.assertEqual(len(list(feedback.iterdir())), 1)
            self.assert_unlocked(feedback)

    def test_raced_existing_name_cannot_be_overwritten(self):
        guarded = retention.live.validated_capture
        @contextmanager
        def capture(*args, **kwargs):
            with guarded(*args, **kwargs) as result:
                (self.feedback / self.analysis_name).write_bytes(b'raced evidence')
                yield result
        with self.case.fixture.pair() as pair:
            with patch.object(retention.live, 'validated_capture', capture), self.assertRaises(retention.Error):
                self.retain(pair)
        self.assertEqual((self.feedback / self.analysis_name).read_bytes(), b'raced evidence')
        self.assertEqual(len(list(self.feedback.iterdir())), 1)
        self.assert_originals()
        self.assert_unlocked()

    def test_original_hardlinks_and_symlinks_are_rejected(self):
        path = self.case.root / self.case.checkpoint_ref['file_name']
        saved = self.case.base / 'saved-original'
        os.link(path, saved)
        with self.case.fixture.pair() as pair, self.assertRaises(retention.Error):
            self.retain(pair)
        # Switch the test fixture to a symlink without discarding either copy.
        path.rename(self.case.base / 'linked-original')
        path.symlink_to(saved)
        with self.case.fixture.pair() as pair, self.assertRaises(retention.Error):
            self.retain(pair)
        self.assertEqual(list(self.feedback.iterdir()), [])
        self.assert_unlocked()

    def test_invalid_scope_and_deadline_reject(self):
        with self.case.fixture.pair() as pair:
            good = self.args(pair)
            changes = [dict(extra='x'), dict(session_id=''), dict(session_id='x'*257),
                dict(exact_request_sha256='A'*64), dict(program_scope_sha256='0'*63),
                dict(window_start_monotonic_ns=True),
                dict(window_end_monotonic_ns=good['scope']['window_end_monotonic_ns'] + 1),
                dict(window_start_monotonic_ns=time.monotonic_ns()+10**9,
                     window_end_monotonic_ns=time.monotonic_ns()+10**9+retention.WINDOW_NS)]
            for change in changes:
                with self.subTest(change=change), self.assertRaises(retention.Error):
                    retention.retain_capture(self.case.root, **dict(good, scope=dict(good['scope'], **change)))
            end = good['scope']['window_end_monotonic_ns']
            with self.assertRaises(retention.Error):
                retention.retain_capture(self.case.root, **dict(good,
                    analysis_arguments=dict(good['analysis_arguments'], deadline_ns=end+1)))
            with patch.object(retention.time, 'monotonic_ns', return_value=end), \
                 self.assertRaises(retention.Error):
                retention.retain_capture(self.case.root, **good)
        self.assertEqual(list(self.feedback.iterdir()), [])

    def test_declaration_and_bank_scope_must_match_live_originals(self):
        for key in ('declaration_sha256', 'source_bank_report_sha256'):
            with self.subTest(key=key), self.case.fixture.pair() as pair:
                args = self.args(pair)
                args['scope'][key] = '0'*64
                with self.assertRaises(retention.Error):
                    retention.retain_capture(self.case.root, **args)
            self.assertEqual(list(self.feedback.iterdir()), [])

    def test_altered_original_and_metadata_reject_live_check(self):
        # Restore test bytes/modes between independent fixtures; production never repairs evidence.
        for target in ('original', 'receipt', 'analysis'):
            feedback = self.case.base / ('tamper-' + target)
            feedback.mkdir()
            with self.subTest(target=target), self.case.fixture.pair() as pair:
                result = self.retain(pair, feedback_root=feedback)
                path = self.case.root / self.case.checkpoint_ref['file_name'] if target == 'original' \
                    else feedback / (self.receipt_name if target == 'receipt' else self.analysis_name)
                original = path.read_bytes()
                os.chmod(path, 0o600)
                path.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
                with self.assertRaises(retention.Error):
                    result._check()
                result.close()
                path.write_bytes(original)
            self.assert_unlocked(feedback)
        self.assert_originals()

    def test_path_replacements_and_immutable_mode_changes_reject(self):
        with self.case.fixture.pair() as pair:
            result = self.retain(pair)
            path = self.feedback / self.receipt_name
            path.rename(self.feedback / 'retained-old-receipt')
            path.write_bytes((self.feedback / 'retained-old-receipt').read_bytes())
            os.chmod(path, 0o400)
            with self.assertRaises(retention.Error):
                result._check()
            result.close()
        self.assertEqual(len(list(self.feedback.iterdir())), 3)

    def test_replaced_roots_are_rejected_and_closing_preserves_held_evidence(self):
        with self.case.fixture.pair() as pair:
            result = self.retain(pair)
            original_saved = self.case.base / 'original-moved'
            self.case.root.rename(original_saved)
            self.case.root.mkdir()
            with self.assertRaises(retention.Error):
                result._check()
            result.close()
        self.assertEqual(len(list(original_saved.iterdir())), 7)
        self.assertEqual(len(list(self.feedback.iterdir())), 2)
        self.assert_unlocked()

    def test_lock_lifetime_pid_thread_private_construction_and_close(self):
        with self.assertRaises(retention.Error):
            retention.RetainedCapture(object(), stack=None, root=None, root_fd=None,
                feedback=None, feedback_fd=None, guard=None, arguments=None, scope=None,
                binding=None, outcome=None, primary_gate=None, records=None)
        with self.case.fixture.pair() as pair:
            args = self.args(pair)
            baseline = len(os.listdir('/proc/self/fd'))
            result = retention.retain_capture(self.case.root, **args)
            with self.assertRaises(BlockingIOError):
                self.assert_unlocked()
            with self.assertRaises(retention.Error):
                self.retain(pair)
            errors = []
            def other_thread():
                for action in (result._check, result.close):
                    try:
                        action()
                    except retention.Error:
                        errors.append(True)
            thread = threading.Thread(target=other_thread)
            thread.start()
            thread.join()
            self.assertEqual(errors, [True, True])
            pid = os.fork()
            if pid == 0:
                try:
                    for action in (result._check, result.close):
                        try:
                            action()
                        except retention.Error:
                            continue
                        os._exit(2)
                    os._exit(0)
                except BaseException:
                    os._exit(3)
            _, status = os.waitpid(pid, 0)
            self.assertEqual(os.waitstatus_to_exitcode(status), 0)
            result._check()
            with self.assertRaises(BlockingIOError):
                self.assert_unlocked()
            # Extra candidates created by the rejected call above are caller-owned.
            result.close()
            closed = len(os.listdir('/proc/self/fd'))
            result.close()
            self.assertEqual(len(os.listdir('/proc/self/fd')), closed)
            self.assertEqual(closed, baseline + 2)
            self.assert_unlocked()
        self.assert_originals()
        self.assertEqual(len(list(self.feedback.iterdir())), 2)

    def test_live_pair_and_deadline_are_required_after_return(self):
        with self.case.fixture.pair() as pair:
            args = self.args(pair)
            result = retention.retain_capture(self.case.root, **args)
            with patch.object(retention.time, 'monotonic_ns',
                              return_value=args['scope']['window_end_monotonic_ns']), \
                 self.assertRaises(retention.Error):
                result._check()
            result._check()
        with self.assertRaises(retention.Error):
            result._check()
        result.close()
        self.assert_unlocked()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('library', 'zigzag-library', 'reference-library', 'join-library', 'zstd'):
        parser.add_argument('--' + name, type=Path, required=True)
    args, remaining = parser.parse_known_args()
    for name, value in vars(args).items():
        setattr(fixtures.previous.previous.cold.NativeJoinColdTests, name, value)
    unittest.main(argv=[sys.argv[0], *remaining])
