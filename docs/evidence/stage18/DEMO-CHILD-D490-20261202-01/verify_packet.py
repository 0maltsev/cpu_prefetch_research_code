"""Read-only demo owned-child SOFTWARE packet; optional historical --revision."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for r in v['files']:
 raw=subprocess.check_output(['git','show',a.revision+':'+r['path']],cwd=root) if a.revision else (root/r['path']).read_bytes()
 assert len(raw)==r['size_bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
assert '100% tests passed, 0 tests failed out of 3' in (home/'normal-ctest.log').read_text()
s=(home/'debug.log').read_text();assert 'Ran 17 tests' in s and '\nOK\n' in s and 'skipped' not in s
reports=json.loads((home/'stand-reports.json').read_bytes())['files']
for name,count in [('native-prestart-v3.log',12),('owned-child-v3.log',17),('isolation-process-v3.log',2),('native-prestart-v3-debug.log',12)]:
 r=reports[name];raw=r['text'].encode();assert len(raw)==r['size_bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
 assert 'Ran '+str(count)+' tests' in r['text'] and '\nOK\n' in r['text'] and 'skipped' not in r['text']
assert '512 implementation' in (home/'repository.log').read_text()
assert v['scientific_measurements']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],lifetime_cases_per_mode=17,stand_native_cases_per_mode=12,execution_authority=False)))
