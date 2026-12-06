"""Read-only D453 scripted metadata evidence; no stand or hardware action."""
import hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for n in ('normal.log','python-debug.log'):
 s=(HERE/n).read_text();assert 'Ran 8 tests' in s and '\nOK\n' in s and 'FAILED' not in s
assert 'Ran 1 test' in (HERE/'evidence-positive.log').read_text() and '\nOK\n' in (HERE/'evidence-positive.log').read_text()
assert '494 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
r=json.loads((HERE/'software-family-validation.json').read_bytes())
Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-pilot-family-v1.schema.json').read_bytes())).validate(r)
assert r['status']=='COMPLETE' and r['captures_checked']==1440 and r['contexts_checked']==48 and r['whole_plots_checked']==16
assert r['execution_authority'] is r['scientific_family_qualified'] is False
m=json.loads((HERE/'software-native-family-observations.json').read_bytes())
assert len(m['contexts'])==48 and len(m['whole_plots'])==16 and m['execution_authority'] is False
assert v['actual_native_captures']==v['research_measurements']==0 and v['readiness_state']=='BLOCKED'
print(json.dumps(dict(status='PASSED',cases_per_mode=8,scripted_frames=1440,research_measurements=0,execution_authority=False),sort_keys=True))
