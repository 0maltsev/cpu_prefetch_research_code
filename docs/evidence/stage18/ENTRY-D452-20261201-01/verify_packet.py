"""Read-only software entry evidence verification; no hardware or stand access."""
import copy,hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name in ('normal.log','asan-python-debug.log'):
 s=(HERE/name).read_text();assert 'Ran 16 tests' in s and '\nOK\n' in s and 'FAILED' not in s
assert '494 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-native-worker-entry-v1.schema.json').read_bytes()))
records={}
for name in ('request','context','entry','return'):
 records[name]=json.loads((HERE/('software-'+name+'.json')).read_bytes());validator.validate(records[name])
assert records['context']['request_sha256']==records['entry']['request_sha256']
assert records['return']['attempted']==0 and records['return']['synthetic_test_only'] is True
for name in ('entry','return'):
 bad=copy.deepcopy(records[name]);bad['execution_authority']=True;assert list(validator.iter_errors(bad))
assert v['stand_mutations']==v['research_measurements']==0 and v['readiness_state']=='BLOCKED'
print(json.dumps(dict(status='PASSED',cases_per_mode=16,research_measurements=0,execution_authority=False),sort_keys=True))
