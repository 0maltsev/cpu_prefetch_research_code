from pathlib import Path
import json,time,datetime,subprocess
r=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d380-1')
names=('plan-admission/plan-evidence.json','plan-admission/compatibility.json','plan-admission/failure.json','source-author/completion.json','clock-qualification/completion.json','q15-qualification/terminal.json','qualification-evidence/index.json','controller-failure.json','qualified-plan-admission.json','resource-admission.json','scoped-journal','pilot-authorization.json','admission-complete.json','controller-handoff.json','isolation/s180-restoration.json')
out={'observed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'entries':{}}
for n in names:
 p=r/n
 if p.exists():
  s=p.stat();out['entries'][n]={'exists':True,'size_bytes':s.st_size,'modified_at_utc':datetime.datetime.fromtimestamp(s.st_mtime,datetime.timezone.utc).isoformat()}
 else:out['entries'][n]={'exists':False}
out['plan_admission_reports']={}
for name in ('plan-admission/plan-evidence.json','plan-admission/compatibility.json'):
 p=r/name
 if p.is_file():
  assert p.stat().st_size<65536
  out['plan_admission_reports'][name]=json.loads(p.read_bytes())
out['root_children']=sorted(p.name for p in r.iterdir())
out['unit']=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-7.service','--property=ExecStopPost,ExecMainExitTimestamp,Result,MainPID,NRestarts'],check=True,capture_output=True,text=True,timeout=10).stdout
print(json.dumps(out,sort_keys=True,indent=2))
