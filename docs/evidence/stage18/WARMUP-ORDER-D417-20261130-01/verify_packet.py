"""Check D417 bindings/software evidence without research inputs or stand access."""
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
        raw=path.read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert len(bindings['preserved_files'])==44 and bindings['base_revision']=='a854ff5'
    assert docs['preexisting_missing_links']==17 and len(docs['preexisting_documents'])==8
    assert len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    assert '100% tests passed, 0 tests failed out of 5' in (PACKET/'final.log').read_text()
    assert 'Ran 11 tests' in (PACKET/'debug.log').read_text() and (PACKET/'debug.log').read_text().rstrip().endswith('OK')
    assert 'FAILED (failures=1)' in (PACKET/'focused-tests.log').read_text()
    for name in ('final-result.json','debug-result.json'):
        result=read(name);assert result['exit_code']==0 and result['measurements']==0 and result['stand_commands']==0
    debug=read('debug-result.json')['environment'];assert debug['PYTHONMALLOC']=='debug' and debug['PYTHONDEVMODE']=='1'
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_warmup_order_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==11
    registry=read('test-registry.json');assert registry['timeout_seconds']==300 and set(registry['labels'])=={'analysis','pilot','synthetic','python'}
    assert '468 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    proof=read('diagnostics-proof.json')
    assert proof['implementation_sha256']==hashlib.sha256((ROOT/'tools/stage18_pilot_warmup_order_v1.py').read_bytes()).hexdigest()
    assert proof['data_kind']=='SYNTHETIC_INTEGER_TRACES_AND_DECLARATIONS_ONLY' and proof['research_measurements']==0
    for key in ('research_data_read','source_generation_performed','stand_commands_issued','operational_window_started',
        'raw_validity_established','whole_process_resources_qualified','whole_runtime_eta_qualified','execution_authority','phase18_authority'):
        assert proof[key] is False,key
    for name in ('baseline','longer_warmup','undefined'):
        report=proof[name];assert report['required_captures']==1440 and len(report['order']['diagnostics'])==90
        assert len({(r['package'],r['context_id']) for r in report['order']['diagnostics']})==90
        assert report['verified_tsc_hz'] is None and report['warmup']['rounding_unit']=='LOGICAL_PICOSECOND'
        for key in ('raw_reconciliation_performed','source_provenance_verified','measurement_zero_loss_verified',
            'run_validity_assessed','warmup_frozen','prospective_horizon_qualified','empirical_qualification_established',
            'restricted_analysis_access_verified','treatment_effects_released','h3_candidates_selected','execution_authority','phase18_authority'):
            assert report[key] is False,(name,key)
    baseline=proof['baseline'];warmup=baseline['warmup']
    assert warmup['required_logical_ticks_decimal']=='5000000000000' and warmup['bootstrap_regime_numerically_compatible'] is True
    assert len(warmup['maximum_horizon_run_ids'])==1440 and len(warmup['minimum_rate_run_ids'])==240
    assert baseline['primary_effective_count_failed_runs']==1440 and baseline['order']['all_order_tolerances_met'] is True
    groups=baseline['order']['groups']
    assert groups[0]['block_ids']==['S18-D402-PILOT-001','S18-D402-PILOT-004','S18-D402-PILOT-006','S18-D402-PILOT-007']
    assert groups[1]['block_ids']==['S18-D402-PILOT-002','S18-D402-PILOT-003','S18-D402-PILOT-005','S18-D402-PILOT-008']
    assert proof['longer_warmup']['warmup']['required_logical_ticks_decimal']=='8000000000000'
    assert proof['longer_warmup']['warmup']['bootstrap_regime_numerically_compatible'] is False
    assert len(proof['longer_warmup']['order']['failed_diagnostic_ordinals'])==1
    assert proof['undefined']['warmup']['status']=='UNRESOLVED' and proof['undefined']['warmup']['required_logical_ticks_decimal'] is None
    review=read('review.json');assert not review['production_findings'] and not review['unresolved_findings'] and len(review['test_findings'])==1
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=44,
        new_cases=11,affected_suites=5,required_reports=1440,order_diagnostics=90,
        research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
