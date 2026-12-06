"""Read-only computational evidence check; no raw transfer, stand or hardware."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'PROCESSING-D454-20261201-01'
for directory in (OLD,HERE):
 v=json.loads((directory/'verification.json').read_bytes())
 for row in v['files']:
  p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
  b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
 b=(directory/'stand-probe.py').read_bytes();binding=json.loads((directory/'stand-bindings.json').read_bytes())
 assert hashlib.sha256(b).hexdigest()==binding['probe_sha256']
 assert v['scientific_measurements']==v['source_artifacts_generated']==0 and v['readiness_state']=='BLOCKED'
 assert v['stand_returncode']==0 and v['stand_originals_unchanged'] is True and v['execution_authority'] is False
old=json.loads((OLD/'stand-timing.json').read_bytes());new=json.loads((HERE/'stand-timing.json').read_bytes())
assert old['d402_numerical_sha256']==new['d402_numerical_sha256']
for a,b in zip(old['phases'],new['phases'],strict=True):
 for k in ('phase','accepted','offered','full','joined_sha256','joined_size_bytes'):assert a[k]==b[k]
assert new['elapsed_ns']<old['elapsed_ns'] and sum(p['elapsed_ns'] for p in new['phases'])<sum(p['elapsed_ns'] for p in old['phases'])
for name in ('native-normal.log','native-asan.log'):assert '[  PASSED  ] 5 tests.' in (HERE/name).read_text()
for name in ('python-normal.log','python-debug.log'):
 s=(HERE/name).read_text();assert 'Ran 8 tests' in s and '\nOK\n' in s and 'FAILED' not in s
assert '494 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
print(json.dumps(dict(status='PASSED',native_cases_per_mode=5,python_cases_per_mode=8,identical_numerical_output=True,execution_authority=False),sort_keys=True))
