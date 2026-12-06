"""Read-only demo guarded-handoff SOFTWARE packet; optional historical --revision."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
 raw=subprocess.check_output(['git','show',a.revision+':'+row['path']],cwd=root) if a.revision else (root/row['path']).read_bytes()
 assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
assert '100% tests passed, 0 tests failed out of 5' in (home/'normal-ctest.log').read_text()
for name in ('normal-targeted.log','debug-asan.log'):
 s=(home/name).read_text();assert 'Ran 18 tests' in s and '\nOK\n' in s and 'skipped' not in s
s=(home/'development-regressions.log').read_text();assert '6/7 Test' in s and '7/7 Test' in s and '1 tests failed out of 7' in s
assert '512 implementation' in (home/'repository.log').read_text()
assert v['scientific_measurements']==v['stand_mutations']==0 and v['physical_qualification'] is v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],guarded_cases_per_mode=18,final_ctest_entries=5,execution_authority=False)))
