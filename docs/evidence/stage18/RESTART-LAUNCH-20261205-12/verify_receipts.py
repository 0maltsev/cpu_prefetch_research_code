"""Verify saved runtime12 launch evidence; create no live authority."""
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
assert installation['operator_revision']==transport['operator_revision']=='ae690b15d266acb913f98960058732a78613424f'
assert installation['source_archive_sha256']==transport['source_archive_sha256']=='b42527599752d708b20caa4cc00f3d407d88d421e22216dd0cccd906b999dd0b'
assert installation['clock_revision']==transport['clock_revision']=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
assert installation['clock_image']['sha256']=='88ac0012935493cc6702d87dbef7b9ccd6437725084f0e0253d2c0a73affed5d'

assert installation['worker_revision']==qualified['worker_revision']==transport['worker_revision']=='e203ea50b2b475f831911168fbb108dedf3e3bc5'
assert installation['runner_revision']==qualified['runner_revision']==transport['runner_revision']=='a466e07cadcb6d97fff33632ff6d464d3aef08db'
assert installation['worker_image']==qualified['worker_image']
assert installation['worker_image']['sha256']=='2c73c4b8a487945fbde84f85c6827c77c6ca8dcf00947715675afc992bcf5dbf'
assert installation['runner_image']==qualified['runner_image']
assert installation['runner_image']['sha256']=='d09268d1db1a3a7a5e9655b952e5b7ac8efe82fd0d49dc8a2fe7580cad84e78e'
assert installation['q15_fixture']==qualified['q15_fixture']
assert qualified['q15_fixture']['sha256']=='b0557d5ffd3db56c621188f45a30a12483ac5310ba6e82b4fb03173f8b096cdc'
assert qualified['software_runtime']['production_runtime_modified'] is False
assert qualified['publication_fixture']['sha256']=='de126c503d824053802343fb0ee568b67a048914e47c75a48d05c6b1834573f1'
for label in ('publication_thread-normal','publication_thread-debug'):
    row=next(r for r in qualified['records'] if r['label']==label)
    proof=row['publication_thread_proof']
    assert row['publication_thread_cases_passed']==row['publication_thread_cases'] and len(row['publication_thread_cases'])==3
    assert proof['native_cases']==3 and proof['native_image_sha256']==qualified['publication_fixture']['sha256']
    assert proof['scientific_measurements']==0 and proof['native_capture_executed'] is False
for label in ('q15_boundary-normal','q15_boundary-debug'):
    row=next(r for r in qualified['records'] if r['label']==label)
    proof=row['q15_boundary_proof']
    assert proof['test_count']==27 and proof['scientific_measurements']==0
    assert proof['cases']==proof['passed_cases'] and len(proof['cases'])==11
    assert installation['q15_boundary_test_counts'][label]==27
    assert proof['software_only'] is True and proof['operational_window_started'] is proof['hardware_qualification'] is False

assert installation['native_revision']=='aaac33b769c525698e450766a400c70fc6b21815'

assert installation['retention_peer']==qualified['retention_peer']
assert qualified['retention_peer']['sha256']=='41a0d6cd416808b86231dc2b06fb0270a19305bf8d6167031fdaedf2e841837a'
assert qualified['retention_peer']['qualification_source_revision']=='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84'
for label in ('checkpoint_retention-normal','checkpoint_retention-debug'):
    row=next(r for r in qualified['records'] if r['label']==label)
    assert row['checkpoint_retention_cases']==row['checkpoint_retention_cases_passed']==installation['checkpoint_retention_cases']
    assert len(row['checkpoint_retention_cases'])==row['checkpoint_retention_test_count']==installation['checkpoint_retention_test_counts'][label]==4
assert 'ServiceTests.test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds' in installation['store_regression_tests']

