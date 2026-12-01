"""Fixed hardware adapter with test-linked CPUID/MSR syscalls; no stand or experiment."""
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
    settings = requested(declaration)
    for row in settings["capture_requests"]:
        for value in row["hardware"]["declared_prestate"]:
            value["value"] = 0x1200 + value["cpu"] * 16
    ceiling = layout.prepare(declaration, **settings, deadline_ns=deadline)
    bindings = []
    # Explicit metadata-only counts; no accepted generator or source files.
    for s in declaration['schedules']:
        bindings.append(dict(source_ordinal=s['source_ordinal'], artifact_id=s['artifact_id'],
            namespace_id=s['namespace_id'], canonical_sha256='b' * 64, offered_count=2,
            size_bytes=16, origin_ticks=s['origin_ticks'], horizon_ticks=s['horizon_ticks']))
    request = dict(schema_version='cpu-prefetch-stage18-exact-demo-family-input/1' if args.demo else 'cpu-prefetch-stage18-exact-pilot-family-input/1',
        capacity_policy='TIGHT_EXACT_COUNTS_V1', ceiling_request=ceiling,
        source_bank_report_sha256='a' * 64, source_bindings=bindings)
    encoded = layout.archive.canonical(request)
    with tempfile.TemporaryDirectory(prefix='stage18-d431-software-hardware-') as temp:
        path = Path(temp) / 'metadata.json'
        path.write_bytes(encoded)
        env = os.environ.copy()
        env['CPU_PREFETCH_STAGE18_SOFTWARE_HARDWARE_REQUEST'] = str(path)
        try:
            result = subprocess.run([str(args.native.resolve(strict=True))], env=env,
                capture_output=True, timeout=240)
        except subprocess.TimeoutExpired as error:
            sys.stderr.buffer.write((error.stdout or b'') + (error.stderr or b''))
            raise
    sys.stderr.buffer.write(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError('native SOFTWARE hardware checks failed')
    assert b'[  PASSED  ] 38 tests.' in result.stdout
    print(json.dumps(dict(data_kind='FIXED_LINUX_HARDWARE_ADAPTER_WITH_LINK_WRAPPED_CPUID_AND_MSR_IO',
        native_image_sha256=hashlib.sha256(args.native.read_bytes()).hexdigest(),
        request_sha256=hashlib.sha256(encoded).hexdigest(), native_cases=38,
        native_definitions_bound=len(declaration['captures']), plots_in_complete_script=len(declaration['whole_plots']),
        exact_native_definitions_checked=True, syscalls_link_wrapped=True, hardware_observations_constructed=True,
        recovery_profile='BASELINE_H0_THEN_APPLY', recovery_clocks_and_sleep_constructed=True,
        accepted_generation_verified=False, original_source_payloads_loaded=False,
        native_capture_envelope_executed=False, durable_archive_custody_verified=False,
        physical_restoration_verified=False, whole_process_memory_qualified=False,
        research_measurements=0, stand_commands=0, operational_window_started=False,
        execution_authority=False, phase18_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
