import datetime,gc,hashlib,json,os,pathlib,resource,signal,stat,struct,subprocess,sys,time
from fractions import Fraction
START=time.monotonic_ns();DEADLINE=START+180*10**9
resource.setrlimit(resource.RLIMIT_CPU,(150,160));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('180-second control study cap')));signal.alarm(180)
ROOT=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
PROGRAM=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
EXPECTED='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14'
PLAN_SHA='5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190'
METADATA_BYTES=0

def before():assert time.monotonic_ns()<DEADLINE,'control study deadline'
def stamp(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def protected(path):
 before();assert path.resolve(strict=True)==path and not any(x.is_symlink() for x in (path,*path.parents))
 fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK);s=os.fstat(fd)
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode&0o022
 return os.fdopen(fd,'rb')
def metadata(path,digest):
 global METADATA_BYTES
 with protected(path) as f:
  n=os.fstat(f.fileno()).st_size;assert 0<n<=4*1024**2;raw=f.read(n+1)
  assert len(raw)==n and hashlib.sha256(raw).hexdigest()==digest
 METADATA_BYTES+=len(raw);assert METADATA_BYTES<=64*1024**2
 return json.loads(raw)
def inactive():
 for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service'):
  result=subprocess.run(['systemctl','show',unit,'--property=ActiveState,MainPID'],check=True,capture_output=True,text=True,timeout=10)
  values=dict(line.split('=',1) for line in result.stdout.splitlines())
  assert values['ActiveState']=='inactive' and values['MainPID']=='0','research service active'
