from pathlib import Path
import json,hashlib,subprocess,datetime
r=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d381-1')
base=r.parents[1];program=base/'local-authoring-cpuprefetchv5-23/formal-archive-program-1'
previous=('controller-intent.json','controller-failure.json','pre-hardware-state.json','hardware-preparation-intent.json','source-author/completion.json','source-author/failure.json','namespace/failure.json','namespace/source-binding.json','clock-qualification/completion.json','isolation/restoration.json','isolation/s180-restoration.json','compaction/guard/intent.json','compaction/guard/restoration.json','compaction/normal-platform.json','q15-qualification/terminal.json','q15-qualification/stage17-q15-r-result-v4.json','q15-qualification/stage17-q15-w-result-v4.json','qualification-evidence/index.json','plan-admission/plan-evidence.json','plan-admission/compatibility.json','plan-admission/platform.json','plan-admission/software-compatibility.json','qualified-plan-admission.json','resource-admission.json','pilot-authorization.json','pilot-authorization.json.sig','S17-EXT-010-resolution-draft.json','S17-EXT-010-resolution-draft.json.sig')
def binding(p,document=False):
 raw=p.read_bytes();s=p.stat(follow_symlinks=False);out=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),uid=s.st_uid,gid=s.st_gid,mode=s.st_mode&0o777,nlink=s.st_nlink)
 if document:out['document']=json.loads(raw)
 return out
files={n:binding(r/n,not n.endswith('.sig')) for n in previous if (r/n).exists()}
for q in (r/'scoped-journal').iterdir():
 if q.name!='journal.lock':files[str(q.relative_to(r))]=binding(q,q.suffix=='.json')
qualified={str(p.relative_to(r)):binding(p) for d in ('q15-qualification','qualification-evidence') for p in (r/d).iterdir()}
fam=files['source-author/completion.json']['document']['plan_sha256']
reservation=binding(program/'metadata'/('s180-reservation-'+fam+'.json'),True)
record=reservation['document']['family_record']
ledger=binding(program/'ledger'/record['file_name'],True)
admission=binding(program/'metadata'/('s180-admission-'+fam+'.json'),True)
extension=binding(program/'metadata'/('s180-extension-'+fam+'.json'),True)
unit=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-8.service','--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost'],check=True,capture_output=True,text=True,timeout=10).stdout
out=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,qualified_files=qualified,unit=dict(row.split('=',1) for row in unit.splitlines()),owner=binding(r/'compaction/owner.json'),family=fam,plan=binding(r/'source-author/plan.json'),ledger=ledger,reservation=reservation,extension=extension,admission=admission,root_children=sorted(p.name for p in r.iterdir()),working_names=sorted(p.name for p in (program/'working'/fam).iterdir()))
print(json.dumps(out,sort_keys=True,indent=2))
