"""Offline D425 software-evidence verifier; no experiment or stand access."""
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
    assert bindings['base_revision']=='3bb2c7d' and len({r['path'] for r in bindings['preserved_files']})==100
    for r in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/r['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==r['size_bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
    extended=bindings['deliberately_extended_component'];assert hashlib.sha256((ROOT/extended['path']).read_bytes()).hexdigest()==extended['current_sha256']
    assert docs['baseline_revision']=='3bb2c7d' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    for log in ('normal-final.log','python-debug-final.log'):assert '100% tests passed, 0 tests failed out of 1' in (PACKET/log).read_text()
    for name in ('normal','python-debug'):assert read(name+'-family-completion.json')['exit_code']==0
    assert '100% tests passed, 0 tests failed out of 3' in (PACKET/'normal-compatibility.log').read_text()
    assert read('normal-completion.json')['exit_code']==0
    assert '479 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'ModuleNotFoundError' in (PACKET/'before-tests.log').read_text()
    assert 'FAILED (failures=1)' in (PACKET/'review-before.log').read_text()
    for log in ('normal-regression-after.log','python-debug-regression-after.log'):assert (PACKET/log).read_text().endswith('OK\n')
    for log in ('normal-before-target-fix.log','python-debug-before-target-fix.log'):
        text=(PACKET/log).read_text();assert 'Ran 19 tests' in text and 'FAILED (failures=1)' in text
    review=read('review.json');assert len(review['findings'])==1 and not review['unresolved_findings'] and review['independent_agent_review_performed'] is False
    assert review['findings'][0]['before_source_sha256']==hashlib.sha256((PACKET/'review-before-source.py').read_bytes()).hexdigest()
    v=read('verification.json');assert all(r['exit_code']==0 for r in v['final_checks'])
    assert v['research_measurements']==v['stand_commands']==0 and v['new_native_sanitizer_claim'] is False
    assert v['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1')
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_family_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==19
    registry=read('test-registry.json');assert registry['timeout_seconds']==900 and set(registry['labels'])=={'analysis','pilot','control','synthetic','python'}
    schema=read('schema-check.json');assert schema['rejected_mutants']==101 and schema['positive_family_reports']==4 and schema['positive_original_capture_frames']==1 and schema['positive_failure_receipts']==1
    proof=read('family-proof.json');assert proof['data_kind']=='SOFTWARE_ONE_ORIGINAL_CAPTURE_AND_EXPANDED_FAMILY_METADATA_ONLY'
    assert proof['actual_combined_capture_validation_successes']==1 and proof['actual_1440_raw_validations_performed'] is False and proof['matrix_frame_expansion_only'] is True
    assert proof['expected_rate_mapper_explicitly_substituted'] is True and proof['software_rate_events_per_second']==6 and proof['constructed_native_observations'] is True
    assert proof['approved_rate_research_sources_generated'] is False and proof['injected_original_guard_failure_rejected'] is True
    assert proof['research_measurements']==proof['stand_commands']==0
    for k in ('execution_authority','phase18_authority','operational_window_started'):assert proof[k] is False
    for name,digest in proof['implementation_sha256'].items():assert hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest()==digest
    flags=('original_capture_frame_custody_verified','all_actual_captures_revalidated','native_publisher_qualified','native_layout_binding_verified',
        'physical_geometry_verified','hardware_state_verified','physical_shared_lifetime_verified','unobserved_prepared_context_cleanup_qualified',
        'live_environment_restoration_verified','operational_exit_verified','scientific_family_qualified','recovery_order_effect_qualified',
        'whole_process_memory_qualified','resource_admission_performed','complete_runtime_qualified','operational_window_started','retry_authorized',
        'storage_release_authorized','execution_authority','phase18_authority')
    reports=proof['reports'];assert set(reports)=={'complete_unresolved','stopped_full','stopped_low','warmup_full_only'}
    for r in reports.values():
        for k in flags:assert r[k] is False,k
        for k in ('recorded_family_consistency_verified','recorded_context_lifetime_consistency_verified','recorded_restore_readbacks_verified','recorded_recovery_intervals_verified'):assert r[k] is True,k
    full=reports['complete_unresolved'];assert (full['captures_checked'],full['contexts_checked'],full['whole_plots_checked'],full['paired_sources_checked'])==(1440,48,16,288)
    assert full['unresolved_estimability_count']==1440 and full['status']=='COMPLETE'
    for name in ('stopped_full','stopped_low'):assert reports[name]['status']=='STOPPED' and reports[name]['captures_checked']==10 and reports[name]['first_failed_gate_ordinal']==9
    assert reports['stopped_full']['phase_count_totals'][1]['full']==1 and reports['stopped_low']['phase_count_totals'][1]['full']==0
    warm=reports['warmup_full_only'];assert warm['status']=='COMPLETE' and warm['warmup_full_capture_count']==1 and warm['phase_count_totals'][1]['full']==0
    frame=proof['original_software_frame'];assert frame['original_control_derived'] is True and frame['recorded_residency_queries_checked']==54
    assert frame['family_id']==full['family_id'] and frame['boot_id']==full['boot_id']
    assert frame['observed_end_absolute_nanoseconds']>=frame['observed_begin_absolute_nanoseconds']
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=100,extended_components=1,family_cases=19,
        final_registered_suites=2,compatibility_suites=3,rejected_schema_mutants=101,expanded_metadata_reports=4,
        actual_combined_capture_successes=1,research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
