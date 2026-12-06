"""Read-only fixed demo controller SOFTWARE packet; optional historical revision."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
 raw=subprocess.check_output(['git','show',a.revision+':'+row['path']],cwd=root) if a.revision else (root/row['path']).read_bytes()
 assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
stand=json.loads((home/'stand-reports.json').read_bytes())
for name,count in [('execution-v8.log',15),('execution-v8-debug.log',15),('native-prestart-v8.log',12)]:
 row=stand['files'][name];raw=row['text'].encode();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 assert (home/name).read_bytes()==raw and 'Ran '+str(count)+' tests' in row['text'] and '\nOK\n' in row['text'] and 'skipped' not in row['text']
for name in ('tests-v8.json','tests-v8-debug.json','prestart-tests-v8.json'):
 report=json.loads(stand['files'][name]['text']);assert report['returncode']==0 and report['scientific_measurements']==0 and report['execution_authority'] is False
assert '100% tests passed, 0 tests failed out of 3' in (home/'adjacent-ctest.log').read_text()
assert '512 implementation' in (home/'repository.log').read_text()
assert stand['manifest_files']==1981 and stand['post_test_state']['active_test_processes']==[]
manifest=json.loads((home/'software-package-manifest.json').read_bytes());rows={r['path']:r for r in manifest['files']}
for name in ('tools/stage18_demo_execution_v1.py','tools/stage18_demo_channels_v1.py','tools/stage18_demo_native_process_v1.py',
             'tests/test_stage18_demo_execution_v1.py','tests/stage18_demo_execution_peer.py'):
 row=rows[name];raw=subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()
 assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
assert v['scientific_measurements']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],cases_per_mode=15,production_no_grant_cases=12,execution_authority=False)))
