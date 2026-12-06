import ctypes,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time
START=time.monotonic_ns();DEADLINE=START+600*10**9
resource.setrlimit(resource.RLIMIT_CPU,(540,550));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
os.sched_setaffinity(0,{2});assert os.sched_getaffinity(0)=={2}
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('600-second software probe cap')));signal.alarm(600)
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
lib=ctypes.CDLL('libzstd.so.1')
for name,result,args in (
 ('ZSTD_versionString',ctypes.c_char_p,[]),('ZSTD_isError',ctypes.c_uint,[ctypes.c_size_t]),
 ('ZSTD_getErrorName',ctypes.c_char_p,[ctypes.c_size_t]),('ZSTD_compressBound',ctypes.c_size_t,[ctypes.c_size_t]),
 ('ZSTD_decompress',ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t]),
 ('ZSTD_createCCtx',ctypes.c_void_p,[]),('ZSTD_freeCCtx',ctypes.c_size_t,[ctypes.c_void_p]),
 ('ZSTD_CCtx_setParameter',ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_int,ctypes.c_int]),
 ('ZSTD_compress2',ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t])):
 f=getattr(lib,name);f.restype=result;f.argtypes=args
assert lib.ZSTD_versionString()==b'1.5.7'
def checked(value):
 assert not lib.ZSTD_isError(value),lib.ZSTD_getErrorName(value).decode()
 return value
completed=[]
def walk(key):
 epoch,header=selected[key];path=PROGRAM/'archives'/epoch['archive_name'];physical=hashlib.sha256();canonical=hashlib.sha256()
 context=lib.ZSTD_createCCtx();assert context
 original_bytes=candidate_bytes=frames=position=transform_ns=compress_ns=0
 try:
  for param,value in ((100,3),(400,0),(101,header['window_log']),(201,1),(200,1),(202,0)):
   checked(lib.ZSTD_CCtx_setParameter(context,param,value))
  with protected(path) as f:
   assert stamp(os.fstat(f.fileno()))==epoch['stamp']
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
    assert 0<decoded<=4*1024**2 and 0<encoded<=lib.ZSTD_compressBound(decoded)
    frame=read(encoded);assert hashlib.sha256(frame).digest()==digest
    data=ctypes.create_string_buffer(decoded);assert checked(lib.ZSTD_decompress(data,decoded,frame,encoded))==decoded
    raw=_engine.columns(data.raw,row_bytes=header['row_bytes'],inverse=True,deadline_ns=DEADLINE)
    canonical.update(raw);position+=len(raw)
    started=time.monotonic_ns();predicted,origin=_engine.forward(raw,row_bytes=header['row_bytes'],worker=key[1],deadline_ns=DEADLINE)
    columns=_engine.columns(predicted,row_bytes=header['row_bytes'],inverse=False,deadline_ns=DEADLINE)
    transform_ns+=time.monotonic_ns()-started
    payload=ctypes.create_string_buffer(columns);capacity=lib.ZSTD_compressBound(decoded);output=ctypes.create_string_buffer(capacity)
    started=time.monotonic_ns();size=checked(lib.ZSTD_compress2(context,output,capacity,payload,decoded));compress_ns+=time.monotonic_ns()-started
    reconstructed=ctypes.create_string_buffer(decoded)
    assert checked(lib.ZSTD_decompress(reconstructed,decoded,output,size))==decoded
    transformed=_engine.columns(reconstructed.raw,row_bytes=header['row_bytes'],inverse=True,deadline_ns=DEADLINE)
    restored=_engine.inverse(transformed,row_bytes=header['row_bytes'],worker=key[1],origin=origin,deadline_ns=DEADLINE)
    assert restored==raw
    original_bytes+=encoded;candidate_bytes+=size+8;frames+=1
    yield raw
   assert read(8)==b'CPFAEND1';count,length=struct.unpack('<2Q',read(16));digest=read(32)
   assert count==frames==header['block_count'] and length==position==header['canonical_size_bytes']
   assert digest.hex()==canonical.hexdigest()==header['canonical_sha256']
   assert not f.read(1) and physical.hexdigest()==epoch['expected_physical']['sha256']
   assert stamp(os.fstat(f.fileno()))==stamp(path.stat(follow_symlinks=False))==epoch['stamp']
   completed.append(dict(phase=key[0],worker=key[1],archive_name=epoch['archive_name'],
    source_physical_sha256=physical.hexdigest(),canonical_sha256=canonical.hexdigest(),canonical_bytes=position,
    rows=header['row_count'],frames=frames,original_compressed_payload_bytes=original_bytes,
    candidate_compressed_payload_plus_origin_bytes=candidate_bytes,forward_transform_ns=transform_ns,
    compression_call_ns=compress_ns,all_block_roundtrips=True,full_source_hashes_verified=True))
 finally:checked(lib.ZSTD_freeCCtx(context))
joined=[]
for phase in ('warmup','measurement'):
 p=selected[(phase,'producer')][1];c=selected[(phase,'consumer')][1]
 expected=next(x['artifact'] for x in publication['joined'] if x['phase']==phase)
 digest=hashlib.sha256();size=0
 for block in _join.reconstruct(walk((phase,'producer')),walk((phase,'consumer')),run_id=phase_ids[phase],
    offered_count=p['row_count'],accepted_count=c['row_count'],deadline_ns=DEADLINE):
  digest.update(block);size+=len(block)
 assert size==expected['size_bytes'] and digest.hexdigest()==expected['sha256']
 joined.append(dict(phase=phase,rows=c['row_count'],canonical_bytes=size,canonical_sha256=digest.hexdigest(),matches_original_joined_publication=True))
assert len(completed)==4;before();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-full-capture-storage-probe/1',status='COMPLETE_BYTE_RECONSTRUCTION_PROOF',
 observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,
 source_family_report_sha256=EXPECTED,source_publication_sha256=source['publication_sha256'],
 source_capture_validation_sha256=source['capture_report_sha256'],execution_ordinal=0,
 native_image_sha256=NATIVE_IMAGE_SHA,native_wrapper_sha256=NATIVE_WRAPPER_SHA,join_reconstruction_source_sha256=JOIN_SOURCE_SHA,
 wall_cap_seconds=600,cpu_cap_seconds=[540,550],address_space_cap_bytes=512*1024**2,
 affinity_cpu_requested=2,affinity_cpus_verified=sorted(os.sched_getaffinity(0)),
 sources=completed,joined=joined,compressed_level=3,raw_files_written=0,joined_files_written=0,
 old_data_deleted=False,new_research_measurements=0,archive_format_qualified=False,retention_release_authorized=False,
 run_validity_reassessed=False,phase18_authority=False),sort_keys=True,indent=2))
