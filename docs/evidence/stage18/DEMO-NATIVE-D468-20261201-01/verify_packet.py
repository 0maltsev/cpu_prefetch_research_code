"""Read-only demo native software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name in ['normal.log','asan-debug.log']:
 s=(HERE/name).read_text();assert 'Ran 7 tests' in s and '\nOK\n' in s
assert '100% tests passed, 0 tests failed out of 3' in (HERE/'legacy.log').read_text()
assert '[  PASSED  ] 24 tests.' in (HERE/'full-session-asan.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',demo_integration_cases_per_mode=7,native_demo_cases_per_mode=6,execution_authority=False),sort_keys=True))
