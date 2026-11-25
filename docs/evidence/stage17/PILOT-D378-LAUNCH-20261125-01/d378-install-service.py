from pathlib import Path
import os,hashlib,io,json,tarfile,importlib.util,subprocess
META={'execution_authority': False, 'files': 69, 'operational_window_started': False, 'profile_sha256': '7b8b09806434a75cd1fa2a11a72f10dc21ad0794fb2d336e74d01e0ab5b1ad17', 'profile_size_bytes': 10878, 'source_clean_verified': True, 'source_revision': '114726525b5c55ee729c15a86fbcec50e94d8ccf', 'transport_sha256': '5798a91854c6ac335eeb36cca8d81a4031916e03cf3e957703b64b4216b753b9', 'transport_size_bytes': 13260800}
source=Path('/tmp/cpu-prefetch-s180-d378-service.tar');raw=source.read_bytes()
assert len(raw)==META['transport_size_bytes'] and hashlib.sha256(raw).hexdigest()==META['transport_sha256']
root=Path('/opt/cpu-prefetch-s180-service-6');assert not os.path.lexists(root)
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
profile,execution,exit_check=service.authenticate(META['profile_sha256'])
assert Path(execution.namespaces.audit.__file__).resolve()==root/'tools/stage17_s180_namespace_audit_v1.py'
assert service.PACKAGE==root and not os.path.lexists(service.RUN) and not os.path.lexists(execution.ROOT)
sizing=json.loads((root/execution.author.SIZING_PATH).read_bytes())
import time
proof=execution.restart.verify_previous(hardware_prestate=sizing['hardware']['prestate'],deadline_ns=time.monotonic_ns()+120*10**9)
source.unlink()
print(json.dumps(dict(status='D378_LITERAL_FIXED_PATH_PACKAGE_AUTHENTICATED',package_root=str(root),source_revision=profile['source_revision'],profile_sha256=META['profile_sha256'],profile_files=len(rows),actual_auditor=str(execution.namespaces.audit.__file__),old_failed_eligibility=proof,operational_window_started=False,execution_authority=False),indent=2))
