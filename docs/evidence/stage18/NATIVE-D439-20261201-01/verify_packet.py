"""Offline D439 evidence consistency; no native-session or stand action."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent

def read(n):return json.loads((PACKET/n).read_bytes())
def bound(row):
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
v=read('verification.json');m=read('evidence-manifest.json');s=read('source-bindings.json')
assert v['base_revision']==m['base_revision']==s['base_revision']
for rows in (m['files'],s['changed_files'],s['preserved_files']):
 assert len({r['path'] for r in rows})==len(rows)
 for row in rows:bound(row)
assert all(c['exit_code']==0 for c in v['accepted_checks'])
assert v['native_cases_per_mode']==18 and v['complete_script_captures']==1440
for mode in ('normal','sanitizer'):
 log=(PACKET/f'{mode}-tests.log').read_text()
 assert '[  PASSED  ] 18 tests.' in log and '[  FAILED  ]' not in log
 assert '100% tests passed, 0 tests failed out of 1' in log
 assert '"actual_attempt_capture_ledger_schema_validated": true' in log
 assert '"native_capture_executed": false' in log and '"worker_returns_scripted": true' in log
 assert v['native_images'][mode]['sha256'] in log
assert 'error:' not in (PACKET/'static-analysis.log').read_text()
assert '486 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
assert '18 warnings treated as errors' in (PACKET/'initial-static-analysis.log').read_text()
assert v['independent_review_required'] is v['independent_review_performed'] is False
assert v['fixed_native_session_implemented'] is True and v['readiness_state']=='BLOCKED'
for k in ('full_native_dispatcher_complete','production_encoded_custody_integrated','physical_qualification_verified','native_capture_executed','execution_authority','storage_release_authority','operational_window_started'):
 assert v[k] is False,k
assert v['scientific_stand_commands']==v['research_measurements']==v['read_only_stand_observations']==0
assert read('document-scope.json')['changed_document_link_failures']==[]
assert all((ROOT/n).read_text().split('\n\n')[1].startswith('**STAGE18 NATIVE SESSION COMPOSITION VERIFIED — D439') for n in ('README.md','STATUS.md','PLAN.md'))
print(json.dumps(dict(status='PASSED',native_cases_per_mode=18,complete_script_captures=1440,fixed_native_session_implemented=True,native_capture_executed=False,independent_review_required=False,execution_authority=False),sort_keys=True))
