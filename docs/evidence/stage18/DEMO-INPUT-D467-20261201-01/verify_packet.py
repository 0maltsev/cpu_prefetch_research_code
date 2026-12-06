"""Read-only demo declaration software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,count in [('normal.log',9),('debug.log',9),('legacy.log',18)]:
 s=(HERE/name).read_text();assert f'Ran {count} tests' in s and '\nOK\n' in s
assert '496 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['scientific_measurements']==v['scientific_source_artifacts_generated']==0 and v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',new_cases_per_mode=9,legacy_cases=18,execution_authority=False),sort_keys=True))
