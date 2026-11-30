"""Synthetic numerical inputs only; pilot sizes grant no empirical authority."""
import argparse
import array
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_sizing_v1 as sizing
from test_stage18_pilot_input_v1 import fixture as declaration_args


def deadline():return time.monotonic_ns()+240*10**9


def fixture():
    args=declaration_args();args['declaration_id']='SOFTWARE-D418'
    for row in args['source_limits']:row['maximum_offered_count']=10000
    declaration=sizing.tail.inputs.build(**args,deadline_ns=deadline());population=sizing.tail.compile_population(declaration,deadline_ns=deadline())
    template=population.analyze_run(0,list(range(1,1001)),maximum_samples=10000,deadline_ns=deadline());reports={}
    # Positive integer scaling preserves every strict tail indicator, rank,
    # horizon and effective count; each actual ordered digest is reconstructed.
    for c in declaration['captures']:
        r=copy.deepcopy(template);r.update(execution_ordinal=c['execution_ordinal'],run_id=c['run_id'],measurement_ns=c['measurement_ns'],measurement_source_ordinal=c['native_phase_windows'][1]['source_ordinal'])
        key=f"D418-SOFTWARE/{c['temporal_block_ordinal']}/{c['cell_ordinal']}".encode()
        scale=1000000+int.from_bytes(hashlib.sha256(key).digest()[:4],'little')%1000
        r['tail']['exact_quantiles_ticks']={name:value*scale for name,value in r['tail']['exact_quantiles_ticks'].items()}
        r['tail']['maximum_ticks']*=scale
        values=array.array('Q',(i*scale for i in range(1,1001)))
        _,digest=sizing.tail.policy._snapshot(values,10000,deadline());r['tail']['ordered_integer_latency_sha256']=digest
        reports[c['run_id']]=r
    candidate=population.candidate(reports,deadline_ns=deadline())
    return dict(declaration=declaration,population=population,reports=reports,candidate=candidate)


