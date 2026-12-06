"""Offline D427 integrity verifier; no capture, hardware or stand access."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent


def read(name):
    return json.loads((PACKET / name).read_bytes())


def main():
    manifest = read('evidence-manifest.json')
    bindings = read('source-bindings.json')
    docs = read('document-scope.json')
    assert len({v['path'] for v in manifest['files']}) == len(manifest['files'])
    assert bindings['base_revision'] == 'a977b39'
    assert len(bindings['preserved_files']) == 107
    assert bindings['existing_production_components_modified'] is False
    for row in [*manifest['files'], *bindings['preserved_files'], *docs['preexisting_documents']]:
        p = ROOT / row['path']
        assert p.resolve().is_relative_to(ROOT)
        raw = p.read_bytes()
        assert len(raw) == row['size_bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256'], row['path']
    assert read('before.json')['native_stage18_session_api_absent_at_base'] is True
    for config in ('normal', 'sanitizer'):
        checks = read(config + '-completion.json')['checks']
        assert len(checks) == 2 and all(c['exit_code'] == 0 for c in checks)
        log = (PACKET / (config + '-tests.log')).read_text()
        assert '100% tests passed, 0 tests failed out of 30' in log
        assert '[  PASSED  ] 17 tests.' in log
        proof = read(config + '-session-proof.json')
        assert proof['data_kind'] == 'SCRIPTED_NATIVE_SESSION_CONTROL_FLOW_ONLY'
        assert (proof['native_cases'], proof['captures_in_complete_script'], proof['plots_in_complete_script']) == (17, 1440, 16)
        assert proof['scripted_clock'] is proof['exact_native_definitions_checked'] is True
        for k in ('accepted_generation_verified', 'original_source_payloads_loaded',
            'native_capture_envelope_executed', 'durable_archive_custody_verified',
            'physical_restoration_verified', 'whole_process_memory_qualified',
            'operational_window_started', 'execution_authority', 'phase18_authority'):
            assert proof[k] is False, k
        assert proof['research_measurements'] == proof['stand_commands'] == 0
    assert read('normal-session-proof.json')['request_sha256'] == read('sanitizer-session-proof.json')['request_sha256']
    assert read('static-analysis-completion.json')['exit_code'] == 0
    assert read('repository-checks-completion.json')['exit_code'] == 0
    assert '479 implementation Draft 2020-12 schemas' in (PACKET / 'repository-checks.log').read_text()
    assert '17 FAILED TESTS' in (PACKET / 'second-tests.log').read_text()
    assert docs['baseline_revision'] == 'a977b39' and docs['global_exit_code'] == 1
    assert docs['preexisting_missing_links'] == 17 and len(docs['preexisting_documents']) == 8
    assert len(docs['changed_documents']) == 6 and not docs['changed_document_link_failures']
    v = read('verification.json')
    assert all(c['exit_code'] == 0 for c in v['final_checks'])
    assert v['independent_agent_review_performed'] is False
    assert v['research_measurements'] == v['stand_commands'] == 0
    assert not v['review']['unresolved_implementation_findings']
    tree = ast.parse((ROOT / 'tests/test_stage18_native_session_v1.py').read_bytes())
    assert not any(isinstance(n, ast.Attribute) and n.attr == 'sleep' for n in ast.walk(tree))
    print(json.dumps(dict(status='PASS', bound_files=len(manifest['files']),
        preserved_files=107, registered_checks_per_build=30, native_session_cases=17,
        research_measurements=0, stand_commands=0, operational_window_started=False,
        execution_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
