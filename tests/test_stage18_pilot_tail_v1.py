"""D402 numerical software checks; no research observations or stand access."""
import array
import copy
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_tail_v1 as tail
import stage17_s180_tail_numerics_v1 as old
from test_stage17_s180_tail_numerics_v1 import reference,frac
from test_stage18_pilot_input_v1 import fixture


def deadline():return time.monotonic_ns()+120*10**9


class TailTests(unittest.TestCase):
    def analyze(self,values,**changes):
        args=dict(maximum_samples=max(1,len(values)),deadline_ns=deadline());args.update(changes)
        return tail.analyze(values,**args)

    def test_all_binary_sequences_through_nine_match_direct_centered_product_oracle(self):
        for n in range(1,10):
            for bits in product((0,1),repeat=n):
                r=tail._dependence(array.array('Q',bits),0,deadline());expected=reference(bits)
                if expected is None:
                    self.assertEqual(r['ips_status'],'UNDEFINED');continue
                for field,key in [('correlation_horizon_events','h'),('ips_first_nonpositive_pair','stop'),
                                  ('ips_positive_pairs','positive'),('evaluated_max_lag','last')]:
                    self.assertEqual(r[field],expected[key],(bits,field))
                for field,key in [('tau_raw','raw'),('tau','tau'),('effective_count','effective'),('ips_stop_pair','stop_pair')]:
                    self.assertEqual(frac(r[field]),expected[key],(bits,field))

    def test_long_clustered_sparse_and_dense_series_match_unchanged_d346(self):
        rng=random.Random('D416-SOFTWARE')
        for n in (11,71,137,2001,4097):
            cases=[[int(rng.randrange(100)==0) for _ in range(n)],
                   [int(n//4<=i<n//2) for i in range(n)] if n<200 else [int(i%997==0) for i in range(n)],
                   [int(i%7 in (1,2)) for i in range(n)] if n<200 else [int(i%1000==0) for i in range(n)]]
            for bits in cases:
                a=tail._dependence(array.array('Q',bits),0,deadline());b=old._dependence(array.array('Q',bits),0,deadline())
                a.pop('evaluated_cross_count_lags');b.pop('sparse_pair_contributions');self.assertEqual(a,b)

    def test_full_public_quantiles_ties_secondary_suppression_and_chronological_digest(self):
        for values in ([],[0],[7]*2001,list(range(1,2002)),[0]*1999+[1,2],
                       [2**64-3]*1999+[2**64-2,2**64-1]):
            a=self.analyze(values);b=old.analyze(values,maximum_samples=max(1,len(values)),deadline_ns=deadline())
            for key in ('raw_accepted_count','exact_quantiles_ticks','maximum_ticks','secondary_p9999_ticks','secondary_p9999_reported','primary_log_status'):
                self.assertEqual(a[key],b[key])
            self.assertEqual(a['ordered_integer_latency_sha256'],tail.policy.analyze(values,ell=None,maximum_samples=max(1,len(values)),deadline_ns=deadline())['ordered_integer_latency_sha256'])
            tail.validate_tail(a,deadline_ns=deadline())
        self.assertNotEqual(self.analyze(list(range(2001)))['ordered_integer_latency_sha256'],self.analyze(list(reversed(range(2001))))['ordered_integer_latency_sha256'])

    def test_actual_trace_above_old_ceiling_is_complete_without_changing_s180(self):
        values=array.array('Q',[7])*(old.MAX_SAMPLES+1)
        r=self.analyze(values);self.assertEqual(r['raw_accepted_count'],len(values));self.assertEqual(r['maximum_ticks'],7)
        self.assertEqual(r['primary_tail']['ips_reason'],'ZERO_TAIL_INDICATOR_VARIANCE')
        with self.assertRaises(old.NumericsError):old.analyze(values,maximum_samples=len(values),deadline_ns=deadline())
        self.assertEqual(old.MAX_SAMPLES,2505857)

    def test_lazy_cross_counts_stop_only_after_both_exact_stopping_conditions(self):
        values=array.array('Q',[1])*200001
        for i in range(999,len(values),1000):values[i]=2
        r=tail._dependence(values,1,deadline());self.assertEqual(r['evaluated_cross_count_lags'],r['evaluated_max_lag']+1)
        self.assertLess(r['evaluated_max_lag'],len(values)-1)
        self.assertEqual(r['evaluated_max_lag'],max(r['horizon_confirmation_endpoint'],2*r['ips_first_nonpositive_pair']+1))
        self.assertLess(r['evaluated_cross_count_lags'],200*199//2)

    def test_exact_boundaries_undefined_horizon_and_positive_tau_are_retained(self):
        for bits in ([0,1],[1,0],[1,0,0],[0,1,1,0]):
            r=tail._dependence(array.array('Q',bits),0,deadline());o=old._dependence(array.array('Q',bits),0,deadline())
            self.assertEqual(r['ips_status'],o['ips_status']);self.assertEqual(r['correlation_horizon_events'],o['correlation_horizon_events'])
        for n,gate in ((199999,'FAIL'),(200000,'PASS'),(200001,'PASS')):
            values=array.array('Q',[1])*n
            for i in range(999,n,1000):values[i]=2
            self.assertEqual(tail._dependence(values,1,deadline())['primary_200000_gate'],gate)
        for n,q,k in ((999,999,0),(1000,999,1),(1001,1000,1)):
            r=self.analyze(list(range(1,n+1)));self.assertEqual(r['exact_quantiles_ticks']['p999'],q);self.assertEqual(r['primary_tail']['exceedance_count'],k)

    def test_bit_boundaries_trailing_zero_extent_and_independent_stopping_order(self):
        orders=set()
        for n,k in ((63,1),(64,16),(65,16),(1001,1),(1001,400)):
            values=array.array('Q',[1]*k+[0]*(n-k))
            r=tail._dependence(values,0,deadline());o=old._dependence(values,0,deadline())
            r_without_count=dict(r);r_without_count.pop('evaluated_cross_count_lags');o.pop('sparse_pair_contributions')
            self.assertEqual(r_without_count,o)
            endpoint=r['horizon_confirmation_endpoint'];stop=2*r['ips_first_nonpositive_pair']+1
            self.assertEqual(r['evaluated_max_lag'],max(endpoint,stop));orders.add(endpoint<stop)
        self.assertEqual(orders,{True,False})
        for n,h in ((10,None),(11,1)):
            r=tail._dependence(array.array('Q',[1]+[0]*(n-1)),0,deadline())
            self.assertEqual(r['correlation_horizon_events'],h)
        self.assertFalse(old._below_threshold(196,100,1))
        self.assertTrue(old._below_threshold(195,100,1))

    def test_secondary_quantile_requires_its_exact_two_million_effective_count(self):
        for n,reported in ((1999999,False),(2000000,True),(2000001,True)):
            values=array.array('Q',[1])*n
            for i in range(9999,n,10000):values[i]=2
            r=self.analyze(values)
            self.assertIs(r['secondary_p9999_reported'],reported)
            self.assertEqual(r['secondary_p9999_ticks'],1 if reported else None)
            self.assertEqual(frac(r['secondary_tail']['effective_count']),n)

    def test_invalid_lossy_ticks_and_expiry_cannot_return_partial_numerics(self):
        for values in ([True],[1.0],[-1],[2**64],array.array('I',[1]),iter([1])):
            with self.subTest(values=values),self.assertRaises((tail.Error,TypeError)):self.analyze(values)
        for cap in (0,True,2**63,1.0):
            with self.assertRaises(tail.Error):self.analyze([1],maximum_samples=cap)
        with self.assertRaises(tail.Error):self.analyze([1,2],maximum_samples=1)
        with self.assertRaises(tail.Error):self.analyze([1],deadline_ns=1)
        real=tail.policy._before;calls=0
        def stop(d):
            nonlocal calls
            calls+=1
            if calls==3:raise tail.policy.Error('synthetic expiry')
            real(d)
        with patch.object(tail.policy,'_before',side_effect=stop),self.assertRaises(tail.Error):self.analyze([1]*20001)

class PopulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args=fixture();args['declaration_id']='SOFTWARE-D416'
        for r in args['source_limits']:r['maximum_offered_count']=10000
        cls.declaration=tail.inputs.build(**args,deadline_ns=deadline())
        cls.population=tail.compile_population(cls.declaration,deadline_ns=deadline())
        cls.values=list(range(1,4002))
        template=cls.population.analyze_run(0,cls.values,maximum_samples=10000,deadline_ns=deadline())
        cls.reports={}
        for capture in cls.declaration['captures']:
            row=copy.deepcopy(template)
            row.update(execution_ordinal=capture['execution_ordinal'],run_id=capture['run_id'],measurement_ns=capture['measurement_ns'],measurement_source_ordinal=capture['native_phase_windows'][1]['source_ordinal'])
            cls.reports[row['run_id']]=row
        cls.candidate=cls.population.candidate(cls.reports,deadline_ns=deadline())

    def test_complete1440_population_is_bound_and_low_counts_are_retained(self):
        r=self.candidate.report();self.assertEqual(r['required_captures'],1440)
        self.assertEqual(r['status'],'NUMERICAL_CANDIDATE_ONLY')
        self.assertEqual(r['candidate_ell_events'],2*r['maximum_observed_horizon_events'])
        self.assertEqual(len(r['primary_effective_count_failed_run_ids']),1440)
        self.assertEqual(r['primary_effective_count_population_gate'],'FAIL')
        self.assertTrue(r['complete_declared_numerical_population_bound'])
        for key in tail.UNQUALIFIED_FIELDS:self.assertIs(r[key],False)
        self.assertEqual(tuple(self.reports),self.population.required_run_ids())

    def test_one_undefined_required_horizon_prevents_ell_without_filtering(self):
        reports=copy.deepcopy(self.reports);last=self.declaration['captures'][-1]
        reports[last['run_id']]=self.population.analyze_run(1439,[7]*4001,maximum_samples=10000,deadline_ns=deadline())
        r=self.population.candidate(reports,deadline_ns=deadline()).report()
        self.assertIsNone(r['candidate_ell_events']);self.assertIsNone(r['maximum_observed_horizon_events'])
        self.assertEqual(r['unresolved_run_ids'],[last['run_id']]);self.assertEqual(r['required_captures'],1440)
        self.assertEqual(r['primary_effective_count_unresolved_run_ids'],[last['run_id']])
        result=self.population.stability(1439,[7]*4001,tail_report=reports[last['run_id']],candidate=self.population.candidate(reports,deadline_ns=deadline()),deadline_ns=deadline())
        self.assertIsNone(result['stability']['global_ell_events']);self.assertEqual(len(result['stability']['blocks']),3)

    def test_empty_all1440_horizons_remain_complete_unresolved_metadata(self):
        template=self.population.analyze_run(0,[],maximum_samples=10000,deadline_ns=deadline());reports={}
        for capture in self.declaration['captures']:
            row=copy.deepcopy(template);row.update(execution_ordinal=capture['execution_ordinal'],run_id=capture['run_id'],measurement_ns=capture['measurement_ns'],measurement_source_ordinal=capture['native_phase_windows'][1]['source_ordinal']);reports[row['run_id']]=row
        r=self.population.candidate(reports,deadline_ns=deadline()).report()
        self.assertEqual(len(r['unresolved_run_ids']),1440);self.assertEqual(len(r['primary_effective_count_unresolved_run_ids']),1440)
        self.assertEqual(r['primary_effective_count_population_gate'],'UNRESOLVED')

    def test_missing_extra_or_cross_run_block_and_warmup_bindings_refuse(self):
        first=self.population.required_run_ids()[0]
        for change in (lambda r:r.pop(first),lambda r:r.update(extra=r[first]),
                       lambda r:r[first].update(execution_ordinal=True),
                       lambda r:r[first].update(run_id=r[first]['run_id']+':WARMUP'),
                       lambda r:r[first].update(measurement_source_ordinal=0),
                       lambda r:r[first].update(declaration_sha256='0'*64),
                       lambda r:r[first].update(measurement_ns=r[first]['measurement_ns']+1),
                       lambda r:r[first]['tail'].update(declared_maximum_samples=10001)):
            rows=copy.deepcopy(self.reports);change(rows)
            with self.subTest(change=change),self.assertRaises(tail.Error):self.population.candidate(rows,deadline_ns=deadline())
        bad=copy.deepcopy(self.declaration);bad['captures'][-1]['measurement_ns']+=1
        with self.assertRaises(tail.Error):tail.compile_population(bad,deadline_ns=deadline())

    def test_schema_and_semantic_gate_variance_and_horizon_forgeries_refuse(self):
        first=self.population.required_run_ids()[0]
        for change in (lambda r:r.update(execution_authority=True),lambda r:r.update(raw_accepted_count=1.0),
                       lambda r:r['primary_tail'].update(primary_200000_gate='PASS'),
                       lambda r:r['primary_tail'].update(variance_numerator_decimal='1'),
                       lambda r:r['primary_tail'].update(correlation_horizon_events=100000),
                       lambda r:r['primary_tail'].update(horizon_confirmation_endpoint=200),
                       lambda r:r['primary_tail'].update(effective_count=tail.policy._fraction(F(300000))),
                       lambda r:r['primary_tail'].update(ips_stop_pair=tail.policy._fraction(F(1)))):
            rows=copy.deepcopy(self.reports);change(rows[first]['tail'])
            with self.subTest(change=change),self.assertRaises(tail.Error):self.population.candidate(rows,deadline_ns=deadline())

    def test_stability_matches_unchanged_d410_only_for_original_chronological_series(self):
        first=self.population.required_run_ids()[0];r=self.population.stability(0,self.values,tail_report=self.reports[first],candidate=self.candidate,deadline_ns=deadline())
        expected=tail.policy.analyze(self.values,ell=self.candidate.report()['candidate_ell_events'],maximum_samples=10000,deadline_ns=deadline())
        self.assertEqual(r['stability'],expected);self.assertTrue(r['chronological_tail_stability_binding_verified'])
        for values in (list(reversed(self.values)),self.values[:-1],[1]*4001):
            with self.assertRaises(tail.Error):self.population.stability(0,values,tail_report=self.reports[first],candidate=self.candidate,deadline_ns=deadline())
        for key in tail.UNQUALIFIED_FIELDS:self.assertIs(r[key],False)

    def test_candidate_and_tail_report_substitution_or_mutation_cannot_change_binding(self):
        first=self.population.required_run_ids()[0];r=self.candidate.report();r['candidate_ell_events']=1000
        self.assertNotEqual(r,self.candidate.report())
        changed=copy.deepcopy(self.reports[first]);changed['tail']['ordered_integer_latency_sha256']='f'*64
        with self.assertRaises(tail.Error):self.population.stability(0,self.values,tail_report=changed,candidate=self.candidate,deadline_ns=deadline())
        another=tail.compile_population(self.declaration,deadline_ns=deadline())
        for candidate in (self.candidate.report(),None):
            with self.assertRaises(tail.Error):self.population.stability(0,self.values,tail_report=self.reports[first],candidate=candidate,deadline_ns=deadline())
        with self.assertRaises(tail.Error):another.stability(0,self.values,tail_report=self.reports[first],candidate=self.candidate,deadline_ns=deadline())

    def test_deadline_expiry_during_final_population_or_stability_validation_issues_no_result(self):
        real=tail._check_schema
        def expire(kind,value,d):
            real(kind,value,d)
            if kind in ('candidate','stability'):raise tail.policy.Error('synthetic final validation expiry')
        with patch.object(tail,'_check_schema',side_effect=expire):
            with self.assertRaises(tail.Error):self.population.candidate(self.reports,deadline_ns=deadline())
            first=self.population.required_run_ids()[0]
            with self.assertRaises(tail.Error):self.population.stability(0,self.values,tail_report=self.reports[first],candidate=self.candidate,deadline_ns=deadline())

    def test_all_work_entries_require_actual_approved_method_bindings(self):
        first=self.population.required_run_ids()[0]
        with patch.object(tail.policy,'_approval',side_effect=tail.policy.Error('approval bytes changed')):
            for call in (lambda:self.population.analyze_run(0,[1],maximum_samples=10000,deadline_ns=deadline()),
                         lambda:tail.compile_population(self.declaration,deadline_ns=deadline()),
                         lambda:self.population.candidate(self.reports,deadline_ns=deadline()),
                         lambda:self.population.stability(0,self.values,tail_report=self.reports[first],candidate=self.candidate,deadline_ns=deadline()),
                         lambda:tail.analyze([1],maximum_samples=1,deadline_ns=deadline())):
                with self.assertRaises(tail.Error):call()

    def test_population_and_candidate_construction_recheck_original_deadline(self):
        real=tail.policy._before;expired=False
        def check(d):
            if expired:raise tail.policy.Error('synthetic construction expiry')
            real(d)
        for cls,call in ((tail._Population,lambda:tail.compile_population(self.declaration,deadline_ns=deadline())),
                         (tail._Candidate,lambda:self.population.candidate(self.reports,deadline_ns=deadline()))):
            original=cls.__init__;expired=False
            def construct(instance,*args):
                nonlocal expired
                original(instance,*args);expired=True
            with patch.object(cls,'__init__',new=construct),patch.object(tail.policy,'_before',side_effect=check):
                with self.assertRaises(tail.Error):call()

    def test_numerical_output_schemas_reject_authority_and_extra_fields(self):
        from jsonschema import Draft202012Validator
        first=self.population.required_run_ids()[0]
        outputs={'tail':self.reports[first]['tail'],'run':self.reports[first],'candidate':self.candidate.report(),
            'stability':self.population.stability(0,self.values,tail_report=self.reports[first],candidate=self.candidate,deadline_ns=deadline())}
        for kind,r in outputs.items():
            validator=tail._validator(kind);validator.validate(r)
            for field,value in [('extra',True),('execution_authority',True),('execution_authority',0)]:
                changed=copy.deepcopy(r);changed[field]=value;self.assertTrue(list(validator.iter_errors(changed)),(kind,field))



class ReviewTests(unittest.TestCase):
 def analyze(self,values):return tail.analyze(values,maximum_samples=max(1,len(values)),deadline_ns=deadline())
 def test_encoding_is_not_reached_with_oversized_string_or_key(self):
  for r in ({'large':'x'*33000},{'k'*33000:0}):
   with patch.object(tail.inputs.archive,'canonical',side_effect=AssertionError('encoding reached')):
    with self.assertRaises(tail.Error):tail._check_schema('tail',r,deadline())
 def test_zero_positive_ips_pairs_cannot_claim_positive_raw_tau(self):
  r=self.analyze(list(range(1,4002)));p=r['primary_tail']
  p.update(ips_positive_pairs=0,ips_first_nonpositive_pair=0,tau_raw=tail.policy._fraction(1),tau=tail.policy._fraction(1),effective_count=tail.policy._fraction(4001))
  with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())
 def test_impossible_stop_pairs_and_positive_pair_numerator_sums_refuse(self):
  original=self.analyze(list(range(1,4002)));n=original['raw_accepted_count'];k=original['primary_tail']['exceedance_count'];d=n*k*(n-k)
  for stop in (F(-3),F(-1,d+1)):
   r=copy.deepcopy(original);r['primary_tail']['ips_stop_pair']=tail.policy._fraction(stop)
   with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())
  r=copy.deepcopy(original);r['primary_tail'].update(ips_first_nonpositive_pair=2,ips_positive_pairs=2,tau_raw=tail.policy._fraction(-1+F(2,d)),ips_status='UNRESOLVED',ips_reason='NONPOSITIVE_RAW_AUTOCORRELATION_TIME',tau=None,effective_count=None,primary_200000_gate='UNRESOLVED',secondary_2000000_gate='UNRESOLVED')
  with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())
 def test_coincident_ecdf_ranks_cannot_have_distinct_quantiles(self):
  r=self.analyze([7]);r['exact_quantiles_ticks']['p50']=0
  with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())
 def test_zero_exceedance_quantile_must_equal_maximum(self):
  r=self.analyze([7]*2001);r['maximum_ticks']=8
  with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())
 def test_reported_secondary_quantile_cannot_exceed_maximum(self):
  v=array.array('Q',[1])*2000000
  for i in range(9999,len(v),10000):v[i]=2
  r=self.analyze(v);r['secondary_p9999_ticks']=3
  with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())
 def test_secondary_exceedances_cannot_exceed_primary(self):
  r=self.analyze(list(range(1,4002)));r['primary_tail'],r['secondary_tail']=r['secondary_tail'],r['primary_tail']
  with self.assertRaises(tail.Error):tail.validate_tail(r,deadline_ns=deadline())



if __name__=='__main__':unittest.main()
