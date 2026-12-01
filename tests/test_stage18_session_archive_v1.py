"""Live original-derived analysis on existing tiny SOFTWARE capture fixtures."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage18_custody_handoff_v1 as previous
import stage18_session_archive_v1 as live


class LiveAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous.HandoffTests.setUpClass()
        cls.addClassCleanup(previous.HandoffTests.tearDownClass)

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-live-',dir=ROOT/'build')
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.scratch=self.base/'scratch';self.scratch.mkdir()
        self.load_capture()

    def load_capture(self,full=False):
        fixtures=previous.HandoffTests
        self.fixture=fixtures.full_case if full else fixtures.case
        payloads=fixtures.full_payloads if full else fixtures.payloads
        template=fixtures.full_template if full else fixtures.template
        self.root=self.base/('full' if full else 'original');self.root.mkdir()
        for name,ref in template['originals'].items():
            (self.root/name).write_bytes(payloads[ref['identity']['artifact_id']])
        self.checkpoint_ref=copy.deepcopy(self.fixture.checkpoint_ref)
        self.checkpoint=json.loads((self.root/self.checkpoint_ref['file_name']).read_bytes())

    def candidate(self):
        file=tempfile.NamedTemporaryFile('w+b',dir=self.base,delete=False)
        self.addCleanup(file.close);return file

    def args(self,pair,**changes):
        case=self.fixture.case
        args=dict(declaration=case.declaration,population=case.population,owner=case.owner,pair=pair,
            execution_ordinal=0,replay=case.replay,checkpoint_artifact=self.checkpoint_ref,
            phase_bounds=copy.deepcopy(self.fixture.f.bounds),capacity_policy='TIGHT_EXACT_COUNTS_V1',
            reader_limits=live.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=self.scratch,
            maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,
            maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=4096,
            maximum_schedule_payload_bytes=1024**2,candidates=[self.candidate(),self.candidate()],deadline_ns=pair.deadline_ns)
        args.update(changes);return args

    def run_case(self,**changes):
        with self.fixture.pair() as pair:return live.analyze_capture(self.root,**self.args(pair,**changes))

    def save_checkpoint(self):
        raw=json.dumps(self.checkpoint,separators=(',',':')).encode()
        (self.root/self.checkpoint_ref['file_name']).write_bytes(raw)
        self.checkpoint_ref.update(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

    def change_control(self,change):
        ref=next(r for r in self.checkpoint['verified_capture_artifacts'] if r['role']=='STAGE18_CAPTURE_CONTROL')
        control=json.loads((self.root/ref['file_name']).read_bytes());change(control)
        raw=json.dumps(control,separators=(',',':')).encode();(self.root/ref['file_name']).write_bytes(raw)
        ref.update(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());self.save_checkpoint()

    def test_original_unresolved_without_final_cleanup_or_custody(self):
        with patch.object(live.checkpoint,'validated_capture',side_effect=AssertionError('final validation forbidden')), \
             patch.object(previous.handoff,'complete_custody',side_effect=AssertionError('final custody forbidden')):
            result=self.run_case()
        self.assertEqual((result.outcome.measurement_offered,result.outcome.measurement_accepted,result.outcome.measurement_full),(42,42,0))
        self.assertTrue(result.outcome.native_complete);self.assertEqual(result.primary_gate,'UNRESOLVED')
        self.assertFalse(hasattr(result.outcome,'primary_gate'))
        self.assertEqual(result.binding['checkpoint_sha256'],self.checkpoint_ref['sha256'])
        self.assertEqual(len(result.originals),7)
        self.assertEqual(len({(r['device'],r['inode']) for r in result.originals}),7)
        for flag in live.FALSE_FLAGS:self.assertIs(result.claims[flag],False)
        self.assertEqual(len(list(self.root.iterdir())),7);self.assertEqual(list(self.scratch.iterdir()),[])

    def test_full_keeps_true_primary_unresolved_separate_from_combined_fail(self):
        self.load_capture(full=True);result=self.run_case()
        self.assertEqual((result.outcome.measurement_offered,result.outcome.measurement_accepted,result.outcome.measurement_full),(42,41,1))
        self.assertEqual(result.primary_gate,'UNRESOLVED')
        self.assertEqual(result.arena_report['measurement_estimability_gate'],'FAIL')
        self.assertEqual(len(list(self.root.iterdir())),7)

    def test_incomplete_or_uncertain_checkpoint_cannot_supply_a_gate(self):
        original=copy.deepcopy(self.checkpoint)
        for field,value in (('native_complete',False),('unconfirmed_capture_write_may_exist',True),('callback_invocations',2)):
            self.checkpoint=copy.deepcopy(original);self.checkpoint[field]=value;self.save_checkpoint()
            with self.subTest(field=field),self.assertRaises(live.Error) as caught:self.run_case()
            self.assertTrue(caught.exception.audit['partial_originals_and_candidates_must_be_retained'])
            self.assertIsNone(caught.exception.audit['primary_gate'])
            self.assertEqual(len(list(self.root.iterdir())),7)

    def test_native_final_counts_must_match_original_control_and_raw(self):
        self.checkpoint['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][1]['producer']['accepted']-=1
        self.save_checkpoint()
        with self.assertRaises(live.Error):self.run_case()

    def test_original_receipt_mismatch_rejects_before_candidate_writes(self):
        self.checkpoint['verified_capture_artifacts'][0]['sha256']='0'*64;self.save_checkpoint()
        with self.fixture.pair() as pair:
            args=self.args(pair)
            with self.assertRaises(live.Error):live.analyze_capture(self.root,**args)
            self.assertEqual([os.fstat(f.fileno()).st_size for f in args['candidates']],[0,0])

    def test_checkpoint_hash_and_explicit_quotas_reject_without_gate(self):
        for change in (dict(checkpoint_artifact=dict(self.checkpoint_ref,sha256='0'*64)),
                       dict(maximum_checkpoint_bytes=1),
                       dict(maximum_checkpoint_bytes=self.checkpoint_ref['size_bytes'],maximum_original_bytes=self.checkpoint_ref['size_bytes']),
                       dict(maximum_metadata_nodes=1),dict(maximum_record_count=8),dict(deadline_ns=1)):
            with self.subTest(change=change),self.assertRaises(live.Error):self.run_case(**change)

    def test_foreign_control_binding_rejects_before_candidate_writes(self):
        self.change_control(lambda c:c.update(execution_ordinal=1))
        with self.fixture.pair() as pair:
            args=self.args(pair)
            with self.assertRaises(live.Error):live.analyze_capture(self.root,**args)
            self.assertEqual([os.fstat(f.fileno()).st_size for f in args['candidates']],[0,0])

    def test_selected_original_arena_mutation_cannot_pass_replay(self):
        self.change_control(lambda c:c['arena'].update(prepared_content_sha256='0'*64))
        with self.assertRaises(live.Error):self.run_case()

    def test_source_owner_pair_must_be_exact_and_live(self):
        with self.assertRaises(live.Error):self.run_case(owner=object())
        with self.fixture.pair() as pair:args=self.args(pair)
        with self.assertRaises(live.Error):live.analyze_capture(self.root,**args)

    def test_candidate_cannot_alias_checkpoint(self):
        with (self.root/self.checkpoint_ref['file_name']).open('r+b') as out:
            data=out.read();out.seek(0)
            with self.assertRaises(live.Error):self.run_case(candidates=[out,self.candidate()])
            self.assertEqual(out.read(),data)

    def test_late_original_mutation_withholds_result_and_retains_candidates(self):
        analyze=live.arena.validate_capture
        def mutate(*args,**kwargs):
            result=analyze(*args,**kwargs)
            path=self.root/self.checkpoint_ref['file_name'];path.write_bytes(path.read_bytes()+b' ')
            return result
        with self.fixture.pair() as pair:
            args=self.args(pair)
            with patch.object(live.arena,'validate_capture',side_effect=mutate),self.assertRaises(live.Error):
                live.analyze_capture(self.root,**args)
            self.assertTrue(all(os.fstat(f.fileno()).st_size>0 for f in args['candidates']))
        self.assertEqual(len(list(self.root.iterdir())),7)

    def test_late_candidate_mutation_withholds_result(self):
        analyze=live.arena.validate_capture
        def mutate(*args,**kwargs):
            result=analyze(*args,**kwargs);out=kwargs['candidates'][0]
            out.seek(0);out.write(b'X');out.flush();return result
        with patch.object(live.arena,'validate_capture',side_effect=mutate),self.assertRaises(live.Error):self.run_case()

    def test_input_identity_and_bounds_are_snapshotted_before_analysis(self):
        analyze=live.arena.validate_capture
        with self.fixture.pair() as pair:
            args=self.args(pair);bounds=copy.deepcopy(args['phase_bounds']);ref=copy.deepcopy(self.checkpoint_ref)
            def mutate(*a,**kw):
                self.checkpoint_ref['sha256']='0'*64;args['phase_bounds'][1]['consumer_poll_limit']=1
                return analyze(*a,**kw)
            with patch.object(live.arena,'validate_capture',side_effect=mutate):result=live.analyze_capture(self.root,**args)
        self.assertEqual(result.binding['checkpoint_sha256'],ref['sha256'])
        self.assertEqual(result.binding['phase_bounds_sha256'],live.checkpoint.family.sha(bounds))

    def test_guard_covers_parent_retention_until_successful_context_exit(self):
        with self.fixture.pair() as pair:
            args=self.args(pair)
            with self.assertRaises(live.Error):
                with live.validated_capture(self.root,**args) as result:
                    self.assertEqual(result.primary_gate,'UNRESOLVED')
                    path=self.root/self.checkpoint_ref['file_name']
                    path.write_bytes(path.read_bytes()+b' ')
            self.assertTrue(all(os.fstat(f.fileno()).st_size>0 for f in args['candidates']))
        self.assertEqual(len(list(self.root.iterdir())),7)

    def test_mutable_metadata_cannot_change_a_guarded_handoff(self):
        with self.fixture.pair() as pair:
            with self.assertRaises(live.Error):
                with live.validated_capture(self.root,**self.args(pair)) as result:
                    result.binding['checkpoint_sha256']='0'*64


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    args,remaining=parser.parse_known_args()
    for name,value in vars(args).items():setattr(previous.previous.cold.NativeJoinColdTests,name,value)
    unittest.main(argv=[sys.argv[0],*remaining])
