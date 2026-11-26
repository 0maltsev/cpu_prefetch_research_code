"""Real cold custody recovery, isolated files/codecs; no measurements."""
import argparse
import contextlib
from dataclasses import asdict
from pathlib import Path
import resource
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import stage17_s180_failed_archive_recovery_v1 as recovery
import test_stage17_s180_archive_broker_v1 as fixtures


class RecoveryTests(unittest.TestCase):
    encoder = None

    def setUp(self):
        if self.encoder is None:
            self.skipTest('actual encoder required')
        self.f = fixtures.S180BrokerTests()
        self.f.encoder = self.encoder
        self.f.reserve_before_admission = True
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.store = self.stack.enter_context(self.f.store())
        self.store.prepare_family(self.f.family)
        self.engine = fixtures.runtime.ColdArchiveRuntime(self.store, profile=self.f.profile, limits=self.f.limits)
        sources, jobs = recovery.build_capture_jobs(store=self.store, action='S180',
            capture=fixtures.broker.capture_contract(self.f.request, 0), document=self.f.document,
            profile=self.f.profile, storage=self.f.request['plan']['storage'],
            maximum_capture_bytes=4*1024**2, deadline_ns=self.f.deadline, verify_quiescence=lambda: None)
        self.store.begin_capture(self.f.checkpoint, sources, verify_checkpoint=lambda *_: None)
        first = jobs[0]
        stem = recovery.hashlib.sha256(first.artifact_id.encode()).hexdigest()
        stage = self.store.reserve_archive(first.artifact_id, staging_name=stem+'.staging',
            maximum_archive_bytes=first.encoder_limits['maximum_archive_bytes'])
        physical, result, transport = self.engine.encode(first, stage)
        self.store.retain_metadata(stem+'.encoder-result.json', result)
        self.store.append('CODEC_RESULT', first.artifact_id, transport)
        self.store.verify_and_publish(first.artifact_id, archive_name=stem+'.cpfa',
            expected_header=first.header, role=first.role, physical=physical,
            profile=self.f.profile.decoder, limits=first.decoder_limits, readback=self.engine.readback)
        self.store.append('CODEC_RESULT', first.artifact_id, self.engine.last_transport)
        for key, value in dict(FAMILY=self.f.family, CHECKPOINT=self.f.checkpoint.sha256,
                SEQUENCE=self.store._sequence, TIP=self.store._previous).items():
            self.stack.enter_context(mock.patch.object(recovery, key, value))
        # Recovery has its own finite child budget; no codec owner is restored.
        self.engine = fixtures.runtime.ColdArchiveRuntime(self.store, profile=self.f.profile, limits=self.f.limits)
        self.first_archive = self.store.root/'archives'/(stem+'.cpfa')
        self.published_bytes = self.first_archive.read_bytes()

    def recover(self, **kwargs):
        return recovery.recover(store=self.store, checkpoint=self.f.checkpoint,
            request=self.f.request, engine=self.engine, confirm_stopped=kwargs.get('confirm_stopped', lambda: None))

    def test_real_resume_preserves_publication_reconstructs_all_sources_and_never_acks(self):
        result = self.recover()
        self.assertEqual(result['status'], 'FAILED_CAPTURE_CUSTODY_RECOVERED_NO_ACK_NO_RETRY')
        self.assertEqual(result['native_acknowledgements'], 0)
        self.assertEqual(result['measurement_captures_added'], 0)
        self.assertEqual(result['codec_children'], 22)
        self.assertFalse(self.store._capture_pending)
        self.assertTrue(all(s['kind'] == 'RELEASED' for s in self.store._states.values()))
        self.assertEqual(self.first_archive.read_bytes(), self.published_bytes)
        receipt = self.f.verify_metadata(self.store, fixtures.custody.BoundFile(**result['custody_receipt']))
        self.assertEqual(len(receipt['artifacts']), 8)
        for name in self.f.originals:
            self.assertFalse((self.f.working/name).exists())
        with self.assertRaises(fixtures.custody.CustodyError):
            self.recover()

    def test_changed_ledger_or_live_original_blocks_before_recovery_intent(self):
        def live():
            raise fixtures.custody.CustodyError('original worker remains live')
        before = self.store._sequence
        with self.assertRaisesRegex(fixtures.custody.CustodyError, 'remains live'):
            self.recover(confirm_stopped=live)
        with mock.patch.object(recovery, 'TIP', '0'*64), self.assertRaisesRegex(
                fixtures.custody.CustodyError, 'tip changed'):
            self.recover()
        self.assertEqual(self.store._sequence, before)

    def test_changed_raw_is_not_released_or_adopted(self):
        first = self.f.working/next(iter(self.f.originals))
        first.write_bytes(first.read_bytes()+b'corrupt')
        before = self.store._sequence
        with self.assertRaises(fixtures.archive.ArchiveError):
            self.recover()
        self.assertEqual(self.store._sequence, before)
        self.assertTrue(all((self.f.working/n).exists() for n in self.f.originals))

    def test_failed_reconstruction_keeps_original_and_published_evidence(self):
        with mock.patch.object(self.engine, 'readback', side_effect=fixtures.archive.ArchiveError('readback failed')):
            with self.assertRaisesRegex(fixtures.archive.ArchiveError, 'readback failed'):
                self.recover()
        self.assertEqual(self.first_archive.read_bytes(), self.published_bytes)
        self.assertTrue(all((self.f.working/n).exists() for n in self.f.originals))
        self.assertTrue(self.store._capture_pending)
        with self.assertRaisesRegex(fixtures.custody.CustodyError, 'tip changed'):
            self.recover()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--encoder', type=Path, required=True)
    args, remaining = parser.parse_known_args()
    RecoveryTests.encoder = args.encoder.resolve()
    resource.setrlimit(resource.RLIMIT_AS, (2*1024**3, resource.getrlimit(resource.RLIMIT_AS)[1]))
    unittest.main(argv=[sys.argv[0], *remaining])
