import json,os,subprocess,re,hashlib,time
from pathlib import Path
binary=Path('/tmp/runtime12-q15-fault-diagnostic');assert hashlib.sha256(binary.read_bytes()).hexdigest()=='489e1c9c4ed130048a2dd1b234bc239a296549f3282bf15234777d851794f18b'
root=Path('/tmp/stage18-d529-probe-before');root.mkdir(exist_ok=False)
records=[]
for i in range(7):
 data=root/f'{i}.data';out=root/f'{i}.txt';trace=root/f'{i}-trace.txt'
 argv=['perf','record','--clockid','mono','-c','1','-e','page-faults:u','-d','-o',str(data),'--','env','LD_LIBRARY_PATH=/opt/cpu-prefetch-stage18-demo-05/native/runtime',str(binary),'--pairs','1','--pages','512']
 r=subprocess.run(argv,capture_output=True,text=True,timeout=20);out.write_text(r.stdout+'\nSTDERR\n'+r.stderr);assert r.returncode==0
 p=subprocess.run(['perf','script','-i',str(data),'-F','comm,pid,time,event,ip,sym,addr,dso'],capture_output=True,text=True,timeout=20);trace.write_text(p.stdout+'\nSTDERR\n'+p.stderr);assert p.returncode==0
 deltas=re.findall(r'pass=(\d+) minor_delta=(\d+) major_delta=(\d+)',r.stdout);assert len(deltas)==2
 records.append(dict(index=i,deltas=deltas,argv=argv,returncode=r.returncode,perf_script_returncode=p.returncode,output=r.stdout,trace=p.stdout))
print(json.dumps({'software_only':True,'hardware_authority':False,'records':records},indent=2))
