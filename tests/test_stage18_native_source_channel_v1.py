"""Real sealed SOFTWARE source loading and IPC lifetime checks; no capture."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import time
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tests')]
import stage18_pilot_layout_v1 as layout
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_layout_v1 import fixture as requested


def fixture(demo=False):
    """All 288 hashes bind actual BE words in each declared source window."""
    deadline = time.monotonic_ns() + 120 * 10**9
    if demo:
        import stage18_demo_input_v1 as demo_inputs
        from test_stage18_demo_input_v1 import fixture as demo_declared
        declaration=demo_inputs.build(**demo_declared(),deadline_ns=deadline)
    else:declaration = layout.inputs.build(**declared(), deadline_ns=deadline)
    ceiling = layout.prepare(declaration, **requested(declaration), deadline_ns=deadline)
    bindings = []
    for source in declaration['schedules']:
        origin = source['origin_ticks']
        assert origin + 202 < source['horizon_ticks']
        payload = struct.pack('>QQ', origin + 101, origin + 202)
        bindings.append(dict(
            source_ordinal=source['source_ordinal'], artifact_id=source['artifact_id'],
            namespace_id=source['namespace_id'],
            canonical_sha256=hashlib.sha256(payload).hexdigest(), offered_count=2,
            size_bytes=len(payload), origin_ticks=origin,
            horizon_ticks=source['horizon_ticks']))
    assert len(bindings) == (72 if demo else 288)
    return dict(schema_version='cpu-prefetch-stage18-exact-demo-family-input/1' if demo else 'cpu-prefetch-stage18-exact-pilot-family-input/1',
                capacity_policy='TIGHT_EXACT_COUNTS_V1', ceiling_request=ceiling,
                source_bank_report_sha256='a' * 64, source_bindings=bindings)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--native', type=Path, required=True)
    parser.add_argument('--demo',action='store_true')
    args = parser.parse_args()
    native = args.native.resolve(strict=True)
    encoded = layout.archive.canonical(fixture(args.demo))
    assert len(encoded) <= 16 * 1024**2
    with tempfile.TemporaryDirectory(prefix='stage18-d438-software-source-') as temp:
        path = Path(temp) / 'family.json'
        path.write_bytes(encoded)
        env = os.environ.copy()
        env['CPU_PREFETCH_STAGE18_SOFTWARE_SOURCE_CHANNEL_REQUEST'] = str(path)
        # The full 1440-step SOFTWARE trace is much slower under ASan. This
        # finite harness budget does not change any original channel deadline.
        try:
            result = subprocess.run([str(native)], env=env, capture_output=True, timeout=240)
        except subprocess.TimeoutExpired as error:
            sys.stderr.buffer.write((error.stdout or b'') + (error.stderr or b''))
            raise
    sys.stderr.buffer.write(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError('native SOFTWARE source channel checks failed')
    passed = re.search(rb'\[  PASSED  \] ([0-9]+) tests?\.', result.stdout)
    assert passed is not None, 'native tests did not report passing cases'
    schema = json.loads((ROOT / 'config/schemas/stage18-source-channel-v1.schema.json').read_bytes())
    validator = Draft202012Validator(schema)
    packet_types = set()
    prefix = b'STAGE18_SOURCE_PACKET '
    for line in result.stdout.splitlines():
        if line.startswith(prefix):
            raw = line[len(prefix):]
            packet = json.loads(raw)
            assert layout.archive.canonical(packet) == raw
            validator.validate(packet)
            packet_types.add(packet['schema_version'])
    assert packet_types == {
        'cpu-prefetch-stage18-source-request/1', 'cpu-prefetch-stage18-source-offer/1',
        'cpu-prefetch-stage18-source-loaded/1', 'cpu-prefetch-stage18-source-released/1'}
    print(json.dumps(dict(
        data_kind='SOFTWARE_SEALED_SOURCE_CHANNEL_ONLY',
        native_image_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
        request_sha256=hashlib.sha256(encoded).hexdigest(),
        native_cases=int(passed.group(1)), real_sealed_be_source_payloads_loaded=True,
        actual_four_wire_packet_types_schema_validated=True,
        original_descriptors_closed_before_loaded=True,
        parent_release_required_before_return=True, native_capture_executed=False,
        hardware_observed=False, accepted_generation_verified=False,
        research_measurements=0, operational_window_started=False,
        execution_authority=False, phase18_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
