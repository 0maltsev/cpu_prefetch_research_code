"""Check D414 byte bindings and finite software proofs without source generation."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def main():
    manifest=json.loads((PACKET/'evidence-manifest.json').read_bytes())
    bindings=json.loads((PACKET/'source-bindings.json').read_bytes())
    for row in [*manifest['files'],*bindings['preserved_files']]:
        raw=(ROOT/row['path']).read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    proof=json.loads((PACKET/'source-proof.json').read_bytes())
    assert proof['complete_verified_bank_sources']==288 and proof['original_metadata_files']==576
    assert proof['sealed_native_pairs']==144 and proof['loaded_sources']==288 and proof['total_loaded_fixture_events']==112
    assert proof['native_loaded_semantic_sha256']=='fbb6bea0a59754cd784015650fb8ffbbd25368f08da29297ebbcbe93f92f0f33'
    for key in ('all_pair_descriptors_released','parent_descriptor_count_restored','source_owners_closed','owned_native_vectors_verified'):
        assert proof[key] is True,key
    assert proof['expected_mapper_substituted_for_software_fixture'] is True
    for key in ('accepted_generator_substituted','approved_rate_research_source_bytes_verified',
                'native_capture_plan_prepared','whole_process_memory_qualified','operational_window_started',
                'stand_commands_issued','execution_authority','phase18_authority'):
        assert proof[key] is False,key
    assert '100% tests passed, 0 tests failed out of 40' in (PACKET/'regression.log').read_text()
    assert '100% tests passed, 0 tests failed out of 9' in (PACKET/'sanitizer-tests.log').read_text()
    for name in ('registered-native-tests.log','registered-sanitizer-native-tests.log'):
        assert '100% tests passed, 0 tests failed out of 8' in (PACKET/name).read_text(),name
    assert '459 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks-final.log').read_text()
    registry=json.loads((PACKET/'test-registry.json').read_bytes())
    for variant in registry['variants']:
        assert len(variant['tests'])==8
        for test in variant['tests']:
            assert set(test['labels'])=={'analysis','pilot','schedule','synthetic'} and test['timeout_seconds']==60
    image=json.loads((PACKET/'native-images.json').read_bytes())['images'][0]
    assert image['sha256']==proof['native_image_sha256'] and image['size_bytes']==proof['native_image_size_bytes']
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=len(bindings['preserved_files']),
        normal_tests=40,sanitizer_tests=9,sealed_native_pairs=144,new_research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
