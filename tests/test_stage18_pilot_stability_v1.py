"""Independent exact rational oracles; every latency is synthetic software data."""
import array
import copy
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_pilot_stability_v1 as stability


def frac(value):
    return None if value is None else F(int(value['numerator_decimal']),int(value['denominator_decimal']))


def quantile(values):
    if not values:return None
    # Enumerate the empirical CDF rather than reusing an array-rank formula.
    for value in sorted(set(values)):
        if sum(v<=value for v in values)*1000>=999*len(values):return value
    raise AssertionError('nonempty ECDF has no quantile')


def direct_dispersion(bits,b):
    n=len(bits);k=sum(bits)
    if n<b or not k or k==n:return None
    mean=F(k,n);variance=mean*(1-mean)
    means=[F(sum(bits[j:j+b]),b) for j in range(n-b+1)]
    return b*sum((m-mean)**2 for m in means)/(len(means)*variance)


class StabilityTests(unittest.TestCase):
    def analyze(self,values,**changes):
        args=dict(ell=2,maximum_samples=max(1,len(values)) if hasattr(values,'__len__') else 1,deadline_ns=time.monotonic_ns()+60*10**9)
        args.update(changes)
        return stability.analyze(values,**args)

    def test_every_short_binary_window_matches_direct_centered_mean_variance(self):
        for n in range(1,8):
            for bits in product((0,1),repeat=n):
                for b in range(1,n+2):
                    r=stability._dispersion(bytearray(bits),n,sum(bits),b,time.monotonic_ns()+60*10**9)
                    self.assertEqual(frac(r['value']),direct_dispersion(bits,b),(bits,b))

    def test_public_full_run_indicator_and_every_overlapping_window_match_oracle(self):
        rng=random.Random('D410-SOFTWARE-ORACLE')
        for n,ell in ((1001,2),(1371,10),(2001,26),(4097,64)):
            values=list(range(1,n+1));rng.shuffle(values)
            r=self.analyze(values,ell=ell);q=quantile(values);bits=[int(v>q) for v in values]
            self.assertEqual(r['full_p999_ticks'],q);self.assertEqual(r['strict_exceedance_count'],sum(bits))
            for row,b in zip(r['blocks'],(ell//2,ell,2*ell),strict=True):
                self.assertEqual(row['block_events'],b)
                self.assertEqual(frac(row['dispersion']['value']),direct_dispersion(bits,b))
                s=(n//(2*b))*b
                self.assertEqual(row['split']['index'],s)
                self.assertEqual(row['split']['first_p999_ticks'],quantile(values[:s]))
                self.assertEqual(row['split']['remaining_p999_ticks'],quantile(values[s:]))
                self.assertEqual(row['minimum_count_met'],n>=20*b)

    def test_exact_split_ratio_boundary_and_no_interpolation(self):
        for low,high,passed in ((20,21,True),(20,22,False),
                (20*2**50,21*2**50-1,True),(20*2**50,21*2**50,True),(20*2**50,21*2**50+1,False)):
            values=[low]*4000;values[:3]=[high]*3;r=self.analyze(values)
            self.assertEqual(r['full_p999_ticks'],low)
            for row in r['blocks']:
                self.assertEqual(row['split']['index'],2000)
                self.assertEqual(row['split']['first_p999_ticks'],high)
                self.assertEqual(row['split']['remaining_p999_ticks'],low)
                self.assertEqual(frac(row['split']['ratio']),F(high,low))
                self.assertIs(row['split']['ratio_met'],passed)

    def test_dispersion_ratio_boundary_is_rational_without_float_rounding(self):
        for values,expected in (([F(1),F(5,4),F(1)],True),([F(1),F(5,4)+F(1,2**100),F(1)],False),([F(1),F(5,4)-F(1,2**100),F(1)],True)):
            ratio,met=stability._ratio(values,F(5,4))
            self.assertEqual(ratio,max(values)/min(values));self.assertIs(met,expected)
        self.assertEqual(stability._ratio([F(0),F(1)],F(5,4)),(None,None))
        self.assertEqual(stability._ratio([None,F(1)],F(5,4)),(None,None))

    def test_uint64_distinctions_and_large_fraction_strings_never_use_float(self):
        low=2**64-3;high=2**64-1;values=[low]*4000;values[:3]=[high]*3
        r=self.analyze(values)
        self.assertEqual(r['full_p999_ticks'],low);self.assertEqual(r['strict_exceedance_count'],3)
        for row in r['blocks']:self.assertEqual(frac(row['split']['ratio']),F(high,low))
        value=F(2**100+1,2**70+3);self.assertEqual(frac(stability._fraction(value)),value)
        from check_canonical import canonicalize
        self.assertEqual(json.loads(canonicalize(r)),r)

    def test_zero_dispersion_is_retained_and_never_repaired_to_positive(self):
        values=[1]*40000
        for i in range(999,len(values),1000):values[i]=2
        r=self.analyze(values,ell=1000)
        self.assertFalse(r['all_dispersion_positive'])
        self.assertIsNone(r['dispersion_sensitivity_ratio']);self.assertIsNone(r['dispersion_sensitivity_ratio_met'])
        self.assertEqual(frac(r['blocks'][1]['dispersion']['value']),0)
        self.assertEqual(r['blocks'][1]['dispersion']['status'],'DEFINED')
        self.assertFalse(r['blocks'][1]['dispersion']['positive'])

    def test_empty_tied_and_zero_quantiles_keep_undefined_results(self):
        for values in ([],[5]*2001,[0]*2001):
            r=self.analyze(values)
            self.assertEqual(r['strict_exceedance_count'],0)
            for row in r['blocks']:
                self.assertIsNone(row['dispersion']['value']);self.assertIsNone(row['dispersion']['positive'])
            self.assertIsNone(r['dispersion_sensitivity_ratio_met'])
        values=[0]*1999+[1,2];r=self.analyze(values)
        self.assertEqual(r['full_p999_ticks'],0);self.assertEqual(r['strict_exceedance_count'],2)
        self.assertFalse(r['all_split_quantiles_positive'])
        self.assertIsNone(r['all_split_ratios_met'])

    def test_twenty_block_requirement_is_exact_and_does_not_truncate_series(self):
        for n,expected in ((79,False),(80,True),(81,True)):
            r=self.analyze(list(range(1,n+1)),ell=2)
            self.assertEqual(r['blocks'][2]['minimum_count_met'],expected)
            self.assertEqual(r['sample_count'],n)
        r=self.analyze([1,2],ell=4)
        self.assertEqual([x['minimum_count_met'] for x in r['blocks']],[False]*3)
        self.assertEqual(r['blocks'][1]['dispersion']['window_count'],0)
        self.assertIsNone(r['blocks'][1]['split']['first_p999_ticks'])
        self.assertEqual(r['blocks'][1]['split']['remaining_p999_ticks'],2)

    def test_known_zero_quantile_stays_nonpositive_with_empty_or_unresolved_splits(self):
        for ell in (2,None):
            r=self.analyze([0],ell=ell)
            self.assertFalse(r['all_split_quantiles_positive'])
            for row in r['blocks']:
                self.assertFalse(row['split']['quantiles_positive'])
                self.assertIsNone(row['split']['first_p999_ticks'])
                self.assertIsNone(row['split']['ratio'])

    def test_inverse_ecdf_rank_and_strict_tie_boundaries(self):
        for n,q,k in ((999,999,0),(1000,999,1),(1001,1000,1)):
            r=self.analyze(list(range(1,n+1)))
            self.assertEqual(r['full_p999_ticks'],q);self.assertEqual(r['strict_exceedance_count'],k)
        tied=self.analyze([1]*998+[2]*2)
        self.assertEqual(tied['full_p999_ticks'],2);self.assertEqual(tied['strict_exceedance_count'],0)

    def test_undefined_global_length_does_not_choose_a_local_length_or_omit_rows(self):
        r=self.analyze(list(range(1,2002)),ell=None)
        self.assertEqual([x['length_role'] for x in r['blocks']],['HALF','BASE','DOUBLE'])
        self.assertTrue(all(x['block_events'] is None for x in r['blocks']))
        self.assertIsNone(r['all_minimum_counts_met'])
        self.assertIsNone(r['all_dispersion_positive'])
        self.assertFalse(r['global_horizon_population_verified'])

    def test_chronological_digest_and_input_snapshot_are_deterministic(self):
        values=list(range(1,2002));original=values.copy();a=self.analyze(values);b=self.analyze(tuple(values))
        self.assertEqual(a,b);self.assertEqual(values,original)
        self.assertEqual(a,self.analyze(array.array('Q',values)))
        digest=hashlib.sha256(b'D402-PILOT-STABILITY-U64BE-v1\0'+struct.pack('>Q',len(values)))
        for v in values:digest.update(struct.pack('>Q',v))
        self.assertEqual(a['ordered_integer_latency_sha256'],digest.hexdigest())
        c=self.analyze(list(reversed(values)))
        self.assertNotEqual(a['ordered_integer_latency_sha256'],c['ordered_integer_latency_sha256'])
        self.assertEqual(a['full_p999_ticks'],c['full_p999_ticks'])

    def test_invalid_lossy_ticks_counts_lengths_and_deadlines_are_rejected(self):
        for values in ([True],[1.0],[-1],[2**64],array.array('I',[1]),iter([1])):
            with self.subTest(values=values),self.assertRaises(stability.Error):self.analyze(values)
        for ell in (True,0,1,3,-2,2.0,2**63):
            with self.subTest(ell=ell),self.assertRaises(stability.Error):self.analyze([1],ell=ell)
        for cap in (0,True,1.0,2**63):
            with self.subTest(cap=cap),self.assertRaises(stability.Error):self.analyze([1],maximum_samples=cap)
        with self.assertRaises(stability.Error):self.analyze([1,2],maximum_samples=1)
        with self.assertRaises(stability.Error):self.analyze([1],deadline_ns=1)

    def test_expiry_inside_dispersion_preserves_input_and_returns_no_partial_result(self):
        bits=bytearray([0,1]*10000);before=bits.copy();real=stability._before;calls=0
        def stop(deadline):
            nonlocal calls
            calls+=1
            if calls==3:raise stability.Error('synthetic fixed deadline expired')
            real(deadline)
        with patch.object(stability,'_before',side_effect=stop):
            with self.assertRaisesRegex(stability.Error,'deadline expired'):stability._dispersion(bits,len(bits),sum(bits),10,time.monotonic_ns()+10**9)
        self.assertEqual(bits,before)

    def test_selector_and_every_accepted_binding_must_match_exact_bytes(self):
        for member in ('selector',*stability.APPROVAL_MEMBERS):
            with self.subTest(member=member),tempfile.TemporaryDirectory(dir=ROOT/'build') as temp:
                root=Path(temp);selector=json.loads((stability.ROOT/stability.SELECTOR).read_bytes())
                names=[stability.SELECTOR]+[selector[m]['path'] for m in stability.APPROVAL_MEMBERS]
                for name in names:
                    p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((stability.ROOT/name).read_bytes())
                selected=root/(stability.SELECTOR if member=='selector' else selector[member]['path'])
                with patch.object(stability,'ROOT',root):
                    self.analyze([1]);selected.write_bytes(selected.read_bytes()+b' ')
                    with self.assertRaises(stability.Error):self.analyze([1])

    def test_schema_accepts_defined_zero_and_unresolved_and_rejects_authority_mutants(self):
        from jsonschema import Draft202012Validator
        schema=json.loads((ROOT/'config/schemas/stage18-pilot-stability-v1.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
        for values,ell in (([],2),([0],2),([0],None),([1]*2001,2),(list(range(2001)),2),(list(range(2001)),None)):
            validator.validate(self.analyze(values,ell=ell))
        report=self.analyze(list(range(1,2002)))
        for mutate in (lambda r:r.update(execution_authority=True),lambda r:r.update(execution_authority=0),lambda r:r.update(global_horizon_population_verified=True),
                lambda r:r.update(dispersion_ratio_limit=stability._fraction(F(3,2))),
                lambda r:r['blocks'][0]['dispersion']['value'].update(denominator_decimal='0'),
                lambda r:r['blocks'].reverse(),lambda r:r['blocks'].pop(),
                lambda r:r['blocks'][0].update(extra=True)):
            changed=copy.deepcopy(report);mutate(changed)
            self.assertTrue(list(validator.iter_errors(changed)))

    def test_no_stage17_cap_change_or_scientific_authority_is_inferred(self):
        import stage17_s180_tail_numerics_v1 as old
        r=self.analyze([1],maximum_samples=old.MAX_SAMPLES+1,ell=2**63-2)
        self.assertEqual(r['declared_maximum_samples'],old.MAX_SAMPLES+1)
        self.assertEqual(r['blocks'][2]['block_events'],2**64-4)
        self.assertEqual(old.MAX_SAMPLES,(5011713+1)//2)
        for name in stability.UNQUALIFIED_FIELDS:self.assertIs(r[name],False,name)
        self.assertTrue(r['diagnostic_not_confidence_interval'])


if __name__=='__main__':unittest.main()
