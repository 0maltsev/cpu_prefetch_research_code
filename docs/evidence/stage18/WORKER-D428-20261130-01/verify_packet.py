"""Offline D428 source/evidence integrity; never calls the native worker or stand."""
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
    assert bindings['base_revision'] == 'a49b437' and len(bindings['preserved_files']) == 108
    assert bindings['existing_eight_publication_test_bodies_unchanged'] is True
    assert len(bindings['deliberately_extended_components']) == 3
    for r in [*manifest['files'], *bindings['preserved_files'], *docs['preexisting_documents']]:
        p = ROOT / r['path']
        assert p.resolve().is_relative_to(ROOT)
        raw = p.read_bytes()
        assert len(raw) == r['size_bytes'] and hashlib.sha256(raw).hexdigest() == r['sha256'], r['path']
    for r in bindings['deliberately_extended_components']:
        assert hashlib.sha256((ROOT / r['path']).read_bytes()).hexdigest() == r['current_sha256']
    assert read('before.json')['native_stage18_worker_api_absent_at_base'] is True
    for name in ('normal', 'sanitizer'):
        for prefix, total in ((name, 41), ('final-' + name, 11)):
            assert all(c['exit_code'] == 0 for c in read(prefix + '-completion.json')['checks'])
            assert f'100% tests passed, 0 tests failed out of {total}' in (PACKET / (prefix + '-tests.log')).read_text()
        proof = read('final-' + name + '-worker-proof.json')
        assert proof['data_kind'] == 'TEST_LINKED_WORKER_AND_ORIGINAL_CHECKPOINT_ONLY'
        assert proof['native_envelope_explicitly_link_wrapped'] is proof['cleanup_observations_constructed'] is True
        assert proof['capture_and_final_checkpoint_bindings_checked'] is True
        assert proof['original_artifact_count'] == len(proof['artifacts']) == 7
        assert proof['checkpoint_schema_mutants_rejected'] == 8
        assert [p['rows'] for p in proof['joined_phases']] == [4, 4]
        for k in ('native_envelope_executed', 'accepted_research_sources_generated',
            'physical_cleanup_verified', 'durable_archive_custody_verified',
            'primary_effective_count_qualified', 'whole_process_memory_qualified',
            'operational_window_started', 'execution_authority', 'phase18_authority'):
            assert proof[k] is False, k
        assert proof['research_measurements'] == proof['stand_commands'] == 0
    assert read('static-analysis-completion.json')['exit_code'] == 0
    assert read('repository-checks-completion.json')['exit_code'] == 0
    assert '480 implementation Draft 2020-12 schemas' in (PACKET / 'repository-checks.log').read_text()
    for name in ('static-analysis-wrapper-review.log', 'static-analysis-optional-review.log'):
        errors = [line for line in (PACKET / name).read_text().splitlines() if ': error:' in line]
        assert errors and all('tests/stage18_pilot_worker_test.cpp:' in line for line in errors)
    assert 'U _ZN12cpu_prefetch11calibration24run_native_pilot_capture' in (PACKET / 'production-symbol.log').read_text()
    assert '__wrap__ZN12cpu_prefetch11calibration24run_native_pilot_capture' in (PACKET / 'software-symbol.log').read_text()
    assert docs['baseline_revision'] == 'a49b437' and docs['global_exit_code'] == 1
    assert docs['preexisting_missing_links'] == 17 and len(docs['preexisting_documents']) == 8
    assert len(docs['changed_documents']) == 6 and not docs['changed_document_link_failures']
    v = read('verification.json')
    assert all(c['exit_code'] == 0 for c in v['final_checks'])
    assert v['independent_agent_review_performed'] is False
    assert not v['review']['unresolved_implementation_findings']
    assert v['research_measurements'] == v['stand_commands'] == 0
    print(json.dumps(dict(status='PASS', bound_files=len(manifest['files']),
        preserved_files=108, extended_components=3, affected_checks_per_build=41,
        final_worker_checks_per_build=11, schema_mutants_rejected=8,
        research_measurements=0, stand_commands=0, operational_window_started=False,
        execution_authority=False), sort_keys=True))


if __name__ == '__main__':
    main()
