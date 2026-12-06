"""Read-only verification of the bounded SOFTWARE cost probe."""
import hashlib
import json
from pathlib import Path

home=Path(__file__).resolve().parent;root=home.parents[3]
v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
collected=json.loads((home/'stand-collection.json').read_bytes())
for name,row in collected.items():
    raw=(home/('stand-'+name)).read_bytes()
    assert raw==row['text'].encode() and len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
c=json.loads(collected['completion.json']['text'])
assert c['status']=='SOFTWARE_CONTROL_VOLUME_COSTS_PASSED_NOT_WHOLE_ETA'
assert c['generation']['size_bytes']==234133415 and c['native_json']['canonical_equal_input']
assert c['native_json']['input_bytes']==c['generation']['size_bytes']
assert c['python_reader']['iterated_synthetic_page_values']==9286828
assert c['python_reader']['usage']['page_arrays']==108 and c['python_reader']['usage']['original_hash_verified']
assert c['python_reader']['reader_limits']['resident_nodes']==32000000
assert {r['backend'] for r in c['independent_full_readbacks']}=={'native','reference'}
assert all(r['size_bytes']==c['generation']['size_bytes'] and r['sha256']==c['generation']['sha256']
           for r in c['independent_full_readbacks'])
assert c['observed_affinity']==[2] and c['observed_rlimit_as']==[16*1024**3]*2
assert c['control']==1 and c['lease_bytes']==0 and c['fresh_campaign_leaf_absent']
assert c['total_elapsed_ns']<1800*10**9
assert c['compression_ratio_not_a_budget_guarantee'] and not c['semantic_hardware_validation_performed']
assert not c['whole_operational_eta_qualified'] and not c['execution_authority'] and c['scientific_measurements']==0
t=json.loads((home/'final-tool-tests.json').read_bytes());assert len(t['cases'])==13
manifest=json.loads((home/'control-volume-inputs.json').read_bytes())
for row in manifest['files']:
    p=home/row['file_name']
    if p.exists():
        raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
print(json.dumps(dict(status=v['status'],software_probe_seconds=c['total_elapsed_ns']/1e9,
                      whole_operational_eta_qualified=False,scientific_measurements=0,execution_authority=False)))
