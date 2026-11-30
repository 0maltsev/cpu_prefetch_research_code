"""Offline D421 evidence verification; no source/raw generation or stand access."""
import ast
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(name):return json.loads((PACKET/name).read_bytes())


def main():
    manifest=read('evidence-manifest.json');bindings=read('source-bindings.json');docs=read('document-scope.json')
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert len({r['path'] for r in bindings['preserved_files']})==76
    for row in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
        raw=path.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert bindings['base_revision']=='9ee9856' and len(bindings['preserved_files'])==76
    assert bindings['deliberately_extended_component']['path']=='tools/stage18_pilot_lifecycle_v1.py'
    assert docs['preexisting_missing_links']==17 and len(docs['preexisting_documents'])==8
    assert len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    assert '100% tests passed, 0 tests failed out of 5' in (PACKET/'normal-final.log').read_text()
    assert '100% tests passed, 0 tests failed out of 1' in (PACKET/'python-debug-final.log').read_text()
    assert '474 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'ModuleNotFoundError' in (PACKET/'before-tests.log').read_text()
    assert 'FAILED (failures=1)' in (PACKET/'review-before.log').read_text()
    assert 'Ran 1 test' in (PACKET/'review-after.log').read_text() and (PACKET/'review-after.log').read_text().endswith('OK\n')
    review=read('review.json');assert len(review['findings'])==1 and not review['unresolved_findings']
    verification=read('verification.json');assert verification['research_measurements']==verification['stand_commands']==0
    assert all(row['exit_code']==0 for row in verification['final_checks'])
    assert verification['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1') and verification['new_native_sanitizer_claim'] is False
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_publication_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==14
    registry=read('test-registry.json');assert registry['timeout_seconds']==900
    assert set(registry['labels'])=={'analysis','pilot','schedule','synthetic','python'}
    assert read('schema-check.json')['rejected_mutants']==73
    proof=read('publication-proof.json');assert proof['data_kind']=='SOFTWARE_NATIVE_PHASE_PUBLICATIONS_AND_TINY_ORIGINAL_RAW_ONLY'
    assert proof['expected_rate_mapper_explicitly_substituted'] is True and proof['constructed_native_observations'] is True
    assert proof['software_rate_events_per_second']==6 and proof['approved_rate_research_sources_generated'] is False
    assert proof['research_measurements']==proof['stand_commands']==0
    for key in ('execution_authority','phase18_authority','operational_window_started'):assert proof[key] is False
    assert proof['implementation_sha256']==hashlib.sha256((ROOT/'tools/stage18_pilot_publication_v1.py').read_bytes()).hexdigest()
    reports=proof['reports'];assert set(reports)=={'warmup_full','measurement_full','long_window'}
    flags=('native_window_release_verified','hardware_state_verified','declared_arena_provenance_verified',
        'original_archive_custody_verified','full_capture_validity_assessed','family_validity_established',
        'resource_admission_performed','whole_process_memory_qualified','operational_window_started',
        'joined_dataset_published','next_capture_authorized','execution_authority','phase18_authority',
        'original_native_artifact_custody_verified','native_publisher_qualified','residency_observations_verified',
        'private_cleanup_verified','shared_cleanup_verified','immutable_arena_verified','recovery_verified',
        'restoration_verified','run_validity_assessed','native_layout_binding_verified','full_native_control_verified')
    for r in reports.values():
        for key in flags:assert r[key] is False,key
        for key in ('phase_publication_evidence_verified','raw_snapshots_and_current_events_verified','native_publication_projection_only'):assert r[key] is True
        assert r['capacity_policy']=='TIGHT_EXACT_COUNTS_V1'
        assert r['capacity_selection_scope']=='CALLER_AUTHENTICATES_PROSPECTIVE_CAPACITY_SELECTION'
        life=r['lifecycle_report'];assert life['both_original_raw_phases_reconciled'] is True
        assert r['measurement_estimability_gate']==life['measurement_estimability_gate']
        assert r['measurement_estimability_gate'] in ('FAIL','UNRESOLVED')
        assert [p['phase'] for p in life['phase_reports']]==['WARMUP','MEASUREMENT']
        assert all(p['raw_reconciliation_performed'] is True for p in life['phase_reports'])
    assert reports['warmup_full']['lifecycle_report']['phase_reports'][0]['reconciliation']['full_count']==1
    assert reports['measurement_full']['lifecycle_report']['phase_reports'][1]['reconciliation']['full_count']==1
    assert reports['long_window']['lifecycle_report']['phase_reports'][1]['declared_duration_ticks']==200*10**12
    assert reports['long_window']['lifecycle_report']['phase_reports'][1]['reconciliation']['accepted_count']==1196
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=76,normal_suites=5,
        publication_cases=14,registered_debug_cases=14,review_regressions=1,rejected_schema_mutants=73,
        software_reports=3,research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
