"""Read-only D481 SOFTWARE evidence; --revision checks historical source bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

parser=argparse.ArgumentParser();parser.add_argument('--revision');args=parser.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3]
value=json.loads((home/'verification.json').read_bytes())
for row in value['files']:
    raw=(subprocess.check_output(['git','show',args.revision+':'+row['path']],cwd=root)
         if args.revision else (root/row['path']).read_bytes())
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
assert '100% tests passed, 0 tests failed out of 2' in (home/'normal-ctest.log').read_text()
assert '100% tests passed, 0 tests failed out of 1' in (home/'compatibility.log').read_text()
debug=(home/'debug.log').read_text();assert 'Ran 16 tests' in debug and '\nOK\n' in debug and 'skipped' not in debug
assert '509 implementation' in (home/'repository.log').read_text()
assert value['scientific_measurements']==value['native_start_grants_sent']==value['stand_os_mutations']==0
assert value['physical_isolation_qualified'] is value['execution_authority'] is False
print(json.dumps(dict(status='PASSED',software_cases_per_mode=16,native_start_grants_sent=0,execution_authority=False),sort_keys=True))
