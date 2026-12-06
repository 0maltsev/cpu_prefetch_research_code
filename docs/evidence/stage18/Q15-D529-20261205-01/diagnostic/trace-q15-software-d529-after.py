import json,os,subprocess,re,hashlib,time
from pathlib import Path
binary=Path('/tmp/runtime12-q15-fault-diagnostic-after');assert hashlib.sha256(binary.read_bytes()).hexdigest()=='42c2ac1e68f24fa519907124d90488207d47e09ba46772fbe47ed866c0a860e0'
root=Path('/tmp/stage18-d529-probe-after');root.mkdir(exist_ok=False)
records=[]
for i in range(8):
 data=root/f'{i}.data';out=root/f'{i}.txt';trace=root/f'{i}-trace.txt'
 argv=['perf','record','--clockid','mono','-c','1','-e','page-faults:u','-d','-o',str(data),'--','env','LD_LIBRARY_PATH=/opt/cpu-prefetch-stage18-demo-05/native/runtime',str(binary),'--pairs','1','--pages','512']
 r=subprocess.run(argv,capture_output=True,text=True,timeout=20);out.write_text(r.stdout+'\nSTDERR\n'+r.stderr);assert r.returncode==0
 p=subprocess.run(['perf','script','-i',str(data),'-F','comm,pid,time,event,ip,sym,addr,dso'],capture_output=True,text=True,timeout=20);trace.write_text(p.stdout+'\nSTDERR\n'+p.stderr);assert p.returncode==0
 deltas=re.findall(r'pass=(\d+) minor_delta=(\d+) major_delta=(\d+)',r.stdout);assert len(deltas)==2
 records.append(dict(index=i,deltas=deltas,argv=argv,returncode=r.returncode,perf_script_returncode=p.returncode,output=r.stdout,trace=p.stdout))
print(json.dumps({'software_only':True,'hardware_authority':False,'records':records},indent=2))
