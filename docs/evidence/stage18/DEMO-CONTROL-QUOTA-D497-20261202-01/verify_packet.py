"""Read-only SOFTWARE quota packet verification and optional pure planning replay."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

p=argparse.ArgumentParser();p.add_argument('--revision');p.add_argument('--planning',action='store_true');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
    raw=subprocess.check_output(['git','show',a.revision+':'+row['path']],cwd=root) if a.revision else (root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for mode in ('normal','debug'):
    text=(home/(mode+'.log')).read_text();assert 'Ran 11 tests' in text and '\nOK\n' in text and 'skipped' not in text
assert '100% tests passed, 0 tests failed out of 3' in (home/'compatibility-ctest.log').read_text()
planning=json.loads((home/'planning.json').read_bytes())
assert planning['sources']==87 and planning['environment_byte_value_ceiling']==18407616
assert not planning['legacy_covers_declared_ceiling'] and not planning['whole_resource_qualified'] and not planning['execution_authority']
if a.planning:
    assert not a.revision,'planning replay uses the current compiler; revision mode verifies historical bytes only'
    sys.path.insert(0,str(root/'tools'))
    import stage18_demo_operator_v1 as operator
    declaration=json.loads((root/'config/stage18/candidates/demo360-20261202-01/declaration.json').read_bytes())
    _,captures=operator.compile_requests(declaration,declared_prestate=[dict(cpu=n,value=0) for n in (0,1,8)],deadline_ns=time.monotonic_ns()+120*10**9)
    sources=captures[0]['monitoring']['environment_sources']
    assert len(sources)==planning['sources'] and sum(s['byte_capacity']*sum(s['requested']) for s in sources)==planning['environment_byte_value_ceiling']
assert not v['execution_authority'] and v['scientific_measurements']==0
print(json.dumps(dict(status=v['status'],reader_cases_per_mode=11,compatibility_checks=3,execution_authority=False)))
