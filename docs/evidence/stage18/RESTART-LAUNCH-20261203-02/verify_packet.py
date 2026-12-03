"""Read-only validation of the observed D507 replacement launch receipts."""
import hashlib
import json
from pathlib import Path

home=Path(__file__).resolve().parent
manifest=json.loads((home/'verification.json').read_bytes())
for row in manifest['files']:
    raw=(home/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
profile='8cba42416e8208984dde9631896d74d624415c344e967387d52c8be59131ee49'
revision='29fe7086f2684274428c21f7bad4ae6ff32df3e1'
software=json.loads((home/'results-qualified.json').read_bytes())
assert software['operator_revision']==revision and len(software['records'])==8
assert all(row['returncode']==0 for row in software['records'])
reuse=software['records'][0]
assert reuse['unchanged_files']==2398 and reuse['base_revision']=='4a410a497a78b2a1ad6cb49a9adc4228174f5395'
assert set(reuse['changed_files'])=={'tools/stage18_demo_service_admission_v1.py','tests/test_stage18_demo_service_admission_v1.py'}
assert software['superseded_harness_failure']['record']['returncode']==1
installation=json.loads((home/'installation.json').read_bytes())
assert installation['operator_revision']==revision and installation['profile_sha256']==profile
assert installation['profile_file_count']==10209 and len(installation['recovery_files'])==350
check=json.loads((home/'successful-check.json').read_bytes())['check']
assert check['status']=='CHECKED_NO_WINDOW' and check['profile_sha256']==profile
assert check['operational_window_started'] is check['execution_authority'] is False
armed=json.loads((home/'run-unit.json').read_bytes())
assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED' and armed['profile_sha256']==profile
assert armed['check_invocation']=='c0449507f3b1474d9737348e0ebeba94'
observed=json.loads((home/'launch-observation.json').read_bytes())
assert observed['operator_revision']==revision and observed['profile_sha256']==profile
assert observed['unit']['returncode']==0
unit=dict(line.split('=',1) for line in observed['unit']['stdout'].splitlines())
assert unit['ActiveState']=='active' and unit['SubState']=='running' and unit['MainPID']=='568913'
assert unit['InvocationID']==observed['invocation']=='7cfb937a7db14c278ae12fe5ea2e195e'
assert observed['bank_file_count']==216 and observed['collection_namespace_exists'] is False
assert 'failure.json' not in observed['source_entries'] and 'verified-bank.json' not in observed['source_entries']
publications=observed['publications']
permission=publications['source-admission-02.json']['record']
assert permission['schema_version']=='cpu-prefetch-stage18-demo-prospective-source-admission/2'
assert permission['history_scope']=='D507_RETAINED_SOURCES_FROM_PRESERVED_PRECOLLECTION_FAILURE'
assert permission['automatic_retry_allowed'] is False and permission['profile_sha256']==profile
assert len(set(permission['prospective_namespace_ids']))==101
start=publications['stage18-demo-02/start.json']['record']
assert start['owner_pid']==568913 and start['started_realtime_ns']==1796293978459071482
assert start['budget']['total_ns']==321920000000000 and start['budget']['operational_cap_ns']==345600000000000
assert armed['configured_realtime_ns']<start['started_realtime_ns']<observed['observed_realtime_ns']
authored=publications['stage18-demo-02/sources/author-complete.json']['record']
assert authored['source_generation_performed_here'] is False and len(authored['authored'])==72
assert len(authored['actual_process_observation']['results'])==72
assert all(row[kind]['path'].startswith('/var/lib/cpu-prefetch-stage18/stage18-demo-02/sources/bank/')
           for row in authored['authored'] for kind in ('binary','envelope','derivation'))
cleanup=json.loads((home/'pc-cleanup-new.json').read_bytes())
old=json.loads((home/'pc-cleanup-initial.json').read_bytes())
assert cleanup['raw_research_deleted'] is old['raw_research_deleted'] is False
assert cleanup['total_bytes_removed']+old['total_bytes_removed']==201620392
print('D507 replacement source-copy/replay startup verified at retained observation; no collection or completion claim')
