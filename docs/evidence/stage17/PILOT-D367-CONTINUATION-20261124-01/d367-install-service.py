from pathlib import Path
import os,hashlib,io,json,tarfile,subprocess
source=Path('/tmp/cpu-prefetch-s180-d367-service.tar');raw=source.read_bytes()
assert len(raw)==3758080 and hashlib.sha256(raw).hexdigest()=='8f7bc237c90dfa835c7488dd123a2426b4cbe051164c7080ff5cd56d9d60ce6d'
root=Path('/opt/cpu-prefetch-s180-service-2')
assert hashlib.sha256((root/'profile.json').read_bytes()).hexdigest()=='15aeb4aae2b0cc44ba6482e0d2cb769be3493c78ead65c055df68c1013b8a956'
for unit in ('cpu-prefetch-s180-operator-2.service','cpu-prefetch-s180-exit-2.service'):
 result=subprocess.run(['systemctl','show',unit,'--property=MainPID,ControlPID,ActiveState'],capture_output=True,text=True,check=True,timeout=10)
 assert dict(row.split('=',1) for row in result.stdout.strip().splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='inactive')
assert not Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d367-1').exists()
retained=Path('/opt/cpu-prefetch-s180-service-726f38b-unstarted-1');assert not os.path.lexists(retained)
root.rename(retained);assert not os.path.lexists(root)
assert not Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d367-1').exists()
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();names=[m.name for m in members];assert len(names)==42 and len(set(names))==42
 assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and m.size<4*1024**2 for m in members)
 profile_raw=tf.extractfile('profile.json').read();assert len(profile_raw)==6147 and hashlib.sha256(profile_raw).hexdigest()=='5d918ab2e315228ad98e9eb7fbc42e5433709a92689ea7239958017030c49bcc'
 profile=json.loads(profile_raw);assert profile['source_revision']=='bd960038c75865ff2002a5bf63fd453f928ae853'
 rows={r['path']:r for r in profile['files']};assert set(names)==set(rows)|{'profile.json'}
 root.mkdir(mode=0o755)
 for member in members:
  data=tf.extractfile(member).read();target=root/member.name
  if member.name!='profile.json':
   r=rows[member.name];assert len(data)==r['size_bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
  target.parent.mkdir(parents=True,exist_ok=True)
  fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:
   view=memoryview(data)
   while view:
    written=os.write(fd,view);assert written>0;view=view[written:]
   os.fsync(fd)
  finally:os.close(fd)
  assert target.read_bytes()==data;target.chmod(0o444)
 for path in sorted(root.rglob('*'),key=lambda p:len(p.parts),reverse=True):
  if path.is_dir():path.chmod(0o555)
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 root.chmod(0o555)
 fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
source.unlink()
print(json.dumps(dict(status='D367_CLEAN_SERVICE_SOFTWARE_INSTALLED',source_revision=profile['source_revision'],files=len(rows),profile_sha256=hashlib.sha256(profile_raw).hexdigest(),operational_window_started=False,qualification_performed=False,execution_authority=False)))
