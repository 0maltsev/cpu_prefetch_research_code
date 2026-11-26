from pathlib import Path
import json,time,datetime,subprocess
r=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d381-1')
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
out['scoped_journal_files']=[]
if (r/'scoped-journal').is_dir():
 for p in sorted((r/'scoped-journal').iterdir()):
  st=p.stat();row={'name':p.name,'size_bytes':st.st_size,'modified_at_utc':datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat()}
  if p.suffix=='.json' and st.st_size<=65536:row['document']=json.loads(p.read_bytes())
  out['scoped_journal_files'].append(row)
out['bounded_evidence_summaries']={}
import hashlib
for name in ('resource-admission.json','qualified-plan-admission.json','pilot-authorization.json'):
 p=r/name
 if p.is_file():
  assert p.stat().st_size<=2*1024**2
  raw=p.read_bytes();d=json.loads(raw)
  out['bounded_evidence_summaries'][name]={'size_bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'schema_version':d.get('schema_version'),'plan_sha256':d.get('plan_sha256'),'execution_authority':d.get('execution_authority'),'automatic_retry':d.get('automatic_retry')}
out['root_children']=sorted(p.name for p in r.iterdir())
out['unit']=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-8.service','--property=ExecStopPost,ExecMainExitTimestamp,Result,MainPID,NRestarts'],check=True,capture_output=True,text=True,timeout=10).stdout
print(json.dumps(out,sort_keys=True,indent=2))
