"""D447 real byte/archive/procfs/unlink operations on SOFTWARE fixtures only.

No production admission issuer exists. These tests explicitly use the private
test constructor to exercise the mechanics inside newly owned temp directories.
"""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_release_v1 as release
import stage18_pilot_store_v1 as original_store
import test_stage18_encoded_retention_v1 as fixtures
from test_stage18_original_retirement_v1 import child,command,_pinned


class ReleaseTests(unittest.TestCase):
    options=None

    @classmethod
    def setUpClass(cls):
        if cls.options is None:raise unittest.SkipTest('explicit codec library paths required')
        fixtures.EncodedRetentionTests.options=cls.options;fixtures.EncodedRetentionTests.setUpClass()
        cls.addClassCleanup(fixtures.EncodedRetentionTests.doClassCleanups)

    def setUp(self):
        self.case=fixtures.EncodedRetentionTests();self.case.setUp();self.addCleanup(self.case.doCleanups)
        self.source_bytes={p.name:p.read_bytes() for p in self.case.root.iterdir()}

    @contextmanager
    def context(self):
        c=self.case
        with c.fixture.pair() as pair:
            owner=c.fixture.case.owner;start=time.monotonic_ns()-10**9
            c.scope=dict(session_id='SOFTWARE_D447',declaration_sha256=owner._declaration_sha,
                exact_request_sha256='1'*64,program_scope_sha256='2'*64,source_bank_report_sha256=owner._report_sha,
                window_start_monotonic_ns=start,window_end_monotonic_ns=start+604800000000000)
            self.limits=original_store.Limits(128*1024**2,0,8*1024**2,64*1024**2,512,8*1024**2,1000000,pair.deadline_ns)
            self.scope_sha=release.storage.Store.initialize(c.store_root,store_id='SOFTWARE_D447',binding_scope=c.scope,
                codec=c.codec,reference_joiner=c.reference,limits=self.limits)
            with self.reopen() as store:
                capture=c.retain(pair,store);facts=capture.snapshot()
                path=c.root/'s18-e0-warmup-producer.bin'
                with child(path) as process,_pinned(process.pid) as worker:
                    probe=release.aliases.RetirementProbe(capture,worker=worker,
                        limits=release.aliases.Limits(4096,1024**2,pair.deadline_ns))
                    admission=release.ExactReleaseAdmission(release._TOKEN,store=store,worker=worker,
                        binding=facts['checkpoint_binding'],original_root=c.root,original_root_identity=facts['original_root_identity'],
                        execution_admission_sha256=hashlib.sha256(b'SOFTWARE_ONLY_NO_PRODUCTION_ADMISSION').hexdigest(),deadline_ns=pair.deadline_ns)
                    yield store,capture,probe,admission,process

    def reopen(self):
        c=self.case
        return release.storage.Store(c.store_root,scope_sha256=self.scope_sha,codec=c.codec,reference_joiner=c.reference,limits=self.limits)

    def run_release(self,capture,probe,admission):
        return release.release_capture(capture,admission=admission,probe=probe)

    def test_complete_release_credits_once_and_recovers_without_live_handle(self):
        with self.context() as (store,capture,probe,admission,process):
            before=store.accounting();manifest=capture._retained.snapshot()['manifest']
            released=self.run_release(capture,probe,admission);facts=released.snapshot()
            self.assertTrue(facts['working_copy_release_completed']);self.assertTrue(facts['workspace_credit_committed'])
            self.assertFalse(facts['execution_authority']);self.assertFalse(facts['checkpoint_ack_authority'])
            self.assertEqual(list(self.case.root.iterdir()),[])
            self.assertEqual(list((self.case.store_root/'release-hold').iterdir()),[])
            debit=sum(max(r['size_bytes'],r['allocated_bytes']) for r in release.storage.release_originals(manifest))
            after=store.accounting();self.assertEqual(after['unreleased_original_bytes'],before['unreleased_original_bytes']-debit)
            self.assertEqual(after['unreleased_original_files'],1)
            self.assertEqual(len(store._unreleased),0)
            for row in manifest['objects']:
                if row['original']['path'] not in {str(self.case.root/n) for n in self.source_bytes}:continue
                for backend in ('native','reference'):
                    with store._open(store._fds['objects'],row['file_name']) as stream:
                        raw=b''.join(store.codec.read(stream,row['physical'],row['identity'],backend=backend,
                            max_bytes=store.limits.max_object_bytes,deadline=store.limits.deadline_ns))
                    self.assertEqual(raw,self.source_bytes[Path(row['original']['path']).name])
            self.assertTrue((self.case.feedback/'s18-e0-encoded-analysis.json').is_file())
            self._saved_accounting=after
            records=dict(snapshot=facts,scope=store.scope,
                intent=store._record('release-intents',manifest['transaction_id']+'.json'),
                receipt=store._record('release-receipts',manifest['transaction_id']+'.json'))
            schema=json.loads((ROOT/'config/schemas/stage18-pilot-release-v1.schema.json').read_bytes())
            Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
            for value in records.values():validator.validate(value)
            for value in records.values():
                self.assertTrue(list(validator.iter_errors(dict(value,execution_authority=True))))
            if output:=os.environ.get('D447_SOFTWARE_EVIDENCE_DIRECTORY'):
                destination=Path(output);destination.mkdir(mode=0o700,parents=True,exist_ok=False)
                for kind,value in records.items():
                    (destination/(kind+'.json')).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
        with self.reopen() as recovered:
            self.assertEqual(recovered.accounting(),self._saved_accounting)
            self.assertIsNone(recovered._pending)
        with self.assertRaises((ValueError,OSError)):
            with original_store.Store(self.case.store_root,scope_sha256=self.scope_sha,codec=self.case.codec,
                    reference_joiner=self.case.reference,limits=self.limits):pass

    def test_json_and_public_constructor_do_not_authorize_unlinks(self):
        with self.assertRaisesRegex(release.Error,'fixed exact-admission'):
            release.ExactReleaseAdmission(None,store=None,worker=None,binding={},original_root='',original_root_identity=[],execution_admission_sha256='',deadline_ns=1)
        with self.assertRaisesRegex(release.Error,'actual exact release'):
            release.release_capture({},admission={},probe={})
        self.assertEqual({p.name:p.read_bytes() for p in self.case.root.iterdir()},self.source_bytes)

    def test_original_hash_drift_prevents_intent_and_unlink(self):
        with self.context() as (store,capture,probe,admission,process):
            path=self.case.root/'s18-e0-warmup-producer.bin';raw=bytearray(path.read_bytes());raw[-1]^=1;path.write_bytes(raw)
            with patch.object(release,'_move',side_effect=AssertionError('no move permitted')):
                with self.assertRaisesRegex(release.Error,'hash'):self.run_release(capture,probe,admission)
            self.assertFalse(list((self.case.store_root/'release-intents').iterdir()))
            self.assertEqual(len(list(self.case.root.iterdir())),7)

    def test_native_descriptor_alias_prevents_intent(self):
        with self.context() as (store,capture,probe,admission,process):
            command(process,'open')
            with self.assertRaisesRegex(release.Error,'alias'):self.run_release(capture,probe,admission)
            command(process,'close')
            self.assertFalse(list((self.case.store_root/'release-intents').iterdir()))
            self.assertEqual({p.name:p.read_bytes() for p in self.case.root.iterdir()},self.source_bytes)

    def test_failed_rename_retains_intent_and_blocks_reopening(self):
        with self.context() as (store,capture,probe,admission,process):
            with patch.object(release,'_move',side_effect=OSError('injected rename refusal')):
                with self.assertRaisesRegex(release.Error,'rename refusal'):self.run_release(capture,probe,admission)
            self.assertEqual(len(list((self.case.store_root/'release-intents').iterdir())),1)
            self.assertFalse(list((self.case.store_root/'release-receipts').iterdir()))
            self.assertEqual({p.name:p.read_bytes() for p in self.case.root.iterdir()},self.source_bytes)
        with self.assertRaisesRegex(ValueError,'incomplete release'):
            with self.reopen():pass

    def test_failed_unlink_keeps_exact_held_original_without_credit(self):
        with self.context() as (store,capture,probe,admission,process):
            before=store._workspace_bytes
            real_unlink=os.unlink
            def blocked(name,*args,**kwargs):
                if kwargs.get('dir_fd')==store._fds['release-hold']:raise OSError('injected held unlink refusal')
                return real_unlink(name,*args,**kwargs)
            with patch.object(release.os,'unlink',side_effect=blocked):
                with self.assertRaisesRegex(release.Error,'unlink refusal'):self.run_release(capture,probe,admission)
            held=list((self.case.store_root/'release-hold').iterdir());self.assertEqual(len(held),1)
            self.assertEqual(held[0].read_bytes(),self.source_bytes['s18-e0-checkpoint.json'])
            self.assertEqual(store._workspace_bytes,before);self.assertEqual(len(list(self.case.root.iterdir())),6)
        with self.assertRaisesRegex(ValueError,'incomplete release'):
            with self.reopen():pass

    def test_receipt_write_failure_never_credits_or_completes(self):
        with self.context() as (store,capture,probe,admission,process):
            before=store._workspace_bytes;write=store._create
            def failed(directory,name,raw):
                if directory==store._fds['release-receipts']:raise OSError('injected completion write failure')
                return write(directory,name,raw)
            with patch.object(store,'_create',side_effect=failed):
                with self.assertRaisesRegex(release.Error,'completion write failure'):self.run_release(capture,probe,admission)
            self.assertEqual(store._workspace_bytes,before);self.assertEqual(list(self.case.root.iterdir()),[])
            self.assertEqual(len(list((self.case.store_root/'release-intents').iterdir())),1)
        with self.assertRaisesRegex(ValueError,'incomplete release'):
            with self.reopen():pass

    def test_move_never_overwrites_an_existing_hold(self):
        with self.context() as (store,capture,probe,admission,process):
            source=self.case.root/'s18-e0-checkpoint.json';held=self.case.store_root/'release-hold'/'existing'
            held.write_bytes(b'protected software evidence')
            a=os.open(self.case.root,os.O_RDONLY|os.O_DIRECTORY);b=os.open(held.parent,os.O_RDONLY|os.O_DIRECTORY)
            try:
                with self.assertRaises(FileExistsError):release._move(a,source.name,b,held.name)
            finally:os.close(a);os.close(b)
            self.assertEqual(held.read_bytes(),b'protected software evidence')
            self.assertEqual(source.read_bytes(),self.source_bytes[source.name])

    def test_completed_release_cannot_be_repeated_or_restore_live_authority(self):
        with self.context() as (store,capture,probe,admission,process):
            released=self.run_release(capture,probe,admission);facts=released.snapshot()
            with self.assertRaisesRegex(release.Error,'repeated|order'):
                self.run_release(capture,probe,admission)
            self.assertTrue(store.failed);self.assertEqual(list(self.case.root.iterdir()),[])
            self.assertFalse(facts['checkpoint_ack_authority'])
            with self.assertRaises(ValueError):released.snapshot()

    def test_completion_receipt_cannot_credit_reappeared_original_paths(self):
        with self.context() as (store,capture,probe,admission,process):
            self.run_release(capture,probe,admission)
        path=self.case.root/'s18-e0-checkpoint.json';path.write_bytes(self.source_bytes[path.name])
        with self.assertRaisesRegex(ValueError,'still exists'):
            with self.reopen():pass

    def test_credit_replay_orders_by_capture_and_recharges_new_originals(self):
        with patch.object(original_store.secrets,'token_hex',return_value='f'*32),self.context() as (store,capture,probe,admission,process):
            old=capture._retained.snapshot()['manifest']
            self.run_release(capture,probe,admission)
            new_originals=[]
            for row in old['objects']:
                ident=dict(row['identity']);path=Path(row['original']['path'])
                if path.name in self.source_bytes:
                    path=self.case.root/path.name.replace('s18-e0-','s18-e1-')
                    path.write_bytes(self.source_bytes[Path(row['original']['path']).name])
                    ident['artifact_id']=ident['artifact_id'].replace('s18-e0-','s18-e1-')
                new_originals.append(dict(path=str(path),identity=ident))
            new_joined=[dict(r,producer_artifact_id=r['producer_artifact_id'].replace('s18-e0-','s18-e1-'),
                consumer_artifact_id=r['consumer_artifact_id'].replace('s18-e0-','s18-e1-')) for r in old['joined']]
            # Byte/accounting fixture only: never a second EncodedCapture or a
            # scientific declaration. Force lexical order opposite capture order.
            self.assertNotEqual(old['transaction_id'],'0'*32)
            with patch.object(original_store.secrets,'token_hex',return_value='0'*32):
                transaction=store.publish(binding=dict(old['binding'],execution_ordinal=1),
                    originals=new_originals,joined=new_joined)
            store.verify(transaction)
            expected=store.accounting();self.assertEqual(expected['unreleased_original_files'],8)
        with self.reopen() as recovered:
            self.assertEqual(recovered.accounting(),expected)
            self.assertEqual(recovered._unreleased,{'0'*32})

    def test_unreleased_capture_blocks_later_publication(self):
        with self.context() as (store,capture,probe,admission,process):
            with patch.object(store.codec,'write',side_effect=AssertionError('no encoding')):
                with self.assertRaisesRegex(ValueError,'previous capture release'):
                    store.publish(binding={},originals=[],joined=[])
            self.assertTrue(store.failed)
            self.assertEqual({p.name:p.read_bytes() for p in self.case.root.iterdir()},self.source_bytes)

    def test_deadline_expiring_during_hold_reservation_prevents_rename(self):
        with self.context() as (store,capture,probe,admission,process):
            calls=0;expired=False;statvfs=os.fstatvfs;clock=time.monotonic_ns
            def reservation(fd):
                nonlocal calls,expired
                result=statvfs(fd);calls+=1
                # First reservation publishes intent; the second admits hold.
                if calls==2:expired=True
                return result
            def current():return admission._deadline+1 if expired else clock()
            with patch.object(release.os,'fstatvfs',side_effect=reservation),patch.object(release.time,'monotonic_ns',side_effect=current),patch.object(release,'_move') as move:
                with self.assertRaises(ValueError):self.run_release(capture,probe,admission)
            self.assertTrue(expired);move.assert_not_called()
            self.assertEqual({p.name:p.read_bytes() for p in self.case.root.iterdir()},self.source_bytes)
            self.assertEqual(len(list((self.case.store_root/'release-intents').iterdir())),1)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();ReleaseTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
