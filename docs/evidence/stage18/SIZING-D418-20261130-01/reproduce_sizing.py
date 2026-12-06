"""D418 synthetic software proof; no raw research data or scientific sources."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_sizing_v1 import fixture,deadline
import stage18_pilot_sizing_v1 as sizing


def summary(report):
    return dict(status=report['status'],undefined_quantile_cells=report['undefined_quantile_cells'],
        provisional_counts=report['provisional_counts'],families=[dict(family=f['family'],family_width=f['family_width'],
            sensitivity_met=f['sensitivity_met'],worst_candidate_count=f['worst_candidate_count'],subsets=[dict(
                subset=r['subset'],status=r['status'],bootstrap_replicates_evaluated=r['bootstrap_replicates_evaluated'],
                zero_standard_error_columns=r['zero_standard_error_columns']) for r in f['subsets']]) for f in report['families']])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);args=parser.parse_args()
    path=args.native.resolve();raw=path.read_bytes();image=sizing.native.runtime.ImageBinding(path,len(raw),hashlib.sha256(raw).hexdigest())
    population=fixture();proof=sizing.describe(**population,image=image,deadline_ns=deadline())
    request=sizing.prepare(**population,deadline_ns=deadline());constant=copy.deepcopy(request)
    for block in constant['blocks']:block['p999_ticks']=constant['blocks'][0]['p999_ticks'].copy()
    constant_report=sizing.native._run(image,sizing.tail.inputs.archive.canonical(constant),deadline());sizing._validate(constant_report,constant,deadline())
    missing=copy.deepcopy(request);missing['blocks'][0]['p999_ticks'][0]=None;missing['blocks'][7]['p999_ticks'][179]=0
    missing_report=sizing.native._run(image,sizing.tail.inputs.archive.canonical(missing),deadline());sizing._validate(missing_report,missing,deadline())
    semantic=copy.deepcopy(proof['native_report']);semantic.pop('native_request_sha256')
    print(json.dumps(dict(schema_version='cpu-prefetch-stage18-sizing-reproduction/1',
        data_kind='SYNTHETIC_SCALED_INTEGER_LATENCY_REPORTS_ONLY',
        synthetic_reports_are_not_empirical_replicates=True,complete_bound_numerical_proof=proof,
        native_only_control_mutants_not_parent_provenance=dict(constant=summary(constant_report),empty=summary(missing_report)),
        semantic_positive_report_sha256=sizing.tail._sha(semantic),
        parent_implementation_sha256=hashlib.sha256((ROOT/'tools/stage18_pilot_sizing_v1.py').read_bytes()).hexdigest(),
        native_implementation_sha256=hashlib.sha256((ROOT/'src/analysis/stage18_pilot_sizing.cpp').read_bytes()).hexdigest(),
        native_image_sha256=image.sha256,native_image_size_bytes=image.size_bytes,
        research_data_read=False,source_generation_performed=False,stand_commands_issued=False,
        research_measurements=0,operational_window_started=False,execution_authority=False,phase18_authority=False),indent=2,sort_keys=True))


if __name__=='__main__':main()