inactive()
report=metadata(ROOT/'analysis/family-validation.json',EXPECTED)
plan=metadata(ROOT/'source-author/plan.json',PLAN_SHA);assert report['plan_sha256']==PLAN_SHA
captures={r['execution_ordinal']:r for r in plan['blueprint']['captures']};assert len(captures)==180
sources={r['execution_ordinal']:r for r in report['family_data_consistency']['source_bindings']}
epochs={r['archive_name']:r for r in report['original_archive_epochs']};assert len(epochs)==1440
by_name={hashlib.sha256((PLAN_SHA+f':s180-e{i}-control.json').encode()).hexdigest()+'.cpfa':i for i in captures}
assert len(SELECTION['archives'])==18 and len({r['context_id'] for r in SELECTION['archives']})==18
archive=sys.modules['stage18_cold_archive_v1'];memory=sys.modules['stage18_native_memory_v1'];decoder=sys.modules['stage17_raw_stream_decoder_v1']
ZSTD_SHA='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
with protected(pathlib.Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7')) as f:zstd_image=f.read(8*1024**2+1)
zstd=archive.PinnedZstd(zstd_image,ZSTD_SHA)
results=[];total_decoded=0
for selected in SELECTION['archives']:
 before();name=selected['archive_name'];ordinal=by_name[name];capture=captures[ordinal];source=sources[ordinal]
 working={'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC','BEYOND_LLC':'BEYOND_LLC'}[capture['working_set_class']]
 cid=f"{capture['placement']}_{working}_{capture['load_level']}";assert cid==selected['context_id']
 publication=metadata(ROOT/f'analysis/captures/capture-{ordinal}/complete.json',source['publication_sha256'])
 validation=metadata(ROOT/f'analysis/captures/capture-{ordinal}/capture-validation.json',source['capture_report_sha256'])
 assert publication['capture_validation']['sha256']==source['capture_report_sha256']
 original=next(r for r in validation['original_artifacts'] if r['file_name']==f's180-e{ordinal}-control.json')
 epoch=epochs[name];path=PROGRAM/'archives'/name;physical=hashlib.sha256();canonical=hashlib.sha256();data=bytearray();position=0
 assert epoch['expected_physical']==selected['source_physical']
 with protected(path) as f:
  s=os.fstat(f.fileno());assert stamp(s)==epoch['stamp']
  assert [stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']]
  def read(n):
   before();assert 0<=n<=8*1024**2;raw=f.read(n);assert len(raw)==n;physical.update(raw);return raw
  assert read(8)==b'CPFA2331';length,=struct.unpack('<Q',read(8));assert 0<length<=65536
  header=read(length);assert hashlib.sha256(header).hexdigest()==selected['header_sha256'];h=json.loads(header)
  assert h['artifact_id']==PLAN_SHA+':'+original['file_name'] and h['artifact_role']=='S180_CAPTURE_CONTROL'
  assert h['codec_id']=='BYTES-4MIB-ZSTD157-L3-v1' and h['block_size_bytes']==4*1024**2
  assert h['canonical_size_bytes']==selected['canonical_size_bytes']==original['size_bytes']<=256*1024**2
  assert h['canonical_sha256']==selected['canonical_sha256']==original['sha256']
  for index in range(h['block_count']):
   number,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   assert number==index and offset==position and decoded==min(h['block_size_bytes'],h['canonical_size_bytes']-position)
   assert 0<decoded<=4*1024**2 and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded)
   frame=read(encoded);assert hashlib.sha256(frame).digest()==digest
   raw=zstd.decompress(frame,decoded,DEADLINE);data.extend(raw);canonical.update(raw);position+=len(raw)
  assert read(8)==b'CPFAEND1';count,size=struct.unpack('<2Q',read(16));digest=read(32)
  assert count==h['block_count'] and size==position==h['canonical_size_bytes'] and digest.hex()==canonical.hexdigest()==h['canonical_sha256']
  assert f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1) and physical.hexdigest()==epoch['expected_physical']['sha256']
  assert stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
 total_decoded+=position;assert total_decoded<=2*1024**3
 control=json.loads(data);entry=plan['captures'][ordinal]
 assert entry['execution_ordinal']==ordinal and control['execution_ordinal']==ordinal
 candidate=memory.exact_capacity_candidate(resources=entry['resources'],phases=entry['phases'],run_ids=[capture['warmup_run_id'],capture['run_id']],count_basis='EXACT_DECLARED_COUNTS')
 originals={r['file_name']:r for r in validation['original_artifacts']}
 for i,phase in enumerate(('warmup','measurement')):
  assert originals[f's180-e{ordinal}-{phase}-schedule.bin']['size_bytes']==entry['phases'][i]['offered_count']*8
 layout=control['layout']
 assert sum(layout['region_bytes'])+layout['monitor_bytes']+3*capture['requested_geometry']['base_page_bytes']==layout['total_mapping_bytes']
 results.append(dict(context_id=cid,placement=capture['placement'],working_set_class=capture['working_set_class'],load_level=capture['load_level'],execution_ordinal=ordinal,archive_name=name,
  canonical_control_bytes=position,canonical_sha256=canonical.hexdigest(),original_physical=epoch['expected_physical'],full_original_control_hashes_and_epochs_verified=True,
  historical_page_bytes_requested=capture['requested_geometry']['base_page_bytes'],historical_layout=layout,original_resources=entry['resources'],original_phases=entry['phases'],original_run_ids=[capture['warmup_run_id'],capture['run_id']],
  monitoring=entry['monitoring'],maximum_original_primary_copy_bytes=max(r['size_bytes'] for r in originals.values() if r['file_name'].endswith(('-producer.bin','-consumer.bin'))),
  exact_capacity_candidate=candidate,source_counts_from_authenticated_plan_and_schedule_extents=True,source_payloads_freshly_verified=False))
 print('Read layout/counts '+cid+' / raw capacities '+str(candidate['original_raw_buffer_bytes'])+' -> '+str(candidate['candidate_raw_buffer_bytes']),file=sys.stderr,flush=True)
 del control,data,raw,frame;gc.collect()
before();inactive();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-retained-native-memory-inputs/1',status='PASSED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
 source_family_report_sha256=EXPECTED,source_plan_sha256=PLAN_SHA,source_modules_sha256=SOURCE_BINDINGS,input_bindings=INPUT_BINDINGS,zstd_image_sha256=ZSTD_SHA,captures=results,
 original_requested_native_cap_bytes=plan['budget']['memory_bytes'],wall_cap_seconds=180,cpu_cap_seconds=[150,160],address_space_cap_bytes=2*1024**3,
 affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),original_data_changed=False,new_research_measurements=0,production_profile_changed=False,execution_authority=False),sort_keys=True,indent=2))
