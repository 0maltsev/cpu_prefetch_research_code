"""D402 numerical diagnostics; all traces and declarations are SOFTWARE only."""
import copy
from fractions import Fraction as F
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_warmup_order_v1 as diagnostics
import stage18_pilot_tail_v1 as tail
from test_stage18_pilot_input_v1 import fixture


def deadline():return time.monotonic_ns()+120*10**9


def setup_fixture():
    args=fixture();args['declaration_id']='SOFTWARE-D417'
    for row in args['source_limits']:row['maximum_offered_count']=10000
    declaration=tail.inputs.build(**args,deadline_ns=deadline());population=tail.compile_population(declaration,deadline_ns=deadline())
    template=population.analyze_run(0,list(range(1,4002)),maximum_samples=10000,deadline_ns=deadline());reports={}
    for capture in declaration['captures']:
        report=copy.deepcopy(template)
        report.update(execution_ordinal=capture['execution_ordinal'],run_id=capture['run_id'],measurement_ns=capture['measurement_ns'],measurement_source_ordinal=capture['native_phase_windows'][1]['source_ordinal'])
        reports[report['run_id']]=report
    return declaration,population,reports,population.candidate(reports,deadline_ns=deadline())


class DiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.declaration,cls.population,cls.reports,cls.candidate=setup_fixture()
        cls.kwargs=dict(declaration=cls.declaration,population=cls.population,reports=cls.reports,candidate=cls.candidate)
        cls.result=diagnostics.analyze(**cls.kwargs,deadline_ns=deadline())

    def test_complete1440_population_and_all90_order_diagnostics_remain_present(self):
        r=self.result;self.assertEqual(r['required_captures'],1440);self.assertEqual(len(r['order']['diagnostics']),90)
        self.assertEqual(len({(x['package'],x['context_id']) for x in r['order']['diagnostics']}),90)
        self.assertTrue(r['order']['all_order_tolerances_met'])
        self.assertEqual([g['block_ids'] for g in r['order']['groups']],
            [['S18-D402-PILOT-001','S18-D402-PILOT-004','S18-D402-PILOT-006','S18-D402-PILOT-007'],
             ['S18-D402-PILOT-002','S18-D402-PILOT-003','S18-D402-PILOT-005','S18-D402-PILOT-008']])
        self.assertEqual(r['primary_effective_count_failed_runs'],1440)
        self.assertFalse(r['run_validity_assessed']);self.assertFalse(r['empirical_qualification_established'])

    def test_warmup_rate_is_exact_count_over_fixed_horizon_and_all_ties_retained(self):
        w=self.result['warmup'];self.assertEqual(w['minimum_rate_events_per_second'],tail.policy._fraction(F(4001,200)))
        self.assertEqual(len(w['minimum_rate_run_ids']),240);self.assertEqual(len(w['maximum_horizon_run_ids']),1440)
        self.assertEqual(w['maximum_horizon_events'],4);self.assertEqual(w['required_logical_ticks_decimal'],'5000000000000')
        self.assertTrue(w['bootstrap_regime_numerically_compatible'])
        self.assertEqual(w['rounding_unit'],'LOGICAL_PICOSECOND');self.assertIsNone(self.result['verified_tsc_hz'])

    def test_exact_ceiling_has_no_epsilon_and_preserves_unrepresentable_requirement(self):
        for rate,expected in ((F(2),5000000000000),(F(20000000000000,10000000000001),5000000000001),
                              (F(10000000000000,5000000000001),5000000000001)):
            r=diagnostics._round_warmup(1,rate)
            self.assertEqual(r['required_logical_ticks_decimal'],str(expected))
            self.assertIs(r['bootstrap_regime_numerically_compatible'],expected==5000000000000)
        r=diagnostics._round_warmup(2**58-1,F(1,200));self.assertFalse(r['fits_u64_tick_domain'])
        self.assertGreater(int(r['required_logical_ticks_decimal']),2**64-1)

    def test_order_boundary_is_exact_and_direction_or_common_scale_cannot_change_it(self):
        scale=10**15
        for offset,expected in ((-1,True),(0,True),(1,False)):
            groups=(0,1,1,0,1,0,0,1)
            # Put the four changed ratios into the H0-first group, not contiguous indices.
            pairs=[(20*scale,21*scale+(offset if i==0 else 0)) if g==0 else (20*scale,20*scale) for i,g in enumerate(groups)]
            self.assertIs(diagnostics._order_met(pairs,groups),expected)
            self.assertIs(diagnostics._order_met([(b,a) for a,b in pairs],groups),expected)
            self.assertIs(diagnostics._order_met(pairs,tuple(1-g for g in groups)),expected)
            self.assertIs(diagnostics._order_met([(a*2,b*2) for a,b in pairs],groups),expected)

    def test_low_rate_requires_longer_warmup_without_adapting_design(self):
        reports=copy.deepcopy(self.reports);capture=next(c for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)
        reports[capture['run_id']]=self.population.analyze_run(capture['execution_ordinal'],list(range(1,1001)),maximum_samples=10000,deadline_ns=deadline())
        candidate=self.population.candidate(reports,deadline_ns=deadline())
        r=diagnostics.analyze(**dict(self.kwargs,reports=reports,candidate=candidate),deadline_ns=deadline())
        self.assertEqual(r['warmup']['required_logical_ticks_decimal'],'8000000000000')
        self.assertFalse(r['warmup']['bootstrap_regime_numerically_compatible']);self.assertFalse(r['additional_measurements_authorized'])
        self.assertEqual(r['warmup']['minimum_rate_run_ids'],[capture['run_id']]);self.assertEqual(r['primary_effective_count_failed_runs'],1440)
        self.assertEqual(len(r['order']['failed_diagnostic_ordinals']),1)

    def test_zero_and_empty_quantiles_are_retained_without_log_or_imputation(self):
        reports=copy.deepcopy(self.reports);first,second=self.declaration['captures'][:2]
        for c,v in ((first,[0]),(second,[])):
            reports[c['run_id']]=self.population.analyze_run(c['execution_ordinal'],v,maximum_samples=10000,deadline_ns=deadline())
        candidate=self.population.candidate(reports,deadline_ns=deadline())
        r=diagnostics.analyze(**dict(self.kwargs,reports=reports,candidate=candidate),deadline_ns=deadline())
        self.assertEqual(r['warmup']['status'],'UNRESOLVED');self.assertIsNone(r['warmup']['maximum_horizon_events'])
        self.assertIsNone(r['warmup']['required_logical_ticks_decimal']);self.assertEqual(r['warmup']['zero_count_run_ids'],[second['run_id']])
        rows=r['order']['diagnostics'];self.assertIn(first['run_id'],sum((x['zero_quantile_run_ids'] for x in rows),[]))
        self.assertIn(second['run_id'],sum((x['undefined_quantile_run_ids'] for x in rows),[]));self.assertEqual(len(rows),90)

    def test_undefined_horizon_with_positive_quantiles_leaves_order_diagnostic_defined(self):
        reports=copy.deepcopy(self.reports);capture=self.declaration['captures'][0]
        reports[capture['run_id']]=self.population.analyze_run(0,[7]*4001,maximum_samples=10000,deadline_ns=deadline())
        candidate=self.population.candidate(reports,deadline_ns=deadline())
        r=diagnostics.analyze(**dict(self.kwargs,reports=reports,candidate=candidate),deadline_ns=deadline())
        self.assertEqual(r['warmup']['status'],'UNRESOLVED');self.assertEqual(r['warmup']['zero_count_run_ids'],[])
        self.assertEqual(r['warmup']['undefined_horizon_run_ids'],[capture['run_id']])
        self.assertEqual(r['order']['unresolved_diagnostic_ordinals'],[]);self.assertEqual(len(r['order']['failed_diagnostic_ordinals']),1)

    def test_approved_method_and_final_candidate_bindings_are_required(self):
        with patch.object(tail.policy,'_approval',side_effect=tail.policy.Error('approved bytes changed')):
            with self.assertRaises(diagnostics.Error):diagnostics.analyze(**self.kwargs,deadline_ns=deadline())
        original=diagnostics._validate;raw=self.candidate._raw
        def changed(result,d):original(result,d);self.candidate._raw=raw+b' '
        try:
            with patch.object(diagnostics,'_validate',side_effect=changed),self.assertRaises(diagnostics.Error):diagnostics.analyze(**self.kwargs,deadline_ns=deadline())
        finally:self.candidate._raw=raw

    def test_missing_stale_foreign_or_serialized_evidence_refuses(self):
        first=self.population.required_run_ids()[0]
        for change in (lambda k:k['reports'].pop(first),lambda k:k.update(candidate=k['candidate'].report()),
                       lambda k:k['reports'][first]['tail'].update(ordered_integer_latency_sha256='0'*64),
                       lambda k:k['declaration']['captures'][0].update(requested_hardware_state='H1')):
            kwargs=dict(self.kwargs,reports=copy.deepcopy(self.reports),declaration=copy.deepcopy(self.declaration));change(kwargs)
            with self.assertRaises(diagnostics.Error):diagnostics.analyze(**kwargs,deadline_ns=deadline())
        other=tail.compile_population(self.declaration,deadline_ns=deadline())
        with self.assertRaises(diagnostics.Error):diagnostics.analyze(**dict(self.kwargs,population=other),deadline_ns=deadline())

    def test_schema_effect_release_and_authority_mutants_refuse(self):
        validator=diagnostics._validator();validator.validate(self.result)
        for field,value in [('execution_authority',True),('execution_authority',0),('empirical_qualification_established',True),('treatment_effects_released',True),('h3_candidates_selected',True),('extra',0)]:
            r=copy.deepcopy(self.result);r[field]=value;self.assertTrue(list(validator.iter_errors(r)))
        def keys(v):
            if isinstance(v,dict):
                for k,x in v.items():yield k;yield from keys(x)
            elif isinstance(v,list):
                for x in v:yield from keys(x)
        self.assertFalse(set(keys(self.result))&{'log_ratio','group_product_ratio','exact_quantiles_ticks','p999_ticks','h3_selection'})

    def test_final_deadline_and_candidate_mutation_cannot_issue_diagnostics(self):
        original=diagnostics._validate
        def expire(result,d):original(result,d);raise tail.policy.Error('synthetic final expiry')
        with patch.object(diagnostics,'_validate',side_effect=expire),self.assertRaises(diagnostics.Error):diagnostics.analyze(**self.kwargs,deadline_ns=deadline())
        with self.assertRaises(diagnostics.Error):diagnostics.analyze(**self.kwargs,deadline_ns=1)


if __name__=='__main__':unittest.main()
