"""Read-only source ownership software evidence; no stand or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
r=json.loads((HERE/'stand-reports.json').read_bytes());files={}
for row in r['files']:
 b=row['text'].encode();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'];files[row['name']]=b
for name in ['normal.log','debug.log']:
 s=files[name].decode();assert 'Ran 6 tests' in s and '\nOK\n' in s
for row in json.loads(files['source-delta.json'])['files']:
 b=(ROOT/row['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
assert '100% tests passed, 0 tests failed out of 2' in (HERE/'legacy.log').read_text()
assert '495 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['scientific_measurements']==v['scientific_source_artifacts_generated']==0 and v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',stand_cases_per_mode=6,execution_authority=False),sort_keys=True))
