"""Read-only D496 SOFTWARE evidence verification, optionally at a git revision."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3]
v=json.loads((home/'verification.json').read_bytes())


def read(name):
    return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()


for row in v['files']:
    raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
final=json.loads((home/'final-verification.json').read_bytes())
assert final['status']=='SOFTWARE_DEADLINES_AND_BOUNDED_CLEANUP_PASSED' and len(final['runs'])==4
for name,digest in final['source_sha256'].items():assert hashlib.sha256(read(name)).hexdigest()==digest
for row in final['runs']:
    assert row['returncode']==0 and row['mode'] in ('normal','debug')
    count={'clocks':28,'q15_session':38}[row['test']];bound=row['log']
    raw=(home/bound['file_name']).read_bytes()
    assert len(raw)==bound['size_bytes'] and hashlib.sha256(raw).hexdigest()==bound['sha256']
    text=raw.decode();assert f'Ran {count} tests' in text and '\nOK\n' in text and 'skipped' not in text
assert 'Ran 17 tests' in (home/'child-regression.log').read_text() and '\nOK\n' in (home/'child-regression.log').read_text()
assert '513 implementation' in (home/'repository.log').read_text()
for row in v['unchanged_ownership_sources']:
    assert hashlib.sha256(read(row['path'])).hexdigest()==row['sha256']
assert final['scientific_measurements']==v['scientific_measurements']==0
assert not final['hardware_controls_changed'] and not final['execution_authority'] and not v['execution_authority']
print(json.dumps(dict(status=v['status'],clock_cases_per_mode=28,q15_cases_per_mode=38,child_cases=17,execution_authority=False)))
