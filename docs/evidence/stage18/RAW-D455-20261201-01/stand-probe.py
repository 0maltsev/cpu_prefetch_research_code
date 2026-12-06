"""Bounded offline timing of retained bytes; never a measurement entry."""
import argparse,array,ctypes,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
START=time.monotonic_ns();DEADLINE=START+720*10**9
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();ROOT=a.root.resolve(strict=True)
D446=Path('/home/omaltsev/stage18-d446-software-py85mjby');SOURCE=ROOT/'source';STAGING=D446/'staging'
FAMILY=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
VALIDATION_SHA=''
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def before():need(time.monotonic_ns()<DEADLINE,'original 720s software deadline expired')
def stamp(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,stat.S_IMODE(s.st_mode),s.st_uid,s.st_gid]
def read(path,maximum):
 before();need(path.resolve(strict=True)==path,'canonical existing input required')
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  old=os.fstat(fd);need(stat.S_ISREG(old.st_mode) and old.st_nlink==1 and old.st_size<=maximum and not old.st_mode&0o022,'bounded protected input required')
  raw=bytearray()
  while len(raw)<old.st_size:
   before();b=os.read(fd,min(1024**2,old.st_size-len(raw)));need(b,'short input');raw.extend(b)
  need(not os.read(fd,1) and stamp(old)==stamp(os.fstat(fd))==stamp(path.stat(follow_symlinks=False)),'input epoch drift')
  return bytes(raw),stamp(old)
 finally:os.close(fd)
def save(name,value):
 raw=json.dumps(value,indent=2,sort_keys=True,allow_nan=False).encode()+b'\n'
 with (ROOT/name).open('xb') as f:need(f.write(raw)==len(raw),'short report');f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:os.fsync(fd)
 finally:os.close(fd)
parent=os.getppid();libc=ctypes.CDLL(None,use_errno=True)
need(parent>1 and libc.prctl(1,signal.SIGKILL,0,0,0)==0 and os.getppid()==parent,'parent death guard failed')
resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,)*2);resource.setrlimit(resource.RLIMIT_CPU,(600,)*2)
resource.setrlimit(resource.RLIMIT_FSIZE,(2*1024**3,)*2);resource.setrlimit(resource.RLIMIT_NOFILE,(256,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.sched_setaffinity(0,{2});need(os.sched_getaffinity(0)=={2},'software affinity differs')
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('720s software cap')));signal.alarm(720)
space=os.statvfs(ROOT);need(space.f_bavail*space.f_frsize>3*1024**3+16*1024**3,'software scratch/reserve unavailable')
manifest=json.loads((ROOT/'code-manifest.json').read_bytes());files={v['path']:v for v in manifest['source_files']}
for name in files:
 b,_=read(SOURCE/name,4*1024**2);need(sha(b)==files[name]['sha256'],'fixed processing source differs')
sys.path.insert(0,str(SOURCE/'tools'))
import stage17_s180_capture_validation_v1 as capture
import stage18_pilot_tail_v1 as tail
import stage18_reconcile_native_v1 as raw_native
import base64
image_raw,_=read(ROOT/manifest['raw_reconciler']['path'],1024**2)
need(len(image_raw)==manifest['raw_reconciler']['size_bytes'] and sha(image_raw)==manifest['raw_reconciler']['sha256'],'fixed raw reconciler image differs')
raw_backend=raw_native.NativeReconciler(base64.b85encode(image_raw),len(image_raw),sha(image_raw),maximum_array_bytes=512*1024**2)
import decimal,generate_schedule as generator
# Preflight the complete method/schema ancestry before any expensive raw work.
tail.analyze(array.array('Q',[1,2,3]),maximum_samples=3,deadline_ns=DEADLINE)
source_kernel_start=time.monotonic_ns();key=generator._derive_key(bytes(range(32)),'SOFTWARE-D454-NOT-A-RESEARCH-NAMESPACE')
with decimal.localcontext(generator._decimal_context(decimal)) as active:
 total=decimal.Decimal(0)
 for ordinal in range(10000):
  before();total=generator._advance_cumulative(active,decimal,total,generator._philox_draw(key,ordinal),1670571,4000000000000)
source_kernel_ns=time.monotonic_ns()-source_kernel_start
validation_raw,_=read(FAMILY/'analysis/captures/capture-1/capture-validation.json',16*1024**2)
validation=json.loads(validation_raw)
family_raw,_=read(FAMILY/'analysis/family-validation.json',16*1024**2)
need(sha(family_raw)=='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14','retained final family binding differs')
family=json.loads(family_raw);binding=next(r for r in family['family_data_consistency']['source_bindings'] if r['execution_ordinal']==1)
need(sha(validation_raw)==binding['capture_report_sha256'],'retained capture lineage differs')
plan_raw,_=read(FAMILY/'source-author/plan.json',32*1024**2);plan=json.loads(plan_raw)
need(capture.sha(plan)==validation['plan_sha256'],'retained plan differs')
entry=plan['captures'][1];declared=next(row for row in plan['blueprint']['captures'] if row['execution_ordinal']==1)
need(declared['execution_ordinal']==entry['execution_ordinal']==1,'exact execution identity differs')
originals={}
for r in validation['original_artifacts']:
 path=STAGING/r['file_name'];old=stamp(path.stat(follow_symlinks=False));need(old[2]==r['size_bytes'],'staged extent differs')
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024**2),b''):before();h.update(b)
 need(h.hexdigest()==r['sha256'] and old==stamp(path.stat(follow_symlinks=False)),'staged original hash/epoch differs')
 originals[r['file_name']]=old
