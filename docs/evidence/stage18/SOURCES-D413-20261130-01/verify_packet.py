"""Verify D413 source/evidence bindings without generating source artifacts."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def main():
    manifest=json.loads((PACKET/'evidence-manifest.json').read_bytes())
    protected=json.loads((PACKET/'source-bindings.json').read_bytes())
    for row in [*manifest['files'],*protected['preserved_files']]:
        raw=(ROOT/row['path']).read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    proof=json.loads((PACKET/'source-proof.json').read_bytes())
    assert proof['source_count']==288 and proof['blocks']==8 and proof['total_fixture_events']==112
    assert proof['original_source_bytes']==896 and proof['original_metadata_bytes']==800731
    assert proof['semantic_bank_sha256']=='10aad045daf068b8d9735265cd249901b6c9b70798e72f6c5d0ab6301dcbc23a'
    assert proof['data_kind']=='SYNTHETIC_LOW_RATE_EXPECTATIONS_NOT_APPROVED_RATE_BYTES'
    assert proof['expected_mapper_substituted_for_software_fixture'] is True
    for key in ('approved_rate_research_source_bytes_verified','accepted_generator_substituted',
                'research_sources_generated','source_owner_created','stand_commands_issued','execution_authority','phase18_authority'):
        assert proof[key] is False,key
    assert '100% tests passed, 0 tests failed out of 31' in (PACKET/'regression.log').read_text()
    assert 'Ran 14 tests' in (PACKET/'focused-tests-reviewed.log').read_text()
    assert '\nOK\n' in (PACKET/'focused-tests-reviewed.log').read_text()
    assert 'Ran 14 tests' in (PACKET/'focused-ctest-output.log').read_text()
    mutant=(PACKET/'review-mutant.log').read_text()
    assert 'EXPECTED MUTANT FAILURE' in mutant and 'FAILED (failures=2)' in mutant
    assert 'PASS: the regression rejects the old acceptance' in mutant
    assert '457 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'PENDING_FINAL_CHECK_RESULTS' not in (PACKET/'REPORT.md').read_text()
    print(json.dumps(dict(status='PASS',manifest_files=len(manifest['files']),preserved_files=len(protected['preserved_files']),
        normal_suites=31,focused_cases=14,approved_rate_research_source_bytes_verified=False,
        new_research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
