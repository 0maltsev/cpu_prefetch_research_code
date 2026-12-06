"""Read-only demo transport software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,n in [('checkpoint-normal.log',92),('checkpoint-asan.log',92),('native-source-demo-normal.log',32),('native-source-demo-asan.log',32),('native-source-full-normal.log',32),('native-source-full-asan.log',32)]:
 assert f'[  PASSED  ] {n} tests.' in (HERE/name).read_text()
for name,n in [('python-source-demo-normal.log',19),('python-source-demo-asan-debug.log',19),('controller-normal.log',6),('controller-debug.log',6)]:
 s=(HERE/name).read_text();assert f'Ran {n} tests' in s and '\nOK\n' in s and 'skipped' not in s
assert '100% tests passed, 0 tests failed out of 2' in (HERE/'full-parent-regression.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is v['storage_release_authority'] is False
print(json.dumps(dict(status='PASSED',native_checkpoint_cases_per_mode=92,native_source_cases_per_profile_per_mode=32,demo_parent_cases_per_mode=19,execution_authority=False),sort_keys=True))
