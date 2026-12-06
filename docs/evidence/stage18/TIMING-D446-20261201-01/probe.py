"""One fixed retained D386 capture1 byte replay; never an experiment entry."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,sys,time
from pathlib import Path

START=time.monotonic_ns();DEADLINE=START+720*10**9
parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True)
args=parser.parse_args();ROOT=args.root.resolve(strict=True)

FAMILY_ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
ARCHIVES=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1/archives')
FAMILY_SHA='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14'
ZSTD=Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7')
ZSTD_SHA='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
RESERVE=16*1024**3

def need(ok,message):
 if not ok:raise ValueError(message)
def before():need(time.monotonic_ns()<DEADLINE,'fixed software deadline exceeded')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stamp(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def regular(path):
 before();need(path.is_absolute() and path.resolve(strict=True)==path and not any(p.is_symlink() for p in (path,*path.parents)),'unsafe original pathname')
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  s=os.fstat(fd);need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode&0o022,'unsafe original file')
  return os.fdopen(fd,'rb')
 except BaseException:os.close(fd);raise
def metadata(path,expected):
 with regular(path) as f:
  s=os.fstat(f.fileno());need(s.st_size<=16*1024**2,'metadata size bound');raw=f.read(16*1024**2+1)
  need(stamp(s)==stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False)),'metadata epoch changed')
 need(sha(raw)==expected,'metadata digest differs');return json.loads(raw)
def publication(name,value):
 raw=json.dumps(value,indent=2,sort_keys=True,allow_nan=False).encode()+b'\n'
 fd=os.open(ROOT/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC,0o600)
 try:
  view=memoryview(raw)
  while view:
   n=os.write(fd,view);need(n>0,'short report write');view=view[n:]
  os.fchmod(fd,0o400);os.fsync(fd)
 finally:os.close(fd)
 directory=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:os.fsync(directory)
 finally:os.close(directory)
def elapsed(start):return time.monotonic_ns()-start

manifest=json.loads((ROOT/'package-manifest.json').read_bytes())
for row in manifest['files']:
 path=ROOT/row['path'];need(path.resolve().is_relative_to(ROOT),'package path escapes')
 with regular(path) as f:raw=f.read(256*1024**2+1)
 need(len(raw)==row['size_bytes'] and sha(raw)==row['sha256'],'package bytes differ')
source_bytes=0
for row in manifest['source_files']:
 path=ROOT/'source'/row['path'];need(path.resolve().is_relative_to(ROOT/'source'),'source path escapes')
 with regular(path) as f:raw=f.read(128*1024**2+1)
 source_bytes+=len(raw);need(source_bytes<=256*1024**2,'source verification byte bound')
 need(len(raw)==row['size_bytes'] and sha(raw)==row['sha256'],'extracted source bytes differ')
sys.path.insert(0,str(ROOT/'source/tools'))
import stage18_pilot_store_v1 as pilot
import stage18_cold_archive_v4 as wire
from stage17_archive_inverse_native_v1 import NativeInverse
from stage18_archive_predictor_native_v1 import NativePredictor
from stage18_zigzag_byteplanes_v1 import NativeZigzagByteplanes
from stage18_reference_decoder_v1 import ReferenceDecoder
from stage18_join_native_v1 import NativeJoiner
from stage18_reference_join_v1 import ReferenceJoiner
resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(600,600))
resource.setrlimit(resource.RLIMIT_FSIZE,(2*1024**3,2*1024**3))
resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
os.sched_setaffinity(0,{2});need(os.sched_getaffinity(0)=={2},'software affinity differs')
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('720s software cap')));signal.alarm(720)
free=os.statvfs(ROOT);free_before=free.f_bavail*free.f_frsize
need(free_before>=6*1024**3+RESERVE,'software staging/store quota and reserve unavailable')

def image(name,owner):
 raw=(ROOT/'images'/name).read_bytes();return owner(base64.b85encode(raw),len(raw),sha(raw))
native=NativePredictor(image('predictor.so',NativeInverse))
zigzag=NativeZigzagByteplanes(image('zigzag.so',NativeInverse))
reference=image('reference.so',ReferenceDecoder);joined=image('join.so',NativeJoiner)
reference_joined=image('reference-join.so',ReferenceJoiner)
with regular(ZSTD) as f:zraw=f.read(8*1024**2+1)
need(sha(zraw)==ZSTD_SHA,'stand zstd binding differs');zstd=pilot.archive.PinnedZstd(zraw,ZSTD_SHA)
closure=manifest['source_closure_sha256']
codec=wire.Codec(native,zstd,closure,zigzag=zigzag,zigzag_implementation_sha256=closure,
 independent=reference,independent_implementation_sha256=closure,joiner=joined,joined_implementation_sha256=closure)
family=metadata(FAMILY_ROOT/'analysis/family-validation.json',FAMILY_SHA)
source=next(r for r in family['family_data_consistency']['source_bindings'] if r['execution_ordinal']==1)
capture_root=FAMILY_ROOT/'analysis/captures/capture-1'
published=metadata(capture_root/'complete.json',source['publication_sha256'])
validation=metadata(capture_root/'capture-validation.json',source['capture_report_sha256'])
need(published['capture_validation']['sha256']==source['capture_report_sha256'],'historical validation lineage differs')
need(len(validation['original_artifacts'])==8,'eight originals required')
expected={family['plan_sha256']+':'+r['file_name']:r for r in validation['original_artifacts']}
selected={};header_bytes=0
for epoch in family['original_archive_epochs']:
 path=ARCHIVES/epoch['archive_name']
 with regular(path) as f:
  need(stamp(os.fstat(f.fileno()))==epoch['stamp'],'historical archive epoch differs')
  need(f.read(8)==b'CPFA2331','historical archive magic differs')
  length,=struct.unpack('<Q',f.read(8));need(0<length<=65536,'legacy header bound')
  raw=f.read(length);need(len(raw)==length,'short legacy header');header_bytes+=length
  need(header_bytes<=64*1024**2,'legacy census byte bound');h=json.loads(raw)
 if h['artifact_id'] not in expected:continue
 original=expected.pop(h['artifact_id'])
 need((h['canonical_size_bytes'],h['canonical_sha256'])==(original['size_bytes'],original['sha256']),'historical canonical binding differs')
 selected[original['file_name']]=(epoch,h)
 if not expected:break
need(not expected and len(selected)==8,'incomplete original inventory')
need(sum(h['canonical_size_bytes'] for _,h in selected.values())<=2*1024**3,'staging original budget exceeded')

def walk(epoch,h):
 physical=hashlib.sha256();canonical=hashlib.sha256();position=0;path=ARCHIVES/epoch['archive_name']
 with regular(path) as f:
  s=os.fstat(f.fileno());need(stamp(s)==epoch['stamp'] and [stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]==[epoch['mode'],epoch['uid'],epoch['gid']],'historical original changed')
  def read(n):
   before();need(0<=n<=8*1024**2,'legacy read bound');raw=f.read(n);need(len(raw)==n,'truncated legacy input');physical.update(raw);return raw
  need(read(8)==b'CPFA2331','legacy magic');length,=struct.unpack('<Q',read(8));need(json.loads(read(length))==h,'legacy header changed')
  primary=h['codec_id']=='RAW-U64LE-COLUMN-MODDELTA8192-ZSTD157-L3-v1'
  need(primary or h['codec_id']=='BYTES-4MIB-ZSTD157-L3-v1','unexpected legacy codec')
  if primary:need(h['row_count']*h['row_bytes']==h['canonical_size_bytes'] and h['block_size_bytes']==8192*h['row_bytes'],'legacy raw geometry')
  else:need(h['block_size_bytes']==4*1024**2,'legacy opaque geometry')
  for index in range(h['block_count']):
   number,offset,decoded,encoded=struct.unpack('<4Q',read(32));digest=read(32)
   need(number==index and offset==position and decoded==min(h['block_size_bytes'],h['canonical_size_bytes']-position),'legacy frame order')
   need(0<decoded<=4*1024**2 and 0<encoded<=zstd.lib.ZSTD_compressBound(decoded),'legacy frame extent')
   frame=read(encoded);need(hashlib.sha256(frame).digest()==digest,'legacy frame hash')
   data=zstd.decompress(frame,decoded,DEADLINE)
   if primary:data=native.columns(data,row_bytes=h['row_bytes'],inverse=True,deadline_ns=DEADLINE)
   canonical.update(data);position+=len(data);yield data
  need(read(8)==b'CPFAEND1','legacy footer')
  count,size=struct.unpack('<2Q',read(16));digest=read(32)
  need(count==h['block_count'] and size==position==h['canonical_size_bytes'] and digest.hex()==canonical.hexdigest()==h['canonical_sha256'],'legacy complete canonical binding')
  need(f.tell()==epoch['expected_physical']['size_bytes'] and not f.read(1) and physical.hexdigest()==epoch['expected_physical']['sha256'],'legacy complete physical binding')
  need(stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp'],'historical epoch changed during complete read')

stage=ROOT/'staging';stage.mkdir(mode=0o700);originals=[];staging_start=time.monotonic_ns()
for name,(epoch,h) in selected.items():
 before();print('staging '+name,file=sys.stderr,flush=True)
 path=stage/name
 with path.open('xb') as f:
  for block in walk(epoch,h):need(f.write(block)==len(block),'short staging write')
  f.flush();os.fsync(f.fileno())
 os.chmod(path,0o400)
 fields={} if h['worker'] is None else dict(worker=h['worker'],phase=h['phase'],run_id=h['run_id'])
 ident=pilot.archive.identity(artifact_id=h['artifact_id'],size_bytes=h['canonical_size_bytes'],sha256=h['canonical_sha256'],canonical_format=h['canonical_format'],**fields)
 originals.append(dict(path=str(path),identity=ident))
staging_ns=elapsed(staging_start)
phase_ids={r['phase'].lower():r['run_id'] for r in validation['phases']};joins=[]
for entry in published['joined']:
 phase=entry['phase'];p=next(r['identity'] for r in originals if r['identity']['worker']=='producer' and r['identity']['phase']==phase)
 c=next(r['identity'] for r in originals if r['identity']['worker']=='consumer' and r['identity']['phase']==phase)
 joins.append(dict(artifact_id='D446/historical-e1/joined/'+phase,run_id=phase_ids[phase],phase=phase,
  size_bytes=entry['artifact']['size_bytes'],sha256=entry['artifact']['sha256'],producer_artifact_id=p['artifact_id'],consumer_artifact_id=c['artifact_id']))
scope=dict(session_id='SOFTWARE_D446_HISTORICAL_E1',declaration_sha256=FAMILY_SHA,exact_request_sha256=source['capture_report_sha256'],program_scope_sha256=sha((ROOT/'package-manifest.json').read_bytes()),source_bank_report_sha256=family['plan_sha256'],window_start_monotonic_ns=START,window_end_monotonic_ns=START+604800000000000)
limits=pilot.Limits(4*1024**3,RESERVE,2*1024**3,2*1024**3,256,1024**2,100000,DEADLINE)
scope_sha=pilot.Store.initialize(ROOT/'store',store_id='SOFTWARE_D446_HISTORICAL_E1',binding_scope=scope,codec=codec,reference_joiner=reference_joined,limits=limits)
binding=dict(scope,execution_ordinal=0,run_id=phase_ids['measurement'],warmup_run_id=phase_ids['warmup'],prospective_capture_sha256=FAMILY_SHA,checkpoint_sha256=source['publication_sha256'])
timings={};readers={};spans={};read=codec.read
def counted(*a,**kw):
 backend=kw['backend'];readers[backend]=readers.get(backend,0)+1
 begin=time.monotonic_ns()
 spans.setdefault(backend,[begin,begin])
 try:yield from read(*a,**kw)
 finally:
  end=time.monotonic_ns();timings[backend]=timings.get(backend,0)+end-begin;spans[backend][1]=max(spans[backend][1],end)
codec.read=counted
with pilot.Store(ROOT/'store',scope_sha256=scope_sha,codec=codec,reference_joiner=reference_joined,limits=limits) as store:
 t=time.monotonic_ns();transaction=store.publish(binding=binding,originals=originals,joined=joins);publication_ns=elapsed(t)
 print('two complete fused sweeps',file=sys.stderr,flush=True)
 t=time.monotonic_ns();verified=store.verify(transaction);verification_ns=elapsed(t);facts=verified.snapshot();accounting=store.accounting()
 need(readers=={'native':8,'reference':8},'exactly one decode per original per sweep required')
 need(len(facts['verification']['readbacks'])==2,'two complete readbacks required')
for epoch,h in selected.values():need(stamp((ARCHIVES/epoch['archive_name']).stat(follow_symlinks=False))==epoch['stamp'],'historical original changed after proof')
before();usage=resource.getrusage(resource.RUSAGE_SELF)
report=dict(schema_version='cpu-prefetch-stage18-d446-retained-byte-timing/1',status='VERIFIED_BYTES_ONLY',
 source_revision=manifest['source_revision'],package_manifest_sha256=sha((ROOT/'package-manifest.json').read_bytes()),
 source_family_report_sha256=FAMILY_SHA,historical_capture_ordinal=1,software_store_execution_ordinal=0,
 source_plan_sha256=family['plan_sha256'],source_publication_sha256=source['publication_sha256'],
 original_archives_fully_reconstructed=8,original_canonical_bytes=sum(r['identity']['size_bytes'] for r in originals),
 joined_canonical_bytes_per_sweep=sum(r['size_bytes'] for r in joins),exact_original_decodes_by_backend=readers,
 staging_ns=staging_ns,publication_ns=publication_ns,verification_ns=verification_ns,
 decoder_generator_inclusive_ns=timings,elapsed_ns=elapsed(START),peak_rss_kib=usage.ru_maxrss,cpu_seconds=usage.ru_utime+usage.ru_stime,
 backend_stream_spans_ns={k:b-a for k,(a,b) in spans.items()},
 requested_cpu=2,observed_cpus=sorted(os.sched_getaffinity(0)),boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
 store_accounting=accounting,profile=codec.profile(),independent_join_profile=dict(profile=reference_joined.PROFILE,image_sha256=reference_joined.image_sha256),
 originals=[dict(artifact_id=r['identity']['artifact_id'],size_bytes=r['identity']['size_bytes'],sha256=r['identity']['sha256']) for r in originals],
 joined=[{k:v for k,v in r.items() if k not in ('producer_artifact_id','consumer_artifact_id')} for r in joins],
 old_original_epochs_unchanged=True,legacy_le_schedules_retained_as_original_bytes=True,original_be_dependencies_timed=False,
 scientific_validation_performed=False,full_d444_lifecycle_timed=False,whole_campaign_eta_qualified=False,
 new_research_measurements=0,source_generation_performed=False,historical_data_changed=False,
 raw_copied_to_pc=False,release_authority=False,execution_authority=False,phase18_authority=False)
publication('complete.json',report)
print(json.dumps(dict(status='VERIFIED_BYTES_ONLY',output_root=str(ROOT),elapsed_ns=report['elapsed_ns'],store_accounting=accounting),sort_keys=True))
