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
archive=sys.modules['stage18_cold_archive_v1'];budget=sys.modules['stage18_control_budget_v1'];decoder=sys.modules['stage17_raw_stream_decoder_v1']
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
 control=json.loads(data);del data,raw,frame
 assert control['schema_version']=='cpu-prefetch-stage17-s180-capture-control/1' and control['execution_ordinal']==ordinal
 regions=control['regions'];layout=control['layout'];assert len(regions)==len(layout['region_bytes'])==9
 page=capture['requested_geometry']['base_page_bytes']
 verified_page=control['native_result_before_publication_returns']['core_mapping']['base_page_bytes']
 assert verified_page==dict(return_value=page,error_number=0)
 assert [r['bytes'] for r in regions]==layout['region_bytes']
 samples=control['residency'];assert len(samples)==54
 during=[None]*9;exact=0;pairs=0;packed=0;largest=None
 for j,row in enumerate(samples):
  before();phase,rest=divmod(j,27);moment,ri=divmod(rest,9);region=regions[ri]
  assert all(row['request'][k]==v for k,v in dict(phase=phase,moment=moment,region_index=ri).items())
  assert row['query']==dict(syscall_return=0,error_number=0)
  a=row['page_addresses'];s=row['page_status'];n=len(a);assert n==len(s)>0
  first,rem=divmod(a[0]-region['address'],page);assert rem==0 and 0<=first and first+n<=region['bytes']//page
  if moment!=1:assert first==0 and n==region['bytes']//page
  elif phase==0:during[ri]=(first,n)
  else:assert during[ri]==(first,n)
  for k,(address,node) in enumerate(zip(a,s,strict=True)):
   if k%8192==0:before()
   assert address==region['address']+(first+k)*page and node==region['expected_node']
  calculated=budget.progression_bytes(a[0],page,n)+budget.uniform_bytes(region['expected_node'],n)
  exact+=calculated;pairs+=n;packed+=2*((n+8191)//8192)*8192*8
  if largest is None or n>largest[0]:largest=(n,a,s,calculated)
 independent=len(json.dumps(largest[1],separators=(',',':')))+len(json.dumps(largest[2],separators=(',',':')))
 assert independent==largest[3]
 bounds=budget.residency_bounds(layout['region_bytes'],page,[r[1] for r in during])
 assert bounds['queried_page_pairs']==pairs and bounds['packed_heap_bytes_required']==packed
 assert bounds['array_json_lower_bound_bytes']<=exact<=bounds['array_json_upper_bound_bytes'] and exact<position
 assert position<=256*1024**2 and packed<=256*1024**2
 rate=Fraction(capture['nominal_rate']['numerator'],capture['nominal_rate']['denominator']);old_phases=[];future_phases=[]
 horizon=CONDITIONAL_HORIZONS[cid]
 for pi,p in enumerate(layout['workers']['phases']):
  run_id=capture['warmup_run_id' if pi==0 else 'run_id'];_,pw,cw,_=decoder.row_layout(run_id)
  oldcap=-(-(2*rate*(5 if pi==0 else 1)).numerator//(2*rate*(5 if pi==0 else 1)).denominator)
  assert p['producer_raw_bytes']==oldcap*pw and p['consumer_raw_bytes']==oldcap*cw
  old_phases.append(dict(producer_rows=oldcap,consumer_rows=oldcap,producer_row_bytes=pw,consumer_row_bytes=cw))
  mean=2*rate*(Fraction(5) if pi==0 else Fraction(horizon,10**9));cap=-(-mean.numerator//mean.denominator)
  future_phases.append(dict(producer_rows=cap,consumer_rows=cap,producer_row_bytes=pw,consumer_row_bytes=cw))
 oldfloor=budget.raw_buffer_floor(old_phases,page,control_limit_bytes=256*1024**2,packed_limit_bytes=256*1024**2)
 assert oldfloor['array_json_lower_bound_bytes']<=exact and oldfloor['packed_heap_lower_bound_bytes']<=packed
 future=budget.raw_buffer_floor(future_phases,page,control_limit_bytes=256*1024**2,packed_limit_bytes=256*1024**2)
 results.append(dict(context_id=cid,execution_ordinal=ordinal,archive_name=name,canonical_control_bytes=position,canonical_sha256=canonical.hexdigest(),
  original_physical=epoch['expected_physical'],full_original_hashes_and_epochs_verified=True,
  historical_page_bytes_requested=page,historical_page_observation=verified_page,region_bytes=layout['region_bytes'],during_page_counts=[r[1] for r in during],
  queried_page_pairs=pairs,exact_page_array_json_bytes=exact,nonarray_residual_bytes=position-exact,packed_heap_bytes_required=packed,
  largest_array_pair_serialization_matches=True,residency_bounds=bounds,old_capacity_raw_floor=oldfloor,
  conditional_unselected_horizon_ns=horizon,conditional_d326_phases=future_phases,conditional_raw_floor=future,
  whole_control_upper_bound_bytes=None,whole_capture_memory_upper_bound_bytes=None,execution_authority=False))
 print('Verified '+cid+' / capture '+str(ordinal)+' / '+str(position)+' control bytes',file=sys.stderr,flush=True)
 del control,samples,regions,layout,a,s,row,largest;gc.collect()
before();inactive();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-retained-control-bounds/1',status='PASSED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 elapsed_ns=time.monotonic_ns()-START,source_family_report_sha256=EXPECTED,source_plan_sha256=PLAN_SHA,source_modules_sha256=SOURCE_BINDINGS,input_bindings=INPUT_BINDINGS,
 zstd_image_sha256=ZSTD_SHA,controls=results,total_canonical_control_bytes=total_decoded,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
 wall_cap_seconds=180,cpu_cap_seconds=[150,160],address_space_cap_bytes=2*1024**3,affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
 legacy_control_limit_bytes=256*1024**2,legacy_packed_limit_bytes=256*1024**2,current_os_page_bytes_observed=os.sysconf('SC_PAGE_SIZE'),
 new_research_measurements=0,old_files_changed=False,raw_payload_transferred_to_pc=False,execution_authority=False),sort_keys=True,indent=2))