class SizingTests(unittest.TestCase):
    native=None
    @classmethod
    def setUpClass(cls):
        cls.args=fixture();raw=cls.native.read_bytes();cls.image=sizing.native.runtime.ImageBinding(cls.native,len(raw),hashlib.sha256(raw).hexdigest())
        cls.proof=sizing.describe(**cls.args,image=cls.image,deadline_ns=deadline());cls.report=cls.proof['native_report']

    def test_all36_fixed_subsets_keep_full_families_keys_and_replicates(self):
        r=self.report;self.assertEqual([f['family_width'] for f in r['families']],[7,20,270,540])
        for family,width in zip(r['families'],sizing.WIDTHS,strict=True):
            self.assertEqual(len(family['subsets']),9)
            for row in family['subsets']:
                self.assertEqual(row['bootstrap_replicates_evaluated'],20000);self.assertEqual(len(row['standard_errors_bits']),width)
                self.assertEqual(row['zero_standard_error_columns'],0)
                self.assertEqual(row['status'],'NUMERICAL_CANDIDATE_ONLY')
        self.assertEqual(r['bootstrap_matrix_payload_peak_bytes'],86400000)
        self.assertEqual(self.proof['primary_effective_count_population_gate'],'FAIL')
        for key in sizing.FLAGS:self.assertIs(r[key],False);self.assertIs(self.proof[key],False)

    def test_complete_shared_draw_indices_match_independent_python_philox(self):
        import generate_schedule as generator
        for row in self.report['families'][0]['subsets'][:2]:
            n=row['subset_blocks'];cursor=0
            threshold=(1<<64)%n;prefix=b'D418-PILOT-BOOTSTRAP-INDEX-U8-v1\0'+bytes([n])+struct.pack('>Q',20000)
            digest=hashlib.sha256(prefix);selected=bytearray()
            for _ in range(20000*n):
                while True:
                    value=generator._philox_draw(tuple(row['key_words_u32_le']),cursor);cursor+=1
                    if value>=threshold:break
                selected.append(value%n)
            digest.update(selected)
            self.assertEqual(row['draw_ordinal'],cursor);self.assertEqual(row['selected_indices_sha256'],digest.hexdigest())

    def test_full_directed540_has_own_critical_and_training_has_none(self):
        for f,family in enumerate(self.report['families']):
            for row in family['subsets']:
                self.assertIs(row['critical_value_bits'] is None,f==2)
                errors=[sizing._float(x) for x in row['standard_errors_bits']]
                self.assertGreater(min(errors),0)
        self.assertNotEqual(self.report['families'][2]['subsets'][0]['selected_indices_sha256'],self.report['families'][3]['subsets'][0]['selected_indices_sha256'])

    def test_declared_counts_must_be_minimal_and_sensitivity_uses_all_nine(self):
        request=sizing.prepare(**self.args,deadline_ns=deadline());report=copy.deepcopy(self.report);report['native_request_sha256']=sizing.tail._sha(request)
        sizing._validate(report,request,deadline())
        for change in (lambda r:r['families'][0]['subsets'][0].update(candidate_count=19),
                       lambda r:r['families'][1]['subsets'][0].update(candidate_count=21),
                       lambda r:r['families'][0].update(sensitivity_met=not r['families'][0]['sensitivity_met']),
                       lambda r:r['families'][3].update(worst_candidate_count=1)):
            bad=copy.deepcopy(report);change(bad)
            with self.assertRaises(sizing.Error):sizing._validate(bad,request,deadline())

    def test_complete_constant_nonzero_columns_stay_zero_not_roundoff_sufficiency(self):
        request=sizing.prepare(**self.args,deadline_ns=deadline())
        # Identical positive, heterogeneous cell responses across all eight
        # blocks have genuine zero block variation, including nonzero contrasts.
        q=request['blocks'][0]['p999_ticks']
        for block in request['blocks']:block['p999_ticks']=q.copy()
        report=sizing.native._run(self.image,sizing.tail.inputs.archive.canonical(request),deadline())
        sizing._validate(report,request,deadline());self.assertIsNone(report['provisional_counts'])
        for family in report['families']:
            for row in family['subsets']:
                self.assertEqual(row['bootstrap_replicates_evaluated'],20000)
                self.assertEqual(row['zero_standard_error_columns'],family['family_width'])
                self.assertEqual(row['status'],'UNRESOLVED_REQUIRED_STANDARD_ERROR')

    def test_empty_or_zero_required_quantiles_retain_all36_unresolved_rows(self):
        request=sizing.prepare(**self.args,deadline_ns=deadline());request['blocks'][0]['p999_ticks'][0]=None;request['blocks'][7]['p999_ticks'][179]=0
        r=sizing.native._run(self.image,sizing.tail.inputs.archive.canonical(request),deadline());sizing._validate(r,request,deadline())
        self.assertEqual(r['undefined_quantile_cells'],2);self.assertEqual(r['bootstrap_matrix_payload_peak_bytes'],0)
        for f in r['families']:
            self.assertIsNone(f['worst_candidate_count'])
            for row in f['subsets']:self.assertEqual(row['status'],'UNRESOLVED_INPUT_QUANTILE');self.assertEqual(row['bootstrap_replicates_evaluated'],0)

    def test_native_contract_rejects_replicate_family_key_order_and_cell_drift(self):
        request=sizing.prepare(**self.args,deadline_ns=deadline())
        for change in (lambda r:r.update(bootstrap_replicates=19999),lambda r:r['keys'][0]['key_words_u32_le'].__setitem__(0,0),
                       lambda r:r['keys'].reverse(),lambda r:r['blocks'][0]['p999_ticks'].pop(),
                       lambda r:r['blocks'][0].update(block_id='OTHER'),lambda r:r.update(extra=True),
                       lambda r:r['blocks'][0]['p999_ticks'].__setitem__(0,1.5)):
            bad=copy.deepcopy(request);change(bad)
            with self.assertRaises((sizing.native.Error,ValueError)):sizing.native._run(self.image,sizing.tail.inputs.archive.canonical(bad),deadline())

    def test_parent_rejects_missing_foreign_serialized_or_stale_population(self):
        first=self.args['population'].required_run_ids()[0]
        for change in (lambda a:a['reports'].pop(first),lambda a:a.update(candidate=a['candidate'].report()),
                       lambda a:a['reports'][first]['tail'].update(ordered_integer_latency_sha256='0'*64),
                       lambda a:a['declaration']['captures'][0].update(measurement_ns=1)):
            args=dict(self.args,reports=copy.deepcopy(self.args['reports']),declaration=copy.deepcopy(self.args['declaration']));change(args)
            with self.assertRaises(sizing.Error):sizing.prepare(**args,deadline_ns=deadline())

    def test_bad_native_flags_metrics_membership_or_timeout_cannot_issue_proof(self):
        for change in (lambda r:r.update(execution_authority=True),lambda r:r['families'][0]['subsets'].pop(),
                       lambda r:r['families'][0]['subsets'][0].update(critical_value_bits='7ff0000000000000'),
                       lambda r:r['families'][2]['subsets'][0].update(critical_value_bits='3ff0000000000000'),
                       lambda r:r['families'][0]['subsets'][0]['standard_errors_bits'].__setitem__(0,'8000000000000001')):
            request=sizing.prepare(**self.args,deadline_ns=deadline());report=copy.deepcopy(self.report);report['native_request_sha256']=sizing.tail._sha(request);change(report)
            with self.assertRaises(sizing.Error):sizing._validate(report,request,deadline())
        with patch.object(sizing.native,'_run',side_effect=sizing.subprocess.TimeoutExpired('software fixture',1)),self.assertRaises(sizing.Error):sizing.describe(**self.args,image=self.image,deadline_ns=deadline())

    def test_candidate_summary_and_unexplained_unresolved_counts_cannot_hide_outcomes(self):
        candidate=self.args['candidate'];original=candidate._raw
        for change in (lambda r:r.update(primary_effective_count_population_gate='PASS'),
                       lambda r:r['primary_effective_count_failed_run_ids'].pop(),
                       lambda r:r.update(candidate_ell_events=1000)):
            forged=candidate.report();change(forged)
            try:
                candidate._raw=sizing.tail.inputs.archive.canonical(forged)
                with self.assertRaises(sizing.Error):sizing.prepare(**self.args,deadline_ns=deadline())
            finally:candidate._raw=original
        request=sizing.prepare(**self.args,deadline_ns=deadline());report=copy.deepcopy(self.report);report['native_request_sha256']=sizing.tail._sha(request)
        family=report['families'][0];family['subsets'][0].update(status='UNRESOLVED_COUNT_OR_SCALE',scale_bits=None,candidate_count=None)
        family.update(scale_ratio_bits=None,sensitivity_met=None,worst_candidate_count=None,h1h2_go_no_go_met=None)
        report.update(status='NUMERICAL_SIZING_UNRESOLVED',provisional_counts=None)
        with self.assertRaises(sizing.Error):sizing._validate(report,request,deadline())

    def test_final_expiry_and_actual_approval_remain_required(self):
        with self.assertRaises(sizing.Error):sizing.describe(**self.args,image=self.image,deadline_ns=1)
        with patch.object(sizing.tail.policy,'_approval',side_effect=sizing.tail.policy.Error('changed approval')):
            with self.assertRaises(sizing.Error):sizing.prepare(**self.args,deadline_ns=deadline())
        request=sizing.prepare(**self.args,deadline_ns=deadline());report=copy.deepcopy(self.report);report['native_request_sha256']=sizing.tail._sha(request)
        with patch.object(sizing,'prepare',return_value=request),patch.object(sizing.native,'_run',return_value=report),patch.object(sizing,'_validate',side_effect=sizing.tail.policy.Error('final expiry')):
            with self.assertRaises(sizing.Error):sizing.describe(**self.args,image=self.image,deadline_ns=deadline())


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);args,rest=parser.parse_known_args()
    SizingTests.native=args.native.resolve();unittest.main(argv=[sys.argv[0],*rest])
