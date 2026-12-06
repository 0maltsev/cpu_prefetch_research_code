import ctypes,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time,subprocess
START=time.monotonic_ns();DEADLINE=START+1200*10**9
resource.setrlimit(resource.RLIMIT_CPU,(1050,1100));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('1200-second software probe cap')));signal.alarm(1200)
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
def filesystem():
 s=os.statvfs(ROOT);return dict(available_bytes=s.f_bavail*s.f_frsize,free_bytes=s.f_bfree*s.f_frsize,total_bytes=s.f_blocks*s.f_frsize)
FS_BEFORE=filesystem()
completed=[];TOTAL_COMPRESS={level:0 for level in LEVELS};TOTAL_ENCODED={level:0 for level in LEVELS}
transform_ns=0
for key,(epoch,h) in sorted(selected.items()):
 path=PROGRAM/'archives'/epoch['archive_name'];physical=hashlib.sha256();canonical=hashlib.sha256();position=0
 identity=archive.identity(artifact_id=h['artifact_id'],size_bytes=h['canonical_size_bytes'],sha256=h['canonical_sha256'],worker=key[2],run_id=h['run_id'],phase=key[1])
 stats={level:dict(compression_call_ns=0,compressed_payload_bytes=0,reconstructed=hashlib.sha256(),frames=0,frame_components=hashlib.sha256()) for level in LEVELS}
 with protected(path) as f:
  s=os.fstat(f.fileno());assert stamp(s)==epoch['stamp']
  assert [stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']]
  def read(n):
   before();assert 0<=n<=8*1024**2;data=f.read(n);assert len(data)==n;physical.update(data);return data
  assert read(8)==b'CPFA2331';length,=struct.unpack('<Q',read(8));assert 0<length<=65536
  assert json.loads(read(length))==h
  assert h['codec_id']=='RAW-U64LE-COLUMN-MODDELTA8192-ZSTD157-L3-v1'
  assert h['row_count']*h['row_bytes']==h['canonical_size_bytes'] and h['block_size_bytes']==8192*h['row_bytes']
  for index in range(h['block_count']):
   ordinal,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   assert ordinal==index and offset==position and decoded==min(h['block_size_bytes'],h['canonical_size_bytes']-position)
   assert 0<decoded<=archive.MAX_BLOCK and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded)
   old_frame=read(encoded);assert hashlib.sha256(old_frame).digest()==digest
   old_columns=zstd.decompress(old_frame,decoded,DEADLINE)
   raw=_engine.columns(old_columns,row_bytes=h['row_bytes'],inverse=True,deadline_ns=DEADLINE)
   canonical.update(raw)
   started=time.monotonic_ns()
   predicted,origin=_engine.forward(raw,row_bytes=h['row_bytes'],worker=key[2],deadline_ns=DEADLINE)
   columns=_engine.columns(predicted,row_bytes=h['row_bytes'],inverse=False,deadline_ns=DEADLINE)
   planes=_zigzag.transform(columns,row_bytes=h['row_bytes'],deadline_ns=DEADLINE)
   assert planes==_zigzag_module.transform(columns,row_bytes=h['row_bytes'])
   transform_ns+=time.monotonic_ns()-started
   # Rotate the starting level by block; every level still sees every block.
   order=LEVELS[index%len(LEVELS):]+LEVELS[:index%len(LEVELS)]
   for level in order:
    started=time.monotonic_ns();frame=zstd.compress(planes,DEADLINE,level=level)
    elapsed=time.monotonic_ns()-started
    restored_planes=zstd.decompress(frame,decoded,DEADLINE)
    restored_columns=_zigzag.transform(restored_planes,row_bytes=h['row_bytes'],inverse=True,deadline_ns=DEADLINE)
    independent_columns=_zigzag_module.transform(restored_planes,row_bytes=h['row_bytes'],inverse=True)
    assert restored_columns==independent_columns==columns
    predicted_again=_engine.columns(restored_columns,row_bytes=h['row_bytes'],inverse=True,deadline_ns=DEADLINE)
    restored=_engine.inverse(predicted_again,row_bytes=h['row_bytes'],worker=key[2],origin=origin,deadline_ns=DEADLINE)
    assert restored==raw
    statrow=stats[level];statrow['compression_call_ns']+=elapsed;statrow['compressed_payload_bytes']+=len(frame)
    statrow['reconstructed'].update(restored);statrow['frames']+=1
    statrow['frame_components'].update(archive.FRAME.pack(index,position,len(raw),len(frame),origin)+frame)
   position+=len(raw)
  assert read(8)==b'CPFAEND1';count,size=struct.unpack('<2Q',read(16));digest=read(32)
  assert count==h['block_count'] and size==position==h['canonical_size_bytes']
  assert digest.hex()==canonical.hexdigest()==h['canonical_sha256']
  assert f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1)
  assert physical.hexdigest()==epoch['expected_physical']['sha256']
  assert stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
 levels=[]
 for level in LEVELS:
  row=stats[level];assert row['frames']==count and row['reconstructed'].hexdigest()==h['canonical_sha256']
  header=codecs[level].header(identity)
  header['profile']['codec_id']+='-ZIGZAG-BYTEPLANES8-v1'
  header['profile']['zigzag_image_sha256']=ZIGZAG_IMAGE_SHA
  header['profile']['zigzag_implementation_sha256']=ZIGZAG_IMPLEMENTATION_SHA
  assert header['block_bytes']==h['block_size_bytes'] and header['blocks']==count
  accounted=16+len(archive.canonical(header))+104*count+row['compressed_payload_bytes']+56
  levels.append(dict(level=level,profile=header['profile'],frames=count,compressed_payload_bytes=row['compressed_payload_bytes'],
   component_accounted_container_bytes=accounted,compression_call_ns=row['compression_call_ns'],
   reconstructed_canonical_sha256=row['reconstructed'].hexdigest(),encoded_frame_components_sha256=row['frame_components'].hexdigest(),
   all_block_roundtrips_match=True))
  TOTAL_COMPRESS[level]+=row['compression_call_ns'];TOTAL_ENCODED[level]+=accounted
 completed.append(dict(execution_ordinal=key[0],context=CONTEXTS[str(key[0])],archive_name=epoch['archive_name'],phase=key[1],worker=key[2],canonical_bytes=position,canonical_sha256=canonical.hexdigest(),
  original_physical=epoch['expected_physical'],full_source_hashes_verified=True,levels=levels,baseline=BASELINES[epoch['archive_name']]))
 print('Completed '+str(key)+' / '+str(count)+' original blocks / zigzag level3',file=sys.stderr,flush=True)
