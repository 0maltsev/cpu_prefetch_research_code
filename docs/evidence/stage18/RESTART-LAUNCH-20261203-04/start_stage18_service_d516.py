"""Start one checked runtime04 invocation and retain its fresh identity."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

stage=Path(sys.argv[1]);action=sys.argv[2];profile_sha=sys.argv[3]
assert action in ('check','run') and os.getresuid()==(0,0,0)
assert re.fullmatch('[0-9a-f]{64}',profile_sha)
operator='cpu-prefetch-stage18-demo-operator-04.service'
package=Path('/opt/cpu-prefetch-stage18-demo-04')
assert hashlib.sha256((package/'profile.json').read_bytes()).hexdigest()==profile_sha
installation=json.loads((stage/'installation.json').read_bytes())
assert installation['profile_sha256']==profile_sha
assert installation['operator_revision']=='c1ac63c2ddfddd801d497cdf19586ff0e72f3edd'
assert installation['clock_revision']=='33912bd856352dab6b0a9588e35cbd48ddeeba12'
assert installation['private_runtime_verified'] is True
assert set(os.listdir('/var/lib/cpu-prefetch-stage18'))=={'admission.lock',
    'source-admission-01.json','source-admission-01.json.sig','stage18-demo-01',
    'source-admission-02.json','source-admission-02.json.sig','stage18-demo-02',
    'source-admission-03.json','source-admission-03.json.sig','stage18-demo-03','diagnostics-d513'}
unit=Path('/run/systemd/system')/operator
if action=='check':assert unit.read_text()==installation['units'][operator]
else:
    armed=json.loads((stage/'run-unit.json').read_bytes())
    assert armed['status']=='RUN_UNIT_CONFIGURED_NOT_STARTED' and armed['profile_sha256']==profile_sha
    assert hashlib.sha256(unit.read_bytes()).hexdigest()==armed['run_unit_sha256']


def fields():
    result=subprocess.run(['/usr/bin/systemctl','show',operator,
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus'],
        capture_output=True,text=True,check=True,timeout=30)
    return dict(line.split('=',1) for line in result.stdout.splitlines())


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
        save(stage/(action+'-started.json'),record);print(json.dumps(record),flush=True)
        break
    time.sleep(0.1)
else:raise RuntimeError('No fresh invocation observed; do not retry automatically')
