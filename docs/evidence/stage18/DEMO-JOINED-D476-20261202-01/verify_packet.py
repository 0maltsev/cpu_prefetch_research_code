"""Read-only demo joined-workspace SOFTWARE evidence."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,n in [('workspace-normal.log',16),('workspace-debug-asan-peer.log',16),('completion-normal.log',3),('completion-debug-asan-peer.log',3)]:
 s=(HERE/name).read_text();assert f'Ran {n} tests' in s and '\nOK\n' in s and 'skipped' not in s
assert '100% tests passed, 0 tests failed out of 3' in (HERE/'compatibility.log').read_text()
assert '507 implementation Draft 2020-12 schemas' in (HERE/'repository.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is v['production_release_issuer_implemented'] is False
print(json.dumps(dict(status='PASSED',distinct_cases_per_mode=17,compatibility_ctest_entries=3,execution_authority=False),sort_keys=True))
