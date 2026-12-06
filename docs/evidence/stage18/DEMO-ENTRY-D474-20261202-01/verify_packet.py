"""Read-only demo entry/session SOFTWARE evidence verification."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,count in [('normal-ctest.log',4),('debug-asan-ctest.log',2)]:
 assert f'100% tests passed, 0 tests failed out of {count}' in (HERE/name).read_text()
assert v['demo_native_cases_per_mode']==31 and v['scientific_measurements']==0
assert v['execution_authority'] is v['qualified_release'] is False
print(json.dumps(dict(status='PASSED',demo_native_cases_per_mode=31,normal_ctest_entries=4,debug_asan_ctest_entries=2,execution_authority=False),sort_keys=True))
