"""Verify D423 software evidence offline; no observations or stand access."""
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
    assert bindings['base_revision']=='5cba527' and len({r['path'] for r in bindings['preserved_files']})==92
    for row in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
        raw=path.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert docs['baseline_revision']=='5cba527' and docs['global_exit_code']==1
    assert docs['preexisting_missing_links']==17 and len(docs['preexisting_documents'])==8
    assert len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    assert '100% tests passed, 0 tests failed out of 6' in (PACKET/'normal-final.log').read_text()
    assert '100% tests passed, 0 tests failed out of 1' in (PACKET/'python-debug-final.log').read_text()
    assert '476 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'ModuleNotFoundError' in (PACKET/'before-tests.log').read_text()
    assert 'FAILED (failures=7)' in (PACKET/'review-before.log').read_text()
    assert 'FAILED (failures=1)' in (PACKET/'scratch-before.log').read_text()
    for name in ('review-after.log','scratch-context-after.log'):
        raw=(PACKET/name).read_text();assert 'Ran 3 tests' in raw and raw.endswith('OK\n')
    assert 'No tests were found' in (PACKET/'python-debug-selection-initial.log').read_text()
    review=read('review.json');assert len(review['findings'])==4 and not review['unresolved_findings']
    verification=read('verification.json');assert verification['research_measurements']==verification['stand_commands']==0
    assert all(r['exit_code']==0 for r in verification['final_checks'])
    assert verification['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1') and verification['new_native_sanitizer_claim'] is False
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_controls_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==18
    registry=read('test-registry.json');assert registry['timeout_seconds']==900
    assert set(registry['labels'])=={'analysis','pilot','control','synthetic','python'}
    schema=read('schema-check.json');assert schema['rejected_mutants']==46 and schema['positive_reports']==3 and schema['positive_failure_receipts']==1
    proof=read('controls-proof.json');assert proof['data_kind']=='SOFTWARE_ORIGINAL_CONTROL_FILES_AND_TINY_SOURCE_BANK_ONLY'
    assert proof['expected_rate_mapper_explicitly_substituted'] is True and proof['constructed_native_observations'] is True
    assert proof['software_rate_events_per_second']==6 and proof['approved_rate_research_sources_generated'] is False
    assert proof['research_measurements']==proof['stand_commands']==0
    for k in ('execution_authority','phase18_authority','operational_window_started'):assert proof[k] is False
    assert proof['implementation_sha256']==hashlib.sha256((ROOT/'tools/stage18_pilot_controls_v1.py').read_bytes()).hexdigest()
    reports=proof['reports'];assert set(reports)=={'h0','h1','long_window'}
    flags=('hardware_state_verified','native_layout_binding_verified','native_publisher_qualified',
        'original_native_artifact_custody_verified','raw_reconciliation_performed','immutable_arena_verified',
        'complete_family_lineage_verified','run_validity_assessed','recovery_verified','restoration_verified',
        'resource_admission_performed','whole_process_memory_qualified','operational_window_started','execution_authority','phase18_authority')
    for r in reports.values():
        for k in flags:assert r[k] is False,k
        for k in ('recorded_mapping_and_cleanup_evidence_verified','recorded_hardware_readbacks_verified','recorded_environment_page_policy_verified','native_control_projection_only'):assert r[k] is True,k
        assert r['recorded_residency_queries_checked']==54 and r['recorded_environment_groups_checked']==6 and len(r['regions'])==9
        assert r['reader_usage']['page_arrays']==108 and r['reader_usage']['original_hash_verified'] is True
        assert r['layout_selection_scope']=='CALLER_AUTHENTICATES_D415_CAPTURE_LAYOUT_AND_INPUTS'
        assert r['hardware_cpu_selection_scope']=='CALLER_AUTHENTICATES_TOPOLOGY_AND_PREFLIGHT'
        assert r['original_control_artifact']['schema_identity']=='cpu-prefetch-stage18-pilot-capture-control/1'
    assert reports['h0']['requested_hardware_state']==reports['h0']['recorded_readback_state']=='H0'
    assert reports['h1']['requested_hardware_state']==reports['h1']['recorded_readback_state']=='H1'
    assert [w['duration_ticks'] for w in reports['long_window']['phase_windows']]==[5*10**12,200*10**12]
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=92,normal_suites=6,
        controls_cases=18,registered_debug_cases=18,review_findings_repaired=4,rejected_schema_mutants=46,
        software_reports=3,research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
