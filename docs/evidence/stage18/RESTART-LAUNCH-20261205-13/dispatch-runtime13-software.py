import json,shlex,subprocess,hashlib,time
from pathlib import Path
r=Path('/home/omaltsev/research/cpu_prefetch_research_code');v=json.loads((r/'build/stage18-retention-d531/deployment-inputs.json').read_bytes());stage='/home/omaltsev/stage18-software-preparation/operator-d531-20261205-13'
args=['systemd-run','--unit=cpu-prefetch-stage18-software13','--description=Stage18 runtime13 SOFTWARE checks only','--property=RuntimeMaxSec=5400','--property=Restart=no','--property=KillMode=control-group','--property=TimeoutStopSec=15','--','/usr/bin/python3.14','-S','-B',stage+'/qualify_stage18_operator_d531.py',v['operator_revision'],stage,v['archive_sha256'],v['clock_revision'],'--worker-revision',v['worker_revision'],'--runner-revision',v['runner_revision']]
opts=['-F','/dev/null','-o','ProxyCommand=none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=12']
p=subprocess.run(['ssh',*opts,'root@94.126.205.83',shlex.join(args)],capture_output=True,text=True,timeout=30)
out=r/'docs/evidence/stage18/RESTART-LAUNCH-20261205-13';out.mkdir(exist_ok=True)
record=dict(argv=args,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,dispatched_realtime_ns=time.time_ns(),software_only=True,operational_window_started=False)
with (out/'software-dispatch.json').open('x') as stream:json.dump(record,stream,indent=2)
print(json.dumps(record,indent=2));p.check_returncode()
