import datetime,hashlib,json,os,pathlib,resource,signal,stat,subprocess,sys,time
START=time.monotonic_ns();DEADLINE=START+180*10**9
resource.setrlimit(resource.RLIMIT_CPU,(150,160));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('180-second cold-layout cap')));signal.alarm(180)
from stage18_retained_layout_replay_v1 import prepare,evaluate,native
ROOT=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
PLAN_SHA='5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190'
IMAGE_SHA='e7caeb22079ad82e686953ea7cccd52e192be94bdc4b6f32b3b0b2e5dfacd7eb'
IMAGE=pathlib.Path('/opt/cpu-prefetch-s180-release-ae22104-1/cpu_prefetch_runner')
def stamp(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def inactive():
 result={}
 for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service'):
  r=subprocess.run(['systemctl','show',unit,'--property=ActiveState,MainPID,NRestarts,Result,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=10)
  row=dict(line.split('=',1) for line in r.stdout.splitlines());assert row['ActiveState']=='inactive' and row['MainPID']=='0' and row['NRestarts']=='0' and row['Result']=='success' and row['ExecMainStatus']=='0'
  result[unit]=row
 return result
initial=inactive();p=ROOT/'source-author/plan.json'
assert p.resolve(strict=True)==p and not any(x.is_symlink() for x in (p,*p.parents))
fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
with os.fdopen(fd,'rb') as f:
 before=os.fstat(f.fileno());assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not before.st_mode&0o022 and 0<before.st_size<=4*1024**2
 raw=f.read(before.st_size+1);assert len(raw)==before.st_size and hashlib.sha256(raw).hexdigest()==PLAN_SHA
 assert stamp(before)==stamp(os.fstat(f.fileno()))==stamp(p.stat(follow_symlinks=False))
replay=prepare(raw,expected_size=len(raw),expected_sha256=PLAN_SHA)
print('Prepared sealed cold replay on stand; private reference and sizing documents remain on stand.',file=sys.stderr,flush=True)
image=native.runtime.ImageBinding(IMAGE,6148496,IMAGE_SHA)
report=evaluate(replay,worker=image,deadline_ns=DEADLINE)
assert report['baseline_reproduces_all_retained_layouts'] is True and report['verified_layout_pairs']==180
assert report['native_source_revision']=='ae221043cdfa04804e41c103a9abe76513142355' and report['native_source_dirty'] is False
assert stamp(before)==stamp(p.stat(follow_symlinks=False))
assert hashlib.sha256(p.read_bytes()).hexdigest()==PLAN_SHA
final=inactive();assert time.monotonic_ns()<DEADLINE;signal.alarm(0)
report.update(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,source_modules_sha256=SOURCE_BINDINGS,
 source_plan_size_bytes=len(raw),private_reference_or_sizing_documents_transferred=False,source_payload_bytes_read=0,new_research_measurements=0,original_files_changed=False,
 wall_cap_seconds=180,cpu_cap_seconds=[150,160],address_space_cap_bytes=2*1024**3,actual_rlimit_as=list(resource.getrlimit(resource.RLIMIT_AS)),
 affinity_cpu_requested=2,affinity_cpus_observed=sorted(os.sched_getaffinity(0)),initial_units=initial,final_units=final)
print(json.dumps(report,sort_keys=True,indent=2))
