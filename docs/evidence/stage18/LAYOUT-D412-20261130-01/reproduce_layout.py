"""Compact real-native proof from synthetic metadata; no source payloads."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_input_v1 as inputs
import stage18_pilot_layout_v1 as layout
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_layout_v1 import fixture as requested


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--native',required=True,type=Path)
    args=parser.parse_args();native=args.native.resolve();raw=native.read_bytes()
    image=layout.runtime.ImageBinding(native,len(raw),hashlib.sha256(raw).hexdigest())
    deadline=time.monotonic_ns()+90*10**9
    declaration=inputs.build(**declared(),deadline_ns=deadline)
    requests=requested(declaration)
    request=layout.prepare(declaration,**requests,deadline_ns=deadline)
    proof=layout.describe(declaration,**requests,image=image,deadline_ns=deadline)
    report=proof['report'];totals=[r['expected_layout']['total_mapping_bytes'] for r in report['captures']]
    shared=sum(r['records_bytes']+r['queues_bytes'] for r in report['contexts'])
    private_peak=max(r['expected_layout']['total_mapping_bytes']-sum(r['expected_layout']['region_bytes'][7:])
                     for r in report['captures'])
    print(json.dumps(dict(schema_version='cpu-prefetch-stage18-native-layout-software-proof/1',
        status='SYNTHETIC_COMPLETE_MATRIX_NATIVE_COMPUTATION_PASS',
        declaration_sha256=layout.sha(declaration),native_request_sha256=layout.sha(request),
        native_request_bytes=len(layout.archive.canonical(request)),native_report_sha256=layout.sha(report),
        native_image_size_bytes=image.size_bytes,native_image_sha256=image.sha256,
        contexts=len(report['contexts']),captures=len(report['captures']),blocks=8,
        source_slots=288,consumers_per_source=10,source_count_basis=report['source_count_basis'],
        synthetic_capture_mapping_min_bytes=min(totals),synthetic_capture_mapping_max_bytes=max(totals),
        synthetic_persistent_shared_bytes=shared,synthetic_mapping_peak_if_all_contexts_retained_bytes=shared+private_peak,
        whole_process_memory_qualified=False,actual_source_counts_bound=False,physical_sources_generated=False,
        randomization_provenance_verified=False,native_layouts_computed=True,hardware_observation_performed=False,
        whole_operational_eta_qualified=False,stand_commands_issued=False,research_data_read=False,
        new_research_measurements=0,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))


if __name__=='__main__':main()
