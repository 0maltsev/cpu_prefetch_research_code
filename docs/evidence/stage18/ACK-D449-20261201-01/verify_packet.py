"""Read-only D449 source/log evidence verifier; no release or stand command."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for name in ('native-normal.log','native-asan.log'):
 assert '[  PASSED  ] 85 tests.' in (HERE/name).read_text()
for name in ('ipc-normal.log','ipc-debug-asan-peer.log','ipc-v1-compatibility.log'):
 log=(HERE/name).read_text();assert 'Ran 8 tests' in log and 'OK' in log
 assert 'FAILED (' not in log and 'skipped' not in log
assert '491 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
static=(HERE/'targeted-static-analysis.log').read_text()
assert 'Suppressed 200 warnings (200 in non-user code).' in static and ': error:' not in static
assert v['targeted_static_analysis_exit_code']==0
assert 'worker exited or pidfd is invalid' in (HERE/'initial-ipc-assertion-failure.log').read_text()
assert 'FAILED (errors=3)' in (HERE/'initial-ipc-assertion-failure.log').read_text()
stand=json.loads((HERE/'stand-status.json').read_bytes())
assert stand['read_only'] is True and stand['active_research_services']==[]
assert v['native_cases_per_mode']==85 and v['new_ipc_cases_per_mode']==8
assert v['stand_mutations']==v['research_captures']==v['stand_data_deletions']==0
assert v['execution_authority'] is False and v['readiness_state']=='BLOCKED'
assert v['changed_document_link_failures']==[]
print(json.dumps(dict(status='PASSED',native_cases_per_mode=85,new_ipc_cases_per_mode=8,execution_authority=False),sort_keys=True))
