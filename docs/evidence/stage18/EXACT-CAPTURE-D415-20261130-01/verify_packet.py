"""Check D415 byte bindings and software evidence without generating sources."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(name):return json.loads((PACKET/name).read_bytes())


def main():
    manifest=read('evidence-manifest.json');bindings=read('source-bindings.json')
    documents=read('document-scope.json')
    paths=set()
    for row in manifest['files']:
        assert row['path'] not in paths;paths.add(row['path'])
    for row in [*manifest['files'],*bindings['preserved_files'],*documents['preexisting_documents']]:
        path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
        raw=path.read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert bindings['approved_selector_reverified'] is True and len(bindings['preserved_files'])==24
    assert documents['preexisting_missing_links']==17 and len(documents['preexisting_documents'])==8
    assert documents['changed_document_link_failures']==[] and len(documents['changed_documents'])==6
    proof=read('exact-proof.json')
    for key,value in dict(retained_captures=1440,shared_contexts=48,source_bindings=288,
        native_compatible_captures=1440,source_bound_templates=10,synthetic_original_events=18974,
        synthetic_preserved_logical_raw_bytes=1399848960,synthetic_tight_logical_raw_bytes=88913600).items():
        assert type(proof[key]) is int and proof[key]==value,key
    assert proof['all_captures_native_compatible'] is True
    assert proof['expected_mapper_substituted_for_software_fixture'] is True
    assert proof['data_kind']=='SYNTHETIC_TWO_EVENTS_PER_SECOND_EXPECTATIONS_NOT_RESEARCH'
    for key in ('accepted_generator_substituted','approved_rate_research_source_bytes_verified',
        'native_capture_ready','resource_admission_performed','operational_window_started',
        'stand_commands_issued','execution_authority','phase18_authority'):
        assert proof[key] is False,key
    assert proof['new_research_measurements']==0
    assert proof['exact_layout_semantic_sha256']=='aef62f515946b652e20046f9c4dd1306b0c39b9dcd36657c11f8c083a2b83e0f'
    assert proof['template_semantic_sha256']=='6fcfcfb56dfa5a73fd2c96eac0234e5da2ad59ced2ba83be4f3769c1e4fc0863'
    assert read('legacy-layout-replay.json')['native_report_sha256']=='d2f134f483c95c56c54a3f3a8d3ed748cecf95c4a4addb0ed73e37068e5587fe'
    assert read('compatibility.json')['ceiling_report_semantics_unchanged'] is True
    image=read('native-images.json')['images'][0]
    assert (image['sha256'],image['size_bytes'])==(proof['native_image_sha256'],proof['native_image_size_bytes'])
    verification=read('verification.json')
    for variant,count in zip(verification['variants'],(46,7),strict=True):
        assert variant['exit_code']==0 and len(variant['tests'])==count
        assert f'100% tests passed, 0 tests failed out of {count}' in (PACKET/variant['log']).read_text()
    tree=ast.parse((ROOT/'tests/test_stage18_pilot_exact_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==13
    for variant in read('test-registry.json')['variants']:
        assert len(variant['tests'])==6
        for test in variant['tests']:
            native='stage18_capture.' in test['name']
            assert set(test['labels'])==({'analysis','pilot','synthetic'} if native else {'analysis','pilot','synthetic','python'})
            assert test['timeout_seconds']==(60 if native else 900)
    assert '463 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    review=read('review.json');assert len(review['findings'])==4 and not review['unresolved_findings']
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=24,
        normal_checks=46,sanitizer_checks=7,integration_cases=13,native_capture_cases=5,
        research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
