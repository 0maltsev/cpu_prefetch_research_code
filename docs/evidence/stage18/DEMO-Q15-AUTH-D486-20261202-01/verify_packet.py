"""Read-only demo Q15 SOFTWARE evidence, including known legacy failure."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
 raw=subprocess.check_output(['git','show',a.revision+':'+row['path']],cwd=root) if a.revision else (root/row['path']).read_bytes()
 assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
assert '100% tests passed, 0 tests failed out of 1' in (home/'normal-ctest.log').read_text()
s=(home/'debug.log').read_text();assert 'Ran 16 tests' in s and '\nOK\n' in s
assert '512 implementation' in (home/'repository.log').read_text()
s=(home/'legacy-baseline.log').read_text();assert '6152256 was expected' in s and 'FAILED (errors=1)' in s
proof=json.loads((home/'legacy-source-proof.json').read_bytes());assert proof['legacy_files_modified'] is False
assert proof['baseline_reproduced_without_new_demo_module'] is True
assert v['scientific_measurements']==v['stand_mutations']==0 and v['execution_authority'] is False
print(json.dumps(dict(status=v['status'],demo_cases_per_mode=16,legacy_compatibility_failures=1,execution_authority=False)))
