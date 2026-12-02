"""Read-only D495 packet verification; optional committed revision."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3]
v=json.loads((home/'verification.json').read_bytes())


def read(name):
    return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()


for row in v['files']:
    raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
stand=json.loads((home/'stand-reports.json').read_bytes())
for name,row in stand['files'].items():
    raw=row['text'].encode();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    if name.endswith('.log'):
        assert (home/name).read_bytes()==raw and 'Ran 76 tests' in row['text'] and '\nOK\n' in row['text'] and 'skipped' not in row['text']
    if name.startswith('tests-'):
        result=json.loads(raw);assert result['returncode']==0 and result['scientific_measurements']==0 and not result['hardware_controls_changed']
manifest=json.loads((home/'software-package-manifest.json').read_bytes());rows={row['path']:row for row in manifest['files']}
for name in v['tested_source_files']:
    row=rows[name];raw=read(name);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],name
assert stand['manifest_files']==2001 and not stand['post_test_state']['active_test_processes']
assert stand['post_test_state']['demo_operator_state']=='inactive' and stand['post_test_state']['control']==1
assert stand['post_test_state']['lease_bytes']==0 and stand['post_test_state']['fresh_window_absent']
namespace=json.loads(stand['files']['namespace.json']['text'])
assert namespace['uid']==0 and namespace['mode']==0o700 and namespace['created'] and namespace['fresh_window_absent']
assert set(namespace['old_home_rejections'])=={'window','platform'} and not namespace['operational_window_started']
for mode in ('normal','debug'):
    raw=(home/('local-'+mode+'.log')).read_text();assert 'Ran 76 tests' in raw and '\nOK\n' in raw
assert '100% tests passed, 0 tests failed out of 5' in (home/'adjacent-ctest.log').read_text()
assert '513 implementation' in (home/'repository.log').read_text()
planning=json.loads((home/'cold-planning.json').read_bytes());proof=json.loads((home/'development-native-layouts.json').read_bytes())
assert planning['captures']==360 and planning['shared_contexts']==12 and planning['maximum_capture_mapping_bytes']==4829786112
assert planning['raw_family_wire_payload_ceiling_bytes']==1068314580480 and planning['primary_and_node_archive_upper_bytes']==1073771828520
assert planning['whole_archive_upper_bytes'] is planning['whole_memory_upper_bound_bytes'] is None
assert not planning['whole_resource_profile_qualified'] and not planning['whole_operational_eta_qualified']
assert len(planning['rows'])==len(proof['report']['captures'])==360 and len(proof['report']['contexts'])==12
assert proof['native_layouts_computed'] and not proof['native_layouts_verified'] and not proof['execution_authority']
assert planning['native_request_sha256']==proof['native_request_sha256']==stand['native_request_copy']['sha256']
cleanup=json.loads((home/'pc-cleanup.json').read_bytes())
assert cleanup['total_bytes']==13119282 and not cleanup['scientific_data_deleted'] and not cleanup['stand_originals_deleted']
assert not v['execution_authority'] and v['scientific_measurements']==0
print(json.dumps(dict(status=v['status'],cases_per_mode=76,cold_layouts=360,execution_authority=False)))
