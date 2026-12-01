"""Offline D445 metadata verification; no procfs probes or experiments."""
import hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
def read(name):return json.loads((HERE/name).read_bytes())
v=read('verification.json')
for row in v['files']:
 path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
 raw=path.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for mode in ('normal','debug'):
 log=(HERE/(mode+'-tests.log')).read_text()
 assert 'Ran 10 tests' in log and '100% tests passed, 0 tests failed out of 1' in log and 'FAILED' not in log
assert '489 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
schema=json.loads((ROOT/'config/schemas/stage18-original-retirement-v1.schema.json').read_bytes())
Draft202012Validator.check_schema(schema);record=read('software-observation.json');Draft202012Validator(schema).validate(record)
assert record['parent']['child_pids']==[record['native']['pid']]
assert record['parent']['pid']!=record['native']['pid']
assert all(record[k]['original_aliases_observed']==0 for k in ('parent','native'))
assert all(record[k] is False for k in ('execution_authority','storage_release_authority','checkpoint_ack_authority','native_waiting_for_checkpoint_verified','original_content_hash_rechecked','process_exit_verified'))
assert v['changed_document_link_failures']==[] and v['readiness_state']=='BLOCKED'
assert v['research_measurements']==v['stand_commands']==v['raw_copy_release_operations']==0
assert v['independent_review_required'] is v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',cases_per_mode=10,actual_observation_schema_verified=True,execution_authority=False),sort_keys=True))
