"""Read-only demo original/custody software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,n in [('pipeline-normal.log',7),('pipeline-debug-asan-peer.log',7),('finalization-normal.log',1),('finalization-debug-asan-peer.log',1)]:
 s=(HERE/name).read_text();assert f'Ran {n} test' in s and '\nOK\n' in s and 'skipped' not in s
assert '100% tests passed, 0 tests failed out of 6' in (HERE/'full-regression.log').read_text()
p=json.loads((HERE/'finite-fail-probe.json').read_bytes());assert p['primary_gate']=='FAIL' and p['outcome']['measurement_offered']==p['outcome']['measurement_accepted']==1932 and p['outcome']['measurement_full']==0
assert v['scientific_measurements']==0 and v['execution_authority'] is v['production_release_issuer_implemented'] is False
print(json.dumps(dict(status='PASSED',distinct_demo_cases_per_mode=8,full_ctest_entries=6,execution_authority=False),sort_keys=True))
