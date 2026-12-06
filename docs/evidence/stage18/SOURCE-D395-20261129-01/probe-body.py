import datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,subprocess,tempfile,time
START=time.monotonic_ns();DEADLINE=START+180*10**9
resource.setrlimit(resource.RLIMIT_CPU,(150,160));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('180-second source software qualification cap')));signal.alarm(180)
ROOT=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
PROGRAM=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
FAMILY_SHA='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14'
PLAN_SHA='5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190'
def before():assert time.monotonic_ns()<DEADLINE
def stamp(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def protected(path):
 before();assert path.is_absolute() and path.resolve(strict=True)==path and not any(p.is_symlink() for p in (path,*path.parents))
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK);s=os.fstat(fd)
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode&0o022
 return os.fdopen(fd,'rb')
def metadata(path,digest):
 with protected(path) as f:
  n=os.fstat(f.fileno()).st_size;assert 0<n<=4*1024**2;raw=f.read(n+1)
  assert len(raw)==n and hashlib.sha256(raw).hexdigest()==digest
 return json.loads(raw)
def progress(message):print(message,file=sys.stderr,flush=True)
for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service'):
 result=subprocess.run(['systemctl','show',unit,'--property=ActiveState,MainPID'],check=True,capture_output=True,text=True,timeout=10)
 values=dict(line.split('=',1) for line in result.stdout.splitlines())
 assert values['ActiveState']=='inactive' and values['MainPID']=='0'
report=metadata(ROOT/'analysis/family-validation.json',FAMILY_SHA)
assert report['plan_sha256']==PLAN_SHA and report['archive_originals_inversely_verified']==1440
plan=metadata(ROOT/'source-author/plan.json',PLAN_SHA)
captures={r['execution_ordinal']:r for r in plan['blueprint']['captures']}
sources={r['execution_ordinal']:r for r in report['family_data_consistency']['source_bindings']}
epochs={r['archive_name']:r for r in report['original_archive_epochs']}
expected={};validation_bindings={}
for ordinal,capture in captures.items():
 # Each candidate is selected by the authenticated original artifact identity,
 # independent of the census's descriptive phase/context labels.
 names={hashlib.sha256((PLAN_SHA+':'+name).encode()).hexdigest()+'.cpfa':name for name in
  (f's180-e{ordinal}-measurement-schedule.bin',f's180-e{ordinal}-node-order.bin')}
 if not any(n in SELECTED_NAMES for n in names):continue
 source=sources[ordinal]
 publication=metadata(ROOT/f'analysis/captures/capture-{ordinal}/complete.json',source['publication_sha256'])
 path=ROOT/f'analysis/captures/capture-{ordinal}/capture-validation.json'
 validation=metadata(path,source['capture_report_sha256'])
 assert publication['capture_validation']['sha256']==source['capture_report_sha256']
 working={'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC','BEYOND_LLC':'BEYOND_LLC'}[capture['working_set_class']]
 context=f"{capture['placement']}_{working}_{capture['load_level']}"
 for original in validation['original_artifacts']:
  archive_name=hashlib.sha256((PLAN_SHA+':'+original['file_name']).encode()).hexdigest()+'.cpfa'
  if archive_name not in SELECTED_NAMES:continue
  assert archive_name in names
  fmt='SCHEDULE-DEADLINES-U64LE-v1' if original['file_name'].endswith('-schedule.bin') else 'NODEORDER-U64LE-v1'
  phase='measurement' if fmt.startswith('SCHEDULE') else None
  identity=dict(artifact_id=PLAN_SHA+':'+original['file_name'],size_bytes=original['size_bytes'],sha256=original['sha256'],canonical_format=fmt,
   run_id=capture['run_id'] if phase else None,phase=phase,context_id=context,parent_plan_sha256=PLAN_SHA)
  assert identity['size_bytes']<=64*1024**2
  expected[archive_name]=identity
  validation_bindings[archive_name]=dict(record_id=str(path),size_bytes=path.stat().st_size,sha256=source['capture_report_sha256'])
