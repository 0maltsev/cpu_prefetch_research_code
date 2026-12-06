"""Offline D424 evidence verification; no stand commands or research data."""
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
    assert bindings['base_revision']=='5d76a18' and len({r['path'] for r in bindings['preserved_files']})==93
    for r in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/r['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==r['size_bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
    for r in bindings['deliberately_extended_components']:assert hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['current_sha256']
    assert docs['baseline_revision']=='5d76a18' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    assert '100% tests passed, 0 tests failed out of 6' in (PACKET/'normal-final.log').read_text()
    assert '100% tests passed, 0 tests failed out of 1' in (PACKET/'python-debug-final.log').read_text()
    for log,names in [('normal-interrupted.log',('analysis.stage18_pilot_lifecycle_v1','analysis.stage18_pilot_publication_v1')),('python-debug-interrupted.log',('analysis.stage18_pilot_arena_v1','analysis.stage18_pilot_controls_v1'))]:
        text=(PACKET/log).read_text();assert text.count('   Passed')==2
        for name in names:assert name in text
    for name in ('normal','python-debug'):assert read(name+'-completion.json')['exit_code']==0
    assert '477 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'ModuleNotFoundError' in (PACKET/'before-tests.log').read_text()
    assert 'FAILED (failures=1)' in (PACKET/'review-before.log').read_text()
    assert (PACKET/'review-after.log').read_text().endswith('OK\n')
    assert "'UNRESOLVED' != 'FAIL'" in (PACKET/'expanded-tests.log').read_text()
    review=read('review.json');assert len(review['findings'])==1 and not review['unresolved_findings']
    v=read('verification.json');assert all(r['exit_code']==0 for r in v['final_checks'])
    assert v['research_measurements']==v['stand_commands']==0 and v['new_native_sanitizer_claim'] is False
    assert v['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1')
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_capture_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==13
    registry=read('test-registry.json');assert registry['timeout_seconds']==900 and set(registry['labels'])=={'analysis','pilot','control','synthetic','python'}
    schema=read('schema-check.json');assert schema['positive_reports']==4 and schema['positive_failure_receipts']==1 and schema['rejected_mutants']==122
    proof=read('capture-proof.json');assert proof['data_kind']=='SOFTWARE_CONSTRUCTED_ORIGINAL_CONTROL_RAW_NODE_AND_TINY_SOURCE_BANK_ONLY'
    assert proof['expected_rate_mapper_explicitly_substituted'] is True and proof['constructed_native_observations'] is True
    assert proof['software_rate_events_per_second']==6 and proof['approved_rate_research_sources_generated'] is False and proof['temporary_fixture_scratch_removed'] is True
    assert proof['research_measurements']==proof['stand_commands']==0
    for k in ('execution_authority','phase18_authority','operational_window_started'):assert proof[k] is False
    for name,digest in proof['implementation_sha256'].items():assert hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest()==digest
    flags=('native_window_release_verified','hardware_state_verified','declared_arena_provenance_verified','original_archive_custody_verified',
        'full_capture_validity_assessed','family_validity_established','resource_admission_performed','whole_process_memory_qualified','operational_window_started',
        'joined_dataset_published','next_capture_authorized','execution_authority','phase18_authority','original_native_artifact_custody_verified','native_publisher_qualified',
        'residency_observations_verified','private_cleanup_verified','shared_cleanup_verified','immutable_arena_verified','recovery_verified','restoration_verified',
        'run_validity_assessed','native_layout_binding_verified','full_native_control_verified','physical_geometry_verified','native_shared_mapping_identity_verified',
        'randomization_provenance_verified','complete_family_lineage_verified')
    reports=proof['reports'];assert set(reports)=={'ordinary','both_full','h1','long_window'}
    for r in reports.values():
        for k in flags:assert r[k] is False,k
        assert r['combined_recorded_capture_evidence_verified'] is True and r['raw_reconciliation_performed'] is True
        controls=r['controls_report'];arena=r['arena_report'];life=arena['publication_report']['lifecycle_report']
        assert controls['raw_reconciliation_performed'] is False and life['both_original_raw_phases_reconciled'] is True
        assert controls['recorded_residency_queries_checked']==54 and controls['reader_usage']['page_arrays']==108
        assert arena['original_node_order_bytes_verified'] is True and arena['deterministic_arena_replayed'] is True
        for k in ('execution_ordinal','run_id','declaration_sha256'):assert r[k]==controls[k]==arena[k]
        assert controls['original_control_artifact']==r['original_control_artifact']
        assert [p['phase'] for p in life['phase_reports']]==['WARMUP','MEASUREMENT']
        assert r['measurement_estimability_gate']==arena['measurement_estimability_gate'] in ('FAIL','UNRESOLVED')
    assert reports['ordinary']['measurement_estimability_gate']=='UNRESOLVED'
    phases=reports['both_full']['arena_report']['publication_report']['lifecycle_report']['phase_reports']
    assert [p['reconciliation']['full_count'] for p in phases]==[1,1] and reports['both_full']['measurement_estimability_gate']=='FAIL'
    assert reports['h1']['controls_report']['recorded_readback_state']=='H1'
    assert reports['long_window']['controls_report']['phase_windows'][1]['duration_ticks']==200*10**12
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=93,extended_components=2,normal_suites=8,
        controls_capture_cases=13,debug_suites=3,rejected_schema_mutants=122,software_reports=4,research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
