"""Start one independently reviewed runtime05 check/run; retain every attempt."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

parser=argparse.ArgumentParser()
parser.add_argument('--stage',type=Path,required=True)
parser.add_argument('--action',choices=('check','run'),required=True)
parser.add_argument('--operator-revision',required=True)
parser.add_argument('--clock-revision',required=True)
parser.add_argument('--profile-sha256',required=True)
parser.add_argument('--installation-sha256',required=True)
arguments=parser.parse_args()
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
for value in (arguments.operator_revision,arguments.clock_revision):assert re.fullmatch('[0-9a-f]{40}',value)
for value in (arguments.profile_sha256,arguments.installation_sha256):assert re.fullmatch('[0-9a-f]{64}',value)
stage=arguments.stage.resolve(strict=True)
action=arguments.action;profile_sha=arguments.profile_sha256
operator='cpu-prefetch-stage18-demo-operator-05.service'
package=Path('/opt/cpu-prefetch-stage18-demo-05')
assert hashlib.sha256((package/'profile.json').read_bytes()).hexdigest()==profile_sha
installation_raw=(stage/'installation.json').read_bytes()
assert hashlib.sha256(installation_raw).hexdigest()==arguments.installation_sha256
installation=json.loads(installation_raw)
assert installation['profile_sha256']==profile_sha
assert installation['operator_revision']==arguments.operator_revision
assert installation['clock_revision']==arguments.clock_revision and installation['private_runtime_verified'] is True
assert installation['clock_policy']['policy_id']=='CLOCK-QUAL-LMRV2-DEMO-ONLY'
assert installation['clock_policy']['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)
assert hashlib.sha256(json.dumps(installation['clock_policy'],sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()==installation['clock_policy_sha256']
expected_data={'admission.lock','diagnostics-d513','stage18-demo-01','source-admission-01.json','source-admission-01.json.sig','stage18-demo-02','source-admission-02.json','source-admission-02.json.sig','stage18-demo-03','source-admission-03.json','source-admission-03.json.sig','stage18-demo-04','source-admission-04.json','source-admission-04.json.sig'}
assert set(os.listdir('/var/lib/cpu-prefetch-stage18'))==expected_data
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
unit=Path('/run/systemd/system')/operator
if action=='check':assert unit.read_text()==installation['units'][operator]
else:
    armed=json.loads((stage/'run-unit.json').read_bytes())
    assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED' and armed['profile_sha256']==profile_sha
    assert armed['operator_revision']==arguments.operator_revision and armed['clock_revision']==arguments.clock_revision
    assert hashlib.sha256(unit.read_bytes()).hexdigest()==armed['run_unit_sha256']


def fields(timeout):
    result=subprocess.run(['/usr/bin/systemctl','show',operator,
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus'],
        capture_output=True,text=True,check=True,timeout=timeout)
    return dict(line.split('=',1) for line in result.stdout.splitlines())


def save(path,value):
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
    with os.fdopen(descriptor,'w') as stream:
        json.dump(value,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())


before=fields(10)
assert before['ActiveState']=='inactive' and before['MainPID']==before['ControlPID']=='0'
save(stage/(action+'-start-attempt.json'),dict(action=action,profile_sha256=profile_sha,
    operator_revision=arguments.operator_revision,clock_revision=arguments.clock_revision,
    before=before,requested_realtime_ns=time.time_ns(),automatic_retry=False))
subprocess.run(['/usr/bin/systemctl','start','--no-block',operator],check=True,timeout=10)
deadline=time.monotonic_ns()+30*10**9
while time.monotonic_ns()<deadline:
    current=fields(max(.001,min(5,(deadline-time.monotonic_ns())/10**9)))
    if len(current['InvocationID'])==32 and current['InvocationID']!=before['InvocationID']:
        record=dict(action=action,profile_sha256=profile_sha,observed_realtime_ns=time.time_ns(),unit=current)
        save(stage/(action+'-started.json'),record);print(json.dumps(record),flush=True)
        break
    time.sleep(min(.1,max(0,(deadline-time.monotonic_ns())/10**9)))
else:raise RuntimeError('No fresh invocation observed; do not retry automatically')
