"""Read-only demo core software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name in ['normal.log','asan-debug.log']:
 assert '100% tests passed, 0 tests failed out of 9' in (HERE/name).read_text()
for mode in ['normal','asan']:
 assert '[  PASSED  ] 10 tests.' in (HERE/f'sources-{mode}.log').read_text()
 assert '[  PASSED  ] 31 tests.' in (HERE/f'channel-{mode}.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',ctest_entries_per_mode=9,source_cases_per_mode=10,channel_cases_per_mode=31,execution_authority=False),sort_keys=True))
