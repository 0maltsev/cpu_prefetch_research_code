"""Complete guarded retention selects the native checker explicitly, without fallback."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_reconcile_native_v1 as native
import test_stage18_encoded_retention_v1 as previous
bridge=previous.bridge


class NativeRetentionTests(unittest.TestCase):
    options=None

    @classmethod
    def setUpClass(cls):
        previous.EncodedRetentionTests.options=cls.options
        previous.EncodedRetentionTests.setUpClass()
        cls.addClassCleanup(previous.EncodedRetentionTests.doClassCleanups)
        raw=cls.options.raw_library.read_bytes()
        cls.backend=native.NativeReconciler(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest(),maximum_array_bytes=64*1024**2)

    def setUp(self):
        self.f=previous.EncodedRetentionTests('test_real_eight_objects_two_sweeps_and_retired_original_guards')
        self.f.setUp();self.addCleanup(self.f.doCleanups)

    def arguments(self,pair):return self.f.args(pair,raw_backend=self.backend)

    def retain(self,pair,store,**changes):
        args=self.arguments(pair);args.update(changes)
        return self.f.retain(pair,store,analysis_arguments=args)

    def document(self):return json.loads((self.f.feedback/'s18-e0-encoded-analysis.json').read_bytes())

    def test_complete_native_retention_matches_independent_guarded_python_analysis(self):
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            expected=bridge.live.analyze_capture(self.f.root,**self.f.args(pair))
            with patch.object(native.original,'_derive',side_effect=AssertionError('forbidden Python fallback')),patch.object(self.backend,'derive',wraps=self.backend.derive) as calls:
                handle=self.retain(pair,store)
            self.assertEqual(calls.call_count,2)
            actual=self.document()
            for key in ('arena_report','outcome','primary_gate'):
                value=getattr(expected,key)
                if key=='outcome':value=dict(native_complete=value.native_complete,measurement_offered=value.measurement_offered,measurement_accepted=value.measurement_accepted,measurement_full=value.measurement_full)
                self.assertEqual(actual[key],value)
            for key,value in expected.claims.items():self.assertIs(actual['claims'][key],value)
            self.assertTrue(all(value is False for value in actual['claims'].values()))
            self.assertTrue(handle.snapshot()['original_guards_retired'])
            self.assertEqual(len(list((self.f.store_root/'objects').iterdir())),8)
            self.assertEqual(actual['primary_gate'],'UNRESOLVED')

    def test_full_remains_retained_valid_data_with_separate_failed_loss_gate(self):
        self.f.load_capture(full=True)
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            expected=bridge.live.analyze_capture(self.f.root,**self.f.args(pair))
            with patch.object(native.original,'_derive',side_effect=AssertionError('forbidden fallback')):
                self.retain(pair,store)
            actual=self.document()
            self.assertEqual(actual['arena_report'],expected.arena_report)
            self.assertEqual(actual['outcome'],dict(native_complete=expected.outcome.native_complete,measurement_offered=expected.outcome.measurement_offered,measurement_accepted=expected.outcome.measurement_accepted,measurement_full=expected.outcome.measurement_full))
            self.assertGreater(actual['outcome']['measurement_full'],0)
            self.assertEqual(actual['arena_report']['measurement_estimability_gate'],'FAIL')
            self.assertEqual(actual['primary_gate'],expected.primary_gate)

    def test_untyped_backend_cannot_publish_or_silently_select_python(self):
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            with self.assertRaisesRegex(bridge.Error,'actual explicit cold'),patch.object(native.original,'_derive',side_effect=AssertionError('forbidden fallback')):
                self.retain(pair,store,raw_backend=object())
            self.assertTrue(store.failed)
            self.assertFalse(list((self.f.store_root/'objects').iterdir()))
            self.assertFalse(list(self.f.feedback.iterdir()))

    def test_explicit_none_is_not_an_authorized_native_backend(self):
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            with self.assertRaisesRegex(bridge.Error,'actual explicit cold'):
                self.retain(pair,store,raw_backend=None)
            self.assertTrue(store.failed)

    def test_native_error_stops_before_archive_and_preserves_every_original(self):
        before={p.name:p.read_bytes() for p in self.f.root.iterdir()}
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            with patch.object(self.backend,'derive',side_effect=native.original.JoinError('native test failure')),patch.object(native.original,'_derive',side_effect=AssertionError('forbidden fallback')),self.assertRaises(bridge.Error):
                self.retain(pair,store)
            self.assertTrue(store.failed);self.assertFalse(list((self.f.store_root/'objects').iterdir()))
            self.assertEqual(before,{p.name:p.read_bytes() for p in self.f.root.iterdir()})

    def test_packed_array_budget_remains_enforced_in_full_retention(self):
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            with patch.object(self.backend,'maximum_array_bytes',1),self.assertRaises(bridge.Error):
                self.retain(pair,store)
            self.assertTrue(store.failed);self.assertFalse(list((self.f.store_root/'objects').iterdir()))

    def test_same_byte_original_epoch_change_after_native_check_is_rejected(self):
        derive=self.backend.derive
        def changed(*args,**kwargs):
            result=derive(*args,**kwargs)
            contract=args[1];p=self.f.root/contract['streams']['producer']['path']
            p.write_bytes(p.read_bytes())
            return result
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            with patch.object(self.backend,'derive',side_effect=changed),self.assertRaises(bridge.Error):
                self.retain(pair,store)
            self.assertTrue(store.failed);self.assertFalse(list((self.f.store_root/'objects').iterdir()))

    def test_joined_candidate_mutation_after_native_check_is_rejected(self):
        derive=self.backend.derive
        def changed(*args,**kwargs):
            result=derive(*args,**kwargs);candidate=args[5]
            candidate.seek(0,2);candidate.write(b'x');candidate.flush();return result
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            with patch.object(self.backend,'derive',side_effect=changed),self.assertRaises(bridge.Error):
                self.retain(pair,store)
            self.assertTrue(store.failed);self.assertFalse(list((self.f.store_root/'objects').iterdir()))


    def test_candidate_changed_during_retention_cannot_return_handle_after_durable_archive(self):
        with self.f.fixture.pair() as pair,self.f.owned(pair) as store:
            args=self.arguments(pair);verify=store.verify
            def changed(transaction):
                verified=verify(transaction);file=args['candidates'][0]
                file.seek(0);first=file.read(1);file.seek(0);file.write(bytes([first[0]^1]));file.flush()
                return verified
            with patch.object(store,'verify',side_effect=changed),self.assertRaises(bridge.Error):
                self.f.retain(pair,store,analysis_arguments=args)
            self.assertTrue(store.failed)
            self.assertEqual(len(list((self.f.store_root/'objects').iterdir())),8)
            self.assertTrue(list((self.f.store_root/'receipts').iterdir()))
            self.assertIsNone(self.backend._candidate_guard)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','raw-library','zstd'):
        p.add_argument('--'+key,type=Path,required=True)
    opts,rest=p.parse_known_args();NativeRetentionTests.options=opts
    unittest.main(argv=[sys.argv[0],*rest])
