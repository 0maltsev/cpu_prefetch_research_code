"""Native session control-flow checks; metadata/scripted callbacks, no experiments."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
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
    args = parser.parse_args()
    deadline = time.monotonic_ns() + 120 * 10**9
    declaration = layout.inputs.build(**declared(), deadline_ns=deadline)
    ceiling = layout.prepare(declaration, **requested(declaration), deadline_ns=deadline)
    bindings = []
    # Explicit metadata-only counts; no accepted generator or source files.
    for s in declaration['schedules']:
        bindings.append(dict(source_ordinal=s['source_ordinal'], artifact_id=s['artifact_id'],
            namespace_id=s['namespace_id'], canonical_sha256='b' * 64, offered_count=2,
            size_bytes=16, origin_ticks=s['origin_ticks'], horizon_ticks=s['horizon_ticks']))
    request = dict(schema_version='cpu-prefetch-stage18-exact-pilot-family-input/1',
        capacity_policy='TIGHT_EXACT_COUNTS_V1', ceiling_request=ceiling,
        source_bank_report_sha256='a' * 64, source_bindings=bindings)
    encoded = layout.archive.canonical(request)
    with tempfile.TemporaryDirectory(prefix='stage18-d427-software-session-') as temp:
        path = Path(temp) / 'metadata.json'
        path.write_bytes(encoded)
        env = os.environ.copy()
        env['CPU_PREFETCH_STAGE18_SOFTWARE_SESSION_REQUEST'] = str(path)
        result = subprocess.run([str(args.native.resolve(strict=True))], env=env,
            capture_output=True, timeout=90)
    sys.stderr.buffer.write(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError('native SOFTWARE controller checks failed')
    assert b'[  PASSED  ] 24 tests.' in result.stdout
    print(json.dumps(dict(data_kind='SCRIPTED_NATIVE_SESSION_CONTROL_FLOW_ONLY',
        native_image_sha256=hashlib.sha256(args.native.read_bytes()).hexdigest(),
        request_sha256=hashlib.sha256(encoded).hexdigest(), native_cases=24,
        captures_in_complete_script=1440, plots_in_complete_script=16,
        exact_native_definitions_checked=True, scripted_clock=True,
        capture_cannot_supply_primary_gate=True, validated_archive_feedback_required=True,
        accepted_generation_verified=False, original_source_payloads_loaded=False,
        native_capture_envelope_executed=False, durable_archive_custody_verified=False,
        physical_restoration_verified=False, whole_process_memory_qualified=False,
        research_measurements=0, stand_commands=0, operational_window_started=False,
        execution_authority=False, phase18_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
