# FROZEN RUNTIME14 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime14 deployment contract is not enabled')

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

EXPECTED_LABELS=[part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')]
EXPECTED_LABELS.extend(('legacy_clock_policy-normal','legacy_clock_policy-debug',
    'native_prestart-normal','native_prestart-debug',
    'publication_thread-normal','publication_thread-debug',
    'q15_boundary-normal','q15_boundary-debug',
    'checkpoint_retention-normal','checkpoint_retention-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution'))

NATIVE_PRESTART_REGRESSIONS=('ProcessTests.test_actual_native_sink_headroom_rejects_32k_and_one_byte_short', 'ProcessTests.test_actual_native_sink_exact_64k_reaches_waiting_without_grant', 'ProcessTests.test_actual_native_sink_file_and_deadline_guards_remain_enforced')
if not NATIVE_PRESTART_REGRESSIONS:raise RuntimeError('Runtime14 handoff not frozen: mandatory native prestart regressions pending Main confirmation')

PUBLICATION_CASES=('NativeBackendSoftware.EncodedPrefixUsesDurableClosedNativeOutputs', 'NativeDirectoryEncodedSoftware.ControllerThreadPublishesSixOriginalsThenCheckpointAndLedger', 'NativeDirectoryEncodedSoftware.StrictFactoryRetainsForeignThreadFailureAndUnderlyingDiagnostic')

Q15_BOUNDARY_CASES=('Q15DynamicFaultWindow.OpenAndResetFaultsAreOutsideTheCountedBracket', 'Q15DynamicFaultWindow.EnableAndDisableFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.FaultReadFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.BeginTimeFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.EntryCpuFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.TracePreservesOneLifecycleAndAllResidencySnapshots', 'Q15DynamicFaultWindow.PreparationClockFaultsAreOutsideTheCountedBracket', 'Q15DynamicFaultWindow.CountedBeginClockFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.CountedEndClockFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.PreparationClockFailureClosesExactlyOnceBeforeFaultSnapshots', 'Q15DynamicFaultWindow.EndTimeFailureAfterCountClosesExactlyOnce')

CHECKPOINT_RETENTION_CASES=('RetentionBudgetTests.test_early_checkpoint_archives_releases_and_acks_same_original_deadline', 'RetentionBudgetTests.test_expired_scope_rejects_without_ack_or_original_release', 'RetentionBudgetTests.test_request_beyond_caller_deadline_rejects_without_ack', 'RetentionBudgetTests.test_request_beyond_finite_composed_bound_rejects_without_ack')

parser=argparse.ArgumentParser(description='Arm runtime14 after an actual successful no-Window check; never start it.')
parser.add_argument('--operator-revision',required=True)
parser.add_argument('--clock-revision',required=True)
parser.add_argument('--worker-revision',required=True)
parser.add_argument('--runner-revision',required=True)
parser.add_argument('--stage',required=True,type=Path)
parser.add_argument('--check-invocation',required=True)
parser.add_argument('--installation-sha256',required=True)
arguments=parser.parse_args()
assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)
assert arguments.worker_revision=='e203ea50b2b475f831911168fbb108dedf3e3bc5'
assert re.fullmatch('[0-9a-f]{40}',arguments.worker_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.operator_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.clock_revision)
assert re.fullmatch('[0-9a-f]{32}',arguments.check_invocation)
assert re.fullmatch('[0-9a-f]{64}',arguments.installation_sha256)
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
assert stage.name=='operator-d532-20261205-14-q2'
assert arguments.clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
package=Path('/opt/cpu-prefetch-stage18-demo-14')
operator='cpu-prefetch-stage18-demo-operator-14.service'
observer='cpu-prefetch-stage18-demo-exit-14.service'
unit=Path('/run/systemd/system')/operator
data=Path('/var/lib/cpu-prefetch-stage18')
expected_data={'admission.lock','diagnostics-d513','stage18-demo-01','source-admission-01.json','source-admission-01.json.sig','stage18-demo-02','source-admission-02.json','source-admission-02.json.sig','stage18-demo-03','source-admission-03.json','source-admission-03.json.sig','stage18-demo-04','source-admission-04.json','source-admission-04.json.sig','stage18-demo-05','source-admission-05.json','source-admission-05.json.sig',
    'stage18-demo-06','source-admission-06.json','source-admission-06.json.sig','diagnostics-d521',
    'stage18-demo-07','source-admission-07.json','source-admission-07.json.sig',
    'stage18-demo-08','source-admission-08.json','source-admission-08.json.sig',
    'stage18-demo-09','source-admission-09.json','source-admission-09.json.sig',
    'stage18-demo-10','source-admission-10.json','source-admission-10.json.sig',
    'stage18-demo-11','source-admission-11.json','source-admission-11.json.sig',
    'stage18-demo-12','source-admission-12.json','source-admission-12.json.sig',
    'stage18-demo-13','source-admission-13.json','source-admission-13.json.sig'}
