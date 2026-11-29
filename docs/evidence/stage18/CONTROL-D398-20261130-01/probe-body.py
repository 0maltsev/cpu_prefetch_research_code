import datetime,gc,io,tempfile,hashlib,json,os,pathlib,resource,signal,stat,struct,subprocess,sys,time
from fractions import Fraction
START=time.monotonic_ns();DEADLINE=START+600*10**9
resource.setrlimit(resource.RLIMIT_CPU,(540,550));resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('600-second control study cap')));signal.alarm(600)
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
assert len(SELECTION['archives'])==1
archive=sys.modules['stage18_cold_archive_v1'];reader=sys.modules['stage18_control_reader_v1'];decoder=sys.modules['stage17_raw_stream_decoder_v1']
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
 control=json.loads(data);compared_nodes=0
 def equal_tree(actual,expected):
  global compared_nodes
  compared_nodes+=1
  if compared_nodes%8192==0:before()
  if isinstance(expected,dict):
   assert type(actual) is dict and actual.keys()==expected.keys()
   for key in expected:equal_tree(actual[key],expected[key])
  elif isinstance(expected,list):
   assert isinstance(actual,(list,reader.PageValues,reader.DrainRows)) and len(actual)==len(expected)
   for a,b in zip(actual,expected,strict=True):equal_tree(a,b)
  else:assert type(actual) is type(expected) and actual==expected
 started=time.monotonic_ns()
 with tempfile.TemporaryDirectory(prefix='stage18-d398-actual-',dir='/home/omaltsev') as scratch:
  limits=reader.Limits(input_bytes=position,scratch_bytes=512*1024**2,page_arrays=108,drain_row_bytes=1024**2,deadline_ns=DEADLINE)
  with reader.open_control(io.BytesIO(data),expected_size=position,expected_sha256=canonical.hexdigest(),limits=limits,scratch_parent=pathlib.Path(scratch)) as parsed:
   equal_tree(parsed.document,control);usage=parsed.usage
  assert not list(pathlib.Path(scratch).iterdir())
 results.append(dict(context_id=cid,execution_ordinal=ordinal,archive_name=name,canonical_bytes=position,canonical_sha256=canonical.hexdigest(),original_physical=epoch['expected_physical'],
  full_original_hashes_and_epochs_verified=True,all_metadata_and_values_equal_independent_standard_json=True,compared_nodes=compared_nodes,reader_and_comparison_ns=time.monotonic_ns()-started,usage=usage))
 print('Verified complete largest retained control / '+str(position)+' bytes / all metadata and values match',file=sys.stderr,flush=True)
 del control,data,parsed;gc.collect()

class RepeatedInput:
 def __init__(self,key,value,count):
  self.prefix=b'{"'+key.encode()+b'":[';self.pattern=value+b',';self.repeats=count-1;self.suffix=value+b']}'
  self.body_bytes=len(self.pattern)*self.repeats;self.size=len(self.prefix)+self.body_bytes+len(self.suffix);self.pos=0
 def read(self,n):
  before();parts=[];n=min(n,self.size-self.pos)
  while n:
   if self.pos<len(self.prefix):part=self.prefix[self.pos:self.pos+n]
   elif self.pos<len(self.prefix)+self.body_bytes:
    offset=self.pos-len(self.prefix);take=min(n,self.body_bytes-offset);first=offset%len(self.pattern)
    part=(self.pattern*((take+first+len(self.pattern)-1)//len(self.pattern)))[first:first+take]
   else:
    offset=self.pos-len(self.prefix)-self.body_bytes;part=self.suffix[offset:offset+n]
   assert part;parts.append(part);self.pos+=len(part);n-=len(part)
  return b''.join(parts)
synthetic=[]
cases=[('CANONICAL_EXTENT_ABOVE_256MIB','page_addresses',b'18446744073709551615',256*1024**2//21+1,(1<<64)-1),
       ('PACKED_PAYLOAD_ABOVE_256MIB','page_status',b'0',256*1024**2//8+1,0)]
for label,key,value,count,expected_value in cases:
 before();source=RepeatedInput(key,value,count);digest=hashlib.sha256();hashed=0
 for block in iter(lambda:source.read(65536),b''):digest.update(block);hashed+=len(block)
 assert hashed==source.size
 if label.startswith('CANONICAL'):assert source.size>256*1024**2
 else:assert count*8>256*1024**2
 source=RepeatedInput(key,value,count);started=time.monotonic_ns();checked=0
 with tempfile.TemporaryDirectory(prefix='stage18-d398-synthetic-',dir='/home/omaltsev') as scratch:
  limits=reader.Limits(input_bytes=source.size,scratch_bytes=count*8,page_arrays=1,drain_row_bytes=1024,deadline_ns=DEADLINE)
  with reader.open_control(source,expected_size=source.size,expected_sha256=digest.hexdigest(),limits=limits,scratch_parent=pathlib.Path(scratch)) as parsed:
   vector=parsed.document[key];assert len(vector)==count
   for number in vector:
    if checked%8192==0:before()
    assert number==expected_value;checked+=1
   assert checked==count and parsed.usage['scratch_bytes']==count*8
   usage=parsed.usage
  assert not list(pathlib.Path(scratch).iterdir())
 synthetic.append(dict(case=label,input_bytes=source.size,input_sha256=digest.hexdigest(),values_checked=checked,every_value_exact=True,usage=usage,
  elapsed_ns=time.monotonic_ns()-started,old_limit_bytes=256*1024**2,old_profile_failure_proven_by_extent_or_payload_floor=True,original_scientific_observations=False))
 print('Passed '+label+' / '+str(count)+' synthetic values / scratch cleaned',file=sys.stderr,flush=True)
 del parsed,vector;gc.collect()
before();inactive();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-control-reader-software-proof/1',status='PASSED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 elapsed_ns=time.monotonic_ns()-START,source_family_report_sha256=EXPECTED,source_plan_sha256=PLAN_SHA,source_modules_sha256=SOURCE_BINDINGS,input_bindings=INPUT_BINDINGS,zstd_image_sha256=ZSTD_SHA,
 retained_controls=results,synthetic_boundary_cases=synthetic,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
 wall_cap_seconds=600,cpu_cap_seconds=[540,550],address_space_cap_bytes=1024**3,affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
 scratch_payload_quota_max_bytes=512*1024**2,scratch_cleaned=True,scratch_payload_transferred_to_pc=False,
 original_data_changed=False,new_research_measurements=0,scientific_schema_admission=False,writer_qualified=False,execution_authority=False),sort_keys=True,indent=2))
