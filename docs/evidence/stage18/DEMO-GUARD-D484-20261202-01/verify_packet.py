"""Read-only D484 SOFTWARE evidence; --revision selects historical source bytes."""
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
assert '100% tests passed, 0 tests failed out of 2' in (home/'normal-ctest.log').read_text()
debug=(home/'debug.log').read_text();assert 'Ran 34 tests' in debug and '\nOK\n' in debug and 'skipped' not in debug
old=(home/'guard-compatibility.log').read_text();assert 'Ran 14 tests' in old and '\nOK\n' in old
assert '510 implementation' in (home/'repository.log').read_text()
stand=json.loads((home/'stand-read-only.json').read_bytes())
assert stand['read_only'] and stand['active_research_units']==[] and stand['lease']['empty']
assert stand['observed_compact_unevictable_allowed']=='1' and not stand['physical_qualification_verified']
assert value['scientific_measurements']==value['native_start_grants_sent']==value['stand_control_changes']==0
assert value['execution_authority'] is value['source_generation_authority'] is value['physical_qualification_verified'] is False
print(json.dumps(dict(status='PASSED_SOFTWARE_ONLY',platform_cases_per_mode=34,execution_authority=False),sort_keys=True))
