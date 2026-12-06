"""Read-only demo clock SOFTWARE packet; --revision selects historical bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

parser=argparse.ArgumentParser();parser.add_argument('--revision');args=parser.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];value=json.loads((home/'verification.json').read_bytes())
for row in value['files']:
    raw=(subprocess.check_output(['git','show',args.revision+':'+row['path']],cwd=root)
         if args.revision else (root/row['path']).read_bytes())
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
assert '100% tests passed, 0 tests failed out of 3' in (home/'normal-ctest.log').read_text()
debug=(home/'debug.log').read_text();assert 'Ran 20 tests' in debug and '\nOK\n' in debug and 'skipped' not in debug
assert '511 implementation' in (home/'repository.log').read_text()
assert value['scientific_measurements']==value['stand_mutations']==0
assert value['physical_clock_qualification_performed'] is value['execution_authority'] is value['source_generation_authority'] is False
print(json.dumps(dict(status='PASSED_SOFTWARE_ONLY',clock_cases_per_mode=20,execution_authority=False),sort_keys=True))
