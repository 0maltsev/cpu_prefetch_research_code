"""Offline D419 packet verification; no raw generation, stand or experiments."""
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
    for row in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
        raw=path.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert bindings['base_revision']=='1780066' and len(bindings['preserved_files'])==64
    assert docs['preexisting_missing_links']==17 and len(docs['preexisting_documents'])==8
    assert len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    assert 'Ran 11 tests' in (PACKET/'repaired-tests.log').read_text() and (PACKET/'repaired-tests.log').read_text().endswith('OK\n')
    for name,count in [('affected-regressions.log',6),('python-debug.log',1)]:
        assert f'100% tests passed, 0 tests failed out of {count}' in (PACKET/name).read_text()
    assert '472 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'corrupt candidate accepted after kernel verification' in (PACKET/'review-handoff-before.log').read_text()
    review=read('review.json');assert len(review['findings'])==2 and not review['unresolved_findings']
    verification=read('verification.json');assert verification['research_measurements']==0 and verification['stand_commands']==0
    assert all(r['exit_code']==0 for r in verification['final_checks'])
    assert verification['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1')
    registry=read('test-registry.json');assert registry['name']=='analysis.stage18_pilot_raw_phase_v1' and registry['timeout_seconds']==900
    assert set(registry['labels'])=={'analysis','pilot','schedule','synthetic','python'}
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_raw_phase_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==11
    proof=read('raw-phase-proof.json')
    assert proof['expected_rate_mapper_explicitly_substituted'] is True and proof['accepted_generator_used'] is True
    assert proof['software_rates_events_per_second']==['6','0.01']
    assert proof['approved_rate_research_sources_generated'] is False
    assert proof['research_measurements']==proof['stand_commands']==0
    for key in ('operational_window_started','execution_authority','phase18_authority'):assert proof[key] is False
    assert proof['implementation_sha256']==hashlib.sha256((ROOT/'tools/stage18_pilot_raw_phase_v1.py').read_bytes()).hexdigest()
    reports=proof['reports'];assert set(reports)=={'empty','full_and_drain','warmup_full','long_window'}
    flags=('native_window_release_verified','hardware_state_verified','declared_arena_provenance_verified',
        'original_archive_custody_verified','full_capture_validity_assessed','family_validity_established',
        'resource_admission_performed','whole_process_memory_qualified','operational_window_started',
        'joined_dataset_published','next_capture_authorized','execution_authority','phase18_authority')
    for r in reports.values():
        assert r['raw_reconciliation_performed'] is True and r['original_schedule_generation_verified'] is True
        for key in flags:assert r[key] is False,key
        assert r['record_index_is_event_identity'] is False
        assert r['reconciliation']['schema_version']=='cpu-prefetch-stage18-primary-reconciliation/1'
        assert r['reconciliation']['source_provenance_verified'] is False
        if r['phase']=='MEASUREMENT':
            assert r['numerical_report_from_checked_raw_latencies'] is True
            assert r['numerical_run_report']['tail']['raw_accepted_count']==r['reconciliation']['accepted_count']
            assert r['numerical_run_report']['tail']['raw_reconciliation_performed'] is False
    empty=reports['empty'];assert empty['reconciliation']['offered_count']==empty['reconciliation']['accepted_count']==0
    assert empty['reconciliation']['zero_loss_status']=='PASS' and empty['measurement_estimability_gate']=='UNRESOLVED'
    assert empty['reconciliation']['joined_sha256']==hashlib.sha256(b'').hexdigest()
    full=reports['full_and_drain'];assert (full['reconciliation']['offered_count'],full['reconciliation']['accepted_count'],full['reconciliation']['full_count'])==(42,41,1)
    assert full['reconciliation']['zero_loss_status']=='FAIL' and full['measurement_estimability_gate']=='FAIL'
    warm=reports['warmup_full'];assert warm['numerical_run_report'] is None and warm['measurement_estimability_gate']=='NOT_APPLICABLE'
    assert (warm['reconciliation']['offered_count'],warm['reconciliation']['accepted_count'])==(26,25)
    long=reports['long_window'];assert long['declared_duration_ticks']==200*10**12 and long['reconciliation']['accepted_count']==1196
    assert long['measurement_estimability_gate']=='FAIL' and long['reconciliation']['full_count']==0
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=64,
        focused_cases=11,affected_suites=6,registered_debug_suite_cases=11,software_reports=4,
        research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
