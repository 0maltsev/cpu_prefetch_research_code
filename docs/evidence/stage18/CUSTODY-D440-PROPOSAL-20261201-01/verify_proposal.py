"""Offline proposed-policy bindings/arithmetic; grants no storage/run authority."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent
v=json.loads((PACKET/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
p=json.loads((ROOT/'config/stage18/proposals/d440-stand-only-custody-v1.json').read_bytes())
r=json.loads((PACKET/'resource-check.json').read_bytes());s=json.loads((PACKET/'stand-observation.json').read_bytes())
assert p['status']=='PROPOSED_NOT_ACCEPTED'
assert (p['scope']['captures'],p['scope']['temporal_blocks'],p['scope']['research_settings'])==(1440,8,180)
assert p['scope']['historical_data_affected'] is p['scope']['confirmatory_families_covered'] is False
assert p['storage']['archive_quota_bytes']==5_000_000_000_000
assert sum(p['storage'][k] for k in ('archive_quota_bytes','workspace_bytes','analysis_scratch_bytes','reserve_bytes'))==r['proposed_quota_and_reserves_bytes']
assert r['observed_free_bytes']==s['root_disk_free_bytes']
assert r['observed_free_bytes']-r['proposed_quota_and_reserves_bytes']==r['headroom_at_observation_bytes']==126547378176
assert all(p['authority'][k] is False for k in p['authority'] if k!='policy_implementation_if_accepted')
assert s['observation_only'] is True and s['experiment_started'] is s['hardware_modified'] is False
assert s['service_query_exit']==0 and s['live_research_services']==[]
assert v['changed_document_link_failures']==[] and v['accepted'] is v['execution_authority'] is False
assert all((ROOT/n).read_text().split('\n\n')[1].startswith('**STAGE18 CUSTODY POLICY PROPOSED — D440') for n in ('README.md','STATUS.md','PLAN.md'))
print(json.dumps(dict(status='PASSED',policy_status='PROPOSED_NOT_ACCEPTED',research_measurements=0,execution_authority=False),sort_keys=True))
