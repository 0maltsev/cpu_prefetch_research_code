"""D444 real D436 guards and D443 codecs; SOFTWARE observations only."""
import argparse
import base64
from contextlib import contextmanager
import copy
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_encoded_retention_v1 as bridge
import stage18_reference_join_v1 as reference
import test_stage18_session_archive_v1 as fixtures


class EncodedRetentionTests(unittest.TestCase):
    options=None
    load_capture=fixtures.LiveAnalysisTests.load_capture
    candidate=fixtures.LiveAnalysisTests.candidate
    args=fixtures.LiveAnalysisTests.args

    @classmethod
    def setUpClass(cls):
        if cls.options is None:raise unittest.SkipTest('explicit codec library paths required')
        cold=fixtures.previous.previous.cold.NativeJoinColdTests
        for key in ('library','zigzag_library','reference_library','join_library','zstd'):
            setattr(cold,key,getattr(cls.options,key))
        fixtures.LiveAnalysisTests.setUpClass.__func__(cls)
        cls.codec=fixtures.previous.HandoffTests.codec
        raw=cls.options.reference_join_library.read_bytes()
        cls.reference=reference.ReferenceJoiner(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest())
        cls.addClassCleanup(cls.reference.close)

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-encoded-');self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.scratch=self.base/'scratch';self.scratch.mkdir(mode=0o700)
        self.load_capture()
        self.feedback=self.base/'feedback';self.feedback.mkdir(mode=0o700)
        self.store_root=self.base/'encoded'

    @contextmanager
    def owned(self,pair,*,deadline=None):
        start=time.monotonic_ns()-10**9
        owner=self.fixture.case.owner
        self.scope=dict(session_id='SOFTWARE_D444',declaration_sha256=owner._declaration_sha,
            exact_request_sha256='1'*64,program_scope_sha256='2'*64,source_bank_report_sha256=owner._report_sha,
            window_start_monotonic_ns=start,window_end_monotonic_ns=start+604800000000000)
        limits=bridge.pilot.Limits(128*1024**2,0,8*1024**2,64*1024**2,256,8*1024**2,1000000,
            pair.deadline_ns if deadline is None else deadline)
        sha=bridge.pilot.Store.initialize(self.store_root,store_id='SOFTWARE_D444',binding_scope=self.scope,
            codec=self.codec,reference_joiner=self.reference,limits=limits)
        with bridge.pilot.Store(self.store_root,scope_sha256=sha,codec=self.codec,
                reference_joiner=self.reference,limits=limits) as store:yield store

    def retain(self,pair,store,**changes):
        kwargs=dict(store=store,feedback_root=self.feedback,scope=self.scope,analysis_arguments=self.args(pair),
            maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=1000000,metadata_quota_bytes=32*1024**2,reserve_bytes=0)
        kwargs.update(changes)
        return bridge.retain_capture(self.root,**kwargs)

    def test_real_eight_objects_two_sweeps_and_retired_original_guards(self):
        guards=[];construct=bridge.live.checkpoint._Guard;read=self.codec.read;reads=[]
        def guarded(*a,**kw):
            value=construct(*a,**kw);guards.append(value);return value
        def observed(*a,**kw):
            self.assertTrue(any(g.active for g in guards))
            reads.append((a[2]['artifact_id'],kw['backend']))
            yield from read(*a,**kw)
        with self.fixture.pair() as pair,self.owned(pair) as store:
            before={p.name:p.read_bytes() for p in self.root.iterdir()}
            with patch.object(bridge.live.checkpoint,'_Guard',side_effect=guarded),patch.object(self.codec,'read',side_effect=observed):
                handle=self.retain(pair,store)
            snapshot=handle.snapshot();self.assertEqual(len(reads),16);self.assertEqual(len(set(reads)),16)
            self.assertEqual(len(list((self.store_root/'objects').iterdir())),8)
            self.assertTrue(guards);self.assertTrue(all(not g.active for g in guards))
            self.assertTrue(all(s.file.closed for g in guards for s in g.streams))
            self.assertTrue(snapshot['original_guards_retired']);self.assertTrue(snapshot['validated_capture_context_exit_succeeded'])
            self.assertEqual(snapshot['deadline_monotonic_ns'],pair.deadline_ns)
            self.assertEqual(snapshot['primary_gate'],'UNRESOLVED')
            self.assertEqual(snapshot['outcome'],dict(native_complete=True,measurement_offered=42,measurement_accepted=42,measurement_full=0))
            self.assertEqual(snapshot['binding']['checkpoint_sha256'],self.checkpoint_ref['sha256'])
            self.assertEqual(snapshot['checkpoint_binding'],{k:snapshot['binding'][k] for k in bridge.pilot.BINDING})
            self.assertEqual(snapshot['original_root'],str(self.root))
            info=self.root.stat();self.assertEqual(snapshot['original_root_identity'],[info.st_dev,info.st_ino])
            for key in bridge.pilot.SCOPE_FIELDS:self.assertEqual(snapshot['binding'][key],self.scope[key])
            self.assertEqual([r['file_name'] for r in snapshot['originals']],
                ['s18-e0-checkpoint.json',*[f's18-e0-{p}-{w}.bin' for p in ('warmup','measurement') for w in ('producer','consumer')],
                 's18-e0-node-order.bin','s18-e0-control.json'])
            document=bridge.archive.prior.parse_json((self.feedback/'s18-e0-encoded-analysis.json').read_bytes())
            schema=json.loads((ROOT/'config/schemas/stage18-encoded-retention-v1.schema.json').read_bytes())
            Draft202012Validator.check_schema(schema)
            for kind,value in (('analysis',document),('snapshot',snapshot)):
                validator=Draft202012Validator(dict(schema,**{'$ref':'#/$defs/'+kind}))
                validator.validate(value)
            if output:=os.environ.get('D444_SOFTWARE_EVIDENCE_DIRECTORY'):
                target=Path(output);target.mkdir(mode=0o700,parents=True,exist_ok=False)
                for kind,value in (('analysis',document),('snapshot',snapshot)):
                    (target/(kind+'.json')).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
            print('D444 actual analysis/snapshot schemas and retired original readers: PASS')
            self.assertEqual(document['outcome'],snapshot['outcome'])
            self.assertEqual(len(store._deps),2)
            for row in store._deps.values():self.assertEqual(row[1]['canonical_format'],'SCHEDULE-ABS-U64BE-v1')
            for flag in bridge.FALSE_FLAGS:self.assertIs(snapshot['claims'][flag],False)
            snapshot['binding']['checkpoint_sha256']='0'*64
            self.assertEqual(handle.snapshot()['binding']['checkpoint_sha256'],self.checkpoint_ref['sha256'])
            self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},before)
            with patch.object(bridge.time,'monotonic_ns',return_value=handle._clock.last-1),self.assertRaisesRegex(bridge.Error,'clock'):
                handle.snapshot()
            with self.assertRaisesRegex(bridge.Error,'stopped'):handle.snapshot()
        with self.assertRaises((bridge.Error,bridge.pilot.Error)):handle.snapshot()

    def test_full_keeps_independent_primary_gate_and_true_loss_counts(self):
        self.load_capture(full=True)
        with self.fixture.pair() as pair,self.owned(pair) as store:
            snapshot=self.retain(pair,store).snapshot()
            self.assertEqual(snapshot['outcome']['measurement_full'],1)
            self.assertEqual(snapshot['outcome']['measurement_accepted'],41)
            self.assertEqual(snapshot['primary_gate'],'UNRESOLVED')

    def test_guard_exit_failure_never_mints_handle_even_after_durable_verification(self):
        actual=bridge.live.validated_capture
        @contextmanager
        def fail(*a,**kw):
            with actual(*a,**kw) as result:
                yield result
                raise bridge.live.Error('injected final original guard failure')
        with self.fixture.pair() as pair,self.owned(pair) as store:
            with patch.object(bridge.live,'validated_capture',fail),patch.object(bridge,'EncodedCapture',side_effect=AssertionError('premature mint')):
                with self.assertRaisesRegex(bridge.Error,'final original guard'):self.retain(pair,store)
            self.assertTrue(store.failed)
            self.assertEqual(len(list((self.store_root/'receipts').iterdir())),1)
            self.assertTrue((self.feedback/'s18-e0-encoded-analysis.json').exists())
            with self.assertRaises(bridge.Error):self.retain(pair,store)

    def test_actual_late_original_mutation_is_caught_by_final_d436_guards(self):
        actual=bridge.pilot.Store.verify
        def mutate(store,transaction):
            retained=actual(store,transaction)
            path=self.root/self.checkpoint_ref['file_name'];path.write_bytes(path.read_bytes()+b' ')
            return retained
        with self.fixture.pair() as pair,self.owned(pair) as store:
            with patch.object(bridge.pilot.Store,'verify',mutate),self.assertRaises(bridge.Error):self.retain(pair,store)
            self.assertTrue(store.failed)
            self.assertEqual(len(list((self.store_root/'receipts').iterdir())),1)

    def test_feedback_epoch_mutation_invalidates_live_handle(self):
        with self.fixture.pair() as pair,self.owned(pair) as store:
            handle=self.retain(pair,store)
            path=self.feedback/'s18-e0-encoded-analysis.json';os.chmod(path,0o600)
            data=path.read_bytes();path.write_bytes(data);os.chmod(path,0o400)
            with self.assertRaisesRegex(bridge.Error,'epoch'):handle.snapshot()
            with self.assertRaisesRegex(bridge.Error,'stopped'):handle.snapshot()

    def test_archive_corruption_invalidates_live_handle(self):
        with self.fixture.pair() as pair,self.owned(pair) as store:
            handle=self.retain(pair,store)
            row=handle._retained.snapshot()['manifest']['objects'][0]
            path=self.store_root/'objects'/row['file_name'];os.chmod(path,0o600)
            path.write_bytes(path.read_bytes()+b'X')
            with self.assertRaises(bridge.pilot.Error):handle.snapshot()

    def test_owner_thread_pid_and_forged_handle_rejection(self):
        with self.assertRaises(bridge.Error):bridge.EncodedCapture(object(),None,None,None,None,None,None,None,None,None)
        with self.fixture.pair() as pair,self.owned(pair) as store:
            handle=self.retain(pair,store);errors=[]
            def foreign():
                try:handle.snapshot()
                except bridge.Error:errors.append(True)
            thread=threading.Thread(target=foreign);thread.start();thread.join();self.assertEqual(errors,[True])
            with patch.object(bridge.os,'getpid',return_value=handle._pid+1),self.assertRaises(bridge.Error):handle.snapshot()
            self.assertEqual(handle.snapshot()['primary_gate'],'UNRESOLVED')
            handle._document['binding']['checkpoint_sha256']='0'*64
            with self.assertRaisesRegex(bridge.Error,'metadata changed'):handle.snapshot()

    def test_long_store_deadline_rejects_before_analysis_or_metadata_publication(self):
        with self.fixture.pair() as pair,self.owned(pair,deadline=pair.deadline_ns+10**9) as store:
            with patch.object(bridge.live,'validated_capture',side_effect=AssertionError('late Store admitted')):
                with self.assertRaisesRegex(bridge.Error,'Store deadline'):self.retain(pair,store)
            self.assertEqual(list(self.feedback.iterdir()),[])

    def test_wrong_scope_namespace_and_explicit_budget_fail_without_archives(self):
        # Each independent invalid request has its own poisoned Store lifetime.
        for mode in ('scope','namespace','quota','nodes'):
            with self.subTest(mode=mode),self.fixture.pair() as pair:
                self.store_root=self.base/('encoded-'+mode)
                with self.owned(pair) as store:
                    changes={}
                    if mode=='scope':changes['scope']=dict(self.scope,exact_request_sha256='0'*64)
                    elif mode=='namespace':changes['feedback_root']=self.root
                    elif mode=='quota':changes['metadata_quota_bytes']=1
                    else:changes['maximum_metadata_nodes']=1
                    with self.assertRaises(bridge.Error):self.retain(pair,store,**changes)
                    self.assertTrue(store.failed);self.assertEqual(list((self.store_root/'objects').iterdir()),[])

    def test_partial_encoding_failure_retains_feedback_and_encoded_prefix_no_retry(self):
        actual=self.codec.write;calls=[]
        def fail(*a,**kw):
            if calls:a[0].write(b'failed prefix');raise RuntimeError('injected encoding failure')
            calls.append(True);return actual(*a,**kw)
        with self.fixture.pair() as pair,self.owned(pair) as store:
            with patch.object(self.codec,'write',side_effect=fail),self.assertRaisesRegex(bridge.Error,'encoding failure'):self.retain(pair,store)
            self.assertTrue(store.failed)
            self.assertEqual(len(list((self.store_root/'objects').iterdir())),2)
            self.assertTrue((self.feedback/'s18-e0-encoded-analysis.json').exists())
            self.assertEqual(list((self.store_root/'receipts').iterdir()),[])

    def test_feedback_lock_and_caught_reentry_cannot_publish(self):
        with self.fixture.pair() as pair,self.owned(pair) as store:
            fd=os.open(self.feedback,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
            try:
                fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
                with patch.object(bridge.live,'validated_capture',side_effect=AssertionError('locked feedback admitted')):
                    with self.assertRaises(bridge.Error):self.retain(pair,store)
            finally:os.close(fd)
            self.assertEqual(list(self.feedback.iterdir()),[])

    def test_caught_reentry_before_record_write_stops_outer_operation(self):
        publish=bridge._publish_analysis
        with self.fixture.pair() as pair,self.owned(pair) as store:
            def reenter(*a,**kw):
                with self.assertRaisesRegex(bridge.Error,'reentrant'):self.retain(pair,store)
                return publish(*a,**kw)
            with patch.object(bridge,'_publish_analysis',side_effect=reenter),self.assertRaises(bridge.Error):self.retain(pair,store)
            self.assertTrue(store.failed);self.assertEqual(list(self.feedback.iterdir()),[])
            self.assertEqual(list((self.store_root/'objects').iterdir()),[])

    def test_late_pair_binary_path_hash_size_drift_cannot_pin_foreign_dependency(self):
        publish=bridge._publish_analysis
        foreign=self.base/'foreign-source.bin';foreign.write_bytes(bytes(16))
        with self.fixture.pair() as pair,self.owned(pair) as store:
            original=copy.deepcopy(pair._rows[0]['binary'])
            def mutate(*a,**kw):
                result=publish(*a,**kw)
                pair._rows[0]['binary'].update(path=str(foreign),size_bytes=16,
                    sha256=hashlib.sha256(bytes(16)).hexdigest())
                return result
            try:
                with patch.object(bridge,'_publish_analysis',side_effect=mutate),self.assertRaisesRegex(bridge.Error,'pair rows changed'):
                    self.retain(pair,store)
                self.assertTrue(store.failed);self.assertEqual(store._deps,{})
                self.assertEqual(list((self.store_root/'objects').iterdir()),[])
                self.assertTrue((self.feedback/'s18-e0-encoded-analysis.json').exists())
            finally:pair._rows[0]['binary'].clear();pair._rows[0]['binary'].update(original)

    def test_publication_and_feedback_close_failure_preserve_primary_audit(self):
        publish=bridge._publish_analysis;close=os.close;feedback_fd=[]
        primary=bridge.Error('injected primary publication failure')
        primary.audit['primary_marker']='original audit preserved'
        def fail(*a,**kw):
            feedback_fd.append(a[1]);publish(*a,**kw);raise primary
        def cleanup(fd):
            close(fd)
            if feedback_fd and fd==feedback_fd[0]:raise OSError('injected secondary close failure')
        with self.fixture.pair() as pair,self.owned(pair) as store:
            with patch.object(bridge,'_publish_analysis',side_effect=fail),patch.object(bridge.os,'close',side_effect=cleanup):
                with self.assertRaisesRegex(bridge.Error,'primary publication failure') as caught:self.retain(pair,store)
            self.assertIs(caught.exception,primary)
            self.assertEqual(caught.exception.audit['primary_marker'],'original audit preserved')
            self.assertEqual(len(caught.exception.audit['cleanup_errors']),1)
            self.assertIn('secondary close failure',caught.exception.audit['cleanup_errors'][0])
            self.assertTrue(store.failed)
            self.assertTrue((self.feedback/'s18-e0-encoded-analysis.json').exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();EncodedRetentionTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
