from pathlib import Path
import os,hashlib,io,json,tarfile
source=Path('/tmp/cpu-prefetch-s180-d367-service.tar');raw=source.read_bytes()
assert len(raw)==3727360 and hashlib.sha256(raw).hexdigest()=='89dbd7badba04ed21aafa38dd19b680915f1a1acf1fff18ff1aa3bbdf8468d77'
root=Path('/opt/cpu-prefetch-s180-service-2');assert not os.path.lexists(root)
assert not Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d367-1').exists()
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();names=[m.name for m in members];assert len(names)==41 and len(set(names))==41
 assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and m.size<4*1024**2 for m in members)
 profile_raw=tf.extractfile('profile.json').read();assert len(profile_raw)==5997 and hashlib.sha256(profile_raw).hexdigest()=='15aeb4aae2b0cc44ba6482e0d2cb769be3493c78ead65c055df68c1013b8a956'
 profile=json.loads(profile_raw);assert profile['source_revision']=='726f38b65d5b1d3c7e67b6ad94998afd96951cbd'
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
