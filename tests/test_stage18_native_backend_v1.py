"""D439 SOFTWARE composition: real IPC/sources/maps, scripted worker/recovery."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tests')]
import stage18_pilot_layout_v1 as layout
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_native_source_channel_v1 import fixture as source_fixture


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--native', type=Path, required=True)
    parser.add_argument('--profile', choices=('full', 'encoded-sanitizer', 'publication-thread'), default='full')
    parser.add_argument('--demo',action='store_true')
    args = parser.parse_args()
    if args.demo and args.profile == 'publication-thread':
        parser.error('publication-thread is the fixed encoded full-profile cold prefix only')
    publication_thread_cases = (
        'NativeBackendSoftware.EncodedPrefixUsesDurableClosedNativeOutputs',
        'NativeDirectoryEncodedSoftware.ControllerThreadPublishesSixOriginalsThenCheckpointAndLedger',
        'NativeDirectoryEncodedSoftware.StrictFactoryRetainsForeignThreadFailureAndUnderlyingDiagnostic')
    native = args.native.resolve(strict=True)
    if args.demo:
        import stage18_demo_input_v1 as demo_inputs
        from test_stage18_demo_input_v1 import fixture as demo_declared
        declaration=demo_inputs.build(**demo_declared(),deadline_ns=time.monotonic_ns()+120*10**9)
    else:declaration = layout.inputs.build(**declared(), deadline_ns=time.monotonic_ns() + 120 * 10**9)
    request = source_fixture(args.demo)
    encoded = layout.archive.canonical(dict(request=request, declaration=declaration))
    assert len(encoded) <= 64 * 1024**2
    with tempfile.TemporaryDirectory(prefix='stage18-d439-software-backend-') as temp:
        path = Path(temp) / 'family.json'
        path.write_bytes(encoded)
        env = os.environ.copy()
        env['GTEST_FILTER'] = ('NativeDemoBackendSoftware.*' if args.demo else
            '-NativeDemoBackendSoftware.*:NativeBackendSoftware.FullScripted1440MatrixUsesFortyEightContextsAndSixteenPlots'
            if args.profile == 'encoded-sanitizer' else '-NativeDemoBackendSoftware.*')
        if args.profile == 'publication-thread':
            env['GTEST_FILTER'] = ':'.join(publication_thread_cases)
        env['CPU_PREFETCH_STAGE18_SOFTWARE_NATIVE_BACKEND_REQUEST'] = str(path)
        result = subprocess.run([str(native)], env=env, capture_output=True, timeout=600)
    sys.stderr.buffer.write(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError('native SOFTWARE composed backend checks failed')
    passed = re.search(rb'\[  PASSED  \] ([0-9]+) tests?\.', result.stdout)
    assert passed is not None
    if args.profile == 'publication-thread':
        assert int(passed.group(1)) == len(publication_thread_cases)
        for case in publication_thread_cases:
            assert ('[       OK ] ' + case).encode() in result.stdout, case
        print(json.dumps(dict(data_kind='SOFTWARE_COLD_PUBLICATION_THREAD_COMPOSITION_ONLY',
            native_image_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
            fixture_sha256=hashlib.sha256(encoded).hexdigest(), native_cases=3,
            verification_profile='publication-thread', exact_cases=list(publication_thread_cases),
            actual_encoded_journal=True, actual_directory_sink=True,
            strict_default_foreign_thread_rejected=True, serialized_controller_publication_checked=True,
            six_constructed_original_payloads=True, checkpoint_and_ledger_on_owner=True,
            durable_closed_original_bytes_checked=True, worker_returns_scripted=True,
            native_capture_executed=False, hardware_access_performed=False,
            operational_window_started=False, scientific_measurements=0,
            execution_authority=False, phase18_authority=False), sort_keys=True))
        return
    assert int(passed.group(1)) == (8 if args.demo else 28 if args.profile == 'encoded-sanitizer' else 29)
    required_cases = [b'EncodedFullScriptedMatrixRetainsAll1440UnresolvedOutcomes',
                      b'EncodedPrefixUsesDurableClosedNativeOutputs',
                      b'ControllerThreadPublishesSixOriginalsThenCheckpointAndLedger',
                      b'StrictFactoryRetainsForeignThreadFailureAndUnderlyingDiagnostic']
    if args.demo:required_cases=[b'All360UnresolvedCapturesHaveTwelveContextsFourPlots',b'ReportedLowFailRemainsFailAcrossCompleteMatrix']
    elif args.profile == 'full':
        required_cases.append(b'FullScripted1440MatrixUsesFortyEightContextsAndSixteenPlots')
    for required in required_cases:
        assert required in result.stdout, 'complete composition checks must not be filtered away'
    validator = Draft202012Validator(json.loads(
        (ROOT / 'config/schemas/stage18-native-session-ledger-v1.schema.json').read_bytes()))
    encoded_validator = Draft202012Validator(json.loads(
        (ROOT / 'config/schemas/stage18-native-session-ledger-v2.schema.json').read_bytes()))
    demo_validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-demo-native-session-ledger-v1.schema.json').read_bytes()))
    packet_types = set()
    prefix = b'STAGE18_NATIVE_PACKET '
    for line in result.stdout.splitlines():
        if line.startswith(prefix):
            raw = line[len(prefix):]
            packet = json.loads(raw)
            assert layout.archive.canonical(packet) == raw
            (demo_validator if args.demo else encoded_validator if packet['schema_version']=='cpu-prefetch-stage18-native-session-ledger/2' else validator).validate(packet)
            packet_types.add(packet['schema_version'])
    expected={'cpu-prefetch-stage18-native-attempt/1',
                            'cpu-prefetch-stage18-native-capture-record/1',
                            'cpu-prefetch-stage18-native-session-ledger/1',
                            'cpu-prefetch-stage18-native-session-ledger/2'}
    assert packet_types == ({'cpu-prefetch-stage18-demo-native-session-ledger/1'} if args.demo else expected)
    print(json.dumps(dict(
        data_kind='SOFTWARE_NATIVE_SESSION_COMPOSITION_ONLY',
        native_image_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
        fixture_sha256=hashlib.sha256(encoded).hexdigest(), native_cases=int(passed.group(1)),
        actual_attempt_capture_ledger_schema_validated=not args.demo,
        actual_demo_ledger_schema_validated=args.demo,
        verification_profile='demo' if args.demo else args.profile,
        complete_encoded_script_captures=360 if args.demo else 1440,
        complete_legacy_script_captures=1440 if not args.demo and args.profile=='full' else 0,
        encoded_session_checked=True, real_sealed_source_loading=True,
        real_local_credential_ipc=True, real_context_mappings=True,
        worker_returns_scripted=True, memory_placement_observations_scripted=True,
        recovery_scripted=True, artifact_sink_memory_only=args.demo,
        durable_disk_prefix_checked=not args.demo, original_writer_aliases_checked_before_ack=not args.demo,
        custody_receipts_scripted=True,
        native_capture_executed=False, hardware_access_performed=False,
        host_binding_authenticated=False, final_custody_verified=False,
        native_process_exit_verified=False, operational_window_started=False,
        scientific_measurements=0, execution_authority=False, phase18_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
