from pathlib import Path
import hashlib,io,json,os,tarfile,subprocess,datetime
META={'files': 1081, 'operational_window_started': False, 'release_files': 22, 'release_manifest': {'path': 'D385_NATIVE_RELEASE_MANIFEST.json', 'sha256': '3a6bee4eb5492a0d116de8e0d0267dab1f5a879bade85255cf0bdf86ac840907', 'size_bytes': 3127}, 'release_root': '/opt/cpu-prefetch-s180-release-ae22104-1', 'source_files': 1057, 'source_manifest': {'path': 'FROZEN_SOURCE_MANIFEST.json', 'sha256': '2cc7eb2bad014839716518324d7e0b4f8dbcf35a7924ef6311d64d7a55d5f855', 'size_bytes': 156364}, 'source_revision': 'ae221043cdfa04804e41c103a9abe76513142355', 'source_root': '/opt/cpu-prefetch-s180-native-sources-ae22104-1', 'transport': {'path': 'd385-native.tar.gz', 'sha256': '4970a8de0dc0170faa1366b3718101135f1cf51df2e40dd8cc56ff477e308f2c', 'size_bytes': 8710382}, 'worker': {'path': 'cpu_prefetch_runner', 'sha256': 'e7caeb22079ad82e686953ea7cccd52e192be94bdc4b6f32b3b0b2e5dfacd7eb', 'size_bytes': 6148496}}
source=Path('/tmp/cpu-prefetch-s180-d385-native.tar.gz');raw=source.read_bytes();assert len(raw)==META['transport']['size_bytes'] and hashlib.sha256(raw).hexdigest()==META['transport']['sha256']
roots={'source':Path(META['source_root']),'release':Path(META['release_root'])};assert all(not os.path.lexists(p) for p in roots.values())
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tf:
 members=tf.getmembers();assert len(members)==META['files'] and len({m.name for m in members})==len(members)
 assert all(m.isfile() and m.size<32*1024**2 and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts for m in members)
 for kind,name in [('source','FROZEN_SOURCE_MANIFEST.json'),('release','D385_NATIVE_RELEASE_MANIFEST.json')]:
  manifest_raw=tf.extractfile(kind+'/'+name).read();ref=META['source_manifest' if kind=='source' else 'release_manifest']
  assert len(manifest_raw)==ref['size_bytes'] and hashlib.sha256(manifest_raw).hexdigest()==ref['sha256']
  manifest=json.loads(manifest_raw);assert manifest['source_revision']==META['source_revision']
  rows={r['path']:r for r in manifest['files']};assert len(rows)==len(manifest['files'])
  selected=[m for m in members if m.name.startswith(kind+'/')];assert {m.name[len(kind)+1:] for m in selected}==set(rows)|{name}
  root=roots[kind];root.mkdir(mode=0o755)
  for m in selected:
   rel=m.name[len(kind)+1:];data=tf.extractfile(m).read()
   if rel!=name:assert len(data)==rows[rel]['size_bytes'] and hashlib.sha256(data).hexdigest()==rows[rel]['sha256']
   p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
   try:
    view=memoryview(data)
    while view:
     written=os.write(fd,view);assert written>0;view=view[written:]
    os.fsync(fd)
   finally:os.close(fd)
   assert p.read_bytes()==data;p.chmod(0o555 if rel=='cpu_prefetch_runner' else 0o444)
  for p in sorted(root.rglob('*'),key=lambda p:len(p.parts),reverse=True):
   if p.is_dir():p.chmod(0o555)
   fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
   try:os.fsync(fd)
   finally:os.close(fd)
  root.chmod(0o555)
  fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
  try:os.fsync(fd)
  finally:os.close(fd)
identities={}
for command in ('--stage17-runtime-identity-v4','--stage17-s180-runtime-identity-v1'):
 result=subprocess.run([str(roots['release']/'cpu_prefetch_runner'),command],capture_output=True,check=True,timeout=30)
 assert len(result.stdout)<16384 and len(result.stderr)<16384
 identities[command]=json.loads(result.stdout)
 assert identities[command]['source_revision']==META['source_revision'] and identities[command]['source_dirty'] is False
source.unlink()
print(json.dumps(dict(status='D385_CLEAN_NATIVE_INSTALLED_AND_BOTH_IDENTITIES_VERIFIED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),package=META,identities=identities,operational_window_started=False,hardware_writes=0),sort_keys=True,indent=2))
