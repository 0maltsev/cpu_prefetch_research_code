import ctypes,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time,subprocess,tempfile
START=time.monotonic_ns();DEADLINE=START+720*10**9
resource.setrlimit(resource.RLIMIT_CPU,(600,660));resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('720-second software probe cap')));signal.alarm(720)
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
source=report['family_data_consistency']['source_bindings'][0];assert source['execution_ordinal']==0
publication=metadata(ROOT/'analysis/captures/capture-0/complete.json',source['publication_sha256'])
validation=metadata(ROOT/'analysis/captures/capture-0/capture-validation.json',source['capture_report_sha256'])
assert publication['capture_validation']['sha256']==source['capture_report_sha256']
originals={r['sha256']:r for r in validation['original_artifacts']}
phase_ids={r['phase'].lower():r['run_id'] for r in validation['phases']}
selected={};headers_read=0
for epoch in report['original_archive_epochs']:
 before();path=PROGRAM/'archives'/epoch['archive_name']
 with protected(path) as f:
  assert stamp(os.fstat(f.fileno()))==epoch['stamp']
  assert f.read(8)==b'CPFA2331';length,=struct.unpack('<Q',f.read(8));assert 0<length<=65536
  raw=f.read(length);headers_read+=len(raw);assert headers_read<=16*1024**2
  h=json.loads(raw)
  if (h['artifact_role']!='S180_PRIMARY_RAW' or h['canonical_sha256'] not in originals):continue
  key=(h['phase'],h['worker']);assert key not in selected and h['run_id']==phase_ids[h['phase']]
  assert h['canonical_size_bytes']==originals[h['canonical_sha256']]['size_bytes']
  selected[key]=(epoch,h)
 if len(selected)==4:break
assert set(selected)=={(p,w) for p in ('warmup','measurement') for w in ('producer','consumer')}
assert sum(h['canonical_size_bytes'] for _,h in selected.values())<=4*1024**3
assert sum(e['expected_physical']['size_bytes'] for e,_ in selected.values())<=2*1024**3
archive=sys.modules['stage18_cold_archive_v3'];custody=sys.modules['stage18_cold_store_v1']
ZSTD_SHA='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
with protected(pathlib.Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7')) as f:
 zstd_image=f.read(8*1024**2+1)
zstd=archive.PinnedZstd(zstd_image,ZSTD_SHA)
codec=sys.modules['stage18_cold_archive_v4'].Codec(_engine,zstd,IMPLEMENTATION_SHA,zigzag=_zigzag,zigzag_implementation_sha256=ZIGZAG_IMPLEMENTATION_SHA,independent=_reference,independent_implementation_sha256=REFERENCE_IMPLEMENTATION_SHA,joiner=_joiner,joined_implementation_sha256=JOINED_IMPLEMENTATION_SHA)
completed=[];references={};recipes=[];readbacks=[];root=None

def progress(label):print(label,flush=True,file=sys.stderr)

def walk(key):
 epoch,header=selected[key];path=PROGRAM/'archives'/epoch['archive_name'];physical=hashlib.sha256();canonical=hashlib.sha256()
 position=0
 with protected(path) as f:
  source_stat=os.fstat(f.fileno());assert stamp(source_stat)==epoch['stamp']
  assert [stat.S_IMODE(source_stat.st_mode),source_stat.st_uid,source_stat.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']]
  def read(n):
   before();assert 0<=n<=8*1024**2;raw=f.read(n);assert len(raw)==n;physical.update(raw);return raw
  assert read(8)==b'CPFA2331';length,=struct.unpack('<Q',read(8));assert 0<length<=65536
  assert json.loads(read(length))==header
  assert header['codec_id']=='RAW-U64LE-COLUMN-MODDELTA8192-ZSTD157-L3-v1'
  assert header['row_count']*header['row_bytes']==header['canonical_size_bytes']
  assert header['block_size_bytes']==8192*header['row_bytes']
  for index in range(header['block_count']):
   ordinal,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   assert ordinal==index and offset==position and decoded==min(header['block_size_bytes'],header['canonical_size_bytes']-position)
   assert 0<decoded<=4*1024**2 and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded)
   frame=read(encoded);assert hashlib.sha256(frame).digest()==digest
   data=zstd.decompress(frame,decoded,DEADLINE)
   raw=_engine.columns(data,row_bytes=header['row_bytes'],inverse=True,deadline_ns=DEADLINE)
   canonical.update(raw);position+=len(raw);yield raw
  assert read(8)==b'CPFAEND1';count,length=struct.unpack('<2Q',read(16));digest=read(32)
  assert count==header['block_count'] and length==position==header['canonical_size_bytes']
  assert digest.hex()==canonical.hexdigest()==header['canonical_sha256']
  assert f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1)
  assert physical.hexdigest()==epoch['expected_physical']['sha256']
  assert stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
  completed.append(dict(phase=key[0],worker=key[1],original_archive_name=epoch['archive_name'],
   original_physical=epoch['expected_physical'],canonical_bytes=position,canonical_sha256=canonical.hexdigest(),
   rows=header['row_count'],frames=count,full_source_hashes_verified=True))

