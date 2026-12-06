import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[3];v=json.loads((H/'verification.json').read_bytes())
for row in v['files']:
 b=(R/row['path']).read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for n in ('normal.log','asan.log'):assert '[  PASSED  ] 5 tests.' in (H/n).read_text()
assert v['execution_authority'] is v['clean_release_qualified'] is False
print(json.dumps(dict(status='PASSED',capture_cases_per_mode=5,clean_release_qualified=False,execution_authority=False),sort_keys=True))