assert set(expected)==SELECTED_NAMES and len(expected)==40
archive=sys.modules['stage18_cold_archive_v1'];custody=sys.modules['stage18_cold_store_v1'];prior=sys.modules['stage17_formal_archive_v1']
ZSTD_SHA='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
with protected(pathlib.Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7')) as f:zstd_image=f.read(8*1024**2+1)
zstd=archive.PinnedZstd(zstd_image,ZSTD_SHA);codec=archive.Codec(_engine,zstd,IMPLEMENTATION_SHA)
verified=[];root=None;payloads=[];aliases=[];readbacks=[];physical_input=0;canonical_input=0

def walk(name,*,independent):
 global physical_input,canonical_input
 identity=expected[name];epoch=epochs[name];path=PROGRAM/'archives'/name
 physical=hashlib.sha256();canonical=hashlib.sha256();position=frames=0
 with protected(path) as f:
  s=os.fstat(f.fileno());assert stamp(s)==epoch['stamp'] and s.st_size==epoch['expected_physical']['size_bytes']
  assert [stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']]
  def read(n):
   before();assert 0<=n<=8*1024**2;data=f.read(n);assert len(data)==n;physical.update(data);return data
  assert read(8)==b'CPFA2331';length,=struct.unpack('<Q',read(8));assert 0<length<=65536
  h=json.loads(read(length))
  for key in ('artifact_id','canonical_format','run_id','phase'):assert h[key]==identity[key]
  assert h['canonical_size_bytes']==identity['size_bytes'] and h['canonical_sha256']==identity['sha256']
  assert h['worker'] is None and h['row_bytes']==8 and h['row_count']*8==identity['size_bytes']
  assert h['codec_id']=='RAW-U64LE-COLUMN-MODDELTA8192-ZSTD157-L3-v1' and h['block_size_bytes']==8192*8
  for index in range(h['block_count']):
   ordinal,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   assert ordinal==index and offset==position and decoded==min(h['block_size_bytes'],identity['size_bytes']-position)
   assert 0<decoded<=65536 and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded)
   frame=read(encoded);assert hashlib.sha256(frame).digest()==digest
   columns=zstd.decompress(frame,decoded,DEADLINE)
   data=_engine.columns(columns,row_bytes=8,inverse=True,deadline_ns=DEADLINE)
   if independent:assert data==prior.inverse_columns(columns,8,deadline_ns=DEADLINE)
   canonical.update(data);position+=len(data);frames+=1;yield data
  assert read(8)==b'CPFAEND1';count,size=struct.unpack('<2Q',read(16));digest=read(32)
  assert count==frames==h['block_count'] and size==position==identity['size_bytes']
  assert digest.hex()==canonical.hexdigest()==identity['sha256']
  assert f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1)
  assert physical.hexdigest()==epoch['expected_physical']['sha256']
  assert stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
  physical_input+=f.tell();canonical_input+=position
  verified.append(dict(archive_name=name,physical=epoch['expected_physical'],canonical_size_bytes=position,canonical_sha256=canonical.hexdigest(),
   original_artifact_id=identity['artifact_id'],independent_python_column_inverse=independent,full_physical_and_canonical_hashes_matched=True))

