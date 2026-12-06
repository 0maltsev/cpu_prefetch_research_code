import ctypes,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time,subprocess
START=time.monotonic_ns();DEADLINE=START+240*10**9
resource.setrlimit(resource.RLIMIT_CPU,(210,220));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('240-second software probe cap')));signal.alarm(240)
ROOT=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
PROGRAM=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
EXPECTED='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14'
def before():assert time.monotonic_ns()<DEADLINE,'software probe deadline'
def stamp(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def protected(path):
 before();assert path.resolve(strict=True)==path and not any(x.is_symlink() for x in (path,*path.parents))
 fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK);s=os.fstat(fd)
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode&0o022
 return os.fdopen(fd,'rb')
def metadata(path,digest):
 with protected(path) as f:
  n=os.fstat(f.fileno()).st_size;assert 0<n<=4*1024**2;raw=f.read(n+1)
  assert len(raw)==n and hashlib.sha256(raw).hexdigest()==digest
 return json.loads(raw)

for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service'):
 result=subprocess.run(['systemctl','show',unit,'--property=ActiveState,MainPID'],check=True,capture_output=True,text=True,timeout=10)
 values=dict(line.split('=',1) for line in result.stdout.splitlines())
 assert values['ActiveState']=='inactive' and values['MainPID']=='0', 'research service still active'

report=metadata(ROOT/'analysis/family-validation.json',EXPECTED)
PLAN_SHA='5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190'
plan=metadata(ROOT/'source-author/plan.json',PLAN_SHA)
captures={r['execution_ordinal']:r for r in plan['blueprint']['captures']}
sources={r['execution_ordinal']:r for r in report['family_data_consistency']['source_bindings']}
selected={};header_bytes=0
for ordinal in ORDINALS:
 source=sources[ordinal];capture=captures[ordinal]
 publication=metadata(ROOT/f'analysis/captures/capture-{ordinal}/complete.json',source['publication_sha256'])
 validation=metadata(ROOT/f'analysis/captures/capture-{ordinal}/capture-validation.json',source['capture_report_sha256'])
 assert publication['capture_validation']['sha256']==source['capture_report_sha256']
 originals={r['sha256']:r for r in validation['original_artifacts']}
 phase_ids={r['phase'].lower():r['run_id'] for r in validation['phases']}
 wanted={hashlib.sha256((PLAN_SHA+f':s180-e{ordinal}-{phase}-{worker}.bin').encode()).hexdigest()+'.cpfa' for phase in ('warmup','measurement') for worker in ('producer','consumer')}
 for epoch in report['original_archive_epochs']:
  if epoch['archive_name'] not in wanted:continue
  before();path=PROGRAM/'archives'/epoch['archive_name']
  with protected(path) as f:
   assert stamp(os.fstat(f.fileno()))==epoch['stamp'] and f.read(8)==b'CPFA2331'
   length,=struct.unpack('<Q',f.read(8));assert 0<length<=65536
   raw=f.read(length);header_bytes+=len(raw);assert header_bytes<=16*1024**2
   h=json.loads(raw);assert h['artifact_role']=='S180_PRIMARY_RAW' and h['canonical_sha256'] in originals
   assert h['canonical_size_bytes']==originals[h['canonical_sha256']]['size_bytes'] and h['run_id']==phase_ids[h['phase']]
   key=(ordinal,h['phase'],h['worker']);assert key not in selected
   selected[key]=(epoch,h)
 assert sum(k[0]==ordinal for k in selected)==4
assert len(selected)==72 and sum(h['canonical_size_bytes'] for _,h in selected.values())<=40*1024**3
archive=sys.modules['stage18_cold_archive_v1']
ZSTD_SHA='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
with protected(pathlib.Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7')) as f:zstd_image=f.read(8*1024**2+1)
zstd=archive.PinnedZstd(zstd_image,ZSTD_SHA)
LEVELS=(3,)
codecs={level:archive.Codec(_engine,zstd,IMPLEMENTATION_SHA,compression_level=level) for level in LEVELS}
completed=[]
for key,(epoch,h) in sorted(selected.items()):
 path=PROGRAM/'archives'/epoch['archive_name'];physical=hashlib.sha256();position=0;sample=[]
 indices=sorted({0,h['block_count']//2,h['block_count']-1})
 with protected(path) as f:
  s=os.fstat(f.fileno());assert stamp(s)==epoch['stamp']
  assert [stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']]
  def read(n):
   before();assert 0<=n<=8*1024**2;data=f.read(n);assert len(data)==n;physical.update(data);return data
  assert read(8)==b'CPFA2331';length,=struct.unpack('<Q',read(8));assert 0<length<=65536
  assert json.loads(read(length))==h
  for index in range(h['block_count']):
   ordinal,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   assert ordinal==index and offset==position and decoded==min(h['block_size_bytes'],h['canonical_size_bytes']-position)
   assert 0<decoded<=archive.MAX_BLOCK and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded)
   old_frame=read(encoded);assert hashlib.sha256(old_frame).digest()==digest
   if index in indices:
    old_columns=zstd.decompress(old_frame,decoded,DEADLINE)
    raw=_engine.columns(old_columns,row_bytes=h['row_bytes'],inverse=True,deadline_ns=DEADLINE)
    predicted,origin=_engine.forward(raw,row_bytes=h['row_bytes'],worker=key[2],deadline_ns=DEADLINE)
    columns=_engine.columns(predicted,row_bytes=h['row_bytes'],inverse=False,deadline_ns=DEADLINE)
    a=_plane_module.transform(columns,row_bytes=h['row_bytes'])
    b=_zigzag_module.transform(columns,row_bytes=h['row_bytes'])
    ca=zstd.compress(a,DEADLINE,level=3);cb=zstd.compress(b,DEADLINE,level=3)
    back=_zigzag_module.transform(zstd.decompress(cb,decoded,DEADLINE),row_bytes=h['row_bytes'],inverse=True)
    assert back==columns
    restored=_engine.columns(back,row_bytes=h['row_bytes'],inverse=True,deadline_ns=DEADLINE)
    restored=_engine.inverse(restored,row_bytes=h['row_bytes'],worker=key[2],origin=origin,deadline_ns=DEADLINE)
    assert restored==raw
    sample.append(dict(index=index,canonical_bytes=len(raw),canonical_sha256=hashlib.sha256(raw).hexdigest(),baseline_level3_payload_bytes=len(ca),zigzag_level3_payload_bytes=len(cb),all_sample_bytes_roundtrip=True))
   position+=decoded
  assert read(8)==b'CPFAEND1';count,size=struct.unpack('<2Q',read(16));digest=read(32)
  assert count==h['block_count'] and size==position==h['canonical_size_bytes'] and digest.hex()==h['canonical_sha256']
  assert f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1)
  assert physical.hexdigest()==epoch['expected_physical']['sha256']
  assert stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
 completed.append(dict(archive_name=epoch['archive_name'],context=CONTEXTS[str(key[0])],phase=key[1],worker=key[2],full_original_physical_hash_verified=True,full_current_canonical_hash_recomputed=False,samples=sample))
 print('Sampled '+str(key),file=sys.stderr,flush=True)
assert len(completed)==72
signal.alarm(0)
print(json.dumps(dict(status='PASSED',schema_version='cpu-prefetch-stage18-zigzag-sample/1',elapsed_ns=time.monotonic_ns()-START,zigzag_python_sha256=ZIGZAG_PY_SHA,sources=completed,complete_canonical_archives_qualified=False,new_data_files_written=0,new_research_measurements=0,raw_payload_transferred_to_pc=False,execution_authority=False),sort_keys=True,indent=2))
