import collections,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time,subprocess
START=time.monotonic_ns();DEADLINE=START+180*10**9
resource.setrlimit(resource.RLIMIT_CPU,(150,160));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('180-second software probe cap')));signal.alarm(180)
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
METADATA_BYTES=0
BINDINGS=[]
def metadata(path,digest):
 global METADATA_BYTES
 with protected(path) as f:
  n=os.fstat(f.fileno()).st_size;assert 0<n<=4*1024**2;raw=f.read(n+1)
  assert len(raw)==n and hashlib.sha256(raw).hexdigest()==digest
 METADATA_BYTES+=len(raw);assert METADATA_BYTES<=64*1024**2
 BINDINGS.append(dict(path=str(path),size_bytes=len(raw),sha256=digest))
 return json.loads(raw)

for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service'):
 result=subprocess.run(['systemctl','show',unit,'--property=ActiveState,MainPID'],check=True,capture_output=True,text=True,timeout=10)
 values=dict(line.split('=',1) for line in result.stdout.splitlines())
 assert values['ActiveState']=='inactive' and values['MainPID']=='0', 'research service still active'

report=metadata(ROOT/'analysis/family-validation.json',EXPECTED)
PLAN_SHA='5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190'
assert report['plan_sha256']==PLAN_SHA
assert report['archive_originals_inversely_verified']==1440
plan=metadata(ROOT/'source-author/plan.json',PLAN_SHA)
captures={r['execution_ordinal']:r for r in plan['blueprint']['captures']}
assert set(captures)==set(range(180)) and len({r['cell_ordinal'] for r in captures.values()})==180
assert len(report['original_archive_epochs'])==1440
originals={};contexts={}
for source in report['family_data_consistency']['source_bindings']:
 ordinal=source['execution_ordinal'];capture=captures[ordinal]
 key=(capture['placement'],capture['working_set_class'],capture['load_level'])
 working={'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC','BEYOND_LLC':'BEYOND_LLC'}[key[1]]
 context_id=f'{key[0]}_{working}_{key[2]}'
 contexts.setdefault(context_id,dict(context_id=context_id,placement=key[0],working_set_class=key[1],load_level=key[2],execution_ordinals=[],roles={}))['execution_ordinals'].append(ordinal)
 publication=metadata(ROOT/f'analysis/captures/capture-{ordinal}/complete.json',source['publication_sha256'])
 validation=metadata(ROOT/f'analysis/captures/capture-{ordinal}/capture-validation.json',source['capture_report_sha256'])
 assert publication['capture_validation']['sha256']==source['capture_report_sha256']
 assert validation['execution_ordinal']==ordinal and validation['cell_ordinal']==capture['cell_ordinal']
 assert len(validation['original_artifacts'])==8
 names={f's180-e{ordinal}-{phase}-{worker}.bin' for phase in ('warmup','measurement') for worker in ('producer','consumer')}
 names|={f's180-e{ordinal}-node-order.bin',f's180-e{ordinal}-control.json',f's180-e{ordinal}-warmup-schedule.bin',f's180-e{ordinal}-measurement-schedule.bin'}
 assert {r['file_name'] for r in validation['original_artifacts']}==names
 for r in validation['original_artifacts']:
  aid=PLAN_SHA+':'+r['file_name'];name=hashlib.sha256(aid.encode()).hexdigest()+'.cpfa'
  assert name not in originals;originals[name]=(aid,r,capture,context_id)
assert len(contexts)==18 and all(len(r['execution_ordinals'])==10 for r in contexts.values())
rows=[];physical_total=canonical_total=header_bytes=0
for epoch in report['original_archive_epochs']:
 before();name=epoch['archive_name'];assert name in originals
 aid,original,capture,cid=originals.pop(name);path=PROGRAM/'archives'/name
 with protected(path) as stream:
  s=os.fstat(stream.fileno());assert stamp(s)==epoch['stamp']
  assert s.st_uid==epoch['uid'] and s.st_gid==epoch['gid'] and stat.S_IMODE(s.st_mode)==epoch['mode']
  assert s.st_size==epoch['expected_physical']['size_bytes']
  assert stream.read(8)==b'CPFA2331';length,=struct.unpack('<Q',stream.read(8));assert 0<length<=65536
  raw=stream.read(length);assert len(raw)==length
  header_bytes+=16+length;assert header_bytes<=16*1024**2
  h=json.loads(raw);filename=original['file_name']
  phase=next((p for p in ('warmup','measurement') if '-'+p+'-' in filename),None)
  worker=next((w for w in ('producer','consumer') if filename.endswith('-'+w+'.bin')),None)
  role=('S180_CAPTURE_CONTROL' if filename.endswith('-control.json') else 'S180_NODE_ORDER' if filename.endswith('-node-order.bin') else 'S180_PREPARED_SCHEDULE' if filename.endswith('-schedule.bin') else 'S180_PRIMARY_RAW')
  assert h['artifact_id']==aid and h['artifact_role']==role and h['phase']==phase and h['worker']==worker
  assert h['run_id']==(None if phase is None else capture['warmup_run_id' if phase=='warmup' else 'run_id'])
  assert h['canonical_size_bytes']==original['size_bytes'] and h['canonical_sha256']==original['sha256']
  assert stamp(os.fstat(stream.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
  bucket=role+':'+str(phase)
  count=contexts[cid]['roles'].setdefault(bucket,dict(archives=0,physical_bytes=0,canonical_bytes=0))
  count['archives']+=1;count['physical_bytes']+=s.st_size;count['canonical_bytes']+=h['canonical_size_bytes']
  physical_total+=s.st_size;canonical_total+=h['canonical_size_bytes']
  rows.append(dict(archive_name=name,header_sha256=hashlib.sha256(raw).hexdigest(),context_id=cid,role=role,phase=phase,
   source_physical=epoch['expected_physical'],canonical_size_bytes=h['canonical_size_bytes'],canonical_sha256=h['canonical_sha256']))
assert not originals and len(rows)==1440 and physical_total==44192728025
for row in contexts.values():
 assert sum(v['archives'] for v in row['roles'].values())==80
 assert row['roles']['S180_PRIMARY_RAW:warmup']['archives']==20
 assert row['roles']['S180_PRIMARY_RAW:measurement']['archives']==20
 assert row['roles']['S180_PREPARED_SCHEDULE:warmup']['archives']==10
 assert row['roles']['S180_PREPARED_SCHEDULE:measurement']['archives']==10
 assert row['roles']['S180_NODE_ORDER:None']['archives']==10
 assert row['roles']['S180_CAPTURE_CONTROL:None']['archives']==10
before();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-original-archive-metadata-census/1',status='PASSED',
 observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
 source_family_report_sha256=EXPECTED,source_plan_sha256=PLAN_SHA,source_metadata_bindings=BINDINGS,
 metadata_json_bytes_read=METADATA_BYTES,archive_prefix_bytes_read=header_bytes,compressed_payload_bytes_read=0,
 source_physical_hashes_freshly_reverified=False,source_previous_verified_epochs_checked_unchanged=True,
 physical_bytes=physical_total,canonical_bytes=canonical_total,archives=1440,captures=180,contexts=[contexts[k] for k in sorted(contexts)],
 source_header_manifest=rows,wall_cap_seconds=180,cpu_cap_seconds=[150,160],address_space_cap_bytes=512*1024**2,
 affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
 old_files_written=0,raw_payload_transferred_to_pc=False,new_research_measurements=0,phase18_authority=False),sort_keys=True,indent=2))
