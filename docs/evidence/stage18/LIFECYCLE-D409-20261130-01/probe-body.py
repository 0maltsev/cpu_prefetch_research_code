import datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,subprocess,tempfile,time
START=time.monotonic_ns();DEADLINE=START+1800*10**9
resource.setrlimit(resource.RLIMIT_AS,(1024**3,)*2)
os.sched_setaffinity(0,{2,3});assert os.sched_getaffinity(0)=={2,3}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('1800-second cold lifecycle software cap')));signal.alarm(1800)
ROOT=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
PROGRAM=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
EXPECTED='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14'
UNITS=('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service')
def before(deadline=DEADLINE):assert time.monotonic_ns()<deadline,'software deadline expired'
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
def units():
 values=[subprocess.check_output(['systemctl','show',u,'--property=ActiveState,MainPID,Result,NRestarts'],text=True,timeout=10) for u in UNITS]
 assert all(all(k in value.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0')) for value in values)
 return values
PRE_UNITS=units()
topology={str(i):{n:pathlib.Path(f'/sys/devices/system/cpu/cpu{i}/topology/{n}').read_text().strip() for n in ('physical_package_id','core_id','thread_siblings_list')} for i in (2,3)}
assert (topology['2']['physical_package_id'],topology['2']['core_id'])!=(topology['3']['physical_package_id'],topology['3']['core_id'])
family=metadata(ROOT/'analysis/family-validation.json',EXPECTED)
# The original private plan is read and retained only on the stand. No plan
# payload, schedule, node order, raw observation or control leaves the stand.
plan=metadata(ROOT/'source-author/plan.json',family['plan_sha256'])
capture_rows={r['execution_ordinal']:r for r in plan['blueprint']['captures']}
source_rows={r['execution_ordinal']:r for r in family['family_data_consistency']['source_bindings']}
expected={};inputs={}
for ordinal in (0,1):
 source=source_rows[ordinal];base=ROOT/f'analysis/captures/capture-{ordinal}'
 publication=metadata(base/'complete.json',source['publication_sha256'])
 validation=metadata(base/'capture-validation.json',source['capture_report_sha256'])
 assert publication['capture_validation']['sha256']==source['capture_report_sha256'] and len(validation['original_artifacts'])==8
 phase_ids={r['phase'].lower():r['run_id'] for r in validation['phases']}
 row=capture_rows[ordinal]
 working={'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC','BEYOND_LLC':'BEYOND_LLC'}[row['working_set_class']]
 inputs[ordinal]=dict(phase_ids=phase_ids,context=f"{row['placement']}_{working}_{row['load_level']}",
  validation=dict(record_id=str(base/'capture-validation.json'),size_bytes=(base/'capture-validation.json').stat().st_size,sha256=source['capture_report_sha256']),
  joined={j['phase']:j['artifact'] for j in publication['joined']},selected={},source_publication_sha256=source['publication_sha256'])
 for original in validation['original_artifacts']:
  expected[family['plan_sha256']+':'+original['file_name']]=(ordinal,original)
header_bytes=0
for epoch in family['original_archive_epochs']:
 before();path=PROGRAM/'archives'/epoch['archive_name']
 with protected(path) as f:
  assert stamp(os.fstat(f.fileno()))==epoch['stamp'];assert f.read(8)==b'CPFA2331'
  n,=struct.unpack('<Q',f.read(8));assert 0<n<=65536;raw=f.read(n);header_bytes+=len(raw);assert header_bytes<=64*1024**2;h=json.loads(raw)
  if h['artifact_id'] not in expected:continue
  ordinal,original=expected.pop(h['artifact_id'])
  assert (h['canonical_size_bytes'],h['canonical_sha256'])==(original['size_bytes'],original['sha256'])
  role=original['file_name'].removeprefix(f's180-e{ordinal}-').removesuffix('.bin').removesuffix('.json').replace('-','_')
  assert role in sys.modules['stage18_capture_cold_lifecycle_v1'].ROLES and role not in inputs[ordinal]['selected']
  inputs[ordinal]['selected'][role]=(epoch,h)
 if not expected:break
assert not expected and all(len(v['selected'])==8 for v in inputs.values())
assert all(sum(h['canonical_size_bytes'] for _,h in x['selected'].values())<=4*1024**3 for x in inputs.values())
archive=sys.modules['stage18_cold_archive_v3'];custody=sys.modules['stage18_cold_store_v1'];pool=sys.modules['stage18_cold_qualification_pool_v1']
ZSTD_SHA='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
with protected(pathlib.Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7')) as f:zstd_image=f.read(8*1024**2+1)
zstd=archive.PinnedZstd(zstd_image,ZSTD_SHA)
codec=sys.modules['stage18_cold_archive_v4'].Codec(_engine,zstd,IMPLEMENTATION_SHA,zigzag=_zigzag,zigzag_implementation_sha256=ZIGZAG_IMPLEMENTATION_SHA,independent=_reference,independent_implementation_sha256=REFERENCE_IMPLEMENTATION_SHA,joiner=_joiner,joined_implementation_sha256=JOINED_IMPLEMENTATION_SHA)

def walk(ordinal,role,deadline):
 epoch,h=inputs[ordinal]['selected'][role];path=PROGRAM/'archives'/epoch['archive_name'];physical=hashlib.sha256();canonical=hashlib.sha256();position=0
 with protected(path) as f:
  s=os.fstat(f.fileno());assert stamp(s)==epoch['stamp'] and [stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']]
  def read(n):
   before(deadline);assert 0<=n<=8*1024**2;data=f.read(n);assert len(data)==n;physical.update(data);return data
  assert read(8)==b'CPFA2331';n,=struct.unpack('<Q',read(8));assert json.loads(read(n))==h
  raw_codec=h['codec_id']=='RAW-U64LE-COLUMN-MODDELTA8192-ZSTD157-L3-v1'
  assert raw_codec or h['codec_id']=='BYTES-4MIB-ZSTD157-L3-v1'
  if raw_codec:
   assert h['row_count']*h['row_bytes']==h['canonical_size_bytes'] and h['block_size_bytes']==8192*h['row_bytes']
  else:assert role=='control' and h['block_size_bytes']==4*1024**2
  for index in range(h['block_count']):
   number,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   assert number==index and offset==position and decoded==min(h['block_size_bytes'],h['canonical_size_bytes']-position)
   assert 0<decoded<=4*1024**2 and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded)
   frame=read(encoded);assert hashlib.sha256(frame).digest()==digest
   data=zstd.decompress(frame,decoded,deadline)
   if raw_codec:data=_engine.columns(data,row_bytes=h['row_bytes'],inverse=True,deadline_ns=deadline)
   canonical.update(data);position+=len(data);yield data
  assert read(8)==b'CPFAEND1';count,size=struct.unpack('<2Q',read(16));digest=read(32)
  assert count==h['block_count'] and size==position==h['canonical_size_bytes']
  assert digest.hex()==canonical.hexdigest()==h['canonical_sha256']
  assert f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1)
  assert physical.hexdigest()==epoch['expected_physical']['sha256']
  assert path.resolve(strict=True)==path and stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']

def job(root,ordinal,deadline):
 x=inputs[ordinal];artifacts={};sources={};joined={}
 for role,(_,h) in x['selected'].items():
  if h['worker'] is not None:
   artifacts[role]=archive.identity(artifact_id=h['artifact_id'],size_bytes=h['canonical_size_bytes'],sha256=h['canonical_sha256'],worker=h['worker'],phase=h['phase'],run_id=h['run_id'])
  else:
   aid=h['artifact_id']+('/payload' if role in pool.capture.SOURCES else '')
   artifacts[role]=archive.identity(artifact_id=aid,size_bytes=h['canonical_size_bytes'],sha256=h['canonical_sha256'],canonical_format=h['canonical_format'])
  if role in pool.capture.SOURCES:
   sources[role]=dict(artifact_id=h['artifact_id'],size_bytes=h['canonical_size_bytes'],sha256=h['canonical_sha256'],canonical_format=h['canonical_format'],run_id=h['run_id'],phase=h['phase'],context_id=x['context'],parent_plan_sha256=family['plan_sha256'])
 for phase,old in x['joined'].items():
  joined[phase]=dict(artifact_id='D409/e'+str(ordinal)+'/'+phase+'/original-joined',run_id=x['phase_ids'][phase],phase=phase,size_bytes=old['size_bytes'],sha256=old['sha256'])
 def progress(label):
  print(f'{root.name}: '+ '/'.join(label.split('/')[:2]),file=sys.stderr,flush=True)
 return dict(root=root,capture_id='D409-retained-e'+str(ordinal),codec=codec,
  limits=custody.Limits(4*1024**3,16*1024**3,2*1024**3,256,deadline),
  artifacts=artifacts,source_identities=sources,joined=joined,prior_validation=x['validation'],
  block_factories={role:(lambda r=role:walk(ordinal,r,deadline)) for role in pool.capture.ROLES},progress=progress)

def manifest(report):
 path=pathlib.Path(report['completion']['root'])/'capture-bytes.json'
 return metadata(path,report['completion']['manifest']['sha256'])

def allocated(root):
 paths=[root,*root.rglob('*')];total=0
 for path in paths:
  s=path.stat(follow_symlinks=False);assert not path.is_symlink();total+=s.st_blocks*512
 return total

parent=None;trials=[]
try:
 fs=os.statvfs(ROOT);initial_free=fs.f_bavail*fs.f_frsize
 reservation=3*(4*1024**3+pool.EXTRA_BYTES)
 assert initial_free>=reservation+16*1024**3 and fs.f_favail>=3*(256+16)
 parent=pathlib.Path(tempfile.mkdtemp(prefix='stage18-d409-software-',dir='/home/omaltsev'))
 assert parent.stat().st_dev==ROOT.stat().st_dev
 for label,ordinals,cpus in (('serial',[0],[2]),('parallel',[0,1],[2,3])):
  units();deadline=min(DEADLINE,time.monotonic_ns()+720*10**9)
  jobs=[job(parent/f'{label}-e{o}',o,deadline) for o in ordinals]
  print('Starting '+label+' complete cold lifecycle',file=sys.stderr,flush=True)
  r=pool.qualify(jobs,cpus=cpus,child_address_space_bytes=1024**3,child_cpu_seconds=600,parent_address_space_cap_bytes=1024**3,aggregate_quota_bytes=9*1024**3,reserve_bytes=16*1024**3,deadline_ns=deadline)
  r['label']=label;r['execution_ordinals']=ordinals;trials.append(r)
  raw=archive.canonical(r);fd=os.open(parent/(label+'-result.json'),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC,0o400)
  try:
   assert os.write(fd,raw)==len(raw);os.fsync(fd)
  finally:os.close(fd)
  fd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
  try:os.fsync(fd)
  finally:os.close(fd)
  print('PASSED '+label+': '+str(round(r['elapsed_ns']/1e9,3))+' seconds',file=sys.stderr,flush=True)
 serial=manifest(trials[0]['workers'][0]);parallel=[manifest(w) for w in trials[1]['workers']]
 def targets(m):return {kind:{k:(v['identity']['size_bytes'],v['identity']['sha256'],v['identity']['artifact_id']) for k,v in m[kind].items()} for kind in ('originals','joined')}
 assert targets(serial)==targets(parallel[0]),'serial/parallel canonical targets differ'
 for ordinal in (0,1):
  for epoch,_ in inputs[ordinal]['selected'].values():assert stamp((PROGRAM/'archives'/epoch['archive_name']).stat())==epoch['stamp']
 retained=allocated(parent);assert retained<=reservation
 post=units();before();signal.alarm(0)
 print(json.dumps(dict(schema_version='cpu-prefetch-stage18-complete-cold-lifecycle-software-proof/1',status='PASSED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
  qualification_root=str(parent),source_family_report_sha256=EXPECTED,source_plan_sha256=family['plan_sha256'],source_bindings=SOURCE_BINDINGS,lifecycle_implementation_sha256=LIFECYCLE_IMPLEMENTATION_SHA,
  profile=codec.profile(),topology=topology,pre_study_units=PRE_UNITS,post_study_units=post,trials=trials,
  capture_manifests=[serial,*parallel],serial_parallel_capture0_targets_equal=True,retained_allocated_bytes=retained,
  all_trial_quota_preflight_bytes=reservation,free_bytes_before=initial_free,free_bytes_after=os.statvfs(parent).f_bavail*fs.f_frsize,
  wall_cap_seconds=1800,per_trial_wall_cap_seconds=720,child_cpu_seconds=600,child_address_space_bytes=1024**3,parent_address_space_bytes=1024**3,shared_free_space_reserve_bytes=16*1024**3,
  original_archives_fully_reconstructed_per_capture=8,joined_streams_verified_per_capture=2,python_qualification_paths_per_capture=6,reopened_paths_per_capture=20,
  historical_data_changed=False,raw_copied_to_pc=False,new_research_measurements=0,hardware_controls_changed=False,
  scientific_validation_performed=False,d402_diagnostics_performed=False,whole_campaign_eta_qualified=False,production_pool_admitted=False,release_authority=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
except BaseException as error:
 print(json.dumps(dict(status='FAILED',error=repr(error),qualification_root=str(parent),elapsed_ns=time.monotonic_ns()-START,trials=trials,workers=getattr(error,'workers',[]),unreaped=getattr(error,'unreaped',[]),new_research_measurements=0,release_authority=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2),flush=True)
 raise
