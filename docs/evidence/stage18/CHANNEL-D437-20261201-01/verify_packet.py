"""Offline D437 evidence integrity; no transport, retention or launch action."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(name):return json.loads((PACKET/name).read_bytes())


def bound(row):
    path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
    raw=path.read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']


manifest=read('evidence-manifest.json');sources=read('source-bindings.json');v=read('verification.json')
assert manifest['base_revision']==sources['base_revision']==v['base_revision']
assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
for row in [*manifest['files'],*sources['changed_files'],*sources['preserved_files']]:bound(row)
assert (v['native_channel_cases_per_mode'],v['retention_cases_per_mode'],v['interop_cases_per_mode'])==(62,19,8)
assert all(c['exit_code']==0 for c in v['accepted_checks'])
for name in ('native-normal-tests.log','native-sanitizer-tests.log'):
    assert '100% tests passed, 0 tests failed out of 62' in (PACKET/name).read_text()
for mode in ('normal','debug'):
    log=(PACKET/f'retention-{mode}-tests.log').read_text()
    assert 'Ran 19 tests' in log and '100% tests passed, 0 tests failed out of 2' in log
    log=(PACKET/f'interop-{mode}-tests.log').read_text()
    assert 'Ran 8 tests' in log and '100% tests passed, 0 tests failed out of 1' in log
assert 'error:' not in (PACKET/'static-analysis.log').read_text()
assert '484 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
assert '3 warnings treated as errors' in (PACKET/'initial-static-analysis.log').read_text()
assert v['readiness_state']=='BLOCKED'
for key in ('execution_authority','raw_release_authority','final_custody_qualified','whole_storage_policy_admitted',
            'full_native_dispatcher_complete','source_descriptor_transfer_complete','review_completed','operational_window_started'):
    assert v[key] is False,key
assert v['scientific_stand_commands']==v['research_measurements']==0
assert v['read_only_stand_observations']==1
stand=read('stand-observation.json')
assert stand['host']=='cpu-prefetch-v5' and stand['live_research_services']==[] and stand['service_query_exit']==0
assert stand['observation_only'] is True and stand['experiment_started'] is stand['hardware_modified'] is False
docs=read('document-scope.json')
assert docs['changed_document_link_failures']==[] and docs['preexisting_missing_links']==17
assert all((ROOT/name).read_text().split('\n\n')[1].startswith(
    '**STAGE18 OWNED CHECKPOINT CHANNEL VERIFIED — D437') for name in ('README.md','STATUS.md','PLAN.md'))
native=(ROOT/'src/runner/stage18_checkpoint_channel.cpp').read_text()
publisher=(ROOT/'tools/stage18_live_retention_v1.py').read_text()
assert 'cpu-prefetch-stage18-live-retention/1' in native and 'cpu-prefetch-stage18-live-retention/1' in publisher
assert 'cpu-prefetch-stage18-pilot-live-retention/1' not in native
assert 'receipt_schema_identity' in (ROOT/'tests/stage18_checkpoint_peer.cpp').read_text()
assert 'stored[\'schema_version\']' in (ROOT/'tests/test_stage18_checkpoint_channel_v1.py').read_text()
print(json.dumps(dict(status='PASSED',native_channel_cases_per_mode=62,retention_cases_per_mode=19,
    interop_cases_per_mode=8,source_descriptor_transfer_complete=False,full_native_dispatcher_complete=False,
    research_measurements=0,execution_authority=False),sort_keys=True))
