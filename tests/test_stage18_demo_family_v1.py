"""D475 scripted 360-frame demo lineage, not scientific captures."""
import copy
import json
from pathlib import Path
import sys
import time
import unittest
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_family_v1 as demo
import stage18_demo_input_v1 as inputs
import stage18_native_family_projection_v1 as projection
from test_stage18_demo_input_v1 import fixture as declared
from test_stage18_native_family_projection_v1 import ProjectionTests
from test_stage18_pilot_family_v1 import FamilyFixture

class DemoFamilyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        template=json.loads((ROOT/'docs/evidence/stage18/FINAL-CAPTURE-D451-20261201-01/software-validation.json').read_bytes())['family_capture_frame']
        template.update(family_id='SOFTWARE-D425',boot_id='SOFTWARE-NO-STAND-BOOT')
        controls=declared()
        for row in controls['source_limits']:row['maximum_offered_count']=64
        cls.declaration=inputs.build(**controls,deadline_ns=time.monotonic_ns()+120*10**9)
        cls.f=FamilyFixture(cls.declaration,template);cls.f.metadata['schema_version']=demo.NATIVE
        cls.base=json.loads((ROOT/'docs/evidence/stage18/NATIVE-D450-20261201-01/software-packet-3.json').read_bytes())
        cls.base['schema_version']='cpu-prefetch-stage18-demo-native-session-ledger/1';cls.base['contexts']=cls.base['contexts'][:12]
        cls.scope=copy.deepcopy(cls.base['binding']);cls.scope['declaration_sha256']=demo.full.sha(cls.declaration)
        cls.cleanups={i:copy.deepcopy(c) for i,c in cls.f.cleanups.items()}

    def fixture(self,count=360):
        result=ProjectionTests.fixture(self,count)
        result['session_result_before_final_publication']['stop']=1 if count==360 else 8
        return result

    def call(self,ledger=None,count=360,**changes):
        if ledger is None:ledger=self.fixture(count)
        custody=ledger['requested_encoded_custody']
        args=dict(declaration=self.declaration,ledger=ledger,expected_scope=self.scope,
            observation_binding={k:self.f.metadata[k] for k in ('family_id','boot_id')},hardware_control=self.f.hardware,
            store_scope_sha256=custody['store_scope_sha256'],execution_admission_sha256=custody['execution_admission_sha256'],
            retained_ordinals=tuple(range(count)),maximum_metadata_bytes=16*1024**2,maximum_metadata_nodes=500000,
            deadline_ns=time.monotonic_ns()+120*10**9)
        args.update(changes);return demo.project(**args)

    def validate(self,frames=None,metadata=None):
        return demo.validate_family(declaration=self.declaration,frames=self.f.frames() if frames is None else frames,
            native_result=self.f.metadata if metadata is None else metadata,hardware_control=self.f.hardware,
            maximum_frame_bytes=1024**2,maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=100000,
            maximum_total_frame_bytes=128*1024**2,deadline_ns=time.monotonic_ns()+120*10**9)

    def test_complete_projection_and_all_360_frames_remain_exploratory(self):
        result=self.call();self.assertEqual(result['native_result'],self.f.metadata)
        report=self.validate(metadata=result['native_result'])
        self.assertEqual((report['captures_checked'],report['contexts_checked'],report['whole_plots_checked'],report['paired_sources_checked']),(360,12,4,72))
        self.assertEqual(report['unresolved_estimability_count'],360)
        self.assertEqual(report['schema_version'],demo.SCHEMA)
        for k in demo.full.FALSE_FLAGS:self.assertIs(report[k],False)
        self.assertTrue(report['exploratory_only']);self.assertFalse(report['formal_d402_credit'])
        full_validator=demo.full._validator('family');self.assertFalse(full_validator.is_valid(report))

    def test_low_effective_failures_are_reported_without_stopping_or_promoting(self):
        def frames():
            for i,frame in enumerate(self.f.frames()):
                if i%2==0:frame['measurement_estimability_gate']='FAIL'
                yield frame
        report=self.validate(frames=frames())
        self.assertEqual(report['failed_estimability_count'],180)
        self.assertEqual(report['unresolved_estimability_count'],180)
        self.assertEqual(report['first_failed_estimability_ordinal'],0)
        self.assertIsNone(report['first_failed_gate_ordinal']);self.assertEqual(report['status'],'COMPLETE')

    def test_loss_cannot_be_a_complete_demo_or_allow_a_later_frame(self):
        def frames():
            for i,frame in enumerate(self.f.frames()):
                if i==0:
                    frame['phase_counts'][1]['accepted']-=1
                    frame['phase_counts'][1]['full']=1
                    frame['measurement_estimability_gate']='FAIL'
                yield frame
        with self.assertRaises(demo.Error) as caught:self.validate(frames=frames())
        audit=caught.exception.audit;self.assertEqual(audit['schema_version'],'cpu-prefetch-stage18-demo-family-failure/1')
        self.assertTrue(demo.full._validator('demo-family').is_valid(audit))

    def test_loss_prefix_is_retained_and_reported_as_stopped(self):
        frame=next(self.f.frames());frame['phase_counts'][1]['accepted']-=1
        frame['phase_counts'][1]['full']=1;frame['measurement_estimability_gate']='FAIL'
        meta=self.call(count=1)['native_result']
        report=self.validate(frames=iter([frame]),metadata=meta)
        self.assertEqual(report['captures_checked'],1)
        self.assertEqual(report['status'],'STOPPED')
        self.assertEqual(report['first_failed_gate_ordinal'],0)
        self.assertEqual(report['phase_count_totals'][1]['full'],1)

    def test_every_setting_is_required_without_topup_or_duplicate(self):
        for kind in ('short','extra','duplicate'):
            def frames():
                saved=None
                for i,frame in enumerate(self.f.frames()):
                    if saved is None:saved=copy.deepcopy(frame)
                    if kind=='short' and i==359:return
                    yield saved if kind=='duplicate' and i==359 else frame
                if kind=='extra':yield saved
            with self.subTest(kind=kind),self.assertRaises(demo.Error):self.validate(frames=frames())

    def test_full_public_validator_and_projector_reject_demo(self):
        with self.assertRaises(demo.full.Error):demo.full.validate_family(declaration=self.declaration,frames=(),
            native_result=self.f.metadata,hardware_control=self.f.hardware,maximum_frame_bytes=1024**2,
            maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=100000,maximum_total_frame_bytes=128*1024**2,
            deadline_ns=time.monotonic_ns()+120*10**9)
        ledger=self.fixture();c=ledger['requested_encoded_custody']
        with self.assertRaises(projection.Error):projection.project(declaration=self.declaration,ledger=ledger,expected_scope=self.scope,
            observation_binding={k:self.f.metadata[k] for k in ('family_id','boot_id')},hardware_control=self.f.hardware,
            store_scope_sha256=c['store_scope_sha256'],execution_admission_sha256=c['execution_admission_sha256'],
            retained_ordinals=tuple(range(360)),maximum_metadata_bytes=16*1024**2,maximum_metadata_nodes=500000,
            deadline_ns=time.monotonic_ns()+120*10**9)

    def test_prefix_preserves_all_prepared_cleanup_without_inventing_frames(self):
        result=self.call(count=1)
        self.assertEqual(len(result['context_cleanups']),12)
        self.assertEqual(len(result['native_result']['contexts']),1)
        self.assertEqual(len(result['contexts_without_retained_frames']),11)
        self.assertEqual(result['native_result']['status'],'STOPPED')

    def test_cleanup_failure_without_retained_frame_still_fails(self):
        d=self.fixture(count=1);d['contexts'][11]['mappings']['queues']['unmap']['return_value']=-1
        with self.assertRaises(projection.Error):self.call(d,count=1)

    def test_complete_native_operational_census_must_agree(self):
        for key in ('attempted','completed','retained','plots_attempted','restoration_attempts'):
            d=self.fixture();d['session_result_before_final_publication'][key]-=1
            with self.subTest(key=key),self.assertRaises(projection.Error):self.call(d)

    test_missing_failed_and_null_cleanup_clocks_rejected=ProjectionTests.test_missing_failed_and_null_cleanup_clocks_rejected
    test_short_recovery_wrong_baseline_and_wrong_restore_rejected=ProjectionTests.test_short_recovery_wrong_baseline_and_wrong_restore_rejected
    test_changed_scope_or_admission_rejected=ProjectionTests.test_changed_scope_or_admission_rejected
    test_omitting_acknowledged_prefix_or_missing_native_record_rejected=ProjectionTests.test_omitting_acknowledged_prefix_or_missing_native_record_rejected
    test_uncertain_publication_and_clock_failure_not_promoted=ProjectionTests.test_uncertain_publication_and_clock_failure_not_promoted

if __name__=='__main__':unittest.main(defaultTest='DemoFamilyTests')
