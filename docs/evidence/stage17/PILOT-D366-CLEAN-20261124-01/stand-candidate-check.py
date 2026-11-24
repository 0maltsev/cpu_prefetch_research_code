from pathlib import Path
import tarfile,io,os,hashlib,json,subprocess,sys,time,datetime
source=Path('/tmp/cpu-prefetch-s180-native-55f4065.tar');raw=source.read_bytes()
assert len(raw)==10178560 and hashlib.sha256(raw).hexdigest()=='ba37e69fc66bf772bd435f02702f7015606f939ae8e63ff7df312f2eff9fcf4d'
root=Path('/opt/cpu-prefetch-s180-native-55f4065-1');assert not os.path.lexists(root)
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
 members=tf.getmembers();assert {m.name for m in members}=={'candidate-manifest.json','cpu_prefetch_runner','generated/version_metadata.json','s180_codegen_report.json'} and len(members)==4
 assert all(m.isfile() and m.size<16*1024**2 for m in members)
 manifest_raw=tf.extractfile('candidate-manifest.json').read();assert hashlib.sha256(manifest_raw).hexdigest()=='bd0824e36d931076b9001c80ce2f1223dc6cdaa1ad9e7fe7fc5fca105074e659'
 manifest=json.loads(manifest_raw);rows={r['path']:r for r in manifest['files']};root.mkdir(mode=0o755)
 for m in members:
  data=tf.extractfile(m).read()
  if m.name in rows:
   row=rows[m.name];assert len(data)==row['size_bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
  path=root/m.name;path.parent.mkdir(parents=True,exist_ok=True)
  fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:assert os.write(fd,data)==len(data);os.fsync(fd)
  finally:os.close(fd)
  assert path.read_bytes()==data;path.chmod(0o555 if m.name=='cpu_prefetch_runner' else 0o444)
 for path in root.rglob('*'):
  if path.is_dir():path.chmod(0o555)
 root.chmod(0o555)
source.unlink()
unit=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-1.service','--property=ActiveState,MainPID,NRestarts'],capture_output=True,text=True,check=True,timeout=10)
props=dict(row.split('=',1) for row in unit.stdout.strip().splitlines());assert props==dict(ActiveState='failed',MainPID='0',NRestarts='0')
sys.path.insert(0,'/opt/cpu-prefetch-s180-common-0919b87-1/tools')
import stage17_s180_source_author_v1 as author
sizing=json.loads(Path('/opt/cpu-prefetch-s180-common-0919b87-1/config/stage17/d362-s180-stand-sizing-v1.json').read_bytes())
bank_path=author.ROOT/'bank.json';bank_raw=bank_path.read_bytes();assert len(bank_raw)==42141 and hashlib.sha256(bank_raw).hexdigest()=='ac2e67a71a68c58522875ba8d8b6ec2e69c10f0946f72e1c3256e095cd145859'
before={p:author.archive.file_stamp(p.stat()) for p in (author.namespaces.ROOT/'sources').iterdir()};assert len(before)==108
exact,records=author._realize(sizing,author.requirements(sizing),json.loads(bank_raw))
identity=json.loads(subprocess.check_output([str(root/'cpu_prefetch_runner'),'--stage17-s180-runtime-identity-v1'],timeout=30))
assert identity['source_revision']=='55f40650521ebe4e11378781437fccfcb3a29251' and identity['source_dirty'] is False and identity['sha256']=='ce27513bf1c623c63d807f3dedc9bad2d854b9e58819fd4c1e12507a9e6024f1'
exact['source_revision']=identity['source_revision'];worker=author.runtime.ImageBinding(root/'cpu_prefetch_runner',identity['size_bytes'],identity['sha256'])
plan,proof=author.planning.prepare(exact,worker=worker,deadline_ns=time.monotonic_ns()+120*10**9)
assert len(plan['captures'])==180 and proof['execution_authority'] is False
assert before=={p:author.archive.file_stamp(p.stat()) for p in before} and bank_path.read_bytes()==bank_raw
print(json.dumps(dict(status='ACTUAL_STAND_RETAINED_BANK_LAYOUT_REPAIR_PASSED',utc=datetime.datetime.now(datetime.UTC).isoformat(),candidate_root=str(root),identity=identity,source_jobs=36,retained_bank_files=108,retained_bank_sha256=hashlib.sha256(bank_raw).hexdigest(),metadata_and_extents_validated=True,retained_bank_epochs_unchanged=True,capture_layouts=180,source_payload_bytes_read=0,source_provenance_verified=False,source_generation_repeated=False,hardware_writes=0,qualification_performed=False,pilot_captures_collected=0,original_operator=props,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
