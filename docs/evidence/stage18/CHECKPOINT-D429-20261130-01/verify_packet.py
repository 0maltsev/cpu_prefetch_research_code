"""Offline D429 integrity verifier; no native capture, store write or stand call."""
import ast
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent
FLAGS='native_publisher_qualified native_layout_binding_verified physical_cleanup_verified checkpoint_deadline_verified operational_exit_verified whole_process_memory_qualified complete_runtime_qualified scientific_family_qualified retry_authorized storage_release_authorized execution_authority phase18_authority'.split()


def read(name):return json.loads((PACKET/name).read_bytes())


def main():
    manifest=read('evidence-manifest.json');bindings=read('source-bindings.json');docs=read('document-scope.json')
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert bindings['base_revision']=='e2c9c54' and len(bindings['preserved_files'])==123
    assert len(bindings['deliberately_extended_components'])==2
    assert bindings['frame_arithmetic_exactly_preserved'] is True and bindings['new_native_source_changed'] is False
    for r in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/r['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==r['size_bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
    for r in bindings['deliberately_extended_components']:
        assert hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['current_sha256']
    assert read('before.json')['checkpoint_integration_module_absent_at_base'] is True
    for profile in ('normal','python-debug'):
        assert read(profile+'-completion.json')['exit_code']==0
        log=(PACKET/(profile+'.log')).read_text();assert 'Ran 13 tests' in log and log.endswith('OK\n')
        p=read(profile+'-proof.json');assert p['native_cases']==13 and p['output_schema_mutants_rejected']==12
        assert p['data_kind']=='CONSTRUCTED_NATIVE_OBSERVATIONS_REAL_SOFTWARE_RAW_AND_COLD_ARCHIVES'
        assert p['native_observations_constructed'] is p['expected_rates_substituted_for_software_only'] is True
        for k in ('accepted_rate_research_sources_generated','native_envelope_executed','new_native_sanitizer_claim','execution_authority','phase18_authority','operational_window_started'):assert p[k] is False,k
        assert p['research_measurements']==p['stand_commands']==0
        positive=p['proofs']['validated_capture'];assert positive['original_count']==7
        assert positive['checkpoint_final_result_used'] is positive['checkpoint_original_bindings_checked'] is True
        assert positive['capture_report']['controls_report']['recorded_residency_queries_checked']==54
        assert positive['capture_report']['measurement_estimability_gate']=='UNRESOLVED'
        assert positive['family_capture_frame']['boot_id']=='SOFTWARE-NO-STAND-BOOT'
        assert positive['family_capture_frame']['original_control_derived'] is True
        for name,gate in (('archived_capture','UNRESOLVED'),('full_capture','FAIL')):
            a=p['proofs'][name];assert a['status']=='VERIFIED_BYTES_AND_RECORDED_CONSISTENCY'
            assert (a['original_archives'],a['validation_archives'],a['joined_recipes'])==(7,1,2)
            assert len(a['originals'])==7 and len(a['joined'])==2 and len(a['reopened_readbacks'])==30
            assert a['measurement_estimability_gate']==gate
            assert a['owned_worker_completion_and_successful_exit_required'] is True
            assert a['custody_result_durably_published'] is a['source_bank_republished'] is False
            for k in FLAGS:assert a[k] is positive[k] is False,k
            for ref in [*a['originals'].values(),a['validation'],*a['joined'].values()]:
                rows=[r for r in a['reopened_readbacks'] if r['artifact_id']==ref['identity']['artifact_id']]
                assert {r['backend'] for r in rows}=={'native','reference','python-reference'}
                assert all(r['size_bytes']==ref['identity']['size_bytes'] and r['sha256']==ref['identity']['sha256'] for r in rows)
    assert read('compatibility-completion.json')['exit_code']==0
    assert '100% tests passed, 0 tests failed out of 4' in (PACKET/'compatibility.log').read_text()
    assert read('repository-checks-completion.json')['exit_code']==0
    assert '482 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'pair deadline exceeds lifetime/loading budget' in (PACKET/'first-test.log').read_text()
    assert docs['baseline_revision']=='e2c9c54' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    v=read('verification.json');assert all(c['exit_code']==0 for c in v['final_checks'])
    assert v['compatibility_case_counts']==[51,14,13,19]
    assert v['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1')
    assert v['independent_agent_review_performed'] is v['new_native_source_changed'] is v['new_native_sanitizer_claim'] is False
    assert not v['review']['unresolved_implementation_findings']
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_checkpoint_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==13
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=123,
        new_cases_per_allocator=13,compatibility_suites=4,reopened_readbacks_per_capture=30,
        schema_mutants_rejected=12,research_measurements=0,stand_commands=0,
        execution_authority=False,operational_window_started=False),sort_keys=True))


if __name__=='__main__':main()
