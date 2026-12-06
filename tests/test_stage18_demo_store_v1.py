"""Real demo archive filesystem/codec custody; SOFTWARE bytes, no release issuer."""
import argparse
import copy
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_store_v1 as demo
import stage18_pilot_store_v1 as base
import stage18_pilot_store_v2 as prior
import test_stage18_pilot_store_v1 as fixtures


class DemoStoreTests(unittest.TestCase):
    options=None
    capture=fixtures.PilotStoreTests.capture
    original=fixtures.PilotStoreTests.original

    @classmethod
    def setUpClass(cls):
        fixtures.PilotStoreTests.options=cls.options;fixtures.PilotStoreTests.setUpClass()
        cls.addClassCleanup(fixtures.PilotStoreTests.doClassCleanups)
        cls.codec=fixtures.PilotStoreTests.codec;cls.reference=fixtures.PilotStoreTests.reference

    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='demo-store-software-');self.addCleanup(temp.cleanup)
        self.base=Path(temp.name);self.root=self.base/'store';self.originals=self.base/'originals';self.originals.mkdir(mode=0o700)
        self.limits=base.Limits(32*1024**2,0,8*1024**2,16*1024**2,256,256*1024,50000,time.monotonic_ns()+90*10**9)
        start=time.monotonic_ns()-10**9
        self.capture_scope=dict(session_id='SOFTWARE_DEMO_STORE',declaration_sha256='1'*64,exact_request_sha256='2'*64,
            program_scope_sha256='3'*64,source_bank_report_sha256='4'*64,window_start_monotonic_ns=start,window_end_monotonic_ns=start+demo.Store.OPERATIONAL_CAP_NS)
        self.scope=demo.Store.initialize(self.root,store_id='SOFTWARE_DEMO_STORE',binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)

    def binding(self,ordinal=0):
        return dict(self.capture_scope,execution_ordinal=ordinal,run_id='r',warmup_run_id='w',prospective_capture_sha256='5'*64,checkpoint_sha256='6'*64)

    def store(self):return demo.Store(self.root,scope_sha256=self.scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)

    def validate(self,value):
        validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-demo-store-v1.schema.json').read_bytes()))
        errors=list(validator.iter_errors(value))
        details=[(e.json_path,e.message[:120],[(c.json_path,c.message[:120]) for c in e.context]) for e in errors]
        self.assertFalse(errors,details)

    def test_exact_demo_scope_binds_accepted_custody_and_four_days_without_authority(self):
        with self.store() as store:
            self.assertEqual(store.scope['schema_version'],demo.Store.SCOPE)
            self.assertEqual(store.scope['policy'],base._approval(demo.Store.POLICY));self.assertEqual(store.scope['governance'],base._approval(demo.Store.GOVERNANCE))
            self.assertEqual(store.OPERATIONAL_CAP_NS,4*86400*10**9);self.assertEqual(store.CAPTURE_COUNT,360)
            self.assertTrue(prior.is_release_store(store))
            for flag in base.FLAGS:self.assertIs(store.scope[flag],False)
            self.validate(store.scope)

    def test_complete_native_and_reference_archive_reconstruction_and_reopening(self):
        args=self.capture();before={p.name:p.read_bytes() for p in self.originals.iterdir()}
        with self.store() as store:
            verified=store.verify(store.publish(**args));snapshot=verified.snapshot()
            self.assertEqual(snapshot['verification']['sweeps'],['native','reference']);self.assertEqual(len(snapshot['manifest']['objects']),5)
            self.validate(snapshot['manifest']);self.validate(snapshot['verification'])
        with self.assertRaises(ValueError):verified.snapshot()
        with self.store() as store:self.assertIsNone(store._pending)
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.originals.iterdir()})

    def test_demo_cannot_be_opened_as_full_scope(self):
        for cls in (base.Store,prior.Store):
            with self.subTest(cls=cls),self.assertRaises(ValueError):
                with cls(self.root,scope_sha256=self.scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits):pass

    def test_wrong_window_and_expired_scope_metadata_fail_before_directory_creation(self):
        for offset in (1,3*86400*10**9):
            root=self.base/str(offset);scope=dict(self.capture_scope);scope['window_end_monotonic_ns']+=offset
            with self.subTest(offset=offset),self.assertRaises(ValueError):demo.Store.initialize(root,store_id='WRONG',binding_scope=scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)
            self.assertFalse(root.exists())
        with self.assertRaises(ValueError):base._binding_scope(self.capture_scope,self.limits)

    def test_last_demo_ordinal_is_valid_and_capture360_is_rejected_before_objects(self):
        args=self.capture();args['binding']=self.binding(359)
        with self.store() as store:
            store.verify(store.publish(**args));before=set((self.root/'objects').iterdir())
            args['binding']=self.binding(360)
            with self.assertRaises(ValueError):store.publish(**args)
            self.assertEqual(before,set((self.root/'objects').iterdir()))

    def test_bounded_operation_preserves_original_four_day_scope_and_campaign_deadline(self):
        with self.store() as store:
            original=store.limits;scope=copy.deepcopy(store.scope)
            end=time.monotonic_ns()+30*10**9
            with store.bounded_operation(end):self.assertEqual(store.limits.deadline_ns,end)
            self.assertIs(store.limits,original);self.assertEqual(store.scope,scope)
            with self.assertRaises(ValueError):
                with store.bounded_operation(original.deadline_ns+1):pass

    def test_custom_subclass_cannot_enter_release_consumer_allowlist(self):
        class Unapproved(demo.Store):pass
        self.assertFalse(prior.is_release_store(object.__new__(Unapproved)))
        self.assertFalse(prior.is_release_store({}));self.assertFalse(prior.is_release_store(object.__new__(base.Store)))

    def test_policy_tampering_invalidates_live_owner_and_prevents_reopening(self):
        with self.store() as store:
            path=self.root/'scope.json';document=json.loads(path.read_bytes());document['policy']=base._approval(base.POLICY)
            os.chmod(path,0o600);path.write_bytes(base.archive.canonical(document));os.chmod(path,0o400)
            with self.assertRaises(ValueError):store.accounting()
        with self.assertRaises(ValueError):
            with self.store():pass

    def test_five_tb_quota_limit_and_existing_root_remain_strict(self):
        with self.assertRaises(ValueError):replace(self.limits,quota_bytes=5*10**12+1).check()
        with self.assertRaises(FileExistsError):demo.Store.initialize(self.root,store_id='REPEAT',binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();DemoStoreTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
