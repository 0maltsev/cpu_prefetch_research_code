"""Verify recorded D412 byte bindings and scoped test evidence, without execution."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def main():
    manifest=json.loads((PACKET/'evidence-manifest.json').read_bytes())
    for row in manifest['files']:
        raw=(ROOT/row['path']).read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    protected=json.loads((PACKET/'source-bindings.json').read_bytes())
    for row in protected['immutable_reference_and_legacy_bindings']:
        raw=(ROOT/row['path']).read_bytes()
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    proof=json.loads((PACKET/'layout-proof.json').read_bytes())
    assert proof['captures']==1440 and proof['contexts']==48 and proof['blocks']==8 and proof['source_slots']==288
    assert proof['declaration_sha256']=='a36f6e8b3d8e96530ff6e13ebb86ce890882f3ddb7e793ff864ecf8cad9c1c4d'
    assert proof['native_request_bytes']==4206669 and proof['native_layouts_computed'] is True
    for key in ('execution_authority','phase18_authority','physical_sources_generated','hardware_observation_performed',
                'research_data_read','stand_commands_issued','whole_process_memory_qualified','whole_operational_eta_qualified'):
        assert proof[key] is False,key
    assert '100% tests passed, 0 tests failed out of 28' in (PACKET/'regression-reviewed.log').read_text()
    assert '100% tests passed, 0 tests failed out of 2' in (PACKET/'sanitizer-tests.log').read_text()
    for name in ('focused-normal-output.log','focused-sanitizer-output.log'):
        assert 'Ran 14 tests' in (PACKET/name).read_text() and '\nOK\n' in (PACKET/name).read_text(),name
    assert '456 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert 'PENDING_FINAL_CHECK_RESULTS' not in (PACKET/'REPORT.md').read_text()
    print(json.dumps(dict(status='PASS',manifest_bound_files=len(manifest['files']),
        preserved_scientific_and_legacy_files=len(protected['immutable_reference_and_legacy_bindings']),
        complete_native_capture_layouts=1440,normal_ctest_suites=28,sanitizer_ctest_suites=2,
        new_research_measurements=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
