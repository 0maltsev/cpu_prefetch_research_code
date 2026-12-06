"""Read-only demo final-custody SOFTWARE packet, optional historical revision."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
def read(name):
 return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()
for row in v['files']:
 raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
stand=json.loads((home/'stand-reports.json').read_bytes())
for name,count in [('finalization-v6.log',12),('finalization-v6-debug.log',12),('execution-compat-v5.log',3)]:
 row=stand['files'][name];raw=row['text'].encode();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 assert (home/name).read_bytes()==raw and 'Ran '+str(count)+' tests' in row['text'] and '\nOK\n' in row['text'] and 'skipped' not in row['text']
for name in ('tests-v6.json','tests-v6-debug.json','execution-compat-tests-v5.json'):
 report=json.loads(stand['files'][name]['text']);assert report['returncode']==0 and report['scientific_measurements']==0 and report['execution_authority'] is False
assert '100% tests passed, 0 tests failed out of 3' in (home/'adjacent-ctest.log').read_text()
assert 'Ran 14 tests' in (home/'family-normal.log').read_text() and '\nOK\n' in (home/'family-normal.log').read_text()
assert '512 implementation' in (home/'repository.log').read_text()
manifest=json.loads((home/'software-package-manifest.json').read_bytes());rows={row['path']:row for row in manifest['files']}
for name in v['tested_source_files']:
 row=rows[name];raw=read(name);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
assert stand['manifest_files']==1987 and stand['post_test_state']['active_test_processes']==[]
assert v['scientific_measurements']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],cases_per_mode=12,controller_compatibility_cases=3,execution_authority=False)))
