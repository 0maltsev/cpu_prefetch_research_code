"""Check D418 byte bindings and finite software evidence, without computation."""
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
    assert bindings['base_revision']=='6f7071b' and len(bindings['preserved_files'])==54
    assert docs['preexisting_missing_links']==17 and len(docs['preexisting_documents'])==8
    assert len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    for name,count in [('normal-final.log',19),('accepted-analysis-regression.log',15),('sanitizer-final.log',14)]:
        assert f'100% tests passed, 0 tests failed out of {count}' in (PACKET/name).read_text(),name
    for name in ('normal-final-result.json','sanitizer-final-result.json'):
        result=read(name);assert result['exit_code']==0 and result['research_measurements']==0 and result['stand_commands']==0
    assert '470 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'forged primary count PASS accepted' in (PACKET/'review-before.log').read_text()
    review=read('review.json');assert len(review['findings'])==2 and not review['unresolved_findings']
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_sizing_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==11
    for variant in read('test-registry.json')['variants']:
        assert len(variant['tests'])==14
        for test in variant['tests']:
            native='stage18_sizing.' in test['name']
            assert set(test['labels'])==({'analysis','pilot','synthetic'} if native else {'analysis','pilot','synthetic','python'})
            assert test['timeout_seconds']==(180 if native else 900)
    proof=read('sizing-proof.json')
    assert proof['data_kind']=='SYNTHETIC_SCALED_INTEGER_LATENCY_REPORTS_ONLY'
    assert proof['synthetic_reports_are_not_empirical_replicates'] is True and proof['research_measurements']==0
    for key in ('research_data_read','source_generation_performed','stand_commands_issued','operational_window_started','execution_authority','phase18_authority'):
        assert proof[key] is False,key
    for key,path in [('parent_implementation_sha256','tools/stage18_pilot_sizing_v1.py'),('native_implementation_sha256','src/analysis/stage18_pilot_sizing.cpp')]:
        assert proof[key]==hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    assert proof['semantic_positive_report_sha256']=='fb022d8c00011270ba704c37b1a63a35518b31568616c2234caaa0989d6e9fd0'
    bound=proof['complete_bound_numerical_proof'];report=bound['native_report']
    assert bound['primary_effective_count_population_gate']=='FAIL' and bound['all36_numerical_subsets_retained'] is True
    assert report['required_captures']==1440 and report['required_blocks']==8 and report['bootstrap_replicates']==20000
    assert [f['family_width'] for f in report['families']]==[7,20,270,540]
    assert report['bootstrap_matrix_payload_peak_bytes']==86400000
    for family in report['families']:
        assert len(family['subsets'])==9 and family['sensitivity_met'] is True
        for row in family['subsets']:
            assert row['bootstrap_replicates_evaluated']==20000 and row['zero_standard_error_columns']==0
            assert len(row['standard_errors_bits'])==family['family_width']
    assert report['provisional_counts']==dict(r_h1=20,r_h2=20,r12=20,r_train=12,r_validation=8,r_total=20,planned_captures=3600)
    flags=('raw_reconciliation_performed','source_provenance_verified','measurement_zero_loss_verified','run_validity_assessed',
        'empirical_covariance_qualified','final_repetitions_selected','restricted_analysis_access_verified','treatment_effects_released',
        'h3_candidates_selected','whole_process_resources_qualified','whole_runtime_eta_qualified','execution_authority','phase18_authority')
    for item in (bound,report):
        for key in flags:assert item[key] is False,key
    mutants=proof['native_only_control_mutants_not_parent_provenance']
    for name in ('constant','empty'):
        mutant=mutants[name];assert mutant['provisional_counts'] is None
        assert len(mutant['families'])==4
        for family in mutant['families']:
            assert len(family['subsets'])==9 and family['worst_candidate_count'] is None
            for row in family['subsets']:
                assert row['status']==('UNRESOLVED_REQUIRED_STANDARD_ERROR' if name=='constant' else 'UNRESOLVED_INPUT_QUANTILE')
                assert row['bootstrap_replicates_evaluated']==(20000 if name=='constant' else 0)
                assert row['zero_standard_error_columns']==(family['family_width'] if name=='constant' else None)
    image=read('native-images.json')['images'][0]
    assert (image['sha256'],image['size_bytes'])==(proof['native_image_sha256'],proof['native_image_size_bytes'])
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=54,
        normal_checks=19,accepted_analysis_checks=15,sanitizer_checks=14,native_cases=13,integration_cases=11,
        required_reports=1440,bootstrap_calculations=36,research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
