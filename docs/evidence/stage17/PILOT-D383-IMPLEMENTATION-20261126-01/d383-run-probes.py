from pathlib import Path
import subprocess,json,sys
root=Path('/tmp/cpu-prefetch-d383-software-1');rows=[]
for name,cap in [('old',120000000000),('new',360000000000)]:
 path=root/('verified-'+name+'-budget.json')
 result=subprocess.run(['/usr/bin/python3.14','-B',str(root/'d383-chain-probe.py'),str(root),str(cap),str(path)],capture_output=True,text=True,timeout=600)
 if result.returncode:
  print(json.dumps(dict(failed_phase=name,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,report=json.loads(path.read_bytes()) if path.exists() else None),indent=2));sys.exit(1)
 rows.append(json.loads(path.read_bytes()))
print(json.dumps(dict(status='D383_COMPLETE_CHAIN_BUDGET_PROBES_PASSED',software_only=True,probes=rows),sort_keys=True,indent=2))
