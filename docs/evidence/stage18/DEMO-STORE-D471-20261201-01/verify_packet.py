"""Read-only demo archive software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name in ['normal.log','debug.log']:
 s=(HERE/name).read_text();assert 'Ran 9 tests' in s and '\nOK\n' in s
assert '100% tests passed, 0 tests failed out of 4' in (HERE/'legacy-store-retention-release-final.log').read_text()
assert '100% tests passed, 0 tests failed out of 1' in (HERE/'legacy-checkpoint.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is v['storage_release_authority'] is False
print(json.dumps(dict(status='PASSED',demo_cases_per_mode=9,legacy_ctest_entries=5,execution_authority=False),sort_keys=True))
