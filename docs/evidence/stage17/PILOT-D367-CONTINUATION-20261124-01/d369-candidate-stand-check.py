from pathlib import Path
import os,hashlib,io,json,tarfile,importlib.util,subprocess
source=Path('/tmp/cpu-prefetch-s180-d369-candidate.tar');raw=source.read_bytes()
assert len(raw)==12994560 and hashlib.sha256(raw).hexdigest()=='7c17b4b2ffa2a1a0bb6e231335d52cba81a79b92b5b11d425ca6161b35ad4add'
root=Path('/opt/cpu-prefetch-s180-service-repair-1248201-1');assert not os.path.lexists(root)
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();names=[m.name for m in members];assert len(names)==45 and len(set(names))==45
 assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and m.size<4*1024**2 for m in members)
 profile_raw=tf.extractfile('profile.json').read();assert len(profile_raw)==6714 and hashlib.sha256(profile_raw).hexdigest()=='f47402f5a461c1faca70b5de8fa7d744ea4013160f27ff60bd02dead72b1cbfd'
 profile=json.loads(profile_raw);assert profile['source_revision']=='1248201bd5f53f29f39a57f1f1a5f40cd89221b9'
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
spec=importlib.util.spec_from_file_location('s180_candidate_software_inspection',root/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
# Explicit software inspection seam only. Production source/units still point
# to the unchanged failed package; no execute/preflight/run entry is called.
service.PACKAGE=root
qualified,execution,exit_check=service.authenticate('f47402f5a461c1faca70b5de8fa7d744ea4013160f27ff60bd02dead72b1cbfd')
binding=execution._binding(service.COMMON/'inputs/d342-local-audit.json')
sizing=execution.archive.parse_json((root/execution.author.SIZING_PATH).read_bytes())
review=execution.namespaces._local(binding,sizing['blueprint'])
assert len(review['recognized_prospective_declarations'])==3 and review['selected_history_reviewed'] is True
assert review['source_generation_performed'] is False and review['execution_authority'] is False
assert execution.ROOT.is_dir() and not os.path.lexists(execution.ROOT/'namespace') and not os.path.lexists(execution.ROOT/'source-author')
p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-2.service','--property=ActiveState,MainPID,ControlPID,NRestarts'],capture_output=True,text=True,check=True,timeout=10)
state=dict(row.split('=',1) for row in p.stdout.strip().splitlines());assert state==dict(ActiveState='failed',MainPID='0',ControlPID='0',NRestarts='0')
print(json.dumps(dict(status='D369_RELOCATED_DECLARATION_CANDIDATE_AUTHENTICATION_PASSED',candidate_root=str(root),
 source_revision=qualified['source_revision'],profile_sha256='f47402f5a461c1faca70b5de8fa7d744ea4013160f27ff60bd02dead72b1cbfd',
 profile_files=len(rows),actual_frozen_declarations_verified=3,actual_local_audit=binding,review=review,
 declared_software_path_seam='PACKAGE points to read-only candidate for authentication inspection only',
 production_package_or_units_modified=False,failed_operator=state,window_restarted=False,source_payload_bytes_read=0,
 source_generation_repeated=False,qualification_performed=False,hardware_writes=0,pilot_captures_collected=0,execution_authority=False),sort_keys=True,indent=2))
