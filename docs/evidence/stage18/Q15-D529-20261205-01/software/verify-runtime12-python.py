import os,subprocess,json,time,hashlib
from pathlib import Path
root=Path('/home/omaltsev/research/cpu_prefetch_research_code');prefix=root/'build/ext007-toolchain-20261101/root/usr';runtime=root/'build/ext007-runtime-20261101/root/usr'
env=dict(os.environ,LD_LIBRARY_PATH=str(prefix/'lib'),PYTHONPATH=f'{root}/tools:{root}/tests:{runtime}/lib/python3.14/site-packages',PYTHONDONTWRITEBYTECODE='1')
classes=['test_stage18_demo_isolation_v1.EnvironmentTests','test_stage18_demo_namespace_v1.NamespaceTests','test_stage18_demo_service_admission_v1.AdmissionTests','test_stage18_demo_service_plan_v1.PlanTests','test_stage18_demo_service_v1.ServiceTests']
records=[]
for mode in ('normal','debug'):
 e=env.copy();extra=[]
 if mode=='debug':e['PYTHONMALLOC']='debug';extra=['-X','dev']
 argv=['/usr/bin/python3.14',*extra,'-B','-m','unittest',*classes,'-v'];out=Path(f'/tmp/runtime12-integrated-{mode}.log');t=time.monotonic_ns()
 with out.open('w') as stream:r=subprocess.run(argv,cwd=root,env=e,stdout=stream,stderr=subprocess.STDOUT,timeout=180)
 records.append(dict(mode=mode,argv=argv,returncode=r.returncode,elapsed_ns=time.monotonic_ns()-t,log=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest()));assert r.returncode==0,out
for name in ['check_protocol.py','check_protocol_fixtures.py','check_canonical.py']:
 argv=['/usr/bin/python3.14','-B',str(root/'tools'/name)];out=Path('/tmp/runtime12-'+name+'.log')
 with out.open('w') as stream:r=subprocess.run(argv,cwd=root,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=180)
 records.append(dict(argv=argv,returncode=r.returncode,log=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest()));assert r.returncode==0,out
Path('/tmp/runtime12-integrated-results.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps(records,indent=2))
