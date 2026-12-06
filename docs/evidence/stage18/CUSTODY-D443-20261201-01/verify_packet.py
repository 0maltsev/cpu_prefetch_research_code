"""Offline D443 consistency only; no replay, stand access, deletion or launch."""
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
 assert 'Ran 16 tests' in log and 'Ran 40 tests' in log and 'FAILED' not in log
 assert '100% tests passed' in log
for mode in ('normal','sanitizer'):
 assert 'PASS (37 checks)' in (PACKET/(mode+'-tests.log')).read_text()
assert 'Ran 51 tests' in (PACKET/'compatibility.log').read_text()
assert 'Ran 19 tests' in (PACKET/'compatibility.log').read_text()
assert '100% tests passed' in (PACKET/'compatibility.log').read_text()
assert 'error:' not in (PACKET/'static-analysis.log').read_text()
assert '487 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
schema=json.loads((ROOT/'config/schemas/stage18-pilot-store-v1.schema.json').read_bytes())
Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
records={kind:read('software-'+kind+'.json') for kind in ('scope','intent','manifest','verification')}
for record in records.values():validator.validate(record)
scope_hash=hashlib.sha256(json.dumps(records['scope'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
assert all(records[k]['scope_sha256']==scope_hash for k in ('intent','manifest','verification'))
assert records['intent']['binding']==records['manifest']['binding']
assert records['verification']['sweeps']==v['sweeps']==['native','reference']
for sweep in records['verification']['readbacks']:
 observed={r['artifact_id']:(r['size_bytes'],r['sha256']) for r in sweep['artifacts']}
 expected={r['identity']['artifact_id']:(r['identity']['size_bytes'],r['identity']['sha256']) for r in records['manifest']['objects']}
 expected.update({r['artifact_id']:(r['size_bytes'],r['sha256']) for r in records['manifest']['joined']})
 assert observed==expected and len(observed)==len(sweep['artifacts'])
assert read('document-scope.json')['changed_document_link_failures']==[]
assert read('document-scope.json')['preexisting_failure_count']==17
assert v['append_only_store_implemented'] is True and v['readiness_state']=='BLOCKED'
for k in ('independent_review_required','independent_review_performed','production_encoded_continuation_integrated','working_copy_release_implemented','physical_qualification_verified','native_capture_executed','execution_authority','storage_release_authority','operational_window_started'):assert v[k] is False,k
for k in ('scientific_stand_commands','read_only_stand_observations','research_measurements','data_release_operations'):assert v[k]==0,k
print(json.dumps(dict(status='PASSED',native_checks_per_mode=37,python_join_cases_per_mode=16,store_cases_per_mode=40,actual_record_schemas_verified=True,execution_authority=False),sort_keys=True))
