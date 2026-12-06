from pathlib import Path
import os,hashlib,io,json,tarfile,importlib.util,subprocess
META={'execution_authority': False, 'files': 49, 'operational_window_started': False, 'profile_sha256': '21c6f55831f245d505eecaea3fd9e106d33319afdaf0aec7fa983a55bbbb9db6', 'profile_size_bytes': 7538, 'source_clean_verified': True, 'source_revision': 'dba5c721ac5f4d2bdeab8b8ec48a5fb43106c229', 'transport_sha256': '76409941d79d3645bf2e959cecb7f9cbefee8508f6baa542acba668c62f582ea', 'transport_size_bytes': 13066240}
source=Path('/tmp/cpu-prefetch-s180-d371-repair.tar');raw=source.read_bytes()
assert len(raw)==META['transport_size_bytes'] and hashlib.sha256(raw).hexdigest()==META['transport_sha256']
root=Path('/opt/cpu-prefetch-s180-service-repair-dba5c72-1');assert not os.path.lexists(root)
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
spec=importlib.util.spec_from_file_location('s180_d371_read_only_candidate',root/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
service.PACKAGE=root
qualified,execution,exit_check=service.authenticate(META['profile_sha256'])
assert Path(execution.q15.__file__).resolve()==root/'tools/stage17_s180_q15_session_v1.py'
old=execution.ROOT
output=json.loads(execution.compaction._root_file(old/'q15-qualification/q15-w-output-v3.json',65536))
request=json.loads(execution.compaction._root_file(old/'q15-qualification/q15-w-request.json',65536))
authorization=execution.compaction._root_file(old/'q15-qualification/q15-w-authorization.json',65536)
assert hashlib.sha256(execution.compaction._root_file(old/'q15-qualification/q15-w-output-v3.json',65536)).hexdigest()=='da0c53a2e1573a03bea5727cc72ecd1e12c48e70bb88c3d6bbc125188910a6e4'
execution.q15._write_gate(output,request,hashlib.sha256(authorization).hexdigest())
from jsonschema import Draft202012Validator
Draft202012Validator(json.loads((root/'config/schemas/stage17-s180-q15-authorization-v1.schema.json').read_bytes())).validate(json.loads(authorization))
negative=[]
for change in ('restore-value','restore-cpu','restore-order','restore-missing','apply-value','counter'):
 value=json.loads(json.dumps(output))
 if change=='restore-value':value['restore_readback'][0]['complete_value_hex']='0000000000000010'
 elif change=='restore-cpu':value['restore_readback'][0]['cpu']=9
 elif change=='restore-order':value['restore_readback'].reverse()
 elif change=='restore-missing':value['restore_readback'].pop()
 elif change=='apply-value':value['apply_readback'][0]['complete_value_hex']='0000000000000000'
 else:value['regular_probe']['counter_value']=2001
 try:execution.q15._write_gate(value,request,hashlib.sha256(authorization).hexdigest())
 except execution.q15.SessionError:negative.append(change)
 else:raise AssertionError('mutant admitted: '+change)
p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-3.service','--property=ActiveState,MainPID,ControlPID,NRestarts,InvocationID'],capture_output=True,text=True,check=True,timeout=10)
state=dict(row.split('=',1) for row in p.stdout.strip().splitlines())
assert state==dict(ActiveState='failed',MainPID='0',ControlPID='0',NRestarts='0',InvocationID='6b3c908f6ea440d287ebee2a44a280fd')
source.unlink()
print(json.dumps(dict(status='D371_CLEAN_CANDIDATE_AUTHENTICATED_AND_ORIGINAL_GATE_REPLAY_PASSED',candidate_root=str(root),source_revision=qualified['source_revision'],profile_sha256=META['profile_sha256'],profile_files=len(rows),actual_imported_q15=str(execution.q15.__file__),original_output_accepted=True,original_authorization_schema_accepted=True,rejected_mutants=negative,software_inspection_seam='PACKAGE candidate location for authentication only',production_units_modified=False,old_failed_service=state,source_payload_bytes_read=0,qualification_performed=False,pilot_captures_collected=0,operational_window_started=False,execution_authority=False),sort_keys=True,indent=2))
