"""Read-only D499 test-only repair verification."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())


def read(name):
    return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()


for row in v['files']:
    raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
source=read('tests/stage18_join_native_test.cpp');original=(home/'original-test.cpp').read_bytes()
assert original.count(b'bad[offset]')==1 and original.replace(b'bad[offset]',b'bad.at(offset)',1)==source
runs=json.loads((home/'runs.json').read_bytes());assert len(runs['results'])==4
assert hashlib.sha256(source).hexdigest()==runs['source_sha256']
for row in runs['results']:
    assert row['returncode']==0;ref=row['log'];raw=(home/ref['file_name']).read_bytes()
    assert len(raw)==ref['size_bytes'] and hashlib.sha256(raw).hexdigest()==ref['sha256']
for name in ('release-test.log','asan-ubsan-test.log'):
    raw=(home/name).read_text();assert 'PASS (26 checks)' in raw and 'ERROR:' not in raw and 'runtime error:' not in raw
assert '-Werror=array-bounds=' in (home/'initial-release-build-failure.log').read_text()
assert runs['scientific_measurements']==v['scientific_measurements']==0 and not v['execution_authority']
print(json.dumps(dict(status=v['status'],checks=26,asan_ubsan='PASS',execution_authority=False)))
