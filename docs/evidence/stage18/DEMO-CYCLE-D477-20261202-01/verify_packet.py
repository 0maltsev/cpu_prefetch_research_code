"""Read-only fixed demo checkpoint SOFTWARE evidence verification."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,n in [('cycle-normal.log',8),('cycle-debug-asan-peer.log',8),('saved-owner-normal.log',1),('saved-owner-debug-asan-peer.log',1)]:
 s=(HERE/name).read_text();assert f'Ran {n} test' in s and '\nOK\n' in s and 'skipped' not in s
assert '100% tests passed, 0 tests failed out of 2' in (HERE/'compatibility.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is v['production_release_issuer_implemented'] is False
print(json.dumps(dict(status='PASSED',distinct_cases_per_mode=9,compatibility_ctest_entries=2,execution_authority=False),sort_keys=True))