assert sha(ROOT/'results-qualified.json')==installation['qualification_sha256']
assert len(qualified['records'])==43 and all(r['returncode']==0 for r in qualified['records'])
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
assert (cases,skips)==(760,2)
assert installation['private_runtime_verified'] is True
assert read('private-runtime-loader.json')==installation['private_runtime_loaders']
assert installation['predecessor_invocation']=='61ef33ece33f48899d8cc17b22374b17'
assert installation['stopped10_invocation']=='38b55c5737ea42e989a9a5caee40daec'
assert installation['stopped09_invocation']=='dfa043625ff440cfa1c514e9583aa275'
assert installation['stopped08_invocation']=='138e3e09454a455ca91498803a82ade1'
assert installation['stopped07_invocation']=='e8a4814b2cf8492cb02ec1e11511d34a'
assert installation['stopped06_invocation']=='509a7293fa2946f28037928b2ef1ae2d'
assert installation['stopped05_invocation']=='d8465fe54c6a4849be305ce384a5e048'
assert installation['retained_source_predecessor_invocation']=='24e8c0dc63a14b4695ddfef4d9edf325'
assert installation['predecessor_readonly']['bindings']==106
profile=installation['profile_sha256'];policy=installation['clock_policy']
assert policy['policy_id']=='CLOCK-QUAL-LMRV3-DEMO-ONLY'
assert policy['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)
assert policy['per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=20000000)
assert policy['strict_per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=10000000)
policy_sha=hashlib.sha256(json.dumps(policy,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert policy_sha==installation['clock_policy_sha256']=='ecaa42dc09e1c311693d6cd7255fc1aba8f57e3b95d5781b8738c16a307a35dc'
assert policy['latency_correction_applied'] is policy['continuous_latency_error_guarantee'] is False
repair=read('failed-check-01/repair.json')
preserved=read('failed-check-01/preservation.json')
assert repair['source_bytes_changed'] is repair['production_bytes_changed'] is repair['operational_window_started'] is False
assert repair['failed_check_invocation']=='3250fcdca5ac46be9c08403b4c14c792'!=checked['check_invocation']
assert repair['source_before']['links']==2 and repair['source_after']['links']==1
assert repair['source_before']['sha256']==repair['source_after']['sha256']=='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
for key in ('device','inode','size','mode','uid','gid','mtime_ns'):
    assert repair['source_before'][key]==repair['source_after'][key]
assert repair['source_after']['ctime_ns']>=repair['source_before']['ctime_ns']
assert preserved['status']=='FAILED_CHECK_DURABLY_PRESERVED_DIAGNOSTICS_QUIESCENT'
for name,digest in repair['original_receipt_hashes'].items():
    assert sha(ROOT/'failed-check-01'/name)==digest
assert read('failed-check-01/check-started.json')['unit']['InvocationID']==repair['failed_check_invocation']
assert sha(ROOT/'failed-check-01/unit-check.service')==hashlib.sha256(installation['units']['cpu-prefetch-stage18-demo-operator-12.service'].encode()).hexdigest()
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
assert all(row['worker_revision']==installation['worker_revision'] and row['runner_revision']==installation['runner_revision'] for row in (armed,started,launch))
unit=dict(line.split('=',1) for line in launch['unit']['stdout'].splitlines())
assert unit['ActiveState']=='active' and unit['SubState']=='running'
assert unit['InvocationID']==launch['invocation']
assert unit['OnSuccess']=='cpu-prefetch-stage18-demo-exit-12.service' and unit['OnFailure']==''
assert unit['RuntimeMaxUSec']=='3d 17h 45min 20s'
assert 'RuntimeMaxSec=323120\n' in installation['units']['cpu-prefetch-stage18-demo-operator-12.service']
pub=launch['publications'];window=pub['stage18-demo-12/start.json']['record']
author=pub['stage18-demo-12/sources/author-complete.json']['record']
reservation=pub['source-admission-12.json']['record']
assert window['owner_pid']==int(unit['MainPID'])==int(started['unit']['MainPID'])
assert window['budget']['bindings']['profile_sha256']==profile
assert window['budget']['total_ns']==321920000000000 and window['budget']['operational_cap_ns']==345600000000000
assert window['budget']['named_target_utc']=='2026-12-09T21:00:00Z'
assert window['permissions']['automatic_retry_allowed'] is False
assert reservation['clock_policy']==policy and reservation['clock_policy_sha256']==policy_sha
assert reservation['schema_version']=='cpu-prefetch-stage18-demo-prospective-source-admission/12'
assert author['source_generation_performed_here'] is False
assert len(author['authored'])==72 and launch['bank_file_count']==216
assert not any(name.endswith('/failure.json') for name in pub)
assert launch['collection_namespace_exists'] is launch['execution_admission_exists'] is launch['q15_namespace_exists'] is False
assert not launch['native_entries']
assert 'stage18-demo-12/sources/verified-bank.json' not in pub
prior=json.loads((ROOT.parent/'RESTART-LAUNCH-20261203-04/launch-observation.json').read_bytes())
previous=prior['publications']['stage18-demo-04/sources/author-complete.json']['record']
def payloads(record):
    return {(r['source_ordinal'],kind):(r[kind]['sha256'],r[kind]['size_bytes'])
        for r in record['authored'] for kind in ('binary','envelope','derivation')}
assert payloads(author)==payloads(previous)
assert cleanup['sha256']==transport['source_archive_sha256']
assert cleanup['size_bytes']==transport['source_archive_size_bytes']==71585990
assert cleanup['verified_installation_sha256']==sha(ROOT/'installation.json')
assert cleanup['scientific_raw_deleted'] is cleanup['failed_evidence_deleted'] is False
print(json.dumps(dict(status='SAVED_LAUNCH_BINDINGS_VERIFIED',invocation=launch['invocation'],
    profile_sha256=profile,clock_policy_sha256=policy_sha,software_commands=43,cases=cases,native_publication_cases=6,native_q15_cases=54,total_reported_cases=cases+60,skips=skips,
    unchanged_source_artifact_count=len(payloads(author)),observed_measurements=0,
    observed_phase='SOURCE_REPLAY_PENDING_CLOCK_Q15_COLLECTION',live_authority=False,
    artifacts={str(p.relative_to(ROOT)):sha(p) for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!='verification.json'}),
    sort_keys=True,indent=2))
