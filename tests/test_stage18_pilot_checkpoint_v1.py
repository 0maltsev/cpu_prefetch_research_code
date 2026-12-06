"""Original checkpoint + full D424/D425 + durable byte custody, SOFTWARE only."""
import argparse
import copy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_checkpoint_v1 as checkpoint
import test_stage18_pilot_capture_v1 as previous
import test_stage18_cold_store_v4 as cold


def sha(raw):return hashlib.sha256(raw).hexdigest()


class CheckpointTests(unittest.TestCase):
    proofs={}
    @classmethod
    def setUpClass(cls):
        previous.CaptureTests.setUpClass();cold.NativeJoinColdTests.setUpClass()
        cls.codec=cold.NativeJoinColdTests.codec

    @classmethod
    def tearDownClass(cls):previous.CaptureTests.tearDownClass()

    def setUp(self):
        self.case=previous.CaptureTests('test_original_control_derives_both_raw_phases_and_node_replay')
        self.case.setUp();self.addCleanup(self.case.doCleanups)
        self.f=self.case.f;self.root=self.case.root;self.base=self.case.base
        self.install()

    def install(self):
        for i,p in enumerate(self.f.control['phases']):
            for worker in ('producer','consumer'):
                ref=p[worker];old=self.root/ref['file_name'];name='s18-e0-'+('warmup','measurement')[i]+'-'+worker+'.bin'
                old.rename(self.root/name);ref['file_name']=name
        node=self.f.control['node_order'];(self.root/node['file_name']).rename(self.root/'s18-e0-node-order.bin');node['file_name']='s18-e0-node-order.bin'
        control=self.case.write();(self.root/'control.json').rename(self.root/'s18-e0-control.json');control['file_name']='s18-e0-control.json'
        refs=[dict(p[w],media_type='application/octet-stream') for p in self.f.control['phases'] for w in ('producer','consumer')]
        refs.extend([dict(node,media_type='application/octet-stream'),dict(control,media_type='application/json')])
        raw=json.dumps(self.f.control,separators=(',',':')).encode();(self.root/control['file_name']).write_bytes(raw);refs[-1].update(size_bytes=len(raw),sha256=sha(raw))
        self.control=refs[-1]
        self.checkpoint=dict(schema_version=checkpoint.CHECKPOINT,method_id=checkpoint.capture.controls.METHOD,
            declaration_sha256=self.case.owner._declaration_sha,execution_ordinal=0,prospective_capture=copy.deepcopy(self.case.declaration['captures'][0]),
            native_result_after_private_cleanup=copy.deepcopy(self.f.final),native_returned=True,native_exception=False,native_complete=True,
            callback_invocations=1,callback_succeeded=True,publication_write_attempts=6,unconfirmed_capture_write_may_exist=False,
            verified_capture_artifacts=refs,observation_scope='AFTER_NATIVE_RETURN_OR_EXCEPTION_NO_FAMILY_CLEANUP_CLAIM',
            primary_effective_gate=None,inferential_validity_established=False,archive_custody_verified=False,execution_authority=False,phase18_authority=False)
        self.checkpoint_ref=self.write_checkpoint()

    def write_checkpoint(self):
        raw=json.dumps(self.checkpoint,separators=(',',':')).encode();name='s18-e0-checkpoint.json';(self.root/name).write_bytes(raw)
        return dict(file_name=name,role='STAGE18_CAPTURE_CHECKPOINT',schema_identity=checkpoint.CHECKPOINT,media_type='application/json',size_bytes=len(raw),sha256=sha(raw))

    def args(self,pair,**changes):
        f=self.f
        args=dict(declaration=self.case.declaration,population=self.case.population,owner=self.case.owner,pair=pair,execution_ordinal=0,replay=self.case.replay,
            checkpoint_artifact=self.checkpoint_ref,requested_geometry=f.geometry,resources=f.resources,monitoring=f.monitoring,hardware_control=f.hardware,
            expected_layout=f.expected_layout,phase_bounds=f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',family_context_cleanup=f.cleanup,expected_hardware_cpus=f.cpus,
            reader_limits=checkpoint.capture.controls.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=self.case.scratch,
            maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=4096,maximum_schedule_payload_bytes=1024**2,
            maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,candidates=[self.case.candidate(),self.case.candidate()],deadline_ns=pair.deadline_ns,
            observation_binding=dict(family_id='SOFTWARE-D429',boot_id='SOFTWARE-NO-STAND-BOOT'))
        args.update(changes);return args

    def pair(self):return self.case.owner.pair_for_capture(0,deadline_ns=previous.arena.previous.previous.raw.deadline())

    def store(self,pair,**changes):
        root=self.base/'cold';limits=checkpoint.custody.Limits(32*1024**2,0,8*1024**2,256,pair.deadline_ns)
        scope=checkpoint.custody.Store.initialize(root,store_id='SOFTWARE-D429',codec=self.codec,limits=limits)
        result=dict(store_root=root,scope_sha256=scope,codec=self.codec,store_limits=limits);result.update(changes);return result

    def test_original_checkpoint_derives_final_and_all_seven_bindings(self):
        with self.pair() as pair:r=checkpoint.validate_capture(self.root,**self.args(pair))
        self.assertTrue(r['checkpoint_final_result_used']);self.assertEqual(r['original_count'],7)
        self.assertEqual(r['capture_report']['controls_report']['recorded_residency_queries_checked'],54)
        self.assertEqual(r['capture_report']['measurement_estimability_gate'],'UNRESOLVED')
        self.assertTrue(r['family_capture_frame']['original_control_derived'])
        self.assertEqual(r['family_capture_frame']['boot_id'],'SOFTWARE-NO-STAND-BOOT')
        for k in checkpoint.FALSE_FLAGS:self.assertIs(r[k],False)
        self.assertFalse(list(self.case.scratch.iterdir()))
        self.proofs['validated_capture']=r
        for field,value in [(k,True) for k in ('execution_authority','physical_cleanup_verified','checkpoint_deadline_verified','complete_runtime_qualified','storage_release_authorized')]+[('original_count',6)]:
            mutant=copy.deepcopy(r);mutant[field]=value
            self.assertIsNotNone(next(checkpoint._validator('validation').iter_errors(mutant),None))

    def test_durable_seven_originals_report_and_both_joins_reopen_all_backends(self):
        with self.pair() as pair:
            r=checkpoint.archive_capture(self.root,**self.store(pair),**self.args(pair))
        self.assertEqual((r['original_archives'],r['validation_archives'],r['joined_recipes']),(7,1,2))
        self.assertEqual(len(r['reopened_readbacks']),30);self.assertEqual(len(r['originals']),7)
        self.assertFalse(r['source_bank_republished']);self.assertEqual(r['measurement_estimability_gate'],'UNRESOLVED')
        self.assertEqual(len(list((self.base/'cold/commits').iterdir())),10)
        self.assertEqual(len(list(self.root.glob('s18-e0-*'))),7)
        self.assertFalse(r['custody_result_durably_published'])
        self.proofs['archived_capture']=r
        for field,value in [(k,True) for k in ('execution_authority','physical_cleanup_verified','checkpoint_deadline_verified','complete_runtime_qualified','storage_release_authorized')]+[('original_archives',6)]:
            mutant=copy.deepcopy(r);mutant[field]=value
            self.assertIsNotNone(next(checkpoint._validator('custody').iter_errors(mutant),None))

    def test_measurement_full_is_archived_with_its_failed_gate_without_retry(self):
        self.root=self.base/'full';self.root.mkdir();self.case.root=self.root
        self.f=previous.fixture(self.root,self.case.declaration,self.case.records,self.case.replay,full=True)
        self.case.f=self.f;self.install()
        with self.pair() as pair:r=checkpoint.archive_capture(self.root,**self.store(pair),**self.args(pair))
        self.assertEqual(r['measurement_estimability_gate'],'FAIL')
        self.assertEqual(len(r['originals']),7);self.assertEqual(len(r['reopened_readbacks']),30)
        self.proofs['full_capture']=r

    def test_final_override_and_wrong_identity_reject_before_candidate_writes(self):
        for change in ('final','identity','receipt','authority','callback'):
            with self.subTest(change=change),self.pair() as pair:
                saved=copy.deepcopy(self.checkpoint)
                if change=='identity':self.checkpoint['prospective_capture']['run_id']='foreign'
                if change=='receipt':self.checkpoint['verified_capture_artifacts'][0]['sha256']='0'*64
                if change=='authority':self.checkpoint['execution_authority']=True
                if change=='callback':self.checkpoint['callback_invocations']=2
                self.checkpoint_ref=self.write_checkpoint();args=self.args(pair)
                if change=='final':args['final']=self.f.final
                with self.assertRaises(checkpoint.Error):checkpoint.validate_capture(self.root,**args)
                self.assertEqual([os.fstat(c.fileno()).st_size for c in args['candidates']],[0,0])
                self.checkpoint=saved;self.checkpoint_ref=self.write_checkpoint()

    def test_checkpoint_hash_quota_symlink_and_hardlink_fail_cold(self):
        with self.pair() as pair:
            for change in ('hash','quota','symlink','hardlink'):
                ref=copy.deepcopy(self.checkpoint_ref);args=self.args(pair,checkpoint_artifact=ref)
                if change=='hash':ref['sha256']='0'*64
                if change=='quota':args['maximum_checkpoint_bytes']=1
                if change=='symlink':
                    link=self.root/'link.json';link.symlink_to(ref['file_name']);ref['file_name']='link.json'
                if change=='hardlink':os.link(self.root/ref['file_name'],self.root/'hard.json')
                try:
                    with self.subTest(change=change),self.assertRaises(checkpoint.Error):checkpoint.validate_capture(self.root,**args)
                    self.assertEqual([os.fstat(c.fileno()).st_size for c in args['candidates']],[0,0])
                finally:
                    for name in ('link.json','hard.json'):
                        if (self.root/name).is_symlink() or (self.root/name).exists():(self.root/name).unlink()

    def test_candidate_cannot_alias_the_seventh_original(self):
        with self.pair() as pair,(self.root/self.checkpoint_ref['file_name']).open('r+b') as out:
            args=self.args(pair);args['candidates'][0]=out;old=out.read();out.seek(0)
            with self.assertRaises(checkpoint.Error):checkpoint.validate_capture(self.root,**args)
            self.assertEqual(out.read(),old)

    def test_uncertain_or_failed_native_checkpoint_stays_retained_without_handoff(self):
        for change in ('native','uncertain','throw'):
            saved=copy.deepcopy(self.checkpoint)
            self.checkpoint['native_complete']=False
            if change=='uncertain':self.checkpoint['unconfirmed_capture_write_may_exist']=True
            if change=='throw':self.checkpoint.update(native_returned=False,native_exception=True,native_result_after_private_cleanup=None)
            self.checkpoint_ref=self.write_checkpoint()
            with self.subTest(change=change),self.pair() as pair,self.assertRaises(checkpoint.Error):checkpoint.validate_capture(self.root,**self.args(pair))
            self.assertTrue((self.root/self.checkpoint_ref['file_name']).exists())
            self.checkpoint=saved;self.checkpoint_ref=self.write_checkpoint()

    def test_guard_lifetime_and_original_mutation_are_checked(self):
        with self.pair() as pair:
            with checkpoint.validated_capture(self.root,**self.args(pair)) as checked:guard=checked.guard
            with self.assertRaises(checkpoint.Error):list(guard.blocks(0))
        with self.pair() as pair:
            with self.assertRaises(checkpoint.Error):
                with checkpoint.validated_capture(self.root,**self.args(pair)) as checked:
                    path=self.root/self.checkpoint_ref['file_name'];path.write_bytes(path.read_bytes()+b' ')

    def test_raw_mutation_after_first_commit_preserves_failed_prefix_and_no_handoff(self):
        with self.pair() as pair:
            raw=self.root/self.checkpoint['verified_capture_artifacts'][0]['file_name']
            def progress(stage):
                if stage.startswith('publish/') and not stage.endswith(self.checkpoint_ref['file_name']):raw.write_bytes(raw.read_bytes()+b'\0')
            with self.assertRaises(checkpoint.Error):checkpoint.archive_capture(self.root,**self.store(pair),**self.args(pair),progress=progress)
        self.assertEqual(len(list((self.base/'cold/commits').iterdir())),1)
        self.assertTrue(raw.exists())

    def test_archive_quota_keeps_all_originals(self):
        with self.pair() as pair:
            settings=self.store(pair);settings['store_limits']=replace(settings['store_limits'],max_object_bytes=1)
            with self.assertRaises(checkpoint.Error):checkpoint.archive_capture(self.root,**settings,**self.args(pair))
        self.assertEqual(len(list(self.root.glob('s18-e0-*'))),7)

    def test_independent_inverse_failure_has_no_fallback_or_next_commit(self):
        with self.pair() as pair:
            settings=self.store(pair)
            with patch.object(self.codec.independent,'decode',side_effect=RuntimeError('independent inverse failed')),self.assertRaises(checkpoint.Error):
                checkpoint.archive_capture(self.root,**settings,**self.args(pair))
        self.assertEqual(len(list(self.root.glob('s18-e0-*'))),7)
        self.assertEqual(len(list((self.base/'cold/commits').iterdir())),1)
        self.assertTrue(list((self.base/'cold/intents').iterdir()))

    def test_late_candidate_mutation_withholds_handoff_after_all_commits(self):
        with self.pair() as pair:
            args=self.args(pair)
            def progress(stage):
                if stage=='finalize':args['candidates'][0].seek(0);args['candidates'][0].write(b'X');args['candidates'][0].flush()
            with self.assertRaises(checkpoint.Error):checkpoint.archive_capture(self.root,**self.store(pair),**args,progress=progress)
        self.assertEqual(len(list((self.base/'cold/commits').iterdir())),10)
        self.assertEqual(len(list(self.root.glob('s18-e0-*'))),7)

    def test_duplicate_checkpoint_keys_and_expired_deadline_reject_without_writes(self):
        with self.pair() as pair:
            raw=(self.root/self.checkpoint_ref['file_name']).read_bytes()
            changed=raw[:-1]+b',"native_complete":true}'
            (self.root/self.checkpoint_ref['file_name']).write_bytes(changed)
            ref=dict(self.checkpoint_ref,size_bytes=len(changed),sha256=sha(changed));args=self.args(pair,checkpoint_artifact=ref)
            with self.assertRaises(checkpoint.Error):checkpoint.validate_capture(self.root,**args)
            self.assertEqual([os.fstat(c.fileno()).st_size for c in args['candidates']],[0,0])
            self.checkpoint_ref=self.write_checkpoint();args=self.args(pair,deadline_ns=1)
            with self.assertRaises(checkpoint.Error):checkpoint.validate_capture(self.root,**args)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--proof',type=Path)
    args,remaining=parser.parse_known_args()
    for name,value in vars(args).items():
        if name!='proof':setattr(cold.NativeJoinColdTests,name,value)
    program=unittest.main(argv=[sys.argv[0],*remaining],exit=False)
    if args.proof is not None and program.result.wasSuccessful():
        proof=dict(data_kind='CONSTRUCTED_NATIVE_OBSERVATIONS_REAL_SOFTWARE_RAW_AND_COLD_ARCHIVES',
            native_observations_constructed=True,expected_rates_substituted_for_software_only=True,
            accepted_rate_research_sources_generated=False,native_envelope_executed=False,
            new_native_sanitizer_claim=False,profile=CheckpointTests.codec.profile(),
            native_cases=program.result.testsRun,output_schema_mutants_rejected=12,
            research_measurements=0,stand_commands=0,execution_authority=False,phase18_authority=False,
            operational_window_started=False,proofs=CheckpointTests.proofs)
        args.proof.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
    raise SystemExit(0 if program.result.wasSuccessful() else 1)
