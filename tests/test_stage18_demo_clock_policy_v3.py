"""Software-only independent arithmetic checks for the accepted D522 policy."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_demo_clock_policy_v3 as policy
import stage17_s180_clock_qualification_v1 as strict_method


def raw_fixture():
    value=dict(schema_version=policy.RAW_SCHEMA,pair='far',producer_cpu=0,consumer_cpu=8,
        producer_pinned=True,consumer_pinned=True,producer_prime_read_count=100000,consumer_prime_read_count=100000,
        producer_delta_count=10000000,consumer_delta_count=10000000,producer_to_consumer_window_count=3,
        consumer_to_producer_window_count=3,exchanges_per_window=100000,producer_per_core_passed=True,
        consumer_per_core_passed=True,cross_core_passed=True,policy_id=policy.POLICY_ID,
        policy_limits=copy.deepcopy(policy.POLICY_LIMITS),strict_cross_core_passed=False,strict_pair_passed=False)
    window=dict(lower_picoseconds=-150000,upper_picoseconds=150000,width_picoseconds=300000,
        midpoint_twice_picoseconds=0,interval_nonempty=True)
    direction=dict(exchange_count_per_window=100000,causal_regressions=0,window_start_span_nanoseconds=60000000000,
        midpoint_range_twice_picoseconds=0,windows=[copy.deepcopy(window) for ordinal in range(3)])
    value['cross_core_observations']={name:copy.deepcopy(direction) for name in ('producer_to_consumer','consumer_to_producer')}
    value.update(per_core_policy_limits=copy.deepcopy(policy.PER_CORE_LIMITS),strict_per_core_policy_limits=copy.deepcopy(policy.STRICT_PER_CORE_LIMITS))
    stat=dict(delta_count=10000000,regression_count=0,equal_count=0,p999_delta_picoseconds=100000,
        p99999_delta_picoseconds=2000000,maximum_delta_picoseconds=3000000,accepted_policy_sample_count=True,
        prime_count_passes=True,read_status_passes=True,affinity_passes=True,strict_passed=True,selected_passed=True)
    value['per_core_observations']={name:copy.deepcopy(stat) for name in ('producer','consumer')}
    return value


class PolicyTests(unittest.TestCase):
    def per_core_tail(self,value,tail):
        for role,stat in value['per_core_observations'].items():
            stat.update(p99999_delta_picoseconds=tail,maximum_delta_picoseconds=max(3000000,tail),
                strict_passed=tail<=10000000,selected_passed=tail<=20000000)
            value[role+'_per_core_passed']=tail<=20000000

    def test_selected_twenty_us_bound_is_inclusive_and_original_ten_is_retained(self):
        for tail in (10000000,10000001,11791000,20000000,20000001):
            value=raw_fixture();self.per_core_tail(value,tail)
            with self.subTest(tail=tail):
                outcome=policy.verify_raw(value,'far',require_pass=False)
                self.assertEqual(outcome['selected_pair_passed'],tail<=20000000)
                for stat in outcome['per_core_outcomes'].values():
                    self.assertEqual(stat['strict_passed'],tail<=10000000)
                    self.assertEqual(stat['selected_passed'],tail<=20000000)
                if tail>20000000:
                    with self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_strict_pair_can_fail_only_per_core_while_cross_core_passes(self):
        value=raw_fixture();self.per_core_tail(value,11969000)
        for direction in value['cross_core_observations'].values():
            for window in direction['windows']:
                window.update(lower_picoseconds=-70000,upper_picoseconds=70000,width_picoseconds=140000)
        value['strict_cross_core_passed']=True
        outcome=policy.verify_raw(value,'far')
        self.assertTrue(outcome['strict_cross_core_passed']);self.assertFalse(outcome['strict_pair_passed'])
        self.assertTrue(outcome['selected_pair_passed'])
        value['strict_pair_passed']=True
        with self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_other_original_per_core_gates_still_reject(self):
        for key,replacement in (('p999_delta_picoseconds',1000001),('regression_count',1),('equal_count',11),
                ('read_status_passes',False),('affinity_passes',False),('prime_count_passes',False)):
            value=raw_fixture();stat=value['per_core_observations']['producer'];stat[key]=replacement
            stat.update(strict_passed=False,selected_passed=False);value['producer_per_core_passed']=False
            with self.subTest(key=key):
                self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])
                with self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_per_core_numeric_integrity_and_forged_verdicts_reject(self):
        for key,replacement in (('delta_count',9999999),('accepted_policy_sample_count',False),
                ('p99999_delta_picoseconds',99999),('maximum_delta_picoseconds',1999999),
                ('regression_count',10000001),('strict_passed',False),('selected_passed',False),
                ('p999_delta_picoseconds',True)):
            value=raw_fixture();value['per_core_observations']['producer'][key]=replacement
            with self.subTest(key=key),self.assertRaises(policy.Error):policy.verify_raw(value,'far',require_pass=False)

    def test_legacy_v2_policy_cannot_be_substituted_for_v3(self):
        import stage18_demo_clock_policy_v2 as old
        from test_stage18_demo_clock_policy_v2 import raw_fixture as old_fixture
        self.assertTrue(old.verify_raw(old_fixture(),'far')['selected_pair_passed'])
        with self.assertRaises(policy.Error):policy.verify_raw(old_fixture(),'far')
        with self.assertRaises(old.Error):old.verify_raw(raw_fixture(),'far')

    def test_strict_failure_demo_pass_preserves_same_observations(self):
        value=raw_fixture();outcome=policy.verify_raw(value,'far')
        self.assertFalse(outcome['strict_pair_passed']);self.assertTrue(outcome['selected_pair_passed'])
        self.assertEqual(outcome['cross_core_observations'],value['cross_core_observations'])

    def test_original_strict_pass_recomputed_without_changing_old_method(self):
        value=raw_fixture()
        for direction in value['cross_core_observations'].values():
            for window in direction['windows']:
                window.update(lower_picoseconds=-100000,upper_picoseconds=100000,width_picoseconds=200000)
        value.update(strict_cross_core_passed=True,strict_pair_passed=True)
        self.assertTrue(policy.verify_raw(value,'far')['strict_pair_passed'])
        original={key:item for key,item in value.items() if key not in ('policy_id','policy_limits',
            'strict_cross_core_passed','strict_pair_passed','cross_core_observations','per_core_policy_limits',
            'strict_per_core_policy_limits','per_core_observations')}
        original['schema_version']=strict_method.RAW_SCHEMA
        self.assertEqual(strict_method.verify_raw(original,'far'),original)
        with self.assertRaises(policy.Error):policy.verify_raw(original,'far')

    def test_wrong_policy_id_version_thresholds_and_extra_fields_reject(self):
        for key,replacement in (('policy_id','STRICT'),('schema_version',strict_method.RAW_SCHEMA),
            ('policy_limits',dict(policy.POLICY_LIMITS,interval_width_picoseconds=500001)),('unexpected',True)):
            with self.subTest(key=key),self.assertRaises(policy.Error):
                value=raw_fixture();value[key]=replacement;policy.verify_raw(value,'far')

    def test_bool_integer_substitutions_reject_at_every_numeric_level(self):
        for level,key in (('raw','producer_cpu'),('raw','producer_prime_read_count'),('limits','interval_width_picoseconds'),
            ('direction','exchange_count_per_window'),('window','width_picoseconds'),('window','lower_picoseconds')):
            value=raw_fixture();direction=value['cross_core_observations']['producer_to_consumer']
            target={'raw':value,'limits':value['policy_limits'],'direction':direction,'window':direction['windows'][0]}[level]
            target[key]=True
            with self.subTest(level=level,key=key),self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_forged_width_midpoint_drift_or_native_flags_reject(self):
        for field in ('width_picoseconds','midpoint_twice_picoseconds','midpoint_range_twice_picoseconds',
                      'strict_cross_core_passed','strict_pair_passed','cross_core_passed','interval_nonempty'):
            value=raw_fixture();direction=value['cross_core_observations']['producer_to_consumer']
            target=value if field in value else direction if field in direction else direction['windows'][0]
            target[field]=not target[field] if type(target[field]) is bool else target[field]+1
            with self.subTest(field=field),self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_original_counts_pair_pinning_and_per_core_gates_are_required(self):
        for field in ('producer_prime_read_count','consumer_prime_read_count','producer_delta_count','consumer_delta_count',
                      'producer_to_consumer_window_count','consumer_to_producer_window_count','exchanges_per_window',
                      'producer_pinned','consumer_pinned','producer_per_core_passed','consumer_per_core_passed','consumer_cpu'):
            value=raw_fixture();value[field]=False if type(value[field]) is bool else value[field]+1
            with self.subTest(field=field),self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_causal_count_and_span_fail_even_with_claimed_selected_pass(self):
        for key,replacement in (('exchange_count_per_window',99999),('causal_regressions',1),
                                ('window_start_span_nanoseconds',59999999999)):
            value=raw_fixture();value['cross_core_observations']['producer_to_consumer'][key]=replacement
            with self.subTest(key=key),self.assertRaises(policy.Error):policy.verify_raw(value,'far')
            value['cross_core_passed']=False
            self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])

    def test_demo_width_and_offset_containment_cannot_be_relaxed(self):
        for lower,upper in ((-250001,250000),(-260000,0),(0,250001)):
            value=raw_fixture();window=value['cross_core_observations']['producer_to_consumer']['windows'][0]
            window.update(lower_picoseconds=lower,upper_picoseconds=upper,width_picoseconds=upper-lower,
                          midpoint_twice_picoseconds=lower+upper)
            value['cross_core_observations']['producer_to_consumer']['midpoint_range_twice_picoseconds']=abs(lower+upper)
            value['cross_core_passed']=False
            with self.subTest(lower=lower,upper=upper),self.assertRaises(policy.Error):policy.verify_raw(value,'far')
            self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])

    def test_demo_midpoint_drift_requires_doubled_range_at_most_200000(self):
        value=raw_fixture();direction=value['cross_core_observations']['producer_to_consumer']
        direction['windows'][0].update(lower_picoseconds=-49999,upper_picoseconds=250000,
            width_picoseconds=299999,midpoint_twice_picoseconds=200001)
        direction['midpoint_range_twice_picoseconds']=200001;value['cross_core_passed']=False
        with self.assertRaises(policy.Error):policy.verify_raw(value,'far')
        self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])

    def test_well_formed_empty_failure_retained_but_never_qualified(self):
        value=raw_fixture();direction=value['cross_core_observations']['producer_to_consumer']
        direction['windows'][0].update(lower_picoseconds=1,upper_picoseconds=-1,width_picoseconds=(1<<64)-1,
            midpoint_twice_picoseconds=0,interval_nonempty=False)
        value['cross_core_passed']=False
        self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])
        with self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_extreme_well_formed_failure_stays_below_raw_byte_ceiling(self):
        value=raw_fixture()
        for direction in value['cross_core_observations'].values():
            for window in direction['windows']:
                window.update(lower_picoseconds=(1<<63)-1,upper_picoseconds=-(1<<63),
                    width_picoseconds=(1<<64)-1,midpoint_twice_picoseconds=0,interval_nonempty=False)
            direction['causal_regressions']=(1<<64)-1;direction['window_start_span_nanoseconds']=(1<<64)-1
        value['cross_core_passed']=False
        self.assertLess(len(policy.canonical(value)),8192)
        self.assertEqual(policy.parse_raw(policy.canonical(value)),value)
        self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])

    def test_exact_raw_json_rejects_duplicate_float_nonfinite_and_noncanonical_bytes(self):
        for raw in (b'{"schema_version":"one","schema_version":"two"}',b'{"value":1.0}',b'{"value":NaN}',
                    b'{ "value":1}',policy.canonical(raw_fixture())+b'\n'):
            with self.subTest(raw=raw[:64]),self.assertRaises(policy.Error):policy.parse_raw(raw)
        value=raw_fixture();value['producer_prime_read_count']=100000.0
        with self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_negative_span_is_retained_as_failed_evidence(self):
        value=raw_fixture();value['cross_core_observations']['producer_to_consumer']['window_start_span_nanoseconds']=-1
        value['cross_core_passed']=False
        self.assertFalse(policy.verify_raw(value,'far',require_pass=False)['selected_pair_passed'])
        with self.assertRaises(policy.Error):policy.verify_raw(value,'far')

    def test_final_disclosure_retains_outcome_informed_strict_failure_without_guarantee(self):
        outcome=policy.verify_raw(raw_fixture(),'far')
        proof=dict(clock_policy=policy.contract(),pair_outcomes={role:copy.deepcopy(outcome) for role in ('near','far')})
        result=policy.disclosure(proof)
        self.assertTrue(result['outcome_informed_policy']);self.assertFalse(result['pair_outcomes']['far']['strict_pair_passed'])
        self.assertFalse(result['clock_policy']['continuous_latency_error_guarantee'])
        result['pair_outcomes']['far']['strict_pair_passed']=True
        self.assertFalse(proof['pair_outcomes']['far']['strict_pair_passed'])
        proof['clock_policy']['accepted_offset_bound_picoseconds']+=1
        with self.assertRaises(policy.Error):policy.disclosure(proof)

    def test_config_contract_and_owner_are_exact_and_returned_copies_are_independent(self):
        value=json.loads((ROOT/policy.CONFIG).read_bytes());policy.verify_binding(value,policy.CONTRACT_SHA256)
        self.assertFalse(value['continuous_latency_error_guarantee']);self.assertFalse(value['latency_correction_applied'])
        self.assertEqual(value['accepted_offset_bound_picoseconds'],250000)
        value['policy_limits']['interval_width_picoseconds']+=1
        with self.assertRaises(policy.Error):policy.verify_binding(value,policy.CONTRACT_SHA256)
        self.assertEqual(policy.contract()['policy_limits']['interval_width_picoseconds'],500000)


if __name__=='__main__':unittest.main()
