"""Read-only D493 SOFTWARE evidence verification; optional historical revision."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3]
v=json.loads((home/'verification.json').read_bytes())
def read(name):
 return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()
for row in v['files']:
 raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
stand=json.loads((home/'stand-reports.json').read_bytes())
for name,row in stand['files'].items():
 raw=row['text'].encode();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 if name.endswith('.log'):
  assert (home/name).read_bytes()==raw and 'Ran 19 tests' in row['text'] and '\nOK\n' in row['text'] and 'skipped' not in row['text']
 if name.startswith('tests-'):
  report=json.loads(raw);assert report['returncode']==0 and report['scientific_measurements']==0 and report['execution_authority'] is False
for name,row in stand['systemd_probe_files'].items():
 raw=row['text'].encode();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 if name=='driver.py':assert (home/'stand-systemd-probe.py').read_bytes()==raw
probe=stand['systemd_probe_files'];result=json.loads(probe['observer-return.json']['text']);running=json.loads(probe['running.json']['text'])
assert result['scope']['session_id']=='SOFTWARE_SYSTEMD_EXIT_ONLY' and result['controller_invocation_id']==running['InvocationID']
assert result['controller_process_exit_verified'] is result['operational_exit_verified'] is True
assert result['execution_authority'] is False and result['observer_still_running'] is True
state=dict(row.split('=',1) for row in probe['observer-service-state.txt']['text'].splitlines())
assert state==dict(ActiveState='active',SubState='exited',MainPID='0',ControlPID='0',Result='success',ExecMainCode='1',ExecMainStatus='0')
assert '100% tests passed, 0 tests failed out of 4' in (home/'adjacent-ctest.log').read_text()
for name in ['budget-normal.log','budget-debug.log']:
 text=(home/name).read_text();assert 'Ran 28 tests' in text and '\nOK\n' in text and 'skipped' not in text
assert '512 implementation' in (home/'repository.log').read_text()
manifest=json.loads((home/'software-package-manifest.json').read_bytes());rows={row['path']:row for row in manifest['files']}
for name in v['tested_source_files']:
 row=rows[name];raw=read(name);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],name
assert stand['manifest_files']==1992 and stand['post_test_state']['active_test_processes']==[]
assert stand['post_test_state']['demo_operator_state']=='inactive' and stand['post_test_state']['control']==1 and stand['post_test_state']['lease_bytes']==0
cleanup=json.loads((home/'pc-cleanup.json').read_bytes());assert cleanup['total_bytes']==910906 and cleanup['scientific_data_deleted'] is False
assert v['scientific_measurements']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],exit_cases_per_mode=19,budget_cases_per_mode=28,actual_manager_software_probe_passed=True,execution_authority=False)))
