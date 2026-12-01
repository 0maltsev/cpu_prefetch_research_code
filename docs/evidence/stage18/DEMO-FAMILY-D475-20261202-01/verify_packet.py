"""Read-only demo family SOFTWARE evidence verification."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name in ('normal.log','debug.log'):
 s=(HERE/name).read_text();assert 'Ran 14 tests' in s and '\nOK\n' in s and 'skipped' not in s
assert '100% tests passed, 0 tests failed out of 2' in (HERE/'full-regression.log').read_text()
assert '506 implementation Draft 2020-12 schemas' in (HERE/'repository.log').read_text()
assert v['scientific_measurements']==0 and v['execution_authority'] is v['formal_d402_credit'] is False
print(json.dumps(dict(status='PASSED',demo_cases_per_mode=14,full_ctest_entries=2,execution_authority=False),sort_keys=True))
