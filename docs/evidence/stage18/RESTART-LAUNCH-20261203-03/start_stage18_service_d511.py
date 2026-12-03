"""Start the single fixed check or armed run, with an exclusive attempt receipt."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

stage=Path(sys.argv[1])
action=sys.argv[2]
assert action in ('check','run') and os.getresuid()==(0,0,0)
operator='cpu-prefetch-stage18-demo-operator-03.service'
package=Path('/opt/cpu-prefetch-stage18-demo-03')
profile_sha='4d8e84881d19cb8cbf1bb333d0898d90fba23dedeabfc13ac7c89e99df85a3a4'
assert hashlib.sha256((package/'profile.json').read_bytes()).hexdigest()==profile_sha
installation=json.loads((stage/'installation.json').read_bytes())
assert installation['profile_sha256']==profile_sha
assert installation['operator_revision']=='bb118e2fbf3194e9636cd716f181a4b805f3a7c2'
assert set(os.listdir('/var/lib/cpu-prefetch-stage18'))=={'admission.lock',
    'source-admission-01.json','source-admission-01.json.sig','stage18-demo-01',
    'source-admission-02.json','source-admission-02.json.sig','stage18-demo-02'}
unit=Path('/run/systemd/system')/operator
if action=='check':assert unit.read_text()==installation['units'][operator]
else:
    armed=json.loads((stage/'run-unit.json').read_bytes())
    assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED' and armed['profile_sha256']==profile_sha
    assert hashlib.sha256(unit.read_bytes()).hexdigest()==armed['run_unit_sha256']


def fields():
    output=subprocess.run(['/usr/bin/systemctl','show',operator,
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus'],
        capture_output=True,text=True,check=True,timeout=30).stdout
    return dict(line.split('=',1) for line in output.splitlines())


def save(path,value):
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(descriptor,'w') as stream:
        json.dump(value,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())


before=fields()
assert before['ActiveState']=='inactive' and before['MainPID']==before['ControlPID']=='0'
save(stage/(action+'-start-attempt.json'),dict(action=action,profile_sha256=profile_sha,
    before=before,requested_realtime_ns=time.time_ns(),automatic_retry=False))
subprocess.run(['/usr/bin/systemctl','start','--no-block',operator],check=True,timeout=30)
deadline=time.monotonic_ns()+30*10**9
while time.monotonic_ns()<deadline:
    current=fields()
    if len(current['InvocationID'])==32 and current['InvocationID']!=before['InvocationID']:
        record=dict(action=action,profile_sha256=profile_sha,observed_realtime_ns=time.time_ns(),unit=current)
        save(stage/(action+'-started.json'),record)
        print(json.dumps(record),flush=True)
        break
    time.sleep(0.1)
else:raise RuntimeError('No fresh service invocation observed; do not retry automatically')
