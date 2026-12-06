"""Offline D447 software-evidence checks. No unlink, replay or stand access."""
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
 assert 'Ran 13 tests' in log and '100% tests passed, 0 tests failed out of 1' in log
 assert 'FAILED' not in log and 'skipped' not in log
assert 'Ran 40 tests' in (HERE/'legacy-store-and-initial-release.log').read_text()
assert 'Ran 14 tests' in (HERE/'retention-compatibility.log').read_text()
assert '100% tests passed' in (HERE/'retention-compatibility.log').read_text()
assert '490 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
schema=json.loads((ROOT/'config/schemas/stage18-pilot-release-v1.schema.json').read_bytes())
Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
records={kind:read('software-'+kind+'.json') for kind in ('scope','intent','receipt','snapshot')}
for record in records.values():validator.validate(record)
i=records['intent'];r=records['receipt'];s=records['snapshot']
assert i['originals']==r['originals'] and len(i['originals'])==7
assert i['transaction_id']==r['transaction_id']==s['transaction_id']
assert i['binding']==r['binding']==s['binding']
assert i['scope_sha256']==r['scope_sha256']==s['store_scope_sha256']
assert i['execution_admission_sha256']==r['execution_admission_sha256']==s['execution_admission_sha256']
raw=json.dumps(i,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
assert r['intent']['size_bytes']==len(raw) and r['intent']['sha256']==hashlib.sha256(raw).hexdigest()
raw=json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
assert s['release_receipt']['size_bytes']==len(raw) and s['release_receipt']['sha256']==hashlib.sha256(raw).hexdigest()
assert s['working_copy_release_completed'] is s['workspace_credit_committed'] is True
assert s['execution_authority'] is s['checkpoint_ack_authority'] is False
assert v['production_admission_issuer_implemented'] is v['v2_checkpoint_ack_implemented'] is False
assert v['stand_commands']==v['research_measurements']==v['stand_data_release_operations']==0
assert v['changed_document_link_failures']==[] and v['readiness_state']=='BLOCKED'
assert v['independent_review_required'] is v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',release_cases_per_mode=13,legacy_storage_cases=40,retention_cases=14,actual_record_schemas_verified=True,production_admission_issuer_implemented=False,execution_authority=False),sort_keys=True))