installation_raw=(stage/'installation.json').read_bytes()
assert hashlib.sha256(installation_raw).hexdigest()==arguments.installation_sha256
installation=json.loads(installation_raw)
assert installation['status']=='INSTALLED_NOT_STARTED'
assert installation['stopped11_invocation']=='61ef33ece33f48899d8cc17b22374b17'
assert installation['stopped12_invocation']=='1bf088adddde4a46b369cc3661d576fe'
assert installation['predecessor_invocation']=='efde84cab7c64f18bfd9da9aea93319b'
assert installation['stopped10_invocation']=='38b55c5737ea42e989a9a5caee40daec'
assert installation['stopped09_invocation']=='dfa043625ff440cfa1c514e9583aa275'
assert installation['stopped08_invocation']=='138e3e09454a455ca91498803a82ade1'
assert installation['stopped07_invocation']=='e8a4814b2cf8492cb02ec1e11511d34a'
assert installation['stopped06_invocation']=='509a7293fa2946f28037928b2ef1ae2d'
assert installation['stopped05_invocation']=='d8465fe54c6a4849be305ce384a5e048'
assert installation['retained_source_predecessor_invocation']=='24e8c0dc63a14b4695ddfef4d9edf325'
assert installation['operator_revision']==arguments.operator_revision
assert installation['native_revision']=='aaac33b769c525698e450766a400c70fc6b21815'
assert installation['clock_revision']==arguments.clock_revision
assert installation['worker_revision']==arguments.worker_revision
assert installation['runner_revision']==arguments.runner_revision
assert installation['source_mode']=='FRESH_BANK_D532'
assert installation['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert installation['predecessor_readonly']['status']=='ACTUAL_HISTORICAL_CUSTODY_VERIFIED'
assert installation['predecessor_readonly']['bindings']==706
assert installation['predecessor_readonly']['directory_bindings']==30
assert installation['predecessor_readonly']['diagnostic_bindings']==7
assert installation['runner_image']['qualification_source_revision']==arguments.runner_revision and installation['runner_image']['source_clean'] is True
assert installation['worker_image']['qualification_source_revision']==arguments.worker_revision and installation['worker_image']['source_clean'] is True
assert installation['clock_policy']['policy_id']=='CLOCK-QUAL-LMRV3-DEMO-ONLY'
assert installation['clock_policy_sha256']=='ecaa42dc09e1c311693d6cd7255fc1aba8f57e3b95d5781b8738c16a307a35dc'
assert installation['clock_policy']['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)

assert installation['clock_policy']['schema_version']=='cpu-prefetch-stage18-demo-clock-policy/3'
assert installation['clock_policy']['per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=20000000)
assert installation['clock_policy']['strict_per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=10000000)
assert installation['clock_policy']['strict_policy_limits']==dict(interval_width_picoseconds=200000,offset_lower_picoseconds=-100000,
    offset_upper_picoseconds=100000,midpoint_range_twice_picoseconds=100000)
assert installation['clock_policy']['exploratory_only'] is True and installation['clock_policy']['latency_correction_applied'] is False
assert installation['clock_policy']['continuous_latency_error_guarantee'] is False

assert hashlib.sha256(json.dumps(installation['clock_policy'],sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()==installation['clock_policy_sha256']
assert installation['private_runtime_verified'] is True
assert {row['image'] for row in installation['private_runtime_loaders']}=={'cpu_prefetch_q15_clock_qualification_tool','cpu_prefetch_runner','cpu_prefetch_stage18_worker'}
assert installation['qualification_record_count']==43
assert installation['checkpoint_retention_cases']==list(CHECKPOINT_RETENTION_CASES)
assert set(installation['checkpoint_retention_test_counts'])=={'checkpoint_retention-normal','checkpoint_retention-debug'}
assert all(type(count) is int and count>=len(CHECKPOINT_RETENTION_CASES) for count in installation['checkpoint_retention_test_counts'].values())
assert installation['q15_boundary_cases']==list(Q15_BOUNDARY_CASES)
assert set(installation['q15_boundary_test_counts'])=={'q15_boundary-normal','q15_boundary-debug'}
assert all(type(count) is int and count>=27 for count in installation['q15_boundary_test_counts'].values())
assert installation['q15_fixture']['qualification_source_revision']==arguments.runner_revision and installation['q15_fixture']['source_clean'] is True
assert installation['publication_thread_cases']==list(PUBLICATION_CASES)
assert installation['publication_thread_case_counts']=={'publication_thread-normal':len(PUBLICATION_CASES),'publication_thread-debug':len(PUBLICATION_CASES)}
assert installation['publication_fixture']['qualification_source_revision']==arguments.worker_revision and installation['publication_fixture']['source_clean'] is True
assert installation['native_prestart_regression_tests']==list(NATIVE_PRESTART_REGRESSIONS)
assert set(installation['native_prestart_test_counts'])=={'native_prestart-normal','native_prestart-debug'}
assert all(type(count) is int and count>=len(NATIVE_PRESTART_REGRESSIONS) for count in installation['native_prestart_test_counts'].values())
assert installation['qualification_labels']==EXPECTED_LABELS
assert installation['retention_peer']['qualification_source_revision']=='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84'
assert installation['retention_peer']['source_clean'] is True
assert installation['retention_peer']['scope']=='SOFTWARE_IPC_PEER_ONLY_NO_CAPTURE_OR_HARDWARE_AUTHORITY'
assert installation['store_regression_tests']==['ServiceTests.test_real_store_opens_before_actual_execution_admission_and_closes_after_completion', 'ServiceTests.test_actual_admission_rejects_closed_store_without_publication_or_spawn', 'ServiceTests.test_store_open_failure_closes_before_any_platform_qualification_or_spawn', 'ServiceTests.test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds', 'ServiceTests.test_successor14_authors_and_verifies_fresh_sources_once_before_native_preparation', 'ServiceTests.test_fresh_source_author_failure_closes_without_verify_native_or_retry', 'ServiceTests.test_fresh_source_verification_failure_closes_without_native_or_retry', 'ServiceTests.test_fresh_source_profile_or_retained_bank_mismatch_rejects_before_window', 'ServiceTests.test_failed_frozen_context_stops_before_hardware_or_collection']
assert installation['predecessor_readonly']['status']=='ACTUAL_HISTORICAL_CUSTODY_VERIFIED'
profile=installation['profile_sha256']
assert re.fullmatch('[0-9a-f]{64}',profile)
assert hashlib.sha256((package/'profile.json').read_bytes()).hexdigest()==profile
protected_profile=json.loads((package/'profile.json').read_bytes())
assert protected_profile['schema_version']=='cpu-prefetch-stage18-demo-service-profile/6'
assert protected_profile['worker_revision']==arguments.worker_revision
assert protected_profile['runner_revision']==arguments.runner_revision
assert protected_profile['source_mode']=='FRESH_BANK_D532'
assert protected_profile['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert set(os.listdir(data))==expected_data
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
predecessor=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-04.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in predecessor.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='24e8c0dc63a14b4695ddfef4d9edf325',ExecMainStatus='1')

state05=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-05.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state05.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='d8465fe54c6a4849be305ce384a5e048',ExecMainStatus='1')

state06=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-06.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state06.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='509a7293fa2946f28037928b2ef1ae2d',ExecMainStatus='1')

state07=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-07.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state07.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='e8a4814b2cf8492cb02ec1e11511d34a',ExecMainStatus='1')

state08=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-08.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state08.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='138e3e09454a455ca91498803a82ade1',ExecMainStatus='1')

state09=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-09.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state09.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='dfa043625ff440cfa1c514e9583aa275',ExecMainStatus='1')

state10=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-10.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state10.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='38b55c5737ea42e989a9a5caee40daec',ExecMainStatus='1')