try:
 fs=os.statvfs(ROOT);initial_free=fs.f_bavail*fs.f_frsize;assert initial_free>17*1024**3
 parent=pathlib.Path(tempfile.mkdtemp(prefix='stage18-d395-software-',dir='/home/omaltsev'));root=parent/'store'
 assert parent.stat().st_dev==ROOT.stat().st_dev
 limits=custody.Limits(quota_bytes=512*1024**2,reserve_bytes=16*1024**3,max_object_bytes=128*1024**2,max_files=512,deadline_ns=DEADLINE)
 scope=custody.Store.initialize(root,store_id='D395-immutable-source-software-only',codec=codec,limits=limits)
 with custody.Store(root,scope_sha256=scope,codec=codec,limits=limits) as store:
  for group in SELECTED_GROUPS:
   names=sorted(group);first=names[0];identity=expected[first]
   assert len(names)==(10 if identity['phase']=='measurement' else 30)
   assert len({(expected[n]['canonical_format'],expected[n]['size_bytes'],expected[n]['sha256']) for n in names})==1
   blob=archive.identity(artifact_id='D395-SHARED-PAYLOAD:'+identity['canonical_format']+':'+identity['sha256'],
    size_bytes=identity['size_bytes'],sha256=identity['sha256'],canonical_format=identity['canonical_format'])
   payload=store.publish_archive(walk(first,independent=True),blob);payloads.append(payload)
   for name in names:
    if name!=first:
     for _ in walk(name,independent=False):pass
    ref=store.publish_source_recipe(identity=expected[name],payload=payload,prior_validation=validation_bindings[name]);aliases.append(ref)
   progress('Verified original group and published '+str(len(names))+' source recipes / '+identity['canonical_format'])
  charge,entries=store._usage()
 progress('Closed owner; reopen and fully reconstruct every original identity under both backends')
 with custody.Store(root,scope_sha256=scope,codec=codec,limits=limits) as store:
  for ref in aliases:
   for backend in ('native','reference'):
    digest=hashlib.sha256();size=0
    for block in store.read_recipe(ref,backend=backend):digest.update(block);size+=len(block)
    assert size==ref['identity']['size_bytes'] and digest.hexdigest()==ref['identity']['sha256']
    readbacks.append(dict(artifact_id=ref['identity']['artifact_id'],backend=backend,canonical_size_bytes=size,canonical_sha256=digest.hexdigest(),matches_original=True))
  assert store._usage()==(charge,entries)
  assert store.scope['release_authority'] is False and store.scope['phase18_authority'] is False
 assert len(verified)==40 and len(aliases)==40 and len(readbacks)==80 and len(payloads)==2
 assert len(list((root/'objects').iterdir()))==2 and len(list((root/'recipes').iterdir()))==40
 assert len(list((root/'commits').iterdir()))==len(list((root/'intents').iterdir()))==42 and not list((root/'pending').iterdir())
 for name in expected:assert stamp((PROGRAM/'archives'/name).stat())==epochs[name]['stamp']
 before();signal.alarm(0)
 result=dict(schema_version='cpu-prefetch-stage18-shared-source-software-proof/1',status='PASSED',
  observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
  qualification_root=str(root),scope_sha256=scope,scope=store.scope,profile=codec.profile(),source_bindings=SOURCE_BINDINGS,
  source_family_report_sha256=FAMILY_SHA,source_plan_sha256=PLAN_SHA,source_selection_sha256=SELECTION_SHA,
  source_archives=verified,payloads=payloads,source_recipes=aliases,reopened_readbacks=readbacks,
  original_source_physical_bytes=physical_input,original_source_canonical_bytes=canonical_input,
  qualification_payload_physical_bytes=sum(r['physical']['size_bytes'] for r in payloads),
  qualification_recipe_physical_bytes=sum(r['physical']['size_bytes'] for r in aliases),
  qualification_store_allocated_bytes=charge,qualification_store_entries=entries,
  quota_bytes=limits.quota_bytes,max_object_bytes=limits.max_object_bytes,reserve_bytes=limits.reserve_bytes,max_files=limits.max_files,
  wall_cap_seconds=180,cpu_cap_seconds=[150,160],address_space_cap_bytes=512*1024**2,
  affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
  free_bytes_before=initial_free,free_bytes_after=os.statvfs(root).f_bavail*os.statvfs(root).f_frsize,
  historical_files_changed=False,raw_payload_transferred_to_pc=False,new_research_measurements=0,
  source_scientific_validity_reassessed=False,source_sharing_production_admitted=False,
  release_authority=False,phase18_authority=False)
 print(json.dumps(result,sort_keys=True,indent=2))
except BaseException as exc:
 print(json.dumps(dict(status='FAILED',qualification_root=str(root),error=repr(exc),elapsed_ns=time.monotonic_ns()-START,
  release_authority=False,phase18_authority=False),indent=2,sort_keys=True),flush=True)
 raise
