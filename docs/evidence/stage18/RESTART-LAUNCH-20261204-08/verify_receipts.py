"""Verify saved runtime08 launch evidence; create no live authority."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent
def read(name):return json.loads((ROOT/name).read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

transport=read('transport.json');installation=read('installation.json')
qualified=read('results-qualified.json');checked=read('successful-check.json')
armed=read('run-unit.json');started=read('run-started.json')
launch=read('launch-observation-v2.json');cleanup=read('pc-cleanup.json')
estimate=read('prelaunch-estimate.json');attempt=read('run-start-attempt.json')
assert estimate['disclosed_realtime_ns']<started['observed_realtime_ns']
assert estimate['planning_range_hours']==[40,60]
assert estimate['total_service_allocation_ns']==323120000000000
assert estimate['completion_guaranteed'] is estimate['automatic_retry_allowed'] is False
assert attempt['action']=='run' and attempt['profile_sha256']==installation['profile_sha256']
assert attempt['installation_sha256']==sha(ROOT/'installation.json')
assert installation['operator_revision']==transport['operator_revision']=='c744d3d266e53488d0acd23ef917f5a9813161a1'
assert installation['source_archive_sha256']==transport['source_archive_sha256']=='c93b3425564d151febf50d097c65e4549ca619c4689872ac9915355e67b41d19'
assert installation['clock_revision']==transport['clock_revision']=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
assert installation['clock_image']['sha256']=='88ac0012935493cc6702d87dbef7b9ccd6437725084f0e0253d2c0a73affed5d'
assert installation['native_revision']=='aaac33b769c525698e450766a400c70fc6b21815'
assert sha(ROOT/'results-qualified.json')==installation['qualification_sha256']
assert len(qualified['records'])==37 and all(r['returncode']==0 for r in qualified['records'])
for label in ('service-normal','service-debug'):
    row=next(r for r in qualified['records'] if r['label']==label)
    assert row['store_regression_tests']==row['store_regressions_passed']==installation['store_regression_tests']
for label in ('native_prestart-normal','native_prestart-debug'):
    row=next(r for r in qualified['records'] if r['label']==label)
    assert row['native_prestart_regression_tests']==row['native_prestart_regressions_passed']==installation['native_prestart_regression_tests']
    assert len(row['native_prestart_regression_tests'])==3
    assert row['native_prestart_test_count']==installation['native_prestart_test_counts'][label]==15
cases=sum(int(n) for row in qualified['records'] for n in re.findall(r'Ran (\d+) tests?',row['stderr']+row['stdout']))
skips=sum(int(n) for row in qualified['records'] for n in re.findall(r'skipped=(\d+)',row['stderr']+row['stdout']))
assert (cases,skips)==(666,2)
assert installation['private_runtime_verified'] is True
assert read('private-runtime-loader.json')==installation['private_runtime_loaders']
assert installation['predecessor_invocation']=='e8a4814b2cf8492cb02ec1e11511d34a'
assert installation['stopped06_invocation']=='509a7293fa2946f28037928b2ef1ae2d'
assert installation['stopped05_invocation']=='d8465fe54c6a4849be305ce384a5e048'
assert installation['retained_source_predecessor_invocation']=='24e8c0dc63a14b4695ddfef4d9edf325'
assert installation['predecessor_readonly']['bindings']==39
profile=installation['profile_sha256'];policy=installation['clock_policy']
assert policy['policy_id']=='CLOCK-QUAL-LMRV3-DEMO-ONLY'
assert policy['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)
assert policy['per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=20000000)
assert policy['strict_per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=10000000)
policy_sha=hashlib.sha256(json.dumps(policy,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert policy_sha==installation['clock_policy_sha256']=='ecaa42dc09e1c311693d6cd7255fc1aba8f57e3b95d5781b8738c16a307a35dc'
assert policy['latency_correction_applied'] is policy['continuous_latency_error_guarantee'] is False
assert checked['check']['status']=='CHECKED_NO_WINDOW'
assert checked['check']['execution_authority'] is checked['check']['operational_window_started'] is False
inactive=dict(line.split('=',1) for line in checked['unit'].splitlines())
assert inactive['ActiveState']=='inactive' and inactive['InvocationID']==''
assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED'
assert armed['check_invocation']==checked['check_invocation']
assert launch['invocation']==started['unit']['InvocationID']!=checked['check_invocation']
assert all(row['profile_sha256']==profile for row in (checked['check'],armed,started,launch))
assert started['installation_sha256']==armed['installation_sha256']==sha(ROOT/'installation.json')
assert all(row['clock_policy']==policy and row['clock_policy_sha256']==policy_sha for row in (checked['check'],armed,launch))
unit=dict(line.split('=',1) for line in launch['unit']['stdout'].splitlines())
assert unit['ActiveState']=='active' and unit['SubState']=='running'
assert unit['InvocationID']==launch['invocation']
assert unit['OnSuccess']=='cpu-prefetch-stage18-demo-exit-08.service' and unit['OnFailure']==''
assert unit['RuntimeMaxUSec']=='3d 17h 45min 20s'
assert 'RuntimeMaxSec=323120\n' in installation['units']['cpu-prefetch-stage18-demo-operator-08.service']
pub=launch['publications'];window=pub['stage18-demo-08/start.json']['record']
author=pub['stage18-demo-08/sources/author-complete.json']['record']
reservation=pub['source-admission-08.json']['record']
assert window['owner_pid']==int(unit['MainPID'])==int(started['unit']['MainPID'])
assert window['budget']['bindings']['profile_sha256']==profile
assert window['budget']['total_ns']==321920000000000 and window['budget']['operational_cap_ns']==345600000000000
assert window['budget']['named_target_utc']=='2026-12-09T21:00:00Z'
assert window['permissions']['automatic_retry_allowed'] is False
assert reservation['clock_policy']==policy and reservation['clock_policy_sha256']==policy_sha
assert reservation['schema_version']=='cpu-prefetch-stage18-demo-prospective-source-admission/8'
assert author['source_generation_performed_here'] is False
assert len(author['authored'])==72 and launch['bank_file_count']==216
assert not any(name.endswith('/failure.json') for name in pub)
assert launch['collection_namespace_exists'] is launch['execution_admission_exists'] is launch['q15_namespace_exists'] is False
assert not launch['native_entries']
assert 'stage18-demo-08/sources/verified-bank.json' not in pub
prior=json.loads((ROOT.parent/'RESTART-LAUNCH-20261203-04/launch-observation.json').read_bytes())
previous=prior['publications']['stage18-demo-04/sources/author-complete.json']['record']
def payloads(record):
    return {(r['source_ordinal'],kind):(r[kind]['sha256'],r[kind]['size_bytes'])
        for r in record['authored'] for kind in ('binary','envelope','derivation')}
assert payloads(author)==payloads(previous)
assert cleanup['sha256']==transport['source_archive_sha256']
assert cleanup['size_bytes']==transport['source_archive_size_bytes']==68369921
assert cleanup['verified_installation_sha256']==sha(ROOT/'installation.json')
assert cleanup['scientific_raw_deleted'] is cleanup['failed_evidence_deleted'] is False
print(json.dumps(dict(status='SAVED_LAUNCH_BINDINGS_VERIFIED',invocation=launch['invocation'],
    profile_sha256=profile,clock_policy_sha256=policy_sha,software_commands=37,cases=cases,skips=skips,
    unchanged_source_artifact_count=len(payloads(author)),observed_measurements=0,
    observed_phase='SOURCE_REPLAY_PENDING_CLOCK_Q15_COLLECTION',live_authority=False,
    artifacts={p.name:sha(p) for p in sorted(ROOT.iterdir()) if p.is_file() and p.name!='verification.json'}),
    sort_keys=True,indent=2))