def filesystem(path):
 fs=os.statvfs(path);return dict(free_bytes=fs.f_bavail*fs.f_frsize,free_inodes=fs.f_favail,device=os.stat(path).st_dev)

TIMINGS=[];PYTHON_READBACKS=[];STAGE='SETUP'
original_write=codec.write;original_read=codec.read
# Read timings count only time inside generator.next, excluding suspension.
def timed_read(*args,**kwargs):
 iterator=iter(original_read(*args,**kwargs));elapsed=size=count=0;complete=False;tag=STAGE
 try:
  while True:
   t=time.monotonic_ns()
   try:part=next(iterator)
   except StopIteration:
    elapsed+=time.monotonic_ns()-t;complete=True;break
   except BaseException:
    elapsed+=time.monotonic_ns()-t;raise
   elapsed+=time.monotonic_ns()-t;size+=len(part);count+=1
   yield part
 finally:
  iterator.close()
  TIMINGS.append(dict(operation='codec_read',stage=tag,backend=kwargs['backend'],worker=args[2]['worker'],phase=args[2]['phase'],active_ns=elapsed,canonical_bytes=size,blocks=count,complete=complete))
def timed_write(*args,**kwargs):
 t=time.monotonic_ns();result=original_write(*args,**kwargs)
 TIMINGS.append(dict(operation='codec_write',stage=STAGE,elapsed_ns=time.monotonic_ns()-t,canonical_bytes=args[2]['size_bytes'],complete=True,includes_source_walk=True))
 return result
