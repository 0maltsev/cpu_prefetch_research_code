"""Deterministic synthetic examples; never research inputs or qualification."""
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_pilot_stability_v1 as stability
from jsonschema import Draft202012Validator


def cases():
    # Three high values are enough to move each first-split p999 while the
    # complete-run inverse ECDF remains at the baseline. Other predicates can
    # remain false: these cases demonstrate one condition, not overall passing.
    for label,low,high in (('split-ratio-exact-limit',20,21),
            ('split-ratio-one-tick-above-limit',20*2**50,21*2**50+1)):
        values=[low]*4000;values[:3]=[high]*3
        yield label,dict(count=4000,baseline_ticks=low,first_three_ticks=high,ell=2),values
    values=[1]*40000
    for i in range(999,40000,1000):values[i]=2
    yield 'defined-zero-dispersion',dict(count=40000,baseline_ticks=1,period=1000,phase=999,tail_ticks=2,ell=1000),values
    yield 'unresolved-global-length-known-zero',dict(values=[0],ell=None),[0]
    yield 'insufficient-count',dict(values=[1,2],ell=64),[1,2]
    yield 'empty-series',dict(values=[],ell=2),[]


def main():
    schema=json.loads((ROOT/'config/schemas/stage18-pilot-stability-v1.schema.json').read_bytes())
    Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
    examples=[]
    for label,descriptor,values in cases():
        result=stability.analyze(values,ell=descriptor['ell'],maximum_samples=max(1,len(values)),deadline_ns=time.monotonic_ns()+60*10**9)
        validator.validate(result)
        assert all(result[k] is False for k in stability.UNQUALIFIED_FIELDS)
        examples.append(dict(case=label,input_descriptor=descriptor,result=result))
    print(json.dumps(dict(schema_version='cpu-prefetch-stage18-stability-software-examples/1',data_kind='SYNTHETIC_SOFTWARE_ONLY',
        method_implementation_sha256=hashlib.sha256((ROOT/'tools/stage18_pilot_stability_v1.py').read_bytes()).hexdigest(),
        schema_sha256=hashlib.sha256((ROOT/'config/schemas/stage18-pilot-stability-v1.schema.json').read_bytes()).hexdigest(),
        examples=examples,new_research_measurements=0,raw_observations_read=False,
        production_scalability_qualified=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))


if __name__=='__main__':main()
