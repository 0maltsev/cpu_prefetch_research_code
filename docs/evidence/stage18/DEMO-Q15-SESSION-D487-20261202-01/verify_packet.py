"""Read-only demo persistent-Q15 SOFTWARE packet, historical --revision optional."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
 raw=subprocess.check_output(['git','show',a.revision+':'+row['path']],cwd=root) if a.revision else (root/row['path']).read_bytes()
 assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for name,count in [('normal-ctest.log',3),('platform-ctest.log',2)]:
 assert '100% tests passed, 0 tests failed out of '+str(count) in (home/name).read_text()
s=(home/'debug.log').read_text();assert 'Ran 37 tests' in s and '\nOK\n' in s and 'skipped' not in s
s=(home/'write-gate.log').read_text();assert 'Ran 3 tests' in s and '\nOK\n' in s
assert '512 implementation' in (home/'repository.log').read_text()
assert v['scientific_measurements']==v['stand_mutations']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],session_cases_per_mode=37,execution_authority=False)))