codec.write=timed_write;codec.read=timed_read
try:
 initial_fs=filesystem(ROOT);assert initial_fs['free_bytes']>20*1024**3
 parent=pathlib.Path(tempfile.mkdtemp(prefix='stage18-d408-software-',dir='/home/omaltsev'))
 assert filesystem(parent)['device']==initial_fs['device'],'qualification must stay on the existing stand filesystem'
 root=parent/'store'
 limits=custody.Limits(quota_bytes=4*1024**3,reserve_bytes=16*1024**3,max_object_bytes=2*1024**3,max_files=256,deadline_ns=DEADLINE)
 scope=custody.Store.initialize(root,store_id='D408-retained-capture-0-software-only',codec=codec,limits=limits)
 progress('New software-only store: '+str(root))
 with custody.Store(root,scope_sha256=scope,codec=codec,limits=limits) as store:
  for key in sorted(selected):
   STAGE='PUBLISH_PRIMARY/'+key[0]+'/'+key[1]
   h=selected[key][1];t=time.monotonic_ns()
   ident=archive.identity(artifact_id=h['artifact_id'],size_bytes=h['canonical_size_bytes'],sha256=h['canonical_sha256'],worker=key[1],run_id=h['run_id'],phase=key[0])
   references[key]=store.publish_archive(walk(key),ident)
   completed[-1]['publication_elapsed_ns']=time.monotonic_ns()-t
   progress('Published and independently verified '+str(key))
  binding=dict(record_id=str(ROOT/'analysis/captures/capture-0/capture-validation.json'),size_bytes=(ROOT/'analysis/captures/capture-0/capture-validation.json').stat().st_size,sha256=source['capture_report_sha256'])
  for phase in ('warmup','measurement'):
   STAGE='PUBLISH_JOINED/'+phase
   expected=next(x['artifact'] for x in publication['joined'] if x['phase']==phase);t=time.monotonic_ns()
   ref=store.publish_recipe(artifact_id='D408/'+phase+'/original-joined',run_id=phase_ids[phase],phase=phase,
    size_bytes=expected['size_bytes'],sha256=expected['sha256'],producer=references[(phase,'producer')],consumer=references[(phase,'consumer')],prior_validation=binding)
   recipes.append(ref);TIMINGS.append(dict(operation='publish_joined',stage=STAGE,elapsed_ns=time.monotonic_ns()-t,canonical_bytes=expected['size_bytes'],complete=True));progress('Published twice-reconstructed joined recipe '+phase)
  for ref in recipes:
   STAGE='QUALIFICATION_PYTHON_JOINED/'+ref['identity']['phase'];content=hashlib.sha256();size=0;t=time.monotonic_ns()
   for block in store.read_recipe(ref,backend='python-reference'):content.update(block);size+=len(block)
   assert size==ref['identity']['size_bytes'] and content.hexdigest()==ref['identity']['sha256']
   PYTHON_READBACKS.append(dict(phase=ref['identity']['phase'],canonical_bytes=size,canonical_sha256=content.hexdigest(),elapsed_ns=time.monotonic_ns()-t,complete=True))
   progress('Complete original-Python decode/join oracle passed '+ref['identity']['phase'])
  initial_charge,initial_files=store._usage()
 progress('Closed owner; reopening the durable store')
 with custody.Store(root,scope_sha256=scope,codec=codec,limits=limits) as store:
  for ref in recipes:
   for backend in ('native','reference'):
    STAGE='REOPEN_JOINED/'+ref['identity']['phase']+'/'+backend
    content=hashlib.sha256();size=0;t=time.monotonic_ns()
    for block in store.read_recipe(ref,backend=backend):content.update(block);size+=len(block)
    assert size==ref['identity']['size_bytes'] and content.hexdigest()==ref['identity']['sha256']
    readbacks.append(dict(phase=ref['identity']['phase'],backend=backend,size_bytes=size,sha256=content.hexdigest(),elapsed_ns=time.monotonic_ns()-t,matches_original_joined=True))
    progress('Reopened joined reconstruction passed '+ref['identity']['phase']+' / '+backend)
  final_charge,final_files=store._usage()
 assert initial_charge==final_charge and initial_files==final_files
 assert len(completed)==4 and len(recipes)==2 and len(readbacks)==4
 assert not list((root/'pending').iterdir())
 assert len(list((root/'intents').iterdir()))==len(list((root/'commits').iterdir()))==6
 for key,(epoch,h) in selected.items():assert stamp((PROGRAM/'archives'/epoch['archive_name']).stat())==epoch['stamp']
 POST_UNITS=[subprocess.check_output(['systemctl','show',u,'--property=ActiveState,MainPID,Result,NRestarts'],text=True,timeout=10) for u in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service')]
 assert all(all(k in u.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0')) for u in POST_UNITS)
 before();signal.alarm(0)
 result=dict(schema_version='cpu-prefetch-stage18-native-joined-software-proof/1',status='PASSED',
  observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
  source_family_report_sha256=EXPECTED,source_publication_sha256=source['publication_sha256'],source_capture_validation_sha256=source['capture_report_sha256'],execution_ordinal=0,
  scope_sha256=scope,qualification_root=str(root),scope=store.scope,profile=codec.profile(),sources=completed,
  archives=[references[k] for k in sorted(references)],recipes=recipes,reopened_readbacks=readbacks,
  store_allocated_charge_bytes=final_charge,store_entry_count=final_files,quota_bytes=limits.quota_bytes,
  minimum_free_reserve_bytes=limits.reserve_bytes,maximum_object_bytes=limits.max_object_bytes,maximum_entries=limits.max_files,
  filesystem_before=initial_fs,filesystem_after=filesystem(root),
  wall_cap_seconds=720,cpu_cap_seconds=[600,660],address_space_cap_bytes=1024**3,
  affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
  source_bindings=SOURCE_BINDINGS,implementation_sha256=IMPLEMENTATION_SHA,
  native_image_sha256=NATIVE_IMAGE_SHA,zigzag_image_sha256=ZIGZAG_IMAGE_SHA,zigzag_implementation_sha256=ZIGZAG_IMPLEMENTATION_SHA,
  codec_timings=TIMINGS,post_study_units=POST_UNITS,python_qualification_readbacks=PYTHON_READBACKS,
  reference_image_sha256=REFERENCE_IMAGE_SHA,reference_implementation_sha256=REFERENCE_IMPLEMENTATION_SHA,
  joined_image_sha256=JOINED_IMAGE_SHA,joined_implementation_sha256=JOINED_IMPLEMENTATION_SHA,
  primary_qualification_files_written=4,joined_payload_files_written=0,joined_recipes_written=2,
  old_data_deleted=False,raw_copied_to_pc=False,new_research_measurements=0,hardware_controls_changed=False,
  release_authority=False,phase18_authority=False,run_validity_reassessed=False)
 print(json.dumps(result,sort_keys=True,indent=2))
except BaseException as exc:
 print(json.dumps(dict(status='FAILED',error=repr(exc),qualification_root=str(root),elapsed_ns=time.monotonic_ns()-START,release_authority=False,phase18_authority=False),sort_keys=True,indent=2),flush=True)
 raise
