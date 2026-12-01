"""Offline D438 evidence integrity; no source loan, hardware or execution."""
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
for rows in (manifest['files'],sources['changed_files'],sources['preserved_files']):
    assert len({r['path'] for r in rows})==len(rows)
    for row in rows:bound(row)
assert (v['native_source_cases_per_mode'],v['native_checkpoint_cases_per_mode'],
        v['source_parent_cases_per_mode'],v['checkpoint_interop_cases_per_mode'])==(31,63,18,8)
assert v['source_descriptor_transfer_complete'] is True
assert all(c['exit_code']==0 for c in v['accepted_checks'])
for name in ('native-normal.log','native-sanitizer.log'):
    log=(PACKET/name).read_text()
    assert '100% tests passed, 0 tests failed out of 64' in log
    assert '[  PASSED  ] 31 tests.' in log and '[  FAILED  ]' not in log
for mode in ('normal','debug'):
    log=(PACKET/f'source-{mode}.log').read_text()
    assert 'Ran 18 tests' in log and '\nOK\n' in log
    log=(PACKET/f'checkpoint-{mode}.log').read_text()
    assert 'Ran 8 tests' in log and '100% tests passed, 0 tests failed out of 1' in log
assert 'Ran 14 tests' in (PACKET/'owner-regression.log').read_text()
assert 'error:' not in (PACKET/'static-analysis.log').read_text()
assert '485 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
assert 'TimeoutExpired' in (PACKET/'initial-native-sanitizer-timeout.log').read_text()
assert 'FAILED' in (PACKET/'initial-python-timeout.log').read_text()
assert v['review']['resolved_sender_authentication_finding'] is True
assert v['readiness_state']=='BLOCKED'
for key in ('execution_authority','raw_release_authority','full_native_dispatcher_complete',
            'source_descriptor_physical_qualification','whole_storage_policy_admitted',
            'review_completed','operational_window_started'):
    assert v[key] is False,key
assert v['scientific_stand_commands']==v['research_measurements']==v['read_only_stand_observations']==0
docs=read('document-scope.json')
assert docs['changed_document_link_failures']==[] and docs['preexisting_missing_links']==17
assert all((ROOT/name).read_text().split('\n\n')[1].startswith(
    '**STAGE18 SEALED SOURCE HANDOFF VERIFIED — D438') for name in ('README.md','STATUS.md','PLAN.md'))
print(json.dumps(dict(status='PASSED',native_source_cases_per_mode=31,
    native_checkpoint_cases_per_mode=63,source_parent_cases_per_mode=18,
    checkpoint_interop_cases_per_mode=8,source_descriptor_transfer_complete=True,
    full_native_dispatcher_complete=False,research_measurements=0,execution_authority=False),sort_keys=True))
