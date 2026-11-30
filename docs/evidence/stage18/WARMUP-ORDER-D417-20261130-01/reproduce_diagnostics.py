"""Synthetic D417 software proof; no research data, source bank or stand."""
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_warmup_order_v1 import setup_fixture,deadline
import stage18_pilot_warmup_order_v1 as diagnostics


def main():
    declaration,population,reports,candidate=setup_fixture()
    kwargs=dict(declaration=declaration,population=population,reports=reports,candidate=candidate)
    baseline=diagnostics.analyze(**kwargs,deadline_ns=deadline())
    low=copy.deepcopy(reports);capture=next(c for c in declaration['captures'] if c['measurement_ns']==200*10**9)
    low[capture['run_id']]=population.analyze_run(capture['execution_ordinal'],list(range(1,1001)),maximum_samples=10000,deadline_ns=deadline())
    low_candidate=population.candidate(low,deadline_ns=deadline())
    longer=diagnostics.analyze(**dict(kwargs,reports=low,candidate=low_candidate),deadline_ns=deadline())
    empty=copy.deepcopy(reports)
    for capture,values in zip(declaration['captures'][:2],([0],[]),strict=True):
        empty[capture['run_id']]=population.analyze_run(capture['execution_ordinal'],values,maximum_samples=10000,deadline_ns=deadline())
    empty_candidate=population.candidate(empty,deadline_ns=deadline())
    undefined=diagnostics.analyze(**dict(kwargs,reports=empty,candidate=empty_candidate),deadline_ns=deadline())
    raw=(ROOT/'tools/stage18_pilot_warmup_order_v1.py').read_bytes()
    result=dict(schema_version='cpu-prefetch-stage18-warmup-order-software-proof/1',
        data_kind='SYNTHETIC_INTEGER_TRACES_AND_DECLARATIONS_ONLY',
        population_fixture='IDENTICAL_TRACE_COPIED_FOR_MEMBERSHIP_NOT_EMPIRICAL_REPLICATION',
        implementation_sha256=hashlib.sha256(raw).hexdigest(),baseline=baseline,longer_warmup=longer,undefined=undefined,
        research_data_read=False,source_generation_performed=False,stand_commands_issued=False,
        research_measurements=0,operational_window_started=False,raw_validity_established=False,
        whole_process_resources_qualified=False,whole_runtime_eta_qualified=False,execution_authority=False,phase18_authority=False)
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':main()
