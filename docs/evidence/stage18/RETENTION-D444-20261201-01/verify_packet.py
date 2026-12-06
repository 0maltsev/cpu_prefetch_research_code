"""Offline D444 metadata/schema consistency; no capture replay or stand action."""
import hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
def read(name):return json.loads((PACKET/name).read_bytes())
def bound(row):
 path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
 raw=path.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
v=read('verification.json');m=read('evidence-manifest.json');s=read('source-bindings.json')
assert v['base_revision']==m['base_revision']==s['base_revision']
for rows in (m['files'],s['changed_files'],s['preserved_files']):
 assert len({r['path'] for r in rows})==len(rows)
 for row in rows:bound(row)
assert all(c['exit_code']==0 for c in v['accepted_checks'])
for mode in ('normal','debug'):
 log=(PACKET/(mode+'-tests.log')).read_text()
 assert 'Ran 14 tests' in log and '100% tests passed, 0 tests failed out of 1' in log
 assert 'D444 actual analysis/snapshot schemas and retired original readers: PASS' in log
 assert 'FAILED' not in log
 old=(PACKET/('initial-'+mode+'-tests.log')).read_text()
 assert 'Ran 14 tests' in old and 'FAILED (errors=1)' in old and 'jsonschema.exceptions.ValidationError' in old
assert '488 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
schema=json.loads((ROOT/'config/schemas/stage18-encoded-retention-v1.schema.json').read_bytes())
Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
analysis=read('software-analysis.json');snapshot=read('software-snapshot.json')
for value in (analysis,snapshot):validator.validate(value)
for k in ('binding','checkpoint_binding','original_root','original_root_identity','originals','deadline_monotonic_ns','outcome','primary_gate','claims'):assert analysis[k]==snapshot[k],k
assert snapshot['checkpoint_binding']=={k:snapshot['binding'][k] for k in snapshot['checkpoint_binding']}
assert snapshot['original_guards_retired'] is snapshot['validated_capture_context_exit_succeeded'] is True
assert all(x is False for x in snapshot['claims'].values())
assert len(snapshot['originals'])==7 and len({(r['device'],r['inode']) for r in snapshot['originals']})==7
raw=json.dumps(analysis,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
assert len(raw)==snapshot['analysis_ref']['size_bytes'] and hashlib.sha256(raw).hexdigest()==snapshot['analysis_ref']['sha256']
assert read('document-scope.json')['changed_document_link_failures']==[]
stand=read('stand-observation.json');assert len(stand['enumerated_units'])==52
assert all('MainPID=0' in rows and any(x in rows for x in ('ActiveState=inactive','ActiveState=failed')) for rows in stand['units'].values())
assert v['guarded_encoded_retention_implemented'] is v['actual_record_schemas_verified'] is True
assert v['readiness_state']=='BLOCKED' and v['read_only_stand_observations']==2
for k in ('independent_review_required','independent_review_performed','working_copy_release_implemented','checkpoint_v2_ack_implemented','native_dispatcher_complete','physical_qualification_verified','execution_authority','storage_release_authority','operational_window_started'):assert v[k] is False,k
for k in ('research_measurements','data_release_operations','source_generation_operations'):assert v[k]==0,k
print(json.dumps(dict(status='PASSED',python_cases_per_mode=14,actual_record_schemas_verified=True,guarded_encoded_retention_implemented=True,independent_review_required=False,execution_authority=False),sort_keys=True))
