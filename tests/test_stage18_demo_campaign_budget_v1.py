"""Engineering clocks and real local-file custody; no stand or source work."""
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import stage18_demo_campaign_budget_v1 as campaign

NS = 10**9


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.bindings = dict(zip(campaign.BINDINGS, ('a'*64, 'b'*64, 'c'*64, 'd'*64, 'e'*64)))
        self.allowances = {stage: NS for stage in campaign.STAGES}

    def prepare(self):
        return campaign.prepare(bindings=self.bindings, allowances_ns=self.allowances)

    def test_complete_ordered_budget_includes_every_source_and_exit_cost(self):
        expected = (
            'preflight', 'source_author', 'source_verify', 'exact_layout',
            'platform_prepare', 'clock_near', 'clock_far', 'q15', 'collection',
            'child_platform_cleanup', 'collection_sealing', 'finalization',
            'external_exit_publication',
        )
        self.assertEqual(campaign.STAGES, expected)
        self.allowances['source_author'] = 7*NS
        self.allowances['source_verify'] = 11*NS
        budget = self.prepare()
        self.assertEqual(budget.total_ns, 29*NS)
        self.assertEqual(budget.snapshot()['bindings'], self.bindings)
        self.assertEqual(len(budget.sha256), 64)
        for value in budget.snapshot()['permissions'].values():
            self.assertIs(value, False)

    def test_cap_boundary_and_excess(self):
        self.allowances['collection'] = campaign.CAP_NS - 12*NS
        self.assertEqual(self.prepare().total_ns, campaign.CAP_NS)
        self.allowances['collection'] += 1
        with self.assertRaisesRegex(campaign.Error, 'four-day'):
            self.prepare()

    def test_missing_extra_boolean_zero_and_huge_allowances_are_rejected(self):
        for kind in ('missing', 'extra', 'boolean', 'zero', 'negative', 'huge', 'float'):
            values = self.allowances.copy()
            if kind == 'missing':
                del values['source_verify']
            elif kind == 'extra':
                values['retry'] = NS
            else:
                values['collection'] = {'boolean': True, 'zero': 0, 'negative': -1,
                                        'huge': campaign.CAP_NS+1, 'float': 1.0}[kind]
            with self.subTest(kind=kind), self.assertRaises(campaign.Error):
                campaign.prepare(bindings=self.bindings, allowances_ns=values)

    def test_binding_dictionary_is_exact_and_all_hashes_are_explicit(self):
        for value in ('A'*64, '0'*63, 'g'*64, None, 1, []):
            bindings = self.bindings.copy()
            bindings['source_revision_sha256'] = value
            with self.subTest(value=value), self.assertRaises(campaign.Error):
                campaign.prepare(bindings=bindings, allowances_ns=self.allowances)
        bindings = self.bindings.copy()
        del bindings['original_seven_sha256']
        with self.assertRaises(campaign.Error):
            campaign.prepare(bindings=bindings, allowances_ns=self.allowances)

    def test_inputs_and_returned_snapshots_cannot_change_budget(self):
        budget = self.prepare()
        original = budget.sha256
        self.allowances['source_author'] = campaign.CAP_NS
        self.bindings['profile_sha256'] = 'f'*64
        snapshot = budget.snapshot()
        snapshot['allowances_ns']['source_verify'] = 0
        self.assertEqual(budget.sha256, original)
        self.assertEqual(budget.total_ns, 13*NS)
        self.assertEqual(budget.snapshot()['bindings']['profile_sha256'], 'a'*64)

    def test_each_evidence_binding_and_allowance_changes_budget_identity(self):
        original = self.prepare().sha256
        for key in campaign.BINDINGS:
            bindings = self.bindings.copy()
            bindings[key] = 'f'*64
            with self.subTest(binding=key):
                self.assertNotEqual(campaign.prepare(bindings=bindings, allowances_ns=self.allowances).sha256, original)
        self.allowances['collection_sealing'] += 1
        self.assertNotEqual(self.prepare().sha256, original)

    def test_named_target_matches_recorded_conservative_moscow_date(self):
        from datetime import datetime
        accepted = json.loads((ROOT/'docs/evidence/stage18/DEMO-D464-ACCEPTED-20261201-01/owner-acceptance.json').read_bytes())
        self.assertEqual(accepted['conservative_data_ready_target'], '2026-12-10T00:00:00+03:00')
        target = datetime.fromisoformat(accepted['conservative_data_ready_target'])
        self.assertEqual(campaign.TARGET_REALTIME_NS, int(target.timestamp())*NS)
        self.assertEqual(campaign.TARGET_UTC, '2026-12-09T21:00:00Z')


