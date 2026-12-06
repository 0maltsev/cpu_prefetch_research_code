"""Start one independently reviewed runtime14 check/run; retain every attempt."""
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
import shlex
import subprocess
import sys
import time

Q15_BOUNDARY_CASES=('Q15DynamicFaultWindow.OpenAndResetFaultsAreOutsideTheCountedBracket', 'Q15DynamicFaultWindow.EnableAndDisableFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.FaultReadFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.BeginTimeFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.EntryCpuFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.TracePreservesOneLifecycleAndAllResidencySnapshots', 'Q15DynamicFaultWindow.PreparationClockFaultsAreOutsideTheCountedBracket', 'Q15DynamicFaultWindow.CountedBeginClockFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.CountedEndClockFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.PreparationClockFailureClosesExactlyOnceBeforeFaultSnapshots', 'Q15DynamicFaultWindow.EndTimeFailureAfterCountClosesExactlyOnce')

parser=argparse.ArgumentParser()
parser.add_argument('--stage',type=Path,required=True)
parser.add_argument('--action',choices=('check','run'),required=True)
parser.add_argument('--operator-revision',required=True)
parser.add_argument('--clock-revision',required=True)
parser.add_argument('--worker-revision',required=True)
parser.add_argument('--runner-revision',required=True)
parser.add_argument('--profile-sha256',required=True)
parser.add_argument('--installation-sha256',required=True)
arguments=parser.parse_args()
assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)
assert arguments.worker_revision=='e203ea50b2b475f831911168fbb108dedf3e3bc5'
assert re.fullmatch('[0-9a-f]{40}',arguments.worker_revision)
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
for value in (arguments.operator_revision,arguments.clock_revision):assert re.fullmatch('[0-9a-f]{40}',value)
for value in (arguments.profile_sha256,arguments.installation_sha256):assert re.fullmatch('[0-9a-f]{64}',value)
stage=arguments.stage.resolve(strict=True)
assert stage.name=='operator-d532-20261205-14-q2'
assert arguments.clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
action=arguments.action;profile_sha=arguments.profile_sha256
operator='cpu-prefetch-stage18-demo-operator-14.service'
package=Path('/opt/cpu-prefetch-stage18-demo-14')
assert hashlib.sha256((package/'profile.json').read_bytes()).hexdigest()==profile_sha
installation_raw=(stage/'installation.json').read_bytes()
assert hashlib.sha256(installation_raw).hexdigest()==arguments.installation_sha256
installation=json.loads(installation_raw)
assert installation['profile_sha256']==profile_sha
assert installation['status']=='INSTALLED_NOT_STARTED'
assert installation['native_revision']=='aaac33b769c525698e450766a400c70fc6b21815'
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
profile=json.loads((package/'profile.json').read_bytes())
assert profile['schema_version']=='cpu-prefetch-stage18-demo-service-profile/6'
assert profile['operator_revision']==arguments.operator_revision
assert profile['worker_revision']==arguments.worker_revision
assert profile['runner_revision']==arguments.runner_revision
assert profile['source_mode']=='FRESH_BANK_D532'
assert profile['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert profile['native_revision']==installation['native_revision']
assert profile['plan_sha256']==hashlib.sha256((package/'source'/'config/stage18/candidates/demo360-d532-20261205/service-plan.json').read_bytes()).hexdigest()
assert installation['operator_revision']==arguments.operator_revision
assert installation['clock_revision']==arguments.clock_revision and installation['private_runtime_verified'] is True
assert installation['worker_revision']==arguments.worker_revision
assert installation['runner_revision']==arguments.runner_revision
assert installation['source_mode']=='FRESH_BANK_D532'
assert installation['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert installation['predecessor_readonly']['status']=='ACTUAL_HISTORICAL_CUSTODY_VERIFIED'
assert installation['predecessor_readonly']['bindings']==706
assert installation['predecessor_readonly']['directory_bindings']==30
assert installation['predecessor_readonly']['diagnostic_bindings']==7
assert installation['q15_boundary_cases']==list(Q15_BOUNDARY_CASES)
assert set(installation['q15_boundary_test_counts'])=={'q15_boundary-normal','q15_boundary-debug'}
assert all(type(count) is int and count>=27 for count in installation['q15_boundary_test_counts'].values())
assert installation['q15_fixture']['qualification_source_revision']==arguments.runner_revision and installation['q15_fixture']['source_clean'] is True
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
expected_data={'admission.lock','diagnostics-d513','stage18-demo-01','source-admission-01.json','source-admission-01.json.sig','stage18-demo-02','source-admission-02.json','source-admission-02.json.sig','stage18-demo-03','source-admission-03.json','source-admission-03.json.sig','stage18-demo-04','source-admission-04.json','source-admission-04.json.sig','stage18-demo-05','source-admission-05.json','source-admission-05.json.sig',
    'stage18-demo-06','source-admission-06.json','source-admission-06.json.sig','diagnostics-d521',
    'stage18-demo-07','source-admission-07.json','source-admission-07.json.sig',
    'stage18-demo-08','source-admission-08.json','source-admission-08.json.sig',
    'stage18-demo-09','source-admission-09.json','source-admission-09.json.sig',
    'stage18-demo-10','source-admission-10.json','source-admission-10.json.sig',
    'stage18-demo-11','source-admission-11.json','source-admission-11.json.sig',
    'stage18-demo-12','source-admission-12.json','source-admission-12.json.sig',
    'stage18-demo-13','source-admission-13.json','source-admission-13.json.sig'}
assert set(os.listdir('/var/lib/cpu-prefetch-stage18'))==expected_data
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
unit=Path('/run/systemd/system')/operator
original=installation['units'][operator]
expected_start=f'ExecStart=/usr/bin/python3.14 -B {package}/stage18_demo_service_v1.py check --profile-sha256 {profile_sha}\n'
assert original.count(expected_start)==1
assert profile['clock_policy']==installation['clock_policy']
assert profile['clock_policy_sha256']==installation['clock_policy_sha256']

state04=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-04.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state04.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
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









if action=='check':assert unit.read_text()==original
else:
    armed=json.loads((stage/'run-unit.json').read_bytes())
    assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED' and armed['profile_sha256']==profile_sha
    assert armed['operator_revision']==arguments.operator_revision and armed['clock_revision']==arguments.clock_revision
    assert armed['worker_revision']==arguments.worker_revision
    assert armed['runner_revision']==arguments.runner_revision
    assert armed['source_mode']=='FRESH_BANK_D532' and armed['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
    assert armed['installation_sha256']==arguments.installation_sha256
    expected_run=original.replace('software admission check','approved D532 fresh-source runtime14 attempt')
    expected_run=expected_run.replace('\n\n[Service]','\nOnSuccess=cpu-prefetch-stage18-demo-exit-14.service\n\n[Service]',1)
    expected_run=expected_run.replace(' check --profile-sha256 ',' run --profile-sha256 ',1)
    assert unit.read_text()==expected_run
    assert hashlib.sha256(unit.read_bytes()).hexdigest()==armed['run_unit_sha256']


def fields(timeout):
    result=subprocess.run(['/usr/bin/systemctl','show',operator,
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus,FragmentPath,DropInPaths,NeedDaemonReload,ExecStart,OnSuccess,OnFailure'],
        capture_output=True,text=True,check=True,timeout=timeout)
    return dict(line.split('=',1) for line in result.stdout.splitlines())


def save(path,value):
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
    with os.fdopen(descriptor,'w') as stream:
        json.dump(value,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())


before=fields(10)
assert before['ActiveState']=='inactive' and before['MainPID']==before['ControlPID']=='0'
assert before['FragmentPath']==str(unit) and before['DropInPaths']=='' and before['NeedDaemonReload']=='no'
assert before['OnSuccess']==('cpu-prefetch-stage18-demo-exit-14.service' if action=='run' else '')
assert before['OnFailure']==''
loaded_argv=re.findall(r'argv\[\]=(.*?) ;',before['ExecStart'])
assert len(loaded_argv)==1
assert shlex.split(loaded_argv[0])==['/usr/bin/python3.14','-B',str(package/'stage18_demo_service_v1.py'),
    action,'--profile-sha256',profile_sha]
save(stage/(action+'-start-attempt.json'),dict(action=action,profile_sha256=profile_sha,
    operator_revision=arguments.operator_revision,clock_revision=arguments.clock_revision,worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b',
    installation_sha256=arguments.installation_sha256,
    before=before,requested_realtime_ns=time.time_ns(),automatic_retry=False))
subprocess.run(['/usr/bin/systemctl','start','--no-block',operator],check=True,timeout=10)
deadline=time.monotonic_ns()+30*10**9
while time.monotonic_ns()<deadline:
    current=fields(max(.001,min(5,(deadline-time.monotonic_ns())/10**9)))
    if len(current['InvocationID'])==32 and current['InvocationID']!=before['InvocationID']:
        record=dict(action=action,profile_sha256=profile_sha,observed_realtime_ns=time.time_ns(),unit=current,
            installation_sha256=arguments.installation_sha256,
            operator_revision=arguments.operator_revision,clock_revision=arguments.clock_revision,worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b')
        save(stage/(action+'-started.json'),record);print(json.dumps(record),flush=True)
        break
    time.sleep(min(.1,max(0,(deadline-time.monotonic_ns())/10**9)))
else:raise RuntimeError('No fresh invocation observed; do not retry automatically')
