"""Offline approval consistency; no storage or experiment action."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
v=json.loads((PACKET/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
a=json.loads((ROOT/'config/stage18/approved-pilot-custody-d440-v1.json').read_bytes())
p=json.loads((ROOT/a['proposal']['path']).read_bytes())
assert a['proposal']['sha256']==hashlib.sha256((ROOT/a['proposal']['path']).read_bytes()).hexdigest()
assert a['acceptance_decision']['sha256']==hashlib.sha256((ROOT/a['acceptance_decision']['path']).read_bytes()).hexdigest()
assert a['status']=='ACCEPTED_IMPLEMENTATION_ONLY' and p['status']=='PROPOSED_NOT_ACCEPTED'
assert a['acceptance']['owner_reply']=='Approve D440 pilot storage policy'
for selected,original in [('selected_scope','scope'),('selected_storage','storage'),('release_conditions','release_conditions'),('failure_rules','failure_rules'),('risk','risk')]:assert a[selected]==p[original]
assert a['authority']['policy_implementation'] is True
assert all(value is False for key,value in a['authority'].items() if key!='policy_implementation')
assert v['scientific_method_changed'] is v['measurements_authorized'] is v['execution_authority'] is False
assert v['changed_document_link_failures']==[]
assert all((ROOT/n).read_text().split('\n\n')[1].startswith('**STAGE18 PILOT CUSTODY ACCEPTED — D441') for n in ('README.md','STATUS.md','PLAN.md'))
print(json.dumps(dict(status='PASSED',policy_implementation_authorized=True,present_file_release=False,execution_authority=False),sort_keys=True))