class WindowTests(unittest.TestCase):
    prepare = BudgetTests.prepare

    def setUp(self):
        BudgetTests.setUp(self)
        self.directory = tempfile.TemporaryDirectory(prefix='campaign-window-software-')
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / 'window'
        self.mono = 1_000_000*NS
        self.real = campaign.TARGET_REALTIME_NS - 2*campaign.CAP_NS
        self.boot = '01234567-89ab-cdef-0123-456789abcdef'
        self.sampling = patch.object(campaign, '_sample_clock', side_effect=self.sample)
        self.sampling.start()
        self.addCleanup(self.sampling.stop)
        actual_info = campaign._ancestor_info
        def ancestor_info(path):
            info = actual_info(path)
            # Managed /, /tmp and /home map root to UID65534. Preserve actual
            # modes; only model that ancestor UID mapping. Window files and
            # their immediate private parent retain actual ownership checks.
            if str(path) in ('/', '/tmp', '/home') and info.st_uid == 65534:
                return SimpleNamespace(st_uid=0, st_mode=info.st_mode)
            return info
        ancestors = patch.object(campaign, '_ancestor_info', side_effect=ancestor_info)
        ancestors.start()
        self.addCleanup(ancestors.stop)

    def sample(self):
        return self.boot, self.mono, self.real, self.mono

    def window(self):
        window = campaign.Window(root=self.root, budget=self.prepare())
        self.addCleanup(window.close)
        return window

    def advance(self, ns):
        self.mono += ns
        self.real += ns

    def test_actual_start_record_and_original_deadlines_persist(self):
        window = self.window()
        record = window.snapshot()
        path = self.root / 'start.json'
        self.assertEqual(json.loads(path.read_bytes()), record)
        self.assertEqual(path.stat().st_mode & 0o777, 0o400)
        self.assertEqual(self.root.stat().st_mode & 0o777, 0o700)
        self.assertEqual(record['owner_pid'], os.getpid())
        self.assertEqual(record['boot_id'], self.boot)
        self.assertEqual(record['end_monotonic_ns'], self.mono+345600*NS)
        self.assertEqual(window.deadline('source_author'), self.mono+2*NS)
        self.advance(NS//2)
        self.assertEqual(window.deadline('source_author'), record['started_monotonic_ns']+2*NS)
        self.assertEqual(window.remaining_ns('source_author'), 3*NS//2)
        window.close()
        self.assertEqual(json.loads(path.read_bytes()), record)
        self.assertTrue(window.closed)

    def test_existing_even_empty_root_is_never_adopted(self):
        self.root.mkdir(mode=0o700)
        with self.assertRaises(campaign.Error):
            self.window()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_closed_window_cannot_be_restarted(self):
        self.window().close()
        original = (self.root/'start.json').read_bytes()
        with self.assertRaises(campaign.Error):
            self.window()
        self.assertEqual((self.root/'start.json').read_bytes(), original)

    def test_prepared_budget_cannot_start_a_second_window_in_another_root(self):
        budget = self.prepare()
        with campaign.Window(root=self.root, budget=budget):
            with self.assertRaisesRegex(campaign.Error, 'consumed'):
                campaign.Window(root=self.root.parent/'second', budget=budget)
        self.assertFalse((self.root.parent/'second').exists())
        with self.assertRaisesRegex(campaign.Error, 'consumed'):
            campaign.Window(root=self.root.parent/'second', budget=budget)

    def test_expired_target_and_insufficient_target_margin_create_no_root(self):
        for real in (campaign.TARGET_REALTIME_NS, campaign.TARGET_REALTIME_NS-13*NS+1):
            self.real = real
            with self.subTest(real=real), self.assertRaisesRegex(campaign.Error, 'target'):
                self.window()
            self.assertFalse(self.root.exists())

    def test_wall_forward_target_and_monotonic_target_are_both_enforced(self):
        window = self.window()
        self.real = campaign.TARGET_REALTIME_NS
        with self.assertRaisesRegex(campaign.Error, 'target'):
            window.check()
        self.assertTrue(window.failed)

    def test_cap_cannot_be_extended_by_slow_wall_clock(self):
        window = self.window()
        self.mono += campaign.CAP_NS
        with self.assertRaisesRegex(campaign.Error, 'window'):
            window.check()

    def test_frozen_monotonic_target_cannot_move_with_a_slow_wall_clock(self):
        self.real = campaign.TARGET_REALTIME_NS-20*NS
        window = self.window()
        original_end = window.snapshot()['end_monotonic_ns']
        self.mono += 20*NS
        with self.assertRaisesRegex(campaign.Error, 'target'):
            window.check()
        self.assertEqual(original_end, self.mono-20*NS+campaign.CAP_NS)

    def test_wall_rollback_latches_failure_instead_of_extending_target(self):
        window = self.window()
        self.advance(NS//4)
        window.check()
        self.real -= 1
        self.mono += 1
        with self.assertRaisesRegex(campaign.Error, 'rollback'):
            window.check()
        self.real += NS
        with self.assertRaisesRegex(campaign.Error, 'failed'):
            window.check()

    def test_monotonic_rollback_and_reboot_reject_original_owner(self):
        window = self.window()
        self.mono -= 1
        with self.assertRaisesRegex(campaign.Error, 'monotonic'):
            window.check()
        self.assertTrue(window.failed)

    def test_reboot_rejects_even_when_clocks_increase(self):
        window = self.window()
        self.advance(1)
        self.boot = 'ffffffff-89ab-cdef-0123-456789abcdef'
        with self.assertRaisesRegex(campaign.Error, 'boot'):
            window.check()

    def test_stage_expiry_is_original_and_latched(self):
        window = self.window()
        self.advance(2*NS)
        with self.assertRaisesRegex(campaign.Error, 'stage'):
            window.deadline('source_author')
        with self.assertRaisesRegex(campaign.Error, 'failed'):
            window.deadline('collection')

    def test_changed_budget_or_window_metadata_is_rejected(self):
        window = self.window()
        window._raw += b' '
        with self.assertRaisesRegex(campaign.Error, 'metadata'):
            window.check()

    def test_changed_prepared_budget_is_rejected(self):
        window = self.window()
        window.budget._raw += b' '
        with self.assertRaisesRegex(campaign.Error, 'budget metadata'):
            window.check()

    def test_replaced_window_directory_cannot_be_adopted(self):
        window = self.window()
        self.root.rename(self.root.parent/'retained-original')
        self.root.mkdir(mode=0o700)
        with self.assertRaisesRegex(campaign.Error, 'directory'):
            window.check()

    def test_foreign_pid_cannot_consume_or_close_the_owner(self):
        window = self.window()
        pid = os.getpid()
        with patch.object(campaign.os, 'getpid', return_value=pid+1):
            with self.assertRaisesRegex(campaign.Error, 'PID/thread'):
                window.check()
            with self.assertRaisesRegex(campaign.Error, 'PID/thread'):
                window.close()
        self.assertFalse(window.failed)
        self.assertFalse(window.closed)
        window.check()

    def test_insecure_parent_and_symlink_root_are_rejected_without_adoption(self):
        parent = self.root.parent
        parent.chmod(0o777)
        try:
            with self.assertRaisesRegex(campaign.Error, 'ancestors'):
                self.window()
        finally:
            parent.chmod(0o700)
        target = parent/'existing'
        target.mkdir(mode=0o700)
        self.root.symlink_to(target, target_is_directory=True)
        with self.assertRaisesRegex(campaign.Error, 'exists'):
            self.window()
        self.assertEqual(list(target.iterdir()), [])

    def test_same_bytes_rewritten_start_record_is_rejected_by_epoch(self):
        window = self.window()
        path = self.root/'start.json'
        raw = path.read_bytes()
        path.chmod(0o600)
        path.write_bytes(raw)
        path.chmod(0o400)
        with self.assertRaisesRegex(campaign.Error, 'record'):
            window.check()

    def test_foreign_thread_cannot_check_or_close_window(self):
        window = self.window()
        errors = []
        def foreign():
            for operation in (window.check, window.close):
                try:
                    operation()
                except campaign.Error as error:
                    errors.append(str(error))
        thread = threading.Thread(target=foreign)
        thread.start()
        thread.join(3)
        self.assertFalse(thread.is_alive())
        self.assertEqual(len(errors), 2)
        self.assertFalse(window.failed)
        self.assertFalse(window.closed)
        window.check()

    def test_record_fsync_failure_keeps_prefix_and_forbids_reuse(self):
        with patch.object(campaign.os, 'fsync', side_effect=OSError('SOFTWARE fsync failure')):
            with self.assertRaises(OSError):
                self.window()
        self.assertTrue(self.root.exists())
        with self.assertRaises(campaign.Error):
            self.window()

    def test_record_open_is_exclusive_and_file_and_directories_are_synced(self):
        real_open, real_sync = campaign.os.open, campaign.os.fsync
        opened, synced = [], []
        def opening(path, flags, *args, **kwargs):
            opened.append((str(path), flags))
            return real_open(path, flags, *args, **kwargs)
        def syncing(fd):
            synced.append(os.fstat(fd).st_mode)
            return real_sync(fd)
        with patch.object(campaign.os, 'open', side_effect=opening), patch.object(campaign.os, 'fsync', side_effect=syncing):
            self.window()
        flags = [flags for name, flags in opened if name == 'start.json' and flags & os.O_CREAT]
        self.assertEqual(len(flags), 1)
        self.assertTrue(flags[0] & os.O_EXCL)
        import stat
        self.assertTrue(any(stat.S_ISREG(mode) for mode in synced))
        self.assertGreaterEqual(sum(stat.S_ISDIR(mode) for mode in synced), 2)


if __name__ == '__main__':
    unittest.main()