state11=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-11.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state11.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='61ef33ece33f48899d8cc17b22374b17',ExecMainStatus='1')

state12=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-12.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state12.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='1bf088adddde4a46b369cc3661d576fe',ExecMainStatus='1')

state13=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-13.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state13.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',InvocationID='efde84cab7c64f18bfd9da9aea93319b',ExecMainStatus='1')









shown=subprocess.run(['/usr/bin/systemctl','show',operator,
    '--property=ActiveState,SubState,MainPID,ControlPID,Result,ExecMainStatus,OnSuccess,OnFailure,InvocationID'],
    capture_output=True,text=True,check=True,timeout=30).stdout
state=dict(line.split('=',1) for line in shown.splitlines())
# The actual successful oneshot has no live InvocationID once inactive.
# Verify its exact completed identity below through journal and start receipts.
assert state==dict(ActiveState='inactive',SubState='dead',MainPID='0',ControlPID='0',Result='success',
    ExecMainStatus='0',OnSuccess='',OnFailure='',InvocationID=''),state
journal=subprocess.run(['/usr/bin/journalctl','_SYSTEMD_INVOCATION_ID='+arguments.check_invocation,
    '-n','100','--no-pager','-o','json'],capture_output=True,text=True,check=True,timeout=30).stdout
journal_records=[json.loads(line) for line in journal.splitlines()]
checks=[]
for entry in journal_records:
    try:record=json.loads(entry.get('MESSAGE',''))
    except (ValueError,TypeError):continue
    if type(record) is dict and record.get('status')=='CHECKED_NO_WINDOW':
        assert entry['_SYSTEMD_INVOCATION_ID']==arguments.check_invocation
        assert entry['_SYSTEMD_UNIT']==operator and entry['_UID']=='0'
        checks.append(record)
