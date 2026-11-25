from pathlib import Path
import os,hashlib,io,json,tarfile,importlib.util,subprocess
META={'execution_authority': False, 'files': 66, 'operational_window_started': False, 'profile_sha256': '384cae0c30d3ac63d362f57bbcbb79dabed5d735129da1f973e5a648cadcd349', 'profile_size_bytes': 10367, 'source_clean_verified': True, 'source_revision': '670674182de91b3153b8bb697c5b7cac0e9a3c34', 'transport_sha256': '4dd798b3137176ec2773baeb046bb2e1e8460fb68fc154f46d1f27b34395b657', 'transport_size_bytes': 13209600}
source=Path('/tmp/cpu-prefetch-s180-d377-schema.tar');raw=source.read_bytes()
assert len(raw)==META['transport_size_bytes'] and hashlib.sha256(raw).hexdigest()==META['transport_sha256']
root=Path('/opt/cpu-prefetch-s180-schema-repair-6706741-1');assert not os.path.lexists(root)
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();names=[m.name for m in members]
 assert len(names)==META['files']+1 and len(set(names))==len(names)
 assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and m.size<4*1024**2 for m in members)
 profile_raw=tf.extractfile('profile.json').read()
 assert len(profile_raw)==META['profile_size_bytes'] and hashlib.sha256(profile_raw).hexdigest()==META['profile_sha256']
 profile=json.loads(profile_raw);assert profile['source_revision']==META['source_revision']
 rows={r['path']:r for r in profile['files']};assert set(names)==set(rows)|{'profile.json'}
 root.mkdir(mode=0o755)
 for member in members:
  data=tf.extractfile(member).read();target=root/member.name
  if member.name!='profile.json':
   row=rows[member.name];assert len(data)==row['size_bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
  target.parent.mkdir(parents=True,exist_ok=True);fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:
   view=memoryview(data)
   while view:
    n=os.write(fd,view);assert n>0;view=view[n:]
   os.fsync(fd)
  finally:os.close(fd)
  assert target.read_bytes()==data;target.chmod(0o444)
 for p in sorted(root.rglob('*'),key=lambda p:len(p.parts),reverse=True):
  if p.is_dir():p.chmod(0o555)
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 root.chmod(0o555)
 fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
spec=importlib.util.spec_from_file_location('s180_history_candidate',root/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
service.PACKAGE=root
profile,execution,exit_check=service.authenticate(META['profile_sha256'])
assert Path(execution.namespaces.audit.__file__).resolve()==root/'tools/stage17_s180_namespace_audit_v1.py'
assert hashlib.sha256(Path('/opt/cpu-prefetch-s180-service-5/profile.json').read_bytes()).hexdigest()=='5df0a5afac9b8ec2d68e08517a6c7395c45e2749009588706c1799d350904d60'
cold=service.qualification_dependencies(execution)
validators=execution.q15._schemas();old=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d369-1/q15-qualification');checked=[]
for phase,entries in execution.q15.ARTIFACTS.items():
 for _,filename,schema in entries:
  path=old/filename;data=path.read_bytes();assert len(data)<65536;validators[schema][1].validate(json.loads(data));checked.append(dict(path=str(path),size_bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),schema=schema))
for phase in ('r','w'):
 path=old/('stage17-q15-'+phase+'-result-v4.json');data=path.read_bytes();assert len(data)<65536;schema='stage17-phase-action-result-v4.schema.json';validators[schema][1].validate(json.loads(data));checked.append(dict(path=str(path),size_bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),schema=schema))
p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-5.service','--property=ActiveState,MainPID,ControlPID,NRestarts,InvocationID,ExecStopPost'],capture_output=True,text=True,check=True,timeout=10)
state=dict(x.split('=',1) for x in p.stdout.strip().splitlines());assert state['ActiveState']=='failed' and state['MainPID']==state['ControlPID']==state['NRestarts']=='0' and state['InvocationID']=='a978cf4d933345eea8c58904ceab7ce7' and 'code=exited ; status=0 }' in state['ExecStopPost']
source.unlink()
print(json.dumps(dict(status='D377_CLEAN_CANDIDATE_Q15_CONSUMERS_PASSED',candidate_root=str(root),source_revision=profile['source_revision'],profile_sha256=META['profile_sha256'],profile_files=len(rows),software_inspection_seam='PACKAGE candidate location for authentication/consumer checking only; no operational action',q15_software_dependencies=cold,original_native_reports_validated=checked,failed_production_unit=state,failed_production_profile_unchanged=True,operational_window_started=False,hardware_actions_performed=False,source_preparation_performed=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
