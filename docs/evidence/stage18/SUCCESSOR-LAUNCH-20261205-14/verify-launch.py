"""Reconcile the archived qualification, admission and start observations."""
import hashlib
import json
from pathlib import Path
import re
root=Path('docs/evidence/stage18/SUCCESSOR-LAUNCH-20261205-14')
def read(name):return json.loads((root/name).read_bytes())
def sha(name):return hashlib.sha256((root/name).read_bytes()).hexdigest()
transport=read('deployment-inputs.json')
install=read('installation.json')
qualified=read('results-qualified.json')
check=read('successful-check.json')
armed=read('run-unit.json')
start=read('run-started.json')
launch=read('launch-observation-v2.json')
eta=read('prelaunch-estimate.json')
assert install['operator_revision']==qualified['operator_revision']==transport['operator_revision']
assert install['source_archive_sha256']==qualified['source_archive_sha256']==transport['archive_sha256']
assert install['qualification_sha256']==sha('results-qualified.json')
assert len(qualified['records'])==43 and all(r['returncode']==0 for r in qualified['records'])
assert install['private_runtime_verified'] and install['predecessor_readonly']==read('historical-custody-readonly.json')
assert [install['predecessor_readonly'][k] for k in ('bindings','directory_bindings','diagnostic_bindings')]==[706,30,7]
assert check['check']['status']=='CHECKED_NO_WINDOW' and check['check']['operational_window_started'] is False
assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED' and check['check_invocation']==armed['check_invocation']
assert len({r['profile_sha256'] for r in (check['check'],install,armed,start,launch)})==1
assert all(r['source_mode']=='FRESH_BANK_D532' for r in (qualified,install,start,launch))
decl='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert all(r['declaration_sha256']==decl for r in (qualified,install,start,launch))
assert sha('installation.json')==armed['installation_sha256']==start['installation_sha256']
assert eta['disclosed_realtime_ns']<start['observed_realtime_ns'] and eta['planning_range_hours']==[40,60]
unit=dict(line.split('=',1) for line in launch['unit']['stdout'].splitlines())
assert unit['ActiveState']=='active' and unit['SubState']=='running'
assert unit['InvocationID']==start['unit']['InvocationID']==launch['invocation']!=check['check_invocation']
pub=launch['publications']
window=pub['stage18-demo-14/start.json']['record']
assert window['owner_pid']==int(unit['MainPID'])==int(start['unit']['MainPID'])
assert window['budget']['bindings']['declaration_sha256']==decl
assert window['budget']['total_ns']==321920000000000 and window['permissions']['automatic_retry_allowed'] is False
reservation=pub['source-admission-14.json']['record']
assert reservation['source_mode']=='FRESH_BANK_D532' and reservation['profile_sha256']==install['profile_sha256']
assert len(reservation['prospective_namespace_ids'])==101
assert 'stage18-demo-14/sources/author-attempt.json' in pub and not any(k.endswith('/failure.json') for k in pub)
assert read('pc-cleanup.json')['sha256']==transport['archive_sha256']
cases=sum(int(n) for r in qualified['records'] for n in re.findall(r'Ran (\d+) tests?',r['stderr']+r['stdout']))
print(json.dumps(dict(release=install['operator_revision'],pid=window['owner_pid'],invocation=launch['invocation'],
                      started=unit['ExecMainStartTimestamp'],checks=43,python_cases=cases,bank_files=launch['bank_file_count'],
                      execution_admitted_at_snapshot=launch['execution_admission_exists']),indent=2))