assert len(checks)==1 and checks[0]['profile_sha256']==profile
check_started=json.loads((stage/'check-started.json').read_bytes())
check_attempt=json.loads((stage/'check-start-attempt.json').read_bytes())
for receipt in (check_started,check_attempt):
    assert receipt['action']=='check' and receipt['profile_sha256']==profile
    assert receipt['installation_sha256']==arguments.installation_sha256
    assert receipt['operator_revision']==arguments.operator_revision and receipt['clock_revision']==arguments.clock_revision
    assert receipt['worker_revision']==arguments.worker_revision
    assert receipt['runner_revision']==arguments.runner_revision
    assert receipt['source_mode']=='FRESH_BANK_D532' and receipt['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert check_started['unit']['InvocationID']==arguments.check_invocation
assert not os.path.lexists(stage/'run-start-attempt.json')
assert not os.path.lexists(stage/'run-started.json')
assert checks[0]['operational_window_started'] is checks[0]['execution_authority'] is False
original=installation['units'][operator]
assert unit.read_text()==original and original.count(' check --profile-sha256 ')==1
assert (unit.parent/observer).read_text()==installation['units'][observer]
run=original.replace('software admission check','approved D532 fresh-source runtime14 attempt')
run=run.replace('\n\n[Service]','\nOnSuccess='+observer+'\n\n[Service]',1)
run=run.replace(' check --profile-sha256 ',' run --profile-sha256 ',1)


def write(path,raw,mode=0o600):
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,mode)
    with os.fdopen(descriptor,'wb') as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())


write(stage/'successful-check.json',(json.dumps(dict(check=checks[0],unit=shown,journal=journal_records,
    check_invocation=arguments.check_invocation,scientific_measurements=0),sort_keys=True,indent=2)+'\n').encode())
write(stage/'check-mode-unit.txt',original.encode())
temporary=unit.with_name(unit.name+'.new')
write(temporary,run.encode(),0o444);os.replace(temporary,unit)
descriptor=os.open(unit.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
try:os.fsync(descriptor)
finally:os.close(descriptor)
subprocess.run(['/usr/bin/systemd-analyze','verify',str(unit),str(unit.parent/observer)],check=True,timeout=30)
subprocess.run(['/usr/bin/systemctl','daemon-reload'],check=True,timeout=30)
shown=subprocess.run(['/usr/bin/systemctl','show',operator,
    '--property=ActiveState,MainPID,ControlPID,ExecStart,ExecStopPost,OnSuccess,OnFailure,NeedDaemonReload,RuntimeMaxUSec,TimeoutStopUSec,MemoryMax,LimitAS,LimitMEMLOCK,LimitNOFILE,Slice,DropInPaths'],
    capture_output=True,text=True,check=True,timeout=30).stdout
fields=dict(line.split('=',1) for line in shown.splitlines())
assert fields['ActiveState']=='inactive' and fields['MainPID']==fields['ControlPID']=='0'
assert fields['OnSuccess']==observer and fields['OnFailure']=='' and fields['NeedDaemonReload']=='no'
assert fields['Slice']=='-.slice' and fields['DropInPaths']==''
assert fields['RuntimeMaxUSec']=='3d 17h 45min 20s' and fields['TimeoutStopUSec']=='4min'
assert fields['MemoryMax']=='137438953472' and fields['LimitAS']==fields['LimitMEMLOCK']=='34359738368'
assert fields['LimitNOFILE']=='8192' and ' run --profile-sha256 '+profile in fields['ExecStart']
assert '/run/cpu-prefetch-stage18-demo-operator-14/stop_post.py' in fields['ExecStopPost']
assert set(os.listdir(data))==expected_data
report=dict(status='RUN_UNIT_CONFIGURED_NOT_STARTED',operator_revision=arguments.operator_revision,
    clock_policy=installation['clock_policy'],clock_policy_sha256=installation['clock_policy_sha256'],
    source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b',
    clock_revision=installation['clock_revision'],worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,
    profile_sha256=profile,check_invocation=arguments.check_invocation,
    installation_sha256=arguments.installation_sha256,
    loaded_unit=shown,run_unit_sha256=hashlib.sha256(run.encode()).hexdigest(),
    configured_realtime_ns=time.time_ns(),scientific_measurements=0,operational_window_started=False)
write(stage/'run-unit.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=report['status'],profile_sha256=profile,scientific_measurements=0)),flush=True)
