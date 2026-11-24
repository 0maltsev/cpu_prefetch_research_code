from pathlib import Path
import os,hashlib,io,json,tarfile
source=Path('/tmp/cpu-prefetch-s180-d367-native-software.tar');raw=source.read_bytes()
assert len(raw)==32481280 and hashlib.sha256(raw).hexdigest()=='3f782f00f33c390eaff2504d5ed1436637f1d6e5660494c177af4b4ef35b3415'
roots=dict(sources=Path('/opt/cpu-prefetch-s180-native-sources-55f4065-1'),release=Path('/opt/cpu-prefetch-s180-release-55f4065-1'))
assert all(not os.path.lexists(p) for p in roots.values())
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();names=[m.name for m in members]
 assert len(members)==1058 and len(set(names))==len(names)
 assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and m.size<16*1024**2 for m in members)
 mraw=tf.extractfile('transport-manifest.json').read();assert hashlib.sha256(mraw).hexdigest()=='799414b7b9269c4d75c98e4e7ae9d27584c2f6c0188a6095c951451a2ceb245b'
 manifest=json.loads(mraw);rows={r['path']:r for r in manifest['files']};assert set(names)==set(rows)|{'transport-manifest.json'}
 for root in roots.values():root.mkdir(mode=0o755)
 for member in members:
  if member.name=='transport-manifest.json':continue
  data=tf.extractfile(member).read();r=rows[member.name]
  assert len(data)==r['size_bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
  category,name=member.name.split('/',1);assert category in roots;target=roots[category]/name
  target.parent.mkdir(parents=True,exist_ok=True)
  fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:
   view=memoryview(data)
   while view:
    written=os.write(fd,view);assert written>0;view=view[written:]
   os.fsync(fd)
  finally:os.close(fd)
  assert target.read_bytes()==data;target.chmod(0o555 if name=='cpu_prefetch_runner' else 0o444)
 for root in roots.values():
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
print(json.dumps(dict(status='D367_REPAIRED_NATIVE_SOFTWARE_INSTALLED',source_revision=manifest['source_revision'],source_manifest_sha256=manifest['source_manifest_sha256'],members=len(rows),operational_window_started=False,qualification_performed=False,execution_authority=False)))
