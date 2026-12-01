"""D448 persistent ownership with original per-capture budgets; SOFTWARE only."""
import argparse
from contextlib import contextmanager,ExitStack
from dataclasses import replace
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage18_pilot_release_v1 as fixtures
from test_stage18_original_retirement_v1 import child,_pinned
release=fixtures.release


class DeadlineTests(unittest.TestCase):
    options=None

    @classmethod
    def setUpClass(cls):
        if cls.options is None:raise unittest.SkipTest('explicit codec library paths required')
        fixtures.ReleaseTests.options=cls.options;fixtures.ReleaseTests.setUpClass()
        cls.addClassCleanup(fixtures.ReleaseTests.doClassCleanups)

    def setUp(self):
        self.case=fixtures.fixtures.EncodedRetentionTests();self.case.setUp();self.addCleanup(self.case.doCleanups)

    @contextmanager
    def owned(self,label='encoded'):
        c=self.case
        with c.fixture.pair() as pair:
            owner=c.fixture.case.owner;start=time.monotonic_ns()-10**9
            c.scope=dict(session_id='SOFTWARE_D448',declaration_sha256=owner._declaration_sha,
                exact_request_sha256='1'*64,program_scope_sha256='2'*64,source_bank_report_sha256=owner._report_sha,
                window_start_monotonic_ns=start,window_end_monotonic_ns=start+604800000000000)
            c.store_root=c.base/label
            limits=release.base.Limits(128*1024**2,0,8*1024**2,64*1024**2,512,8*1024**2,1000000,pair.deadline_ns+30*10**9)
            sha=release.storage.Store.initialize(c.store_root,store_id='SOFTWARE_D448',binding_scope=c.scope,
                codec=c.codec,reference_joiner=c.reference,limits=limits)
            with release.storage.Store(c.store_root,scope_sha256=sha,codec=c.codec,reference_joiner=c.reference,limits=limits) as store:
                yield store,pair,limits

    def test_persistent_store_releases_under_short_budget_without_rehashing_bank(self):
        c=self.case
        with self.owned() as (store,pair,campaign),ExitStack() as stack:
            with store.bounded_operation(pair.deadline_ns):
                self.assertEqual(store.limits.deadline_ns,pair.deadline_ns)
                capture=c.retain(pair,store);facts=capture.snapshot()
                process=stack.enter_context(child(c.root/'s18-e0-warmup-producer.bin'))
                worker=stack.enter_context(_pinned(process.pid))
                probe=release.aliases.RetirementProbe(capture,worker=worker,limits=release.aliases.Limits(4096,1024**2,pair.deadline_ns))
                admission=release.ExactReleaseAdmission(release._TOKEN,store=store,worker=worker,
                    binding=facts['checkpoint_binding'],original_root=c.root,original_root_identity=facts['original_root_identity'],
                    execution_admission_sha256='d'*64,deadline_ns=pair.deadline_ns)
                completed=release.release_capture(capture,admission=admission,probe=probe)
                descriptors={path:row[0] for path,row in store._deps.items()}
                self.assertEqual(len(descriptors),2)
            self.assertIs(store.limits,campaign)
            self.assertEqual(completed.snapshot()['deadline_monotonic_ns'],pair.deadline_ns)
            self.assertEqual({path:row[0] for path,row in store._deps.items()},descriptors)
            # Empty subsequent budget: source ownership/descriptors remain live,
            # and no bank payload is rehashed merely to enter/exit a new budget.
            with patch.object(release.base.os,'pread',side_effect=AssertionError('no bank or original rehash')):
                with store.bounded_operation(pair.deadline_ns+10**9):store.accounting()
            with store.bounded_operation(pair.deadline_ns+10**9):
                with patch.object(release.time,'monotonic_ns',return_value=pair.deadline_ns+1):
                    with self.assertRaises(ValueError):completed.snapshot()
            self.assertEqual(list(c.root.iterdir()),[])

    def test_nested_or_caught_budget_failure_poison_owner(self):
        with self.owned() as (store,pair,campaign):
            with self.assertRaises(ValueError):
                with store.bounded_operation(pair.deadline_ns):
                    try:
                        with store.bounded_operation(pair.deadline_ns-1):pass
                    except ValueError:pass
                    store._guard()
            self.assertTrue(store.failed);self.assertIs(store.limits,campaign)

    def test_expired_or_extended_budget_is_rejected_before_publication(self):
        for label,kind in (('expired','expired'),('owner','owner'),('window','window')):
            with self.subTest(kind=kind),self.owned(label) as (store,pair,campaign):
                deadline=time.monotonic_ns()-1 if kind=='expired' else campaign.deadline_ns+1
                if kind=='window':deadline=store.scope['binding_scope']['window_end_monotonic_ns']+1
                with self.assertRaises(ValueError):
                    with store.bounded_operation(deadline):self.fail('invalid budget entered')
                self.assertTrue(store.failed);self.assertIs(store.limits,campaign)
                self.assertEqual(list((self.case.store_root/'intents').iterdir()),[])

    def test_unreleased_capture_cannot_exit_for_ack(self):
        with self.owned() as (store,pair,campaign):
            with self.assertRaisesRegex(ValueError,'release must finish'):
                with store.bounded_operation(pair.deadline_ns):self.case.retain(pair,store)
            self.assertTrue(store.failed);self.assertIs(store.limits,campaign)
            self.assertEqual(len(list(self.case.root.iterdir())),7)
            self.assertEqual(len(list((self.case.store_root/'objects').iterdir())),8)

    def test_direct_limit_broadening_is_not_a_budget_transition(self):
        with self.owned() as (store,pair,campaign):
            with self.assertRaisesRegex(ValueError,'operation limits changed'):
                with store.bounded_operation(pair.deadline_ns):
                    store.limits=store._bound_limits=replace(store.limits,deadline_ns=campaign.deadline_ns)
                    store._guard()
            self.assertTrue(store.failed);self.assertIs(store.limits,campaign)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();DeadlineTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