setup=time.monotonic_ns();arena,_,_=capture.ReplayCache().get(declared,plan['blueprint']['master_seed_hex'],DEADLINE);replay_ns=time.monotonic_ns()-setup
phases=[];measurement=None
for i,name in enumerate(('warmup','measurement')):
 before();old=validation['phases'][i];window=validation['control_evidence']['phase_windows'][i];phase=entry['phases'][i]
 source_ref=validation['source_publications'][i]['publication'];raw,_=read(STAGING/source_ref['file_name'],32*1024**2)
 need(sha(raw)==source_ref['sha256'],'schedule hash differs');schedule=array.array('Q');schedule.frombytes(raw)
 if sys.byteorder!='little':schedule.byteswap()
 del raw
 contract=dict(schema_version=capture.join.CONTRACT,run_id=old['run_id'],phase=name.upper(),
  clock_origin_absolute_nanoseconds=window['clock_origin_absolute_nanoseconds'],phase_origin_relative_picoseconds=window['measurement_origin']['relative_picoseconds'],
  duration_ticks=window['duration_ticks'],drain_deadline_ticks=window['measurement_origin']['relative_picoseconds']+window['duration_ticks']+phase['drain_duration_ticks'],
  source_origin_ticks=phase['source_origin_ticks'],source_horizon_ticks=phase['source_horizon_ticks'],maximum_offered=max(1,phase['producer_attempt_limit']),
  initial_checksum=entry['resources']['initial_consumer_state'],expected_checksum=old['payload_checksum'],streams=old['primary_streams'])
 start=time.monotonic_ns();print('offline '+name+' primary reconciliation',file=sys.stderr,flush=True)
 with (ROOT/(name+'-joined.bin')).open('x+b') as candidate:
  audit,latencies=raw_backend.derive(STAGING,contract,arena.order,arena.payload,schedule,candidate,DEADLINE)
 need(audit==old,'independent original audit differs')
 phases.append(dict(phase=name,elapsed_ns=time.monotonic_ns()-start,offered=audit['offered_count'],accepted=audit['accepted_count'],full=audit['full_count'],joined_size_bytes=audit['joined_size_bytes'],joined_sha256=audit['joined_sha256']))
 save(name+'-phase-timing.json',dict(timing=phases[-1],original_audit_reproduced=True,original_audit_sha256=capture.sha(audit),scientific_measurements=0,execution_authority=False))
 if i==1:measurement=latencies
 before()
start=time.monotonic_ns();print('offline fixed D402 numerical processing',file=sys.stderr,flush=True)
numeric=tail.analyze(measurement,maximum_samples=len(measurement),deadline_ns=DEADLINE);numeric_ns=time.monotonic_ns()-start
need(numeric['raw_accepted_count']==len(measurement),'numerical population differs')
for name,epoch in originals.items():need(stamp((STAGING/name).stat(follow_symlinks=False))==epoch,'original epoch changed')
u=resource.getrusage(resource.RUSAGE_SELF)
report=dict(status='PASSED_NATIVE_RETAINED_PROCESSING_TIMING_ONLY',source_family_sha256=sha(family_raw),source_capture_report_sha256=sha(validation_raw),source_revision=manifest['source_revision'],
 raw_reconciler_profile=raw_backend.PROFILE,raw_reconciler_image_sha256=raw_backend.image_sha256,phases=phases,accepted_source_kernel_draws=10000,accepted_source_kernel_ns=source_kernel_ns,decimal_library_version=decimal.__libmpdec_version__,python_version=sys.version,replay_ns=replay_ns,d402_numerical_ns=numeric_ns,d402_numerical_sha256=tail._sha(numeric),measurement_latencies=len(measurement),
 elapsed_ns=time.monotonic_ns()-START,peak_rss_kib=u.ru_maxrss,cpu_seconds=u.ru_utime+u.ru_stime,boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),requested_cpu=2,observed_cpus=sorted(os.sched_getaffinity(0)),
 exact_previous_audits_reproduced=True,original_epochs_unchanged=True,source_generation_performed=False,hardware_access_performed=False,scientific_measurements=0,operational_window_started=False,
 full_d444_lifecycle_timed=False,whole_campaign_eta_qualified=False,execution_authority=False,phase18_authority=False)
save('timing-report.json',report)
print(json.dumps(dict(status=report['status'],elapsed_ns=report['elapsed_ns'],peak_rss_kib=report['peak_rss_kib']),sort_keys=True),flush=True)
