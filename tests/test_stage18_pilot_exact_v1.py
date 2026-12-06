"""Exact native integration; disjoint tiny SOFTWARE generator expectations only."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_exact_v1 as exact
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_layout_v1 import fixture as requested
from test_stage18_pilot_sources_v1 import generate_bank


def deadline():return time.monotonic_ns()+120*10**9


def fixture():
    args=declared();args['declaration_id']='SOFTWARE-D415'
    for row in args['source_limits']:row['maximum_offered_count']=1024
    declaration=exact.inputs.build(**args,deadline_ns=deadline())
    expected=exact.owned.provenance._expected(declaration)
    for row in expected:row['nominal_offered_rate']=dict(numerator_events=1,denominator_ticks=5*10**11)
    return declaration,expected


class ExactTests(unittest.TestCase):
    native=None

    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-d415-software-');cls.directory=Path(cls.temp.name)
        cls.declaration,cls.expected=fixture();cls.records=generate_bank(cls.directory,cls.expected)
        cls.requests=requested(cls.declaration)
        raw=cls.native.read_bytes();cls.image=exact.owned.runtime.ImageBinding(cls.native,len(raw),hashlib.sha256(raw).hexdigest())
        now=time.monotonic_ns()
        cls.bank=exact.owned.verified_bank(declaration=cls.declaration,records=cls.records,maximum_source_bytes=1024**2,
            maximum_metadata_bytes=4*1024**2,maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,
            maximum_pair_loading_ns=180*10**9,descriptor_reserve=4,verification_deadline_ns=now+90*10**9,valid_until_ns=now+850*10**9)
        with patch.object(exact.owned.provenance,'_expected',return_value=cls.expected):cls.owner=cls.bank.__enter__()
        cls.kwargs=dict(declaration=cls.declaration,**cls.requests,capacity_policy='TIGHT_EXACT_COUNTS_V1')
        cls.request=exact.prepare(owner=cls.owner,**cls.kwargs,deadline_ns=deadline())
        cls.proof=exact.describe(owner=cls.owner,**cls.kwargs,image=cls.image,deadline_ns=deadline())

    @classmethod
    def tearDownClass(cls):cls.bank.__exit__(None,None,None);cls.temp.cleanup()

    def test_complete1440_exact_layouts_keep_all_sources_contexts_and_phases(self):
        report=self.proof['report']
        self.assertEqual(len(report['captures']),1440);self.assertEqual(len(report['contexts']),48)
        self.assertTrue(report['all_captures_native_compatible']);self.assertEqual(report['native_compatible_captures'],1440)
        self.assertFalse(report['native_capture_plan_prepared']);self.assertFalse(report['accepted_generation_verified'])
        self.assertTrue(self.proof['live_owner_d413_provenance_verified'])
        for row in report['captures']:
            self.assertEqual(row['offered_counts'],[self.records[i]['offered_count'] for i in row['source_ordinals']])
            self.assertEqual(row['producer_attempt_limits'],[max(1,n) for n in row['offered_counts']])
        self.assertEqual(self.owner.proof()['source_count'],288)
        for name,value in (('stage18-exact-pilot-family-input-v1',self.request),('stage18-exact-pilot-family-v1',report)):
            validator=Draft202012Validator(json.loads((ROOT/'config/schemas'/f'{name}.schema.json').read_bytes()))
            validator.validate(value)

    def test_preserve_and_explicit_tight_policies_keep_events_and_only_change_capacity(self):
        preserved=exact.describe(owner=self.owner,**dict(self.kwargs,capacity_policy='PRESERVE_REQUESTED_BOUNDS'),image=self.image,deadline_ns=deadline())['report']
        tight=self.proof['report'];old_bytes=new_bytes=0
        for a,b in zip(preserved['captures'],tight['captures'],strict=True):
            self.assertEqual(a['source_ordinals'],b['source_ordinals']);self.assertEqual(a['offered_counts'],b['offered_counts'])
            self.assertEqual(a['producer_attempt_limits'],[1024,1024])
            for phase in range(2):
                old_bytes+=sum(a['expected_layout']['workers']['phases'][phase]['raw'].values())
                new_bytes+=sum(b['expected_layout']['workers']['phases'][phase]['raw'].values())
        self.assertLess(new_bytes,old_bytes)
        self.assertTrue(all(r['resources']['phase_capacity'][0]['producer_primary_rows']==1024 for r in self.request['ceiling_request']['captures']))

    def test_native_templates_prepare_ten_cases_per_owned_pair_without_shared_arena(self):
        for ordinal in (0,284):
            with self.owner.pair(ordinal,deadline_ns=deadline()) as pair:
                proof=exact.prepare_pair_templates(owner=self.owner,pair=pair,**self.kwargs,image=self.image,deadline_ns=pair.deadline_ns)
                self.assertTrue(proof['live_owner_d413_provenance_verified']);self.assertFalse(proof['native_capture_ready'])
                rows=proof['native_report']['captures'];self.assertEqual(len(rows),10)
                Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-source-bound-capture-templates-v1.schema.json').read_bytes())).validate(proof['native_report'])
                for row in rows:
                    self.assertTrue(row['source_bound_template_prepared']);self.assertTrue(row['empty_shared_view_rejected'])
                    self.assertEqual(row['expected_layout'],self.proof['report']['captures'][row['execution_ordinal']]['expected_layout'])

    def test_zero_measurement_remains_ten_incompatible_rows_with_no_fallback(self):
        request=copy.deepcopy(self.request);binding=request['source_bindings'][1]
        binding.update(offered_count=0,size_bytes=0,canonical_sha256=hashlib.sha256(b'').hexdigest())
        report=exact.layouts._run(self.image,exact.archive.canonical(request),deadline())
        self.assertEqual(len(report['captures']),1440);self.assertEqual(report['native_compatible_captures'],1430)
        self.assertFalse(report['all_captures_native_compatible'])
        rejected=[r for r in report['captures'] if r['source_ordinals'][1]==1]
        self.assertEqual(len(rejected),10)
        for row in rejected:
            self.assertEqual(row['offered_counts'][1],0);self.assertIsNone(row['expected_layout'])
            self.assertEqual(row['status'],'INCOMPATIBLE_EMPTY_MEASUREMENT')
        exact._validate_family(report,request,deadline())

    def test_empty_warmup_remains_zero_sources_with_one_unused_positive_slot(self):
        request=copy.deepcopy(self.request);request['source_bindings'][0].update(offered_count=0,size_bytes=0,canonical_sha256=hashlib.sha256(b'').hexdigest())
        report=exact.layouts._run(self.image,exact.archive.canonical(request),deadline())
        for row in report['captures']:
            if row['source_ordinals'][0]==0:
                self.assertEqual(row['offered_counts'][0],0);self.assertEqual(row['producer_attempt_limits'][0],1)
                self.assertEqual(row['phase_capacity'][0],dict(producer_primary_rows=1,consumer_primary_rows=1))
        exact._validate_family(report,request,deadline())

    def test_native_catalog_refuses_missing_duplicate_over_ceiling_alias_and_extent_drift(self):
        for change in ('missing','ordinal','count','id','namespace','extent','window','policy'):
            request=copy.deepcopy(self.request)
            if change=='missing':request['source_bindings'].pop()
            elif change=='ordinal':request['source_bindings'][1]['source_ordinal']=0
            elif change=='count':request['source_bindings'][0].update(offered_count=1025,size_bytes=1025*8)
            elif change=='id':request['source_bindings'][0]['artifact_id']='foreign'
            elif change=='namespace':request['source_bindings'][0]['namespace_id']='foreign'
            elif change=='extent':request['source_bindings'][0]['size_bytes']+=8
            elif change=='window':request['source_bindings'][0]['horizon_ticks']+=1
            else:request['capacity_policy']='AUTOMATIC'
            with self.subTest(change=change),self.assertRaises(ValueError):exact.layouts._run(self.image,exact.archive.canonical(request),deadline())

    def test_original_ceiling_validation_cannot_be_bypassed_by_smaller_exact_counts(self):
        request=copy.deepcopy(self.request)
        request['ceiling_request']['captures'][0]['resources']['phase_capacity'][0]['producer_primary_rows']=1023
        with self.assertRaises(ValueError):exact.layouts._run(self.image,exact.archive.canonical(request),deadline())

    def test_owner_and_declaration_identity_are_required_before_native_work(self):
        with self.assertRaises(exact.Error):exact.prepare(owner=json.loads(self.owner.report()),**self.kwargs,deadline_ns=deadline())
        declaration=copy.deepcopy(self.declaration);declaration['captures'][0]['measurement_ns']+=1
        with self.assertRaises(exact.Error):exact.prepare(owner=self.owner,**dict(self.kwargs,declaration=declaration),deadline_ns=deadline())
        with patch.object(self.owner,'_check',side_effect=exact.owned.Error('stale owner')),\
             patch.object(exact.layouts,'_run',side_effect=AssertionError('native call forbidden')),self.assertRaises(exact.Error):
            exact.describe(owner=self.owner,**self.kwargs,image=self.image,deadline_ns=deadline())

    def test_missing_layout_bad_raw_bool_counts_and_authority_cannot_form_proof(self):
        for change in ('missing','raw','bool','authority','summary','core','worker'):
            report=copy.deepcopy(self.proof['report'])
            if change=='missing':del report['captures'][0]['expected_layout']
            elif change=='raw':report['captures'][0]['expected_layout']['workers']['phases'][0]['raw']['producer_bytes']+=8
            elif change=='bool':report['captures'][0]['source_ordinals'][0]=False
            elif change=='authority':report['execution_authority']=True
            elif change=='summary':report['native_compatible_captures']=0
            elif change=='core':report['captures'][0]['expected_layout']['core_bytes']+=4096
            else:report['captures'][0]['expected_layout']['workers']['producer_bytes']+=4096
            with self.subTest(change=change),self.assertRaises((exact.Error,ValueError,KeyError)):exact._validate_family(report,self.request,deadline())

    def test_expiry_during_family_validation_cannot_escape_as_success(self):
        original_validate=exact._validate_family;clock=time.monotonic_ns;finished=False;end=deadline()
        def validate(*args):
            nonlocal finished
            original_validate(*args);finished=True
        with patch.object(exact.layouts,'_run',return_value=copy.deepcopy(self.proof['report'])),\
             patch.object(exact,'_validate_family',side_effect=validate),\
             patch.object(exact.inputs.policy.time,'monotonic_ns',side_effect=lambda:end+1 if finished else clock()),\
             self.assertRaises(exact.Error):
            exact.describe(owner=self.owner,**self.kwargs,image=self.image,deadline_ns=end)

    def test_owner_closing_during_family_validation_cannot_escape_as_success(self):
        original_validate=exact._validate_family
        def validate(*args):original_validate(*args);self.owner._closed=True
        try:
            with patch.object(exact.layouts,'_run',return_value=copy.deepcopy(self.proof['report'])),\
                 patch.object(exact,'_validate_family',side_effect=validate),self.assertRaises(exact.Error):
                exact.describe(owner=self.owner,**self.kwargs,image=self.image,deadline_ns=deadline())
        finally:self.owner._closed=False

    def test_closed_console_timeout_is_normalized_and_reaps_child(self):
        popen=exact.subprocess.Popen;children=[]
        def start(*args,**kwargs):
            child=popen([sys.executable,'-B','-c','import os,time;os.close(1);os.close(2);time.sleep(10)'],
                stdin=exact.subprocess.DEVNULL,stdout=exact.subprocess.PIPE,stderr=exact.subprocess.PIPE,pass_fds=kwargs['pass_fds'])
            children.append(child);return child
        with patch.object(exact,'prepare',return_value=self.request),patch.object(exact.subprocess,'Popen',side_effect=start),\
             self.assertRaises(exact.Error):
            exact.describe(owner=self.owner,**self.kwargs,image=self.image,deadline_ns=time.monotonic_ns()+3*10**9)
        self.assertEqual(len(children),1);self.assertIsNotNone(children[0].poll())
        self.assertTrue(children[0].stdout.closed);self.assertTrue(children[0].stderr.closed)

    def test_empty_context_cannot_hide_zero_shared_region_sizes(self):
        request=copy.deepcopy(self.request);report=copy.deepcopy(self.proof['report'])
        for ordinal in (1,3,5):request['source_bindings'][ordinal].update(offered_count=0,size_bytes=0,canonical_sha256=hashlib.sha256(b'').hexdigest())
        report['native_request_sha256']=exact.layouts.sha(request)
        report['native_compatible_captures']=1410;report['all_captures_native_compatible']=False
        for row in report['captures']:
            if row['source_ordinals'][1] in (1,3,5):
                row['offered_counts'][1]=0;row['producer_attempt_limits'][1]=1
                row['phase_capacity'][1]=dict(producer_primary_rows=1,consumer_primary_rows=1)
                row['status']='INCOMPATIBLE_EMPTY_MEASUREMENT';row['expected_layout']=None
        report['contexts'][0].update(records_bytes=0,queues_bytes=0)
        with self.assertRaisesRegex(exact.Error,'positive size'):exact._validate_family(report,request,deadline())


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',required=True,type=Path)
    args,rest=parser.parse_known_args();ExactTests.native=args.native.resolve()
    unittest.main(argv=[sys.argv[0],*rest])
