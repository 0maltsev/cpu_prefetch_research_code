"""Reproduce numerical D416 software evidence; no stand or research inputs."""
import array
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_tail_v1 as tail
from test_stage18_pilot_tail_v1 import PopulationTests,deadline


def main():
    PopulationTests.setUpClass();fixture=PopulationTests
    candidate=fixture.candidate.report();first=fixture.population.required_run_ids()[0]
    stability=fixture.population.stability(0,fixture.values,tail_report=fixture.reports[first],
        candidate=fixture.candidate,deadline_ns=deadline())
    reports=copy.deepcopy(fixture.reports);last=fixture.declaration['captures'][-1]['run_id']
    reports[last]=fixture.population.analyze_run(1439,[7]*4001,maximum_samples=10000,deadline_ns=deadline())
    unresolved=fixture.population.candidate(reports,deadline_ns=deadline()).report()
    above_cap=tail.analyze(array.array('Q',[7])*(tail.conventions.MAX_SAMPLES+1),
        maximum_samples=tail.conventions.MAX_SAMPLES+1,deadline_ns=deadline())
    values=array.array('Q',[1])*200001
    for i in range(999,len(values),1000):values[i]=2
    periodic=tail.analyze(values,maximum_samples=len(values),deadline_ns=deadline())
    source=(ROOT/'tools/stage18_pilot_tail_v1.py').read_bytes()
    result=dict(schema_version='cpu-prefetch-stage18-tail-software-proof/1',
        data_kind='SYNTHETIC_INTEGER_SEQUENCES_ONLY',population_fixture='IDENTICAL_SYNTHETIC_TRACE_COPIED_FOR_MEMBERSHIP_NOT_EMPIRICAL_REPLICATION',
        implementation_sha256=hashlib.sha256(source).hexdigest(),declaration_sha256=tail._sha(fixture.declaration),
        complete_population=candidate,complete_population_sha256=tail._sha(candidate),
        bound_stability=stability,one_undefined_population=unresolved,
        actual_above_s180_cap_samples=above_cap['raw_accepted_count'],old_s180_cap=tail.conventions.MAX_SAMPLES,
        above_cap_complete_tail_sha256=tail._sha(above_cap),
        periodic_sample_count=periodic['raw_accepted_count'],periodic_primary_tail=periodic['primary_tail'],
        periodic_tail_sha256=tail._sha(periodic),
        research_data_read=False,research_measurements=0,stand_commands_issued=False,
        raw_validity_established=False,whole_process_resources_qualified=False,whole_runtime_eta_qualified=False,
        operational_window_started=False,execution_authority=False,phase18_authority=False)
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':main()
