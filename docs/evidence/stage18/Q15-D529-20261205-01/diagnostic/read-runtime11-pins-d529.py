import json,hashlib,subprocess
from pathlib import Path
r=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-11')
names=['start.json','sources/author-complete.json','sources/failure.json','sources/verified-bank.json','clock-qualification/completion.json','clock-qualification/near/result.json','clock-qualification/far/result.json','q15-qualification/terminal.json','platform/normal-restoration.json']
files={};records={}
for n in names:
 p=r/n;b=p.read_bytes();assert len(b)<512*1024;files[n]=hashlib.sha256(b).hexdigest();records[n]=json.loads(b)
report={'files':files,'records':records,'reservation_sha256':hashlib.sha256((r.parent/'source-admission-11.json').read_bytes()).hexdigest()}
for n in ['native','final','exit','controller','store']:
 p=r/n;report[n+'_exists']=p.exists();report[n+'_inventory']=sorted(x.name for x in p.iterdir()) if p.is_dir() else []
report['store_counts']={p.name:sum(1 for _ in p.iterdir()) for p in (r/'store').iterdir() if p.is_dir()}
report['unit']=subprocess.check_output(['systemctl','show','cpu-prefetch-stage18-demo-operator-11.service','-p','InvocationID','-p','MainPID','-p','ControlPID','-p','ExecMainStatus','-p','ActiveState','-p','Restart'],text=True)
print(json.dumps(report,indent=2,sort_keys=True))
