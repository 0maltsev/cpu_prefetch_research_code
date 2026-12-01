"""Read-only joined proof evidence check; no experiment or transport."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,count in [('proof-normal.log',10),('proof-debug.log',10),('final-normal.log',3),('final-debug.log',3)]:
 s=(HERE/name).read_text();assert f'Ran {count} tests' in s and '\nOK\n' in s
for name,count in [('normal.log',3),('debug.log',2),('native-wrapper.log',1)]:
 assert f'100% tests passed, 0 tests failed out of {count}' in (HERE/name).read_text()
assert '495 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['scientific_measurements']==v['source_artifacts_generated']==0 and v['readiness_state']=='BLOCKED'
print(json.dumps(dict(status='PASSED',proof_cases_per_mode=10,integration_cases_per_mode=9,execution_authority=False),sort_keys=True))
