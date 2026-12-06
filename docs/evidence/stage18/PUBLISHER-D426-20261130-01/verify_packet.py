"""Offline D426 evidence integrity checks; no hardware or experiment dispatch."""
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
    assert len({r['path'] for r in manifest['files']}) == len(manifest['files'])
    for r in [*manifest['files'], *bindings['preserved_files'], *docs['preexisting_documents']]:
        p = ROOT / r['path']
        assert p.resolve().is_relative_to(ROOT)
        raw = p.read_bytes()
        assert len(raw) == r['size_bytes'] and hashlib.sha256(raw).hexdigest() == r['sha256'], r['path']
    assert bindings['base_revision'] == '34aeaaa'
    for r in bindings['deliberately_extended_components']:
        assert hashlib.sha256((ROOT / r['path']).read_bytes()).hexdigest() == r['current_sha256']
    assert bindings['legacy_s180_publication_prefix_identical'] is True
    assert read('before.json')['native_stage18_publisher_absent_at_base'] is True
    for name in ('normal', 'sanitizer'):
        assert all(r['exit_code'] == 0 for r in read(name + '-completion.json')['checks'])
        assert '100% tests passed, 0 tests failed out of 17' in (PACKET / (name + '-tests.log')).read_text()
        assert '100% tests passed, 0 tests failed out of 1' in (PACKET / (name + '-cross-language.log')).read_text()
    assert all(r['exit_code'] == 0 for r in read('cross-language-completion.json')['checks'])
    assert read('static-analysis-completion.json')['exit_code'] == 0
    assert read('repository-checks-completion.json')['exit_code'] == 0
    assert '479 implementation Draft 2020-12 schemas' in (PACKET / 'repository-checks.log').read_text()
    assert docs['preexisting_missing_links'] == 17 and len(docs['preexisting_documents']) == 8
    assert docs['baseline_revision'] == '34aeaaa' and docs['global_exit_code'] == 1
    assert len(docs['changed_documents']) == 6 and not docs['changed_document_link_failures']
    proof = read('native-proof.json')
    assert proof['data_kind'] == 'TEST_LINKED_NATIVE_PUBLICATION_BYTES_ONLY'
    assert proof['original_artifact_count'] == len(proof['artifacts']) == 6
    assert len({r['file_name'] for r in proof['artifacts']}) == 6
    assert all(proof[k] is True for k in ('control_header_and_prospective_row_verified',
        'accepted_deterministic_arena_and_nodes_matched', 'raw_rows_and_checksums_checked'))
    assert [p['rows'] for p in proof['joined_phases']] == [4, 4]
    assert [p['phase'] for p in proof['joined_phases']] == ['WARMUP', 'MEASUREMENT']
    for k in ('original_sources_republished', 'hardware_observed', 'native_envelope_executed',
        'native_publisher_qualified', 'live_controller_admitted', 'whole_process_memory_qualified',
        'operational_window_started', 'execution_authority', 'phase18_authority'):
        assert proof[k] is False, k
    v = read('verification.json')
    assert all(c['exit_code'] == 0 for c in v['final_checks'])
    assert v['independent_agent_review_performed'] is False
    assert v['research_measurements'] == v['stand_commands'] == proof['research_measurements'] == proof['stand_commands'] == 0
    print(json.dumps(dict(status='PASS', bound_files=len(manifest['files']),
        preserved_files=len(bindings['preserved_files']), native_cases_per_build=17,
        cross_language_suites=2, research_measurements=0, stand_commands=0,
        operational_window_started=False, execution_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
