from pathlib import Path
import os,hashlib,io,json,tarfile,importlib.util,subprocess
META={'execution_authority': False, 'files': 55, 'operational_window_started': False, 'profile_sha256': '6e1905365258fbf4c13644da8c75a8101cb9fa102ac31ffbcdbba7aa40e41209', 'profile_size_bytes': 8541, 'source_clean_verified': True, 'source_revision': '1ce4abaa86a4d437c00367ffd2d63dc1cc9caa80', 'transport_sha256': '35cb442ee7f17279b10222841dbed7651d6047b80824ce141a57e44a37eeeb28', 'transport_size_bytes': 13137920}
source=Path('/tmp/cpu-prefetch-s180-d374-history.tar');raw=source.read_bytes()
assert len(raw)==META['transport_size_bytes'] and hashlib.sha256(raw).hexdigest()==META['transport_sha256']
root=Path('/opt/cpu-prefetch-s180-history-repair-1ce4aba-1');assert not os.path.lexists(root)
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
assert hashlib.sha256(Path('/opt/cpu-prefetch-s180-service-4/profile.json').read_bytes()).hexdigest()=='5fefe049454acecb72f68dd45ea85a783a9773e623b5ac1b32a01b48660eb9f4'
p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-4.service','--property=ActiveState,MainPID,ControlPID,NRestarts,InvocationID'],capture_output=True,text=True,check=True,timeout=10)
state=dict(x.split('=',1) for x in p.stdout.strip().splitlines())
assert state==dict(ActiveState='failed',MainPID='0',ControlPID='0',NRestarts='0',InvocationID='c886cbaa7e32478f85179ca41c2a5d74')
source.unlink()
print(json.dumps(dict(status='D374_CLEAN_CANDIDATE_AUTHENTICATED',candidate_root=str(root),source_revision=profile['source_revision'],profile_sha256=META['profile_sha256'],profile_files=len(rows),actual_auditor=str(execution.namespaces.audit.__file__),software_inspection_seam='PACKAGE candidate location for authentication only',failed_production_unit=state,production_profile_unchanged=True,operational_window_started=False,execution_authority=False),indent=2))
