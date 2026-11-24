from pathlib import Path
import os,hashlib,io,json,tarfile,subprocess
source=Path('/tmp/cpu-prefetch-s180-d369-service.tar');raw=source.read_bytes()
assert len(raw)==13004800 and hashlib.sha256(raw).hexdigest()=='e6b0fdeb8a74ff280baede70ac5f24afd55b56c843f614fd9c54c8125037f694'
root=Path('/opt/cpu-prefetch-s180-service-3')
assert hashlib.sha256((root/'profile.json').read_bytes()).hexdigest()=='961e009a709b3874807bf7ccd201bb306fe6ebbeb02babf25459daa09e34336a'
assert not Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d369-1').exists()
assert not Path('/run/cpu-prefetch-s180-operator-3').exists()
for unit in ('cpu-prefetch-s180-operator-3.service','cpu-prefetch-s180-exit-3.service'):
 p=subprocess.run(['systemctl','show',unit,'--property=MainPID,ControlPID,NRestarts,ActiveState,InvocationID'],capture_output=True,text=True,check=True,timeout=10)
 assert dict(row.split('=',1) for row in p.stdout.strip().splitlines())==dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='inactive',InvocationID='')
retained=Path('/opt/cpu-prefetch-s180-service-1ea86ab-unstarted-3');assert not os.path.lexists(retained)
root.rename(retained);assert not os.path.lexists(root)
assert not Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d369-1').exists()
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();names=[m.name for m in members];assert len(names)==48 and len(set(names))==48
 assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and m.size<4*1024**2 for m in members)
 profile_raw=tf.extractfile('profile.json').read();assert len(profile_raw)==7229 and hashlib.sha256(profile_raw).hexdigest()=='e1d35b195b53be4932c68f98980493100c48cc1b3a6fe676b0e927eb3c00c729'
 profile=json.loads(profile_raw);assert profile['source_revision']=='4af94f90118baaf871513559fc2408826668fd90'
 rows={r['path']:r for r in profile['files']};assert set(names)==set(rows)|{'profile.json'}
 root.mkdir(mode=0o755)
 for member in members:
  data=tf.extractfile(member).read();target=root/member.name
  if member.name!='profile.json':
   r=rows[member.name];assert len(data)==r['size_bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
  target.parent.mkdir(parents=True,exist_ok=True);fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:
   view=memoryview(data)
   while view:
    written=os.write(fd,view);assert written>0;view=view[written:]
   os.fsync(fd)
  finally:os.close(fd)
  assert target.read_bytes()==data;target.chmod(0o444)
 for p in sorted(root.rglob('*'),key=lambda p:len(p.parts),reverse=True):
  if p.is_dir():p.chmod(0o555)
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 root.chmod(0o555);fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
source.unlink()
print(json.dumps(dict(status='D369_CLEAN_FIXED_SERVICE_INSTALLED',source_revision=profile['source_revision'],files=len(rows),profile_sha256=hashlib.sha256(profile_raw).hexdigest(),restart_started=False,execution_authority=False)))
