"""Read-only D451 software evidence check; no native capture or stand access."""
import copy,hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for mode in ('normal','debug'):
 assert 'Ran 7 tests' in (HERE/(mode+'-integration.log')).read_text()
 assert '100% tests passed, 0 tests failed out of 1' in (HERE/(mode+'-integration.log')).read_text()
 log=(HERE/(mode+'-close-fault.log')).read_text();assert 'Ran 1 test' in log and 'OK' in log and 'FAILED' not in log
schema=json.loads((ROOT/'config/schemas/stage18-archive-final-capture-v1.schema.json').read_bytes())
validator=Draft202012Validator(schema)
records={name:json.loads((HERE/('software-'+name+'.json')).read_bytes()) for name in ('validation','completion','result')}
for value in records.values():
 validator.validate(value);bad=copy.deepcopy(value);bad['execution_authority']=True;assert list(validator.iter_errors(bad))
s=records['validation'];r=records['result'];c=records['completion']
assert s['raw_reconciliation_reused_from_verified_d444'] is True and s['raw_analyses_performed_during_final_validation']==0
assert s['family_capture_frame']==r['family_capture_frame']
assert c['validation']==r['validation'] and c['status']=='COMPLETED'
assert c['reconstructed_workspace_unlinked'] is c['workspace_directory_fsync_completed'] is True
assert '493 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['stand_commands']==v['research_measurements']==v['stand_mutations']==0
assert v['execution_authority'] is False and v['readiness_state']=='BLOCKED' and v['changed_document_link_failures']==[]
print(json.dumps(dict(status='PASSED',cases_per_mode=8,full_validator_equivalence=True,execution_authority=False),sort_keys=True))
