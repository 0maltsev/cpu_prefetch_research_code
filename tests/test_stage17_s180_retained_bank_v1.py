"""Real tiny disjoint sources and retained leases; no research bank generation."""
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_retained_bank_v1 as retained
import test_stage17_s180_source_author_v1 as fixtures

author=fixtures.author


class RetainedTests(unittest.TestCase):
    software_namespaces=True
    setUp_namespace=fixtures.AuthorTests.setUp_namespace
    reserve=fixtures.AuthorTests.reserve

    def setUp(self):
        fixtures.AuthorTests.setUp(self);self.owner.close()
        self.old=self.root/'old-failed';self.old.mkdir(mode=0o700)
        for name in ('namespace','namespace/sources','source-author'):(self.old/name).mkdir(mode=0o700)
        (self.old/'namespace/owner.lock').touch(mode=0o600)
        budget=author.requirements(self.sizing)
        rows=[author._generate(job,i,self.old/'namespace/sources',self.sizing['blueprint']['master_seed_hex'])
            for i,job in enumerate(budget['jobs'])]
        docs={
            'source-author/bank.json':dict(schema_version=author.SCHEMA,source_count=36,sources=rows,
                independent_verification_performed=False,execution_authority=False),
            'source-author/generation-result.json':dict(failure=None,source_child_returncode=0,
                cleanup=dict(leader_reaped=True,process_group_gone=True,returncode=0,cleanup_deadline_overrun=False)),
            'namespace/generation-intent.json':dict(kind='ONE_SOURCE_GENERATION_CONSUMED'),
            'namespace/failure.json':dict(status='FAILED_NO_RETRY'),
            'controller-failure.json':dict(stage17_complete=False),
            'controller-intent.json':dict(automatic_retry=False)}
        bindings={}
        for name,value in docs.items():
            p=self.old/name;raw=author.archive.canonical(value);p.write_bytes(raw);p.chmod(0o600)
            bindings[name]=(len(raw),hashlib.sha256(raw).hexdigest())
        self.stack.enter_context(mock.patch.object(retained,'ROOT',self.old))
        self.stack.enter_context(mock.patch.object(retained,'ORIGINALS',bindings))
        self.stack.enter_context(mock.patch.object(author.namespaces,'ROOT',self.root/'reuse-namespace'))
        self.before={p:p.read_bytes() for p in self.old.rglob('*') if p.is_file()}

    @contextlib.contextmanager
    def prepare(self,**changes):
        with retained.own_retained_bank() as bank:
            owner=self.reserve(retained_bank=bank)
            args=dict(namespace_owner=owner,sizing=self.sizing,native_image=self.image,
                deadline_ns=time.monotonic_ns()+30*10**9,protected_remaining_ns=4*3600*10**9)
            args.update(changes)
            with author.prepare_retained_sources(**args) as authored:yield bank,owner,authored

    def unchanged(self):
        self.assertEqual({p:p.read_bytes() for p in self.old.rglob('*') if p.is_file()},self.before)

    def test_retained_metadata_never_claims_provenance_or_regenerates(self):
        with mock.patch.object(author.generator,'generate_schedule',side_effect=AssertionError('no regeneration')):
            with retained.own_retained_bank() as bank:
                self.assertFalse(bank.proof()['source_provenance_verified'])
                self.assertFalse(bank.proof()['old_window_adopted']);self.assertEqual(len(bank.bank['sources']),36)
        self.unchanged()

    def test_one_independent_verification_yields_sealed_sources_with_original_paths(self):
        original=author.namespaces.sources.provenance.verify_source_bank
        with mock.patch.object(author,'_run_child',side_effect=AssertionError('cannot generate')):
            with mock.patch.object(author.namespaces.sources.provenance,'verify_source_bank',wraps=original) as calls:
                with self.prepare() as (bank,namespace,authored):
                    proof=authored.proof();self.assertTrue(proof['source_bank_owned_and_verified'])
                    self.assertEqual(calls.call_count,1)
                    self.assertFalse(namespace.proof()['source_generation_consumed'])
                    self.assertTrue(namespace.proof()['source_reuse_consumed'])
                    self.assertFalse((namespace.source_directory.parent.parent/'new-source').exists())
                    self.assertEqual(namespace.source_directory,self.old/'namespace/sources')
                    self.assertTrue(all(Path(r['binary']['path']).parent==namespace.source_directory for r in authored.records))
                    source=authored.source_owner;family=author.planning.sha(authored.plan)
                    source.native_inputs(plan_sha256=family,loading_deadline_ns=time.monotonic_ns()+10**9)
                    authored.proof();self.assertEqual(calls.call_count,1)
                self.assertTrue(source.released_proof(plan_sha256=family)['all_owned_source_descriptors_released'])
        self.unchanged()

    def test_corrupted_original_payload_fails_independent_check_and_cannot_retry(self):
        p=self.old/'namespace/sources/source-00.u64be';raw=p.read_bytes();p.write_bytes(b'\xff'*len(raw))
        with self.assertRaises(ValueError):
            with self.prepare():self.fail('corrupt bank yielded')
        self.assertTrue((author.namespaces.ROOT/'failure.json').exists())
        self.assertFalse((self.author_root/'completion.json').exists())
        self.assertEqual(p.read_bytes(),b'\xff'*len(raw))
        with self.assertRaises(FileExistsError):
            with self.prepare():self.fail('retry yielded')

    def test_changed_bank_metadata_rejected_without_reading_payloads(self):
        p=self.old/'source-author/bank.json';p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaisesRegex(retained.RetainedError,'receipt/bank changed'):
            with retained.own_retained_bank():self.fail('changed original admitted')

    def test_unknown_bank_member_and_partial_old_hardware_state_reject(self):
        p=self.old/'namespace/sources/extra';p.write_bytes(b'preserve')
        with self.assertRaisesRegex(retained.RetainedError,'inventory'):
            with retained.own_retained_bank():self.fail('extra member admitted')
        p.unlink();(self.old/'isolation').mkdir()
        with self.assertRaisesRegex(retained.RetainedError,'progressed'):
            with retained.own_retained_bank():self.fail('partial old preparation admitted')

    def test_changed_payload_epoch_after_verification_latches_owner(self):
        with self.prepare() as (bank,namespace,authored):
            p=self.old/'namespace/sources/source-00.u64be';p.write_bytes(p.read_bytes())
            with self.assertRaisesRegex(retained.RetainedError,'file changed'):authored.proof()
            self.assertTrue(bank.failed)

    def test_second_generation_or_reuse_never_creates_new_sources(self):
        with self.prepare() as (bank,owner,authored):
            with self.assertRaisesRegex(author.namespaces.NamespaceError,'one actual retained'):
                owner.consume_reuse(deadline_ns=time.monotonic_ns()+10**9,protected_remaining_ns=10**9)
        self.assertFalse((author.namespaces.ROOT/'sources').exists());self.unchanged()

    def test_retained_namespace_never_issues_generation_permit(self):
        with retained.own_retained_bank() as bank:
            owner=self.reserve(retained_bank=bank)
            with self.assertRaisesRegex(author.namespaces.NamespaceError,'cannot generate'):
                owner.consume_generation(deadline_ns=time.monotonic_ns()+10**9,protected_remaining_ns=10**9)
        self.assertFalse((author.namespaces.ROOT/'sources').exists());self.unchanged()

    def test_four_hour_cap_and_closed_owner_reject(self):
        with self.assertRaisesRegex(author.AuthorError,'four hours'):
            with self.prepare(deadline_ns=time.monotonic_ns()+retained.VERIFY_NS+10**9):self.fail('overlong verification yielded')
        with retained.own_retained_bank() as bank:bank.check()
        with self.assertRaisesRegex(retained.RetainedError,'closed'):bank.check()

    def test_namespace_preparation_does_not_renew_verification_deadline(self):
        with retained.own_retained_bank() as bank:
            original_deadline=bank.verification_deadline_ns
            owner=self.reserve(retained_bank=bank)
            self.assertEqual(bank.verification_deadline_ns,original_deadline)
            with mock.patch.object(bank,'verification_deadline_ns',time.monotonic_ns()-1):
                with self.assertRaisesRegex(author.AuthorError,'four hours including ownership'):
                    with author.prepare_retained_sources(namespace_owner=owner,sizing=self.sizing,native_image=self.image,
                            deadline_ns=time.monotonic_ns()+30*10**9,protected_remaining_ns=4*3600*10**9):
                        self.fail('elapsed original verification budget was reset')
            self.assertFalse(self.author_root.exists())
        self.unchanged()

    def test_namespace_reuse_permit_independently_keeps_original_verification_cap(self):
        with retained.own_retained_bank() as bank:
            owner=self.reserve(retained_bank=bank)
            with mock.patch.object(bank,'verification_deadline_ns',time.monotonic_ns()-1):
                with self.assertRaisesRegex(author.namespaces.NamespaceError,'verification/post-work'):
                    owner.consume_reuse(deadline_ns=time.monotonic_ns()+30*10**9,protected_remaining_ns=4*3600*10**9)
            self.assertFalse((author.namespaces.ROOT/'reuse-intent.json').exists())
        self.unchanged()

    def test_reports_and_foreign_process_cannot_create_or_use_retained_owner(self):
        with self.assertRaisesRegex(retained.RetainedError,'actual original'):
            retained._RetainedBank(token=object(),lease=None,documents={},epochs={},directories={})
        with retained.own_retained_bank() as bank:
            with mock.patch.object(retained.os,'getpid',return_value=-1):
                with self.assertRaisesRegex(retained.RetainedError,'process'):bank.check()


if __name__=='__main__':unittest.main()