assert len(completed)==72
POST_UNITS=[subprocess.check_output(['systemctl','show',u,'--property=ActiveState,MainPID,Result,NRestarts'],text=True,timeout=10) for u in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service')]
assert all(all(k in u.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0')) for u in POST_UNITS)
before();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-zigzag-codec-comparison/1',status='PASSED',
 observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
 source_family_report_sha256=EXPECTED,source_plan_sha256=PLAN_SHA,source_modules_sha256=SOURCE_BINDINGS,input_bindings=INPUT_BINDINGS,
 implementation_sha256=IMPLEMENTATION_SHA,native_image_sha256=NATIVE_IMAGE_SHA,zstd_image_sha256=ZSTD_SHA,
 zigzag_image_sha256=ZIGZAG_IMAGE_SHA,zigzag_implementation_sha256=ZIGZAG_IMPLEMENTATION_SHA,zigzag_python_sha256=ZIGZAG_PY_SHA,baseline_comparison_sha256=BASELINE_COMPARISON_SHA,
 independent_python_zigzag_forward_and_inverse_each_block=True,
 filesystem_before=FS_BEFORE,filesystem_after=filesystem(),post_study_units=POST_UNITS,
 selected_capture_ordinals=ORDINALS,source_archives=completed,transform_ns=transform_ns,
 aggregate=[dict(level=l,component_accounted_container_bytes=TOTAL_ENCODED[l],compression_call_ns=TOTAL_COMPRESS[l]) for l in LEVELS],
 all_canonical_bytes_roundtrip=True,source_archives_physically_and_canonically_verified=True,new_container_publication_performed=False,
 wall_cap_seconds=1200,cpu_cap_seconds=[1050,1100],address_space_cap_bytes=512*1024**2,
 affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
 production_default_changed=False,old_files_changed=False,raw_payload_transferred_to_pc=False,new_research_measurements=0,
 release_authority=False,phase18_authority=False),sort_keys=True,indent=2))
