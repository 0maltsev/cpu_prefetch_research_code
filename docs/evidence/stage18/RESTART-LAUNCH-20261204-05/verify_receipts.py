"""Verify saved runtime05 launch bindings; create no live execution authority."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent


def read(name):return json.loads((ROOT/name).read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


installation=read('installation.json');qualified=read('results-qualified.json')
check=read('successful-check.json');armed=read('run-unit.json')
started=read('run-started.json');launch=read('launch-observation-v2.json');cleanup=read('pc-cleanup.json')
profile=installation['profile_sha256'];policy=installation['clock_policy']
assert sha(ROOT/'installation.json')=='2f02cdc2a9d552bc391e9aa9925208d567cc402c65e0ebcde7ab7555f3e6f7f4'
assert sha(ROOT/'results-qualified.json')==installation['qualification_sha256']=='e9ad1e0daa16e8992a22a59997640f2af2fc5d5fba490777ff6a8cfbbbd0ab88'
assert installation['operator_revision']=='da828567aec8400307fe9ab76bc1834de2f9ec30'
assert installation['clock_revision']=='8cf26350b295f586ce94576b288a1cf131609770'
assert installation['clock_image']['sha256']=='143a06baa1b5c1243a5bcc83ae42c9cbc2df28ac1953a53d010c4e47f5ae5270'
assert installation['clock_image']['size_bytes']==544752
assert installation['profile_file_count']==10573 and installation['private_runtime_verified'] is True
assert read('private-runtime-loader.json')==installation['private_runtime_loaders']
assert policy['policy_id']=='CLOCK-QUAL-LMRV2-DEMO-ONLY'
assert policy['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)
assert policy['continuous_latency_error_guarantee'] is policy['latency_correction_applied'] is False
policy_sha=hashlib.sha256(json.dumps(policy,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert policy_sha==installation['clock_policy_sha256']=='c65cc8f57e7f9d16478140d8eba4df79233b89a4bea25f0e1a25217c00bb7977'
assert len(qualified['records'])==33 and all(row['returncode']==0 for row in qualified['records'])
cases=sum(int(n) for row in qualified['records'] for n in re.findall(r'Ran (\d+) tests?',row['stderr']+row['stdout']))
skips=sum(int(n) for row in qualified['records'] for n in re.findall(r'skipped=(\d+)',row['stderr']+row['stdout']))
assert (cases,skips)==(550,2)
assert check['check']['status']=='CHECKED_NO_WINDOW'
assert check['check']['execution_authority'] is check['check']['operational_window_started'] is False
assert check['check_invocation']=='d62251b6a7f2410c854eb9a26cca969d'
assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED'
assert armed['check_invocation']==check['check_invocation']
assert launch['invocation']==started['unit']['InvocationID']=='d8465fe54c6a4849be305ce384a5e048'
assert started['unit']['MainPID']=='591756'
assert all(row['profile_sha256']==profile for row in (check['check'],armed,started,launch))
assert all(row['clock_policy']==policy and row['clock_policy_sha256']==policy_sha for row in (check['check'],armed,launch))
unit=dict(line.split('=',1) for line in launch['unit']['stdout'].splitlines())
assert unit['ActiveState']=='active' and unit['SubState']=='running'
assert unit['InvocationID']==launch['invocation']
assert unit['OnSuccess']=='cpu-prefetch-stage18-demo-exit-05.service'
assert unit['OnFailure']=='' and unit['RuntimeMaxUSec']=='3d 23h 45min'
pub=launch['publications'];window=pub['stage18-demo-05/start.json']['record']
assert window['owner_pid']==int(unit['MainPID'])==int(started['unit']['MainPID'])
preparation=pub['stage18-demo-05/sources/preparation.json']['record']
author=pub['stage18-demo-05/sources/author-complete.json']['record']
reservation=pub['source-admission-05.json']['record']
assert reservation['clock_policy']==policy and reservation['clock_policy_sha256']==policy_sha
assert reservation['schema_version']=='cpu-prefetch-stage18-demo-prospective-source-admission/5'
assert preparation['window_start_record_sha256']==pub['stage18-demo-05/start.json']['sha256']
assert window['budget']['bindings']['profile_sha256']==profile
assert window['budget']['total_ns']==321920000000000 and window['budget']['operational_cap_ns']==345600000000000
assert window['budget']['named_target_utc']=='2026-12-09T21:00:00Z'
assert window['permissions']['automatic_retry_allowed'] is False
assert author['source_generation_performed_here'] is False
assert launch['bank_file_count']==216 and len(author['authored'])==72
assert launch['collection_namespace_exists'] is False and not launch['native_entries']
assert launch['q15_namespace_exists'] is launch['execution_admission_exists'] is False
assert 'stage18-demo-05/sources/verified-bank.json' not in pub
assert not any(name.endswith('/failure.json') for name in pub)
prior=json.loads((ROOT.parent/'RESTART-LAUNCH-20261203-04'/'launch-observation.json').read_bytes())
previous=prior['publications']['stage18-demo-04/sources/author-complete.json']['record']


def payloads(record):
    return {(r['source_ordinal'],kind):(r[kind]['sha256'],r[kind]['size_bytes'])
            for r in record['authored'] for kind in ('binary','envelope','derivation')}


assert payloads(author)==payloads(previous)
assert cleanup['sha256']==installation['source_archive_sha256']
assert cleanup['verified_installation_sha256']==sha(ROOT/'installation.json')
assert cleanup['size_bytes']==67703832
assert cleanup['scientific_raw_deleted'] is cleanup['failed_evidence_deleted'] is False
result=dict(status='SAVED_LAUNCH_BINDINGS_VERIFIED',invocation=launch['invocation'],profile_sha256=profile,
    clock_policy_sha256=policy_sha,software_commands=33,cases=cases,skips=skips,
    unchanged_source_artifact_count=len(payloads(author)),observed_phase='SOURCE_REPLAY_PENDING_CLOCK_Q15_COLLECTION',
    observed_measurements=0,live_authority=False,
    artifacts={p.name:sha(p) for p in sorted(ROOT.iterdir()) if p.is_file() and p.name!='verification.json'})
print(json.dumps(result,sort_keys=True,indent=2))
