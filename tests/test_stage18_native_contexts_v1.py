"""Shared mappings and sealed synthetic sources; scripted workers and one real failed checkpoint."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import struct
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tests')]
import stage18_pilot_layout_v1 as layout
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_layout_v1 import fixture as requested


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--native', type=Path, required=True)
    parser.add_argument('--demo',action='store_true')
    args = parser.parse_args()
    deadline = time.monotonic_ns() + 120 * 10**9
    if args.demo:
        import stage18_demo_input_v1 as demo
        from test_stage18_demo_input_v1 import fixture as demo_fixture
        selected=demo_fixture()
        selected['declaration_id']='SOFTWARE-DEMO-HARDWARE-0'
        declaration=demo.build(**selected,deadline_ns=deadline)
    else:declaration = layout.inputs.build(**declared(), deadline_ns=deadline)
    ceiling = layout.prepare(declaration, **requested(declaration), deadline_ns=deadline)
    bindings = []
    # Explicit metadata-only counts; no accepted generator or source files.
    for s in declaration['schedules']:
        bindings.append(dict(source_ordinal=s['source_ordinal'], artifact_id=s['artifact_id'],
            namespace_id=s['namespace_id'], canonical_sha256=hashlib.sha256(struct.pack('>QQ',s['origin_ticks']+1,s['origin_ticks']+2)).hexdigest(), offered_count=2,
            size_bytes=16, origin_ticks=s['origin_ticks'], horizon_ticks=s['horizon_ticks']))
    request = dict(schema_version='cpu-prefetch-stage18-exact-demo-family-input/1' if args.demo else 'cpu-prefetch-stage18-exact-pilot-family-input/1',
        capacity_policy='TIGHT_EXACT_COUNTS_V1', ceiling_request=ceiling,
        source_bank_report_sha256='a' * 64, source_bindings=bindings)
    encoded = layout.archive.canonical(dict(request=request,declaration=declaration))
    with tempfile.TemporaryDirectory(prefix='stage18-d432-software-context-') as temp:
        path = Path(temp) / 'metadata.json'
        path.write_bytes(encoded)
        env = os.environ.copy()
        env['CPU_PREFETCH_STAGE18_SOFTWARE_CONTEXT_REQUEST'] = str(path)
        result = subprocess.run([str(args.native.resolve(strict=True))], env=env,
            capture_output=True, timeout=300)
    sys.stderr.buffer.write(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError('native SOFTWARE context checks failed')
    assert b'[  PASSED  ] 20 tests.' in result.stdout
    print(json.dumps(dict(data_kind='REAL_SHARED_MAPPINGS_AND_SEALED_TWO_EVENT_SOURCES_WITH_SCRIPTED_WORKERS',
        native_image_sha256=hashlib.sha256(args.native.read_bytes()).hexdigest(),
        request_sha256=hashlib.sha256(encoded).hexdigest(), native_cases=20,
        captures_in_complete_script=len(declaration['captures']), plots_in_complete_script=len(declaration['whole_plots']),
        exact_native_definitions_checked=True, memory_placement_observations_constructed=True, worker_successes_scripted=True, real_worker_failed_checkpoint_exercised=True, raw_boundary_clock_observations_per_complete_matrix=2*len(declaration['captures'])+4*len(declaration['shared_contexts']), raw_clock_fault_cases=6,
        accepted_generation_verified=False, constructed_original_source_payloads_loaded=True,
        native_capture_envelope_executed=False, durable_archive_custody_verified=False,
        physical_restoration_verified=False, whole_process_memory_qualified=False,
        research_measurements=0, stand_commands=0, operational_window_started=False,
        execution_authority=False, phase18_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
