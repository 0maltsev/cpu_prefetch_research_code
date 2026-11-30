"""Check D416 software evidence without research inputs or new computation."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(name):return json.loads((PACKET/name).read_bytes())


def main():
    manifest=read('evidence-manifest.json');bindings=read('source-bindings.json');docs=read('document-scope.json')
    seen=set()
    for row in manifest['files']:
        assert row['path'] not in seen;seen.add(row['path'])
    for row in [*manifest['files'],*bindings['preserved_files'],*docs['preexisting_documents']]:
        path=(ROOT/row['path']);assert path.resolve().is_relative_to(ROOT)
        raw=path.read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert len(bindings['preserved_files'])==36 and bindings['base_revision']=='43d34f1'
    assert docs['preexisting_missing_links']==17 and len(docs['preexisting_documents'])==8
    assert docs['changed_document_link_failures']==[] and len(docs['changed_documents'])==6
    assert '100% tests passed, 0 tests failed out of 47' in (PACKET/'regression-before-review.log').read_text()
    assert '100% tests passed, 0 tests failed out of 4' in (PACKET/'final.log').read_text()
    assert 'Ran 27 tests' in (PACKET/'debug.log').read_text() and (PACKET/'debug.log').read_text().rstrip().endswith('OK')
    for name in ('final-result.json','debug-result.json','regression-before-review-result.json'):
        result=read(name);assert result['exit_code']==0 and result['measurements']==0 and result['stand_commands']==0
    debug=read('debug-result.json')['environment']
    assert debug['PYTHONMALLOC']=='debug' and debug['PYTHONDEVMODE']=='1'
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_tail_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==27
    registry=read('test-registry.json')
    assert registry['timeout_seconds']==300 and set(registry['labels'])=={'analysis','pilot','synthetic','python'}
    assert '467 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    proof=read('tail-proof.json')
    assert proof['implementation_sha256']==hashlib.sha256((ROOT/'tools/stage18_pilot_tail_v1.py').read_bytes()).hexdigest()
    assert proof['data_kind']=='SYNTHETIC_INTEGER_SEQUENCES_ONLY'
    assert proof['actual_above_s180_cap_samples']==2505858 and proof['old_s180_cap']==2505857
    assert proof['research_measurements']==0
    for key in ('research_data_read','stand_commands_issued','raw_validity_established','whole_process_resources_qualified',
        'whole_runtime_eta_qualified','operational_window_started','execution_authority','phase18_authority'):
        assert proof[key] is False,key
    candidate=proof['complete_population'];unresolved=proof['one_undefined_population']
    assert candidate['required_captures']==1440 and candidate['candidate_ell_events']==8
    assert len(candidate['primary_effective_count_failed_run_ids'])==1440
    assert len(set(candidate['primary_effective_count_failed_run_ids']))==1440
    assert candidate['primary_effective_count_population_gate']=='FAIL'
    assert unresolved['candidate_ell_events'] is None and len(unresolved['unresolved_run_ids'])==1
    assert unresolved['required_captures']==1440
    stability=proof['bound_stability']
    assert stability['chronological_tail_stability_binding_verified'] is True
    assert stability['stability']['global_ell_events']==8 and stability['stability']['sample_count']==4001
    assert stability['stability']['global_horizon_population_verified'] is False
    for report in (candidate,unresolved,stability):
        for key in ('raw_reconciliation_performed','source_provenance_verified','measurement_zero_loss_verified',
            'run_validity_assessed','prospective_horizon_qualified','repeated_block_covariance_estimated',
            'long_window_resources_qualified','execution_authority','phase18_authority'):
            assert report[key] is False,key
    periodic=proof['periodic_primary_tail']
    assert periodic['evaluated_cross_count_lags']==11 and periodic['primary_200000_gate']=='PASS'
    assert periodic['effective_count']==dict(numerator_decimal='200001',denominator_decimal='1')
    review=read('review.json');assert len(review['findings'])==4 and review['unresolved_findings']==[]
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=36,
        final_cases=27,final_suites=4,pre_review_regression_checks=47,
        research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
