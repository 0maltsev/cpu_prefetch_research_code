import ctypes,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time,subprocess,tempfile
START=time.monotonic_ns();DEADLINE=START+60*10**9
resource.setrlimit(resource.RLIMIT_CPU,(45,50));resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('60-second software probe cap')));signal.alarm(60)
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
expected={};validated={}
for source in report['family_data_consistency']['source_bindings'][:2]:
 ordinal=source['execution_ordinal'];assert ordinal in (0,1)
 validation=metadata(ROOT/f'analysis/captures/capture-{ordinal}/capture-validation.json',source['capture_report_sha256'])
 assert len(validation['original_artifacts'])==8
 for original in validation['original_artifacts']:
  aid=report['plan_sha256']+':'+original['file_name'];expected[aid]=(ordinal,original)
found=[];total=0
for epoch in report['original_archive_epochs']:
 path=PROGRAM/'archives'/epoch['archive_name']
 with protected(path) as f:
  assert stamp(os.fstat(f.fileno()))==epoch['stamp']
  assert f.read(8)==b'CPFA2331';n,=struct.unpack('<Q',f.read(8));assert 0<n<=65536
  raw=f.read(n);total+=len(raw);assert total<=64*1024**2;h=json.loads(raw)
  if h['artifact_id'] not in expected:continue
  ordinal,original=expected.pop(h['artifact_id'])
  assert (h['canonical_size_bytes'],h['canonical_sha256'])==(original['size_bytes'],original['sha256'])
  found.append(dict(ordinal=ordinal,file_name=original['file_name'],role=h['artifact_role'],format=h['canonical_format'],phase=h['phase'],worker=h['worker'],codec=h['codec_id'],row_bytes=h['row_bytes'],canonical_bytes=h['canonical_size_bytes']))
 if not expected:break
assert not expected and len(found)==16
signal.alarm(0)
print(json.dumps(dict(status='PASSED',artifacts=found,headers_bytes=total,elapsed_ns=time.monotonic_ns()-START,new_research_measurements=0),sort_keys=True,indent=2))
