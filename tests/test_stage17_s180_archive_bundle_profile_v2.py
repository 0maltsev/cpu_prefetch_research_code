"""Exact D384 package deltas and real sealed cold custody; software fixtures."""
import argparse
import copy
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import stage17_s180_archive_bundle_profile_v2 as current
import stage17_archive_overlay_v1 as inverse
import stage17_archive_inventory_bundle_v1 as inventory
import test_stage17_s180_archive_bundle_profile_v1 as fixtures

ROOT = Path(__file__).resolve().parents[1]


class ColdPackageTests(unittest.TestCase):
    encoder = None

    def setUp(self):
        if self.encoder is None:
            self.skipTest('actual encoder required')
        self.f = fixtures.ProfileTests()
        self.f.encoder = self.encoder
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        old = dict(schema_version=current.original.SCHEMA, source_revision=revision, source_dirty=False,
            blueprint_sha256=current.original.BLUEPRINT_SHA256, approval_sha256=current.original.APPROVAL_SHA256,
            archive_profile=current.base.binding(self.f.bundle, current.PROFILE_PATH),
            runtime_python=self.f.document['python'],
            files=[current.base.binding(self.f.bundle, p.relative_to(self.f.bundle).as_posix())
                   for p in sorted(self.f.bundle.rglob('*')) if p.is_file()],
            scope='COLD_S180_ARCHIVE_COMPONENT_ONLY', native_worker_included=False,
            stand_qualification_performed=False, operational_window_started=False,
            execution_authority=False, phase18_authority=False)
        (self.f.bundle/current.MANIFEST_PATH).write_bytes(current.base.canonical(old))
        self.bound = current.base.binding(self.f.bundle, current.MANIFEST_PATH)
        self.patch = mock.patch.object(current, 'BASELINE_MANIFEST', self.bound)
        self.patch.start(); self.addCleanup(self.patch.stop)
        self.destination = self.f.root/'accelerated'
        images = ROOT/'docs/evidence/stage17/PILOT-D384-NATIVE-IMAGES-20261126-01'
        real = subprocess.check_output
        def git(*args, **kwargs):
            command = args[0]
            # Explicit test-only workspace cleanliness seam; actual source
            # bytes, Git reads, ELF images and sealed codecs remain real.
            if command[-2:] == ['status', '--porcelain']:
                return b''
            return real(*args, **kwargs)
        with mock.patch.object(current.subprocess, 'check_output', side_effect=git):
            self.manifest = current.create_package(repository_root=ROOT, baseline_root=self.f.bundle,
                bundle_root=self.destination, runtime_root=self.f.runtime,
                image_sources={n: images/(n+'.py') for n in current.IMAGES})

    def verify(self):
        return current.verify_package(bundle_root=self.destination, runtime_root=self.f.runtime,
            expected_manifest=current.base.binding(self.destination, current.MANIFEST_PATH))

    def test_exact_existing_hooks_images_and_sealed_eight_artifact_custody(self):
        self.assertEqual(current.PATCH, inverse.PATCH)
        self.assertEqual(current.CUSTODY_PATCH, inverse.CUSTODY_PATCH+inventory.PATCH)
        self.assertEqual(self.verify(), self.manifest)
        self.assertFalse(self.manifest['execution_authority'])
        old = {m['module'] for m in self.f.document['source_closure']}
        profile = current.original.verify_profile(bundle_root=self.destination, runtime_root=self.f.runtime)
        self.assertEqual({m['module'] for m in profile['source_closure']}, old|current.ADDED)
        bound = current.base.binding(self.destination, current.PROFILE_PATH)
        loaded = current.load_profile(bundle_root=self.destination, runtime_root=self.f.runtime,
            expected=current.archive.PhysicalBinding(bound['size_bytes'], bound['sha256']),
            deadline_ns=current.original.time.monotonic_ns()+30*10**9)
        self.f.fixture(loaded).test_actual_broker_reconstructs_all_eight_sources_and_preserves_shared_quota()

    def test_rebound_manifest_cannot_hide_an_original_body_change(self):
        p = self.destination/'tools/stage17_s180_archive_custody_v1.py'
        p.chmod(0o600); p.write_bytes(p.read_bytes()+b'\n# forbidden delta\n')
        doc = copy.deepcopy(self.manifest)
        doc['files'] = [current.base.binding(self.destination, r['path']) for r in doc['files']]
        # Even rebind the source profile and manifest: the independently
        # authenticated baseline/delta check must still reject this body.
        profile = current.original.build_profile(bundle_root=self.destination, runtime_root=self.f.runtime, window_log=22)
        q = self.destination/current.PROFILE_PATH; q.chmod(0o600); q.write_bytes(current.base.canonical(profile))
        doc['archive_profile'] = current.base.binding(self.destination, current.PROFILE_PATH)
        doc['files'] = [current.base.binding(self.destination, r['path']) for r in doc['files']]
        m = self.destination/current.MANIFEST_PATH; m.chmod(0o600); m.write_bytes(current.base.canonical(doc))
        with self.assertRaisesRegex(current.original.ProfileError, 'source body differs'):
            self.verify()

    def test_altered_image_and_foreign_manifest_reject(self):
        raw = (self.destination/'tools/stage17_archive_inverse_image_v1.py').read_bytes()
        with self.assertRaises(current.original.ProfileError):
            current.image_binding(raw, (15384, '0'*64))
        with self.assertRaises(current.original.ProfileError):
            current.verify_package(bundle_root=self.destination, runtime_root=self.f.runtime,
                expected_manifest=dict(path=current.MANIFEST_PATH, size_bytes=1, sha256='0'*64))

    def test_exclusive_candidate_never_overwrites_or_adopts(self):
        before = (self.destination/current.MANIFEST_PATH).read_bytes()
        real = subprocess.check_output
        def git(command, **kwargs):
            return b'' if command[-2:] == ['status', '--porcelain'] else real(command, **kwargs)
        with mock.patch.object(current.subprocess, 'check_output', side_effect=git):
            with self.assertRaisesRegex(current.original.ProfileError, 'fresh exclusive'):
                current.create_package(repository_root=ROOT, baseline_root=self.f.bundle,
                    bundle_root=self.destination, runtime_root=self.f.runtime, image_sources={})
        self.assertEqual((self.destination/current.MANIFEST_PATH).read_bytes(), before)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--encoder', type=Path, required=True)
    args, remaining = parser.parse_known_args()
    ColdPackageTests.encoder = args.encoder.resolve()
    unittest.main(argv=[sys.argv[0], *remaining])
