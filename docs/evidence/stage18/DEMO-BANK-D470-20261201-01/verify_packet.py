"""Read-only demo source software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name in ['normal.log','asan-debug.log']:
 s=(HERE/name).read_text();assert 'Ran 10 tests' in s and '\nOK\n' in s and 'skipped' not in s
s=(HERE/'legacy-provenance.log').read_text();assert 'Ran 14 tests' in s and '\nOK\n' in s
assert '100% tests passed, 0 tests failed out of 3' in (HERE/'legacy-owned-exact.log').read_text()
assert v['scientific_measurements']==v['scientific_source_artifacts_generated']==0 and v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',demo_cases_per_mode=10,skips=0,legacy_ctest_entries=3,execution_authority=False),sort_keys=True))
