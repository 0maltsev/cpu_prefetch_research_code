"""Synthetic byte-custody tests; no scientific replay, admission or experiment.

The 72 rows mirror the author API's eight-field records and four-field file
bindings. Files contain tiny synthetic payloads, not scientifically valid
schedules. UID doubles explicitly model root ownership on a software user's
managed filesystem; modes, links, inode identities and timestamps remain real.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tests')]
import stage18_demo_retained_sources_v1 as retained
import stage18_demo_input_v1 as demo
from test_stage18_demo_input_v1 import fixture


def deadline():
    return time.monotonic_ns() + 60 * 10**9


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write_protected(path, raw):
    if path.exists():
        path.chmod(0o600)
    path.write_bytes(raw)
    path.chmod(0o400)


class RetainedBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        arguments = fixture()
        for limit in arguments['source_limits']:
            limit['maximum_offered_count'] = 128
        cls.frozen = demo.build(**arguments, deadline_ns=deadline())

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='retained-sources-SOFTWARE-')
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.directory.chmod(0o700)
        self.predecessor = self.directory/'attempt01'
        self.predecessor.mkdir(mode=0o700)
        self.root = self.predecessor/'sources'
        self.root.mkdir(mode=0o700)
        self.bank = self.root/'bank'
        self.bank.mkdir(mode=0o700)
        self.runtime = self.directory/'runtime02'
        self.runtime.mkdir(mode=0o700)
        self.destination = self.runtime/'bank'
        self.destination.mkdir(mode=0o700)
        self.declaration = copy.deepcopy(self.frozen)
        self.rows = []
        for ordinal, schedule in enumerate(self.declaration['schedules']):
            row = dict(source_ordinal=ordinal, offered_count=1,
                       **{key: schedule[key] for key in retained.COORDINATES})
            for kind, suffix in retained.KINDS:
                path = self.bank/f'source-{ordinal:03d}{suffix}'
                raw = ((ordinal+1).to_bytes(8, 'big') if kind == 'binary' else
                       retained.archive.canonical(dict(software_only=True, source_ordinal=ordinal, kind=kind)))
                write_protected(path, raw)
                artifact = (schedule['artifact_id'] if kind == 'binary' else
                            schedule['artifact_id']+':envelope' if kind == 'envelope' else
                            'SOFTWARE-DERIVATION-'+str(ordinal))
                row[kind] = dict(artifact_id=artifact, path=str(path), size_bytes=len(raw), sha256=digest(raw))
            self.rows.append(row)
        self.author = dict(schema_version=retained.SCHEMA, authored=self.rows,
                           actual_process_observation=dict(results=self.result_rows(), software_only=True),
                           source_generation_performed_here=True, completed_monotonic_ns=time.monotonic_ns(),
                           execution_authority=False, measurement_authority=False,
                           physical_qualification_verified=False, namespace_freshness_verified=False,
                           whole_campaign_admission_verified_here=False, automatic_retry_allowed=False)
        write_protected(self.root/'declaration.json', retained.archive.canonical(self.declaration))
        self.save_author()
        for name in ('preparation.json', 'author-attempt.json', 'verified-bank.json', 'failure.json'):
            write_protected(self.root/name, retained.archive.canonical(dict(software_only=True)))
        write_protected(self.root/'author-jobs.json', b'[]')
        self.real_stat, self.real_fstat = os.stat, os.fstat
        self.uid_model = True
        self.foreign_inodes = set()
        self.managed_ancestors = {
            (info.st_dev, info.st_ino)
            for info in (self.real_stat('/'), self.real_stat('/tmp'))
            if info.st_uid == 65534
        }

        def modeled(info):
            if not self.uid_model:
                return info
            identity = (info.st_dev, info.st_ino)
            owner = 19 if identity in self.foreign_inodes else info.st_uid
            if identity not in self.foreign_inodes and (owner == os.geteuid() or identity in self.managed_ancestors):
                owner = 0
            attributes = {key: getattr(info, key) for key in dir(info) if key.startswith('st_')}
            return SimpleNamespace(**dict(attributes, st_uid=owner))

        stat_patch = patch.object(retained.os, 'stat', side_effect=lambda *args, **kwargs: modeled(self.real_stat(*args, **kwargs)))
        fstat_patch = patch.object(retained.os, 'fstat', side_effect=lambda descriptor: modeled(self.real_fstat(descriptor)))
        stat_patch.start()
        fstat_patch.start()
        self.addCleanup(stat_patch.stop)
        self.addCleanup(fstat_patch.stop)

    def result_rows(self):
        return [{key: copy.deepcopy(row[key]) for key in retained.ROW_KEYS} for row in self.rows]

    def save_author(self, *, mirror=True):
        if mirror:
            self.author['actual_process_observation']['results'] = self.result_rows()
        raw = retained.archive.canonical(self.author)
        write_protected(self.root/'author-complete.json', raw)
        self.author_sha = digest(raw)

    def capture(self, **changes):
        arguments = dict(root=self.root, declaration=self.declaration,
                         expected_author_sha256=self.author_sha, deadline_ns=deadline())
        arguments.update(changes)
        return retained.RetainedBank(**arguments)

    def snapshot(self):
        return {str(path): (retained._epoch(self.real_stat(path, follow_symlinks=False)),
                            path.read_bytes() if path.is_file() else None)
                for path in (self.root, self.bank, *self.root.glob('*.json'), *self.bank.iterdir())}

    def test_exact216_byte_copies_full_metadata_only_paths_change_original_prefix_preserved(self):
        before = self.snapshot()
        original_declaration = copy.deepcopy(self.declaration)
        bank = self.capture()
        bank.check(deadline())
        with patch.object(demo.rng, 'draws', side_effect=AssertionError('RNG forbidden')):
            result = bank.copy_into(self.destination, deadline_ns=deadline())
        self.assertEqual(set(result), {'results'})
        self.assertEqual(len(result['results']), 72)
        self.assertEqual(len(list(self.destination.iterdir())), 216)
        for ordinal, (row, old) in enumerate(zip(result['results'], self.result_rows(), strict=True)):
            self.assertEqual(set(row), retained.ROW_KEYS)
            self.assertEqual(row['source_ordinal'], ordinal)
            self.assertEqual(row['offered_count'], old['offered_count'])
            for kind, suffix in retained.KINDS:
                new_path = self.destination/f'source-{ordinal:03d}{suffix}'
                self.assertEqual(row[kind], dict(old[kind], path=str(new_path)))
                self.assertEqual(new_path.read_bytes(), Path(old[kind]['path']).read_bytes())
                info = self.real_stat(new_path)
                self.assertEqual(stat.S_IMODE(info.st_mode), 0o400)
                self.assertEqual(info.st_nlink, 1)
                self.assertNotEqual(info.st_ino, self.real_stat(old[kind]['path']).st_ino)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.declaration, original_declaration)
        bank.check(deadline())

    def test_check_is_epoch_census_only_without_payload_reads(self):
        bank = self.capture()
        with patch.object(retained.os, 'read', side_effect=AssertionError('check read payload')):
            bank.check(deadline())

    def test_corruption_rejected_by_constructor_hash(self):
        path = self.bank/'source-000.u64be'
        write_protected(path, b'CORRUPT!')
        with self.assertRaisesRegex(retained.Error, 'hash mismatch'):
            self.capture()

    def test_wrong_external_author_sha_rejected(self):
        with self.assertRaisesRegex(retained.Error, 'author SHA256 mismatch'):
            self.capture(expected_author_sha256='0'*64)
        for bad in (None, '', 'A'*64):
            with self.subTest(bad=bad), self.assertRaises(retained.Error):
                self.capture(expected_author_sha256=bad)

    def test_extra_file_rejected_initially_and_after_capture(self):
        bank = self.capture()
        for directory in (self.root, self.bank):
            extra = directory/'unowned.json'
            write_protected(extra, b'{}')
            with self.subTest(directory=directory), self.assertRaises(retained.Error):
                self.capture()
            with self.assertRaises(retained.Error):
                bank.check(deadline())
            extra.unlink()

    def test_symlink_artifact_metadata_root_and_destination_rejected(self):
        path = self.bank/'source-000.u64be'
        path.unlink()
        path.symlink_to(self.bank/'source-001.u64be')
        with self.assertRaises(retained.Error):
            self.capture()
        path.unlink()
        write_protected(path, (1).to_bytes(8, 'big'))
        bank = self.capture()
        root_alias = self.directory/'source-alias'
        root_alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(retained.Error):
            self.capture(root=root_alias)
        destination_alias = self.runtime/'alias'
        destination_alias.symlink_to(self.destination, target_is_directory=True)
        with self.assertRaises(retained.Error):
            bank.copy_into(destination_alias, deadline())
        declaration_path = self.root/'declaration.json'
        declaration_path.unlink()
        declaration_path.symlink_to(self.bank/'source-001-schedule.json')
        with self.assertRaises(retained.Error):
            self.capture()

    def test_same_nested_missing_nonempty_and_public_destination_rejected(self):
        bank = self.capture()
        for destination in (self.bank, self.root, self.predecessor, self.root/'new-bank', self.runtime/'missing'):
            with self.subTest(destination=destination), self.assertRaises(retained.Error):
                bank.copy_into(destination, deadline())
        write_protected(self.destination/'extra', b'x')
        with self.assertRaises(retained.Error):
            bank.copy_into(self.destination, deadline())
        (self.destination/'extra').unlink()
        self.destination.chmod(0o755)
        with self.assertRaisesRegex(retained.Error, 'private directory'):
            bank.copy_into(self.destination, deadline())

    def test_hardlinked_original_and_writable_original_rejected(self):
        path = self.bank/'source-000.u64be'
        alias = self.runtime/'hardlink'
        os.link(path, alias)
        with self.assertRaisesRegex(retained.Error, 'singly-linked'):
            self.capture()
        alias.unlink()
        path.chmod(0o600)
        with self.assertRaisesRegex(retained.Error, 'protected file'):
            self.capture()

    def test_mutation_after_capture_stops_check_and_copy_even_with_restored_mtime(self):
        bank = self.capture()
        path = self.bank/'source-000.u64be'
        original = self.real_stat(path)
        write_protected(path, b'CORRUPT!')
        os.utime(path, ns=(original.st_atime_ns, original.st_mtime_ns))
        with self.assertRaisesRegex(retained.Error, 'epoch changed'):
            bank.check(deadline())
        with self.assertRaises(retained.Error):
            bank.copy_into(self.destination, deadline())
        self.assertFalse(list(self.destination.iterdir()))

    def test_optional_root_metadata_edits_are_guarded(self):
        bank = self.capture()
        write_protected(self.root/'failure.json', b'{"software_only":false}')
        with self.assertRaisesRegex(retained.Error, 'file epoch changed'):
            bank.check(deadline())

    def test_object_inventory_and_returned_rows_cannot_replace_original_binding(self):
        bank = self.capture()
        files = bank._files
        bank._files = {}
        with self.assertRaisesRegex(retained.Error, 'object state changed'):
            bank.check(deadline())
        bank._files = files
        result = bank.copy_into(self.destination, deadline())
        result['results'][0]['binary']['sha256'] = '0'*64
        bank.check(deadline())
        with self.assertRaises(retained.Error):
            bank.copy_into(self.destination, deadline())

    def test_incomplete_declaration_and_changed_saved_declaration_rejected(self):
        for key in ('schedules', 'source_limits', 'block_inputs', 'captures'):
            changed = copy.deepcopy(self.declaration)
            changed.pop(key)
            write_protected(self.root/'declaration.json', retained.archive.canonical(changed))
            with self.subTest(key=key), self.assertRaises(retained.Error):
                self.capture(declaration=changed)
        write_protected(self.root/'declaration.json', retained.archive.canonical(self.declaration))
        changed = copy.deepcopy(self.declaration)
        changed['declaration_id'] += '-changed'
        with self.assertRaisesRegex(retained.Error, 'declaration differs'):
            self.capture(declaration=changed)

    def test_incomplete_rows_bindings_paths_and_process_mirror_rejected(self):
        original = copy.deepcopy(self.author)
        for change in ('missing-row', 'ordinal', 'coordinate', 'offered-count', 'binding', 'path', 'extra-key', 'process'):
            self.author = copy.deepcopy(original)
            self.rows = self.author['authored']
            if change == 'missing-row':
                self.rows.pop()
            elif change == 'ordinal':
                self.rows[0]['source_ordinal'] = 1
            elif change == 'coordinate':
                self.rows[0]['context_id'] = 'changed'
            elif change == 'offered-count':
                self.rows[0]['offered_count'] = True
            elif change == 'binding':
                self.rows[0]['envelope'].pop('sha256')
            elif change == 'path':
                self.rows[0]['binary']['path'] = str(self.bank/'../bank/source-000.u64be')
            elif change == 'extra-key':
                self.rows[0]['binary']['claimed_authority'] = False
            else:
                self.author['actual_process_observation']['results'][0]['binary']['sha256'] = '0'*64
            self.save_author(mirror=change != 'process')
            with self.subTest(change=change), self.assertRaises(retained.Error):
                self.capture()

    def test_noncanonical_authenticated_metadata_rejected(self):
        raw = (self.root/'author-complete.json').read_bytes() + b'\n'
        write_protected(self.root/'author-complete.json', raw)
        with self.assertRaisesRegex(retained.Error, 'exact JCS'):
            self.capture(expected_author_sha256=digest(raw))

    def test_wrong_root_owner_on_directory_metadata_artifact_and_destination(self):
        for path in (self.root, self.root/'author-complete.json', self.bank/'source-000.u64be'):
            info = self.real_stat(path)
            identity = (info.st_dev, info.st_ino)
            self.foreign_inodes.add(identity)
            with self.subTest(path=path), self.assertRaisesRegex(retained.Error, 'root-owned'):
                self.capture()
            self.foreign_inodes.remove(identity)
        bank = self.capture()
        info = self.real_stat(self.destination)
        self.foreign_inodes.add((info.st_dev, info.st_ino))
        with self.assertRaisesRegex(retained.Error, 'root-owned'):
            bank.copy_into(self.destination, deadline())

    def test_actual_software_user_is_not_implicitly_accepted_as_root(self):
        if os.geteuid() == 0:
            self.skipTest('this negative case specifically requires nonroot actual ownership')
        self.uid_model = False
        with self.assertRaisesRegex(retained.Error, 'root-owned'):
            self.capture()

    def test_original_pretty_metadata_is_preserved_without_reencoding(self):
        for kind in ('envelope','derivation'):
            binding=self.rows[0][kind]
            path=Path(binding['path'])
            raw=(json.dumps(dict(software_only=True,kind=kind),indent=2)+'\n').encode()
            path.chmod(0o600);path.write_bytes(raw);path.chmod(0o400)
            binding['size_bytes']=len(raw);binding['sha256']=digest(raw)
        self.author['actual_process_observation']['results']=self.result_rows()
        self.save_author()
        bank=self.capture()
        bank.copy_into(self.destination,deadline())
        for kind in ('envelope','derivation'):
            source=Path(self.rows[0][kind]['path'])
            self.assertEqual(source.read_bytes(),(self.destination/source.name).read_bytes())

    def test_finite_positive_deadlines_and_expiration(self):
        for bad in (0, -1, True, 1.5, float('inf'), 1 << 64, 1):
            with self.subTest(bad=bad), self.assertRaises(retained.Error):
                self.capture(deadline_ns=bad)
        bank = self.capture()
        with self.assertRaisesRegex(retained.Error, 'expired'):
            bank.check(1)
        with self.assertRaisesRegex(retained.Error, 'expired'):
            bank.copy_into(self.destination, 1)

    def test_payload_metadata_and_perfile_bounds(self):
        with patch.object(retained, 'MAX_PAYLOAD', 72*8-1), self.assertRaisesRegex(retained.Error, 'byte limit'):
            self.capture()
        with patch.object(retained, 'MAX_METADATA', 1), self.assertRaisesRegex(retained.Error, 'metadata byte limit'):
            self.capture()
        with patch.object(retained, 'MAX_FILE', 1), self.assertRaisesRegex(retained.Error, 'per-file byte limit'):
            self.capture()

    def test_mid_copy_original_mutation_fails_and_keeps_partial_evidence(self):
        bank = self.capture()
        actual_write = os.write
        changed = False

        def mutate(descriptor, data):
            nonlocal changed
            count = actual_write(descriptor, data)
            if not changed:
                changed = True
                write_protected(self.bank/'source-000.u64be', b'CORRUPT!')
            return count

        with patch.object(retained.os, 'write', side_effect=mutate), self.assertRaises(retained.Error):
            bank.copy_into(self.destination, deadline())
        self.assertTrue(list(self.destination.iterdir()))
        self.assertTrue((self.root/'author-complete.json').exists())

    def test_readback_corruption_and_fsync_failure_rejected(self):
        bank = self.capture()
        actual_fsync = os.fsync

        def corrupt(descriptor):
            if stat.S_ISREG(self.real_fstat(descriptor).st_mode):
                os.pwrite(descriptor, b'CORRUPT!', 0)
            actual_fsync(descriptor)

        with patch.object(retained.os, 'fsync', side_effect=corrupt), self.assertRaisesRegex(retained.Error, 'hash mismatch'):
            bank.copy_into(self.destination, deadline())
        alternate = self.runtime/'alternate'
        alternate.mkdir(mode=0o700)
        with patch.object(retained.os, 'fsync', side_effect=OSError('synthetic fsync failure')):
            with self.assertRaisesRegex(retained.Error, 'fsync failure'):
                bank.copy_into(alternate, deadline())
        bank.check(deadline())


if __name__ == '__main__':
    unittest.main()
