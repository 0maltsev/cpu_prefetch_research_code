"""Verify accepted prospective demo choices; no experiment or stand access."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
r=json.loads((HERE/'bindings.json').read_bytes())
for row in r['files']:
 b=(ROOT/row['path']).read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
s=json.loads((ROOT/'config/stage18/approved-demo-d463-d464-v1.json').read_bytes())
assert s['complete_blocks']==2 and s['settings_per_block']==180 and s['maximum_captures']==360 and s['source_count']==72 and s['shared_context_count']==12
assert (s['warmup_seconds'],s['measurement_seconds'],s['recovery_seconds'],s['operational_cap_seconds'])==(5,1,60,345600)
assert s['implementation_authority'] and s['software_qualification_authority'] and s['low_or_undefined_neff_is_informational']
for k in ['source_generation_authority','empirical_qualification_authority','measurement_authority','execution_authority','operational_window_start_authority','operational_window_reset_authority','storage_release_authority']:assert s[k] is False
assert r['scientific_measurements']==r['scientific_source_artifacts_generated']==0
print(json.dumps(dict(status='PASSED',design='DEMO360',cap_hours=96,execution_authority=False),sort_keys=True))
