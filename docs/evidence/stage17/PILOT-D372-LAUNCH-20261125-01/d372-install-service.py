from pathlib import Path
import os,hashlib,io,json,tarfile,importlib.util,subprocess
META={'execution_authority': False, 'files': 54, 'operational_window_started': False, 'profile_sha256': '5fefe049454acecb72f68dd45ea85a783a9773e623b5ac1b32a01b48660eb9f4', 'profile_size_bytes': 8394, 'source_clean_verified': True, 'source_revision': '446abdd878e4a6589db7403a78ee51bfa05b8403', 'transport_sha256': '637ccaefd1e715dc98bd101078fa8e7576549cf20da8b4593f25428d68ae049f', 'transport_size_bytes': 13117440}
source=Path('/tmp/cpu-prefetch-s180-d372-service.tar');raw=source.read_bytes()
assert len(raw)==META['transport_size_bytes'] and hashlib.sha256(raw).hexdigest()==META['transport_sha256']
root=Path('/opt/cpu-prefetch-s180-service-4')
assert hashlib.sha256((root/'profile.json').read_bytes()).hexdigest()=='07333065c6709bbab30c3b255929b687a323a7e360168540ffb3aae550d3f78b'
assert not os.path.lexists('/run/cpu-prefetch-s180-operator-4')
assert not os.path.lexists('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d372-1')
for name in ('cpu-prefetch-s180-operator-4.service','cpu-prefetch-s180-exit-4.service'):
 assert not os.path.lexists(Path('/run/systemd/system')/name)
 p=subprocess.run(['systemctl','show',name,'--property=MainPID,ControlPID,ActiveState,InvocationID'],capture_output=True,text=True,timeout=10)
 state=dict(row.split('=',1) for row in p.stdout.strip().splitlines())
 assert state==dict(MainPID='0',ControlPID='0',ActiveState='inactive',InvocationID=''),state
retained=Path('/opt/cpu-prefetch-s180-service-b1fef34-unstarted-4');assert not os.path.lexists(retained)
root.rename(retained);assert not os.path.lexists(root)
assert not os.path.lexists('/run/cpu-prefetch-s180-operator-4')
assert not os.path.lexists('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d372-1')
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
spec=importlib.util.spec_from_file_location('qualified_s180_service',root/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
profile,execution,exit_check=service.authenticate(META['profile_sha256'])
sizing=execution.archive.parse_json((root/execution.author.SIZING_PATH).read_bytes())
previous=execution.restart.verify_previous(hardware_prestate=sizing['hardware']['prestate'],deadline_ns=execution.time.monotonic_ns()+120*10**9)
assert previous['operational_window_started'] is False
assert not execution.restart._WINDOW_CREATED and not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
source.unlink()
print(json.dumps(dict(status='D372_CLEAN_FIXED_PATH_PACKAGE_INSTALLED_AND_AUTHENTICATED',source_revision=profile['source_revision'],profile_sha256=META['profile_sha256'],profile_files=len(rows),eligibility=previous,operational_window_started=False,execution_authority=False),indent=2))
