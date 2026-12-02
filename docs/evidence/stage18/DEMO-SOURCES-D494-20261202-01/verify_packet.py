"""Read-only D494 SOFTWARE packet verification, optional historical revision."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
def read(name):
 return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()
for row in v['files']:
 raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
stand=json.loads((home/'stand-reports.json').read_bytes())
for name,row in stand['files'].items():
 raw=row['text'].encode();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 if name.endswith('.log'):
  assert (home/name).read_bytes()==raw and 'Ran 16 tests' in row['text'] and '\nOK\n' in row['text'] and 'skipped' not in row['text']
 if name.startswith('tests-'):
  report=json.loads(raw);assert report['returncode']==0 and report['scientific_measurements']==0 and report['hardware_controls_changed'] is False
manifest=json.loads((home/'software-package-manifest.json').read_bytes());rows={row['path']:row for row in manifest['files']}
for name in v['tested_source_files']:
 row=rows[name];raw=read(name);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],name
assert stand['manifest_files']==1997 and stand['post_test_state']['active_test_processes']==[]
assert stand['post_test_state']['demo_operator_state']=='inactive' and stand['post_test_state']['control']==1 and stand['post_test_state']['lease_bytes']==0
assert '100% tests passed, 0 tests failed out of 5' in (home/'adjacent-ctest.log').read_text()
assert '512 implementation' in (home/'repository.log').read_text()
candidate=json.loads((home/'candidate-check.log').read_bytes());assert candidate['status']=='PROSPECTIVE_INPUT_REPLAY_PASSED_NOT_ADMISSION' and candidate['captures']==360 and candidate['sources']==72
assert candidate['expected_arrivals']==180421668 and candidate['maximum_source_payload_bytes']==2887336704 and candidate['execution_authority'] is False
cleanup=json.loads((home/'pc-cleanup.json').read_bytes());assert cleanup['total_bytes']==359563 and cleanup['scientific_data_deleted'] is False
assert v['scientific_measurements']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],cases_per_mode=16,prospective_candidate_verified=True,execution_authority=False)))
