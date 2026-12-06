import base64,sys,types
PREDICTOR_SOURCE_SHA='0622f6b93e1217a857f026274007596709a2278716ea1e7f189580cde543d7eb'
_module=types.ModuleType('stage18_archive_predictor_v1')
exec(compile(base64.b64decode('IiIiRXhwZXJpbWVudGFsIGNvbGQtc3RvcmFnZSBwcmVkaWN0b3IsIG5vdCBhbiBhZG1pdHRlZCBjb2RlYyBvciBydW4gYXV0aG9yaXR5LgoKUHJlc2VydmVzIGFyYml0cmFyeSBieXRlcywgaW5jbHVkaW5nIGludmFsaWQgZXZpZGVuY2UgYW5kIEZVTEwgc2VudGluZWxzLiBObwptZWFzdXJlbWVudCwgZnJhbWUgZm9ybWF0LCBjdXJyZW50IGVuY29kZXIgb3IgZXhpc3RpbmcgYXJjaGl2ZSBpcyBjaGFuZ2VkLgoiIiIKZnJvbSBfX2Z1dHVyZV9fIGltcG9ydCBhbm5vdGF0aW9ucwoKaW1wb3J0IGFycmF5CmltcG9ydCBzeXMKCk1BU0sgPSAoMSA8PCA2NCkgLSAxCk1BWF9CWVRFUyA9IDQgKiAxMDI0KioyCk1BWF9ST1dTID0gODE5MgpQUk9GSUxFID0gJ1NUQUdFMTgtUFJJTUFSWS1DTE9DSy1SRVNJRFVBTC1QUkVESUNUT1ItdjEnCkxBWU9VVFMgPSB7J3Byb2R1Y2VyJzogKDE1LCAoMywgNSwgNywgOSwgMTEpKSwgJ2NvbnN1bWVyJzogKDEwLCAoMiwgNCwgNiwgOCkpfQoKCmNsYXNzIFByZWRpY3RvckVycm9yKFZhbHVlRXJyb3IpOgogICAgcGFzcwoKCmRlZiBfd29yZHMoZGF0YSwgcm93X2J5dGVzLCB3b3JrZXIpOgogICAgaWYgKHR5cGUoZGF0YSkgaXMgbm90IGJ5dGVzIG9yIHR5cGUocm93X2J5dGVzKSBpcyBub3QgaW50IG9yIHJvd19ieXRlcyA8PSAwCiAgICAgICAgICAgIG9yIHJvd19ieXRlcyAlIDggb3Igbm90IGRhdGEgb3IgbGVuKGRhdGEpID4gTUFYX0JZVEVTCiAgICAgICAgICAgIG9yIGxlbihkYXRhKSAlIHJvd19ieXRlcyBvciBsZW4oZGF0YSkvL3Jvd19ieXRlcyA+IE1BWF9ST1dTCiAgICAgICAgICAgIG9yIHR5cGUod29ya2VyKSBpcyBub3Qgc3RyIG9yIHdvcmtlciBub3QgaW4gTEFZT1VUUyk6CiAgICAgICAgcmFpc2UgUHJlZGljdG9yRXJyb3IoJ2JvdW5kZWQgd2hvbGUgcHJpbWFyeSByb3dzIGFuZCBleHBsaWNpdCB3b3JrZXIgcmVxdWlyZWQnKQogICAgbG9naWNhbCwgcGFpcnMgPSBMQVlPVVRTW3dvcmtlcl0KICAgIGNvbHVtbnMgPSByb3dfYnl0ZXMgLy8gOAogICAgaWYgY29sdW1ucyA8IGxvZ2ljYWw6CiAgICAgICAgcmFpc2UgUHJlZGljdG9yRXJyb3IoJ3ByaW1hcnkgcm93IHRvbyBzaG9ydCcpCiAgICB2YWx1ZXMgPSBhcnJheS5hcnJheSgnUScpCiAgICBpZiB2YWx1ZXMuaXRlbXNpemUgIT0gODoKICAgICAgICByYWlzZSBQcmVkaWN0b3JFcnJvcigndWludDY0IGFycmF5IHJlcHJlc2VudGF0aW9uIHJlcXVpcmVkJykKICAgIHZhbHVlcy5mcm9tYnl0ZXMoZGF0YSkKICAgIGlmIHN5cy5ieXRlb3JkZXIgIT0gJ2xpdHRsZSc6CiAgICAgICAgdmFsdWVzLmJ5dGVzd2FwKCkKICAgIHJldHVybiB2YWx1ZXMsIGNvbHVtbnMsIHR1cGxlKGNvbHVtbnMtbG9naWNhbCtpIGZvciBpIGluIHBhaXJzKQoKCmRlZiBfYnl0ZXModmFsdWVzKToKICAgIGlmIHN5cy5ieXRlb3JkZXIgIT0gJ2xpdHRsZSc6CiAgICAgICAgdmFsdWVzLmJ5dGVzd2FwKCkKICAgIHJldHVybiB2YWx1ZXMudG9ieXRlcygpCgoKZGVmIGZvcndhcmQoZGF0YTogYnl0ZXMsICosIHJvd19ieXRlczogaW50LCB3b3JrZXI6IHN0cikgLT4gdHVwbGVbYnl0ZXMsIGludF06CiAgICB2YWx1ZXMsIGNvbHVtbnMsIHBhaXJzID0gX3dvcmRzKGRhdGEsIHJvd19ieXRlcywgd29ya2VyKQogICAgIyBBbiBpbmZlcnJlZCBwcmVkaWN0aW9uIHBhcmFtZXRlciwgbm90IGEgbWVhc3VyZWQvdmVyaWZpZWQgaGFyZHdhcmUgdmFsdWUuCiAgICAjIFJlbWFpbmRlcnMgYW5kIGFyYml0cmFyeSBpbmNvbnNpc3RlbnQgcGFpcnMgYXJlIHJldGFpbmVkIGluIFhPUiByZXNpZHVhbHMuCiAgICBvcmlnaW4gPSAodmFsdWVzW3BhaXJzWzBdXSAtIHZhbHVlc1twYWlyc1swXSsxXS8vMTAwMCkgJiBNQVNLCiAgICBmb3Igb2Zmc2V0IGluIHJhbmdlKDAsIGxlbih2YWx1ZXMpLCBjb2x1bW5zKToKICAgICAgICBiYXNlID0gdmFsdWVzW29mZnNldCtwYWlyc1swXV0KICAgICAgICBmb3IgcG9zaXRpb24gaW4gcGFpcnM6CiAgICAgICAgICAgIHJhdyA9IHZhbHVlc1tvZmZzZXQrcG9zaXRpb25dCiAgICAgICAgICAgIHZhbHVlc1tvZmZzZXQrcG9zaXRpb24rMV0gXj0gKChyYXctb3JpZ2luKSoxMDAwKSAmIE1BU0sKICAgICAgICAgICAgaWYgcG9zaXRpb24gIT0gcGFpcnNbMF06CiAgICAgICAgICAgICAgICB2YWx1ZXNbb2Zmc2V0K3Bvc2l0aW9uXSA9IChyYXctYmFzZSkgJiBNQVNLCiAgICByZXR1cm4gX2J5dGVzKHZhbHVlcyksIG9yaWdpbgoKCmRlZiBpbnZlcnNlKGRhdGE6IGJ5dGVzLCAqLCByb3dfYnl0ZXM6IGludCwgd29ya2VyOiBzdHIsIG9yaWdpbjogaW50KSAtPiBieXRlczoKICAgIGlmIHR5cGUob3JpZ2luKSBpcyBub3QgaW50IG9yIG5vdCAwIDw9IG9yaWdpbiA8PSBNQVNLOgogICAgICAgIHJhaXNlIFByZWRpY3RvckVycm9yKCdleGFjdCB1aW50NjQgcHJlZGljdG9yIG9yaWdpbiByZXF1aXJlZCcpCiAgICB2YWx1ZXMsIGNvbHVtbnMsIHBhaXJzID0gX3dvcmRzKGRhdGEsIHJvd19ieXRlcywgd29ya2VyKQogICAgZm9yIG9mZnNldCBpbiByYW5nZSgwLCBsZW4odmFsdWVzKSwgY29sdW1ucyk6CiAgICAgICAgYmFzZSA9IHZhbHVlc1tvZmZzZXQrcGFpcnNbMF1dCiAgICAgICAgZm9yIHBvc2l0aW9uIGluIHBhaXJzOgogICAgICAgICAgICBpZiBwb3NpdGlvbiAhPSBwYWlyc1swXToKICAgICAgICAgICAgICAgIHZhbHVlc1tvZmZzZXQrcG9zaXRpb25dID0gKHZhbHVlc1tvZmZzZXQrcG9zaXRpb25dK2Jhc2UpICYgTUFTSwogICAgICAgICAgICByYXcgPSB2YWx1ZXNbb2Zmc2V0K3Bvc2l0aW9uXQogICAgICAgICAgICB2YWx1ZXNbb2Zmc2V0K3Bvc2l0aW9uKzFdIF49ICgocmF3LW9yaWdpbikqMTAwMCkgJiBNQVNLCiAgICByZXR1cm4gX2J5dGVzKHZhbHVlcykK'),'<predictor-'+PREDICTOR_SOURCE_SHA+'>','exec'),_module.__dict__)
sys.modules[_module.__name__]=_module
"""Bounded read-only metadata/frame probe; no new measurements or archive writes."""
import ctypes,datetime,hashlib,json,os,pathlib,resource,signal,stat,struct,time,array,sys
import stage18_archive_predictor_v1 as predictor
ROOT=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
PROGRAM=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
EXPECTED='2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14'
RAW_CODEC='RAW-U64LE-COLUMN-MODDELTA8192-ZSTD157-L3-v1'
START=time.monotonic_ns();DEADLINE=START+60*10**9
resource.setrlimit(resource.RLIMIT_CPU,(50,55));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
os.sched_setaffinity(0,{2})
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('60-second probe cap')));signal.alarm(60)
def before():
 assert time.monotonic_ns()<DEADLINE,'probe deadline'
def protected(path):
 assert path.resolve(strict=True)==path and not any(x.is_symlink() for x in (path,*path.parents))
 fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
 s=os.fstat(fd);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode&0o022
 return os.fdopen(fd,'rb')
def read_json(path,expected):
 before()
 with protected(path) as f:
  s=os.fstat(f.fileno());assert 0<s.st_size<=4*1024**2
  data=f.read(s.st_size+1);assert len(data)==s.st_size and hashlib.sha256(data).hexdigest()==expected
 return json.loads(data)
report=read_json(ROOT/'analysis/family-validation.json',EXPECTED)
joined={k:dict(bytes=0,rows=0) for k in ('warmup','measurement')}
for source in report['family_data_consistency']['source_bindings']:
 ordinal=source['execution_ordinal'];p=read_json(ROOT/f'analysis/captures/capture-{ordinal}/complete.json',source['publication_sha256'])
 validation=read_json(ROOT/f'analysis/captures/capture-{ordinal}/capture-validation.json',p['capture_validation']['sha256'])
 assert p['capture_validation']['sha256']==source['capture_report_sha256']
 for entry,phase in zip(p['joined'],validation['phases'],strict=True):
  key=entry['phase'];size=entry['artifact']['size_bytes'];assert size==phase['joined_size_bytes']
  joined[key]['bytes']+=size;joined[key]['rows']+=phase['accepted_count']
lib=ctypes.CDLL('libzstd.so.1')
for name,result,args in (
 ('ZSTD_versionString',ctypes.c_char_p,[]),('ZSTD_isError',ctypes.c_uint,[ctypes.c_size_t]),
 ('ZSTD_getErrorName',ctypes.c_char_p,[ctypes.c_size_t]),('ZSTD_compressBound',ctypes.c_size_t,[ctypes.c_size_t]),
 ('ZSTD_decompress',ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t]),
 ('ZSTD_createCCtx',ctypes.c_void_p,[]),('ZSTD_freeCCtx',ctypes.c_size_t,[ctypes.c_void_p]),
 ('ZSTD_CCtx_setParameter',ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_int,ctypes.c_int]),
 ('ZSTD_compress2',ctypes.c_size_t,[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t])):
 f=getattr(lib,name);f.restype=result;f.argtypes=args
def checked(value):
 assert not lib.ZSTD_isError(value),lib.ZSTD_getErrorName(value).decode()
 return value
library_paths={line.split()[-1] for line in pathlib.Path('/proc/self/maps').read_text().splitlines() if '/libzstd.so' in line}
assert len(library_paths)==1
library_path=pathlib.Path(next(iter(library_paths)))
library=dict(path=str(library_path),sha256=hashlib.sha256(library_path.read_bytes()).hexdigest(),version=lib.ZSTD_versionString().decode())
def columns(data,row_bytes,inverse):
 values=array.array('Q');values.frombytes(data)
 if sys.byteorder!='little':values.byteswap()
 rows=len(data)//row_bytes;cols=row_bytes//8;out=array.array('Q',[0])*len(values)
 for col in range(cols):
  before();previous=0
  for row in range(rows):
   if inverse:
    previous=(previous+values[col*rows+row])&((1<<64)-1);out[row*cols+col]=previous
   else:
    current=values[row*cols+col];out[col*rows+row]=(current-previous)&((1<<64)-1);previous=current
 if sys.byteorder!='little':out.byteswap()
 return out.tobytes()
seen=set();samples=[];encoded_read=0
for epoch in report['original_archive_epochs'][:64]:
 before()
 path=PROGRAM/'archives'/epoch['archive_name']
 with protected(path) as f:
  s=os.fstat(f.fileno());stamp=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
  assert stamp==epoch['stamp'],'original archive filesystem stamp differs'
  assert f.read(8)==b'CPFA2331';length,=struct.unpack('<Q',f.read(8));assert 0<length<=65536
  header=json.loads(f.read(length))
  if header['codec_id']!=RAW_CODEC or header['artifact_role']!='S180_PRIMARY_RAW':continue
  key=(header['phase'],header['worker'],header['artifact_role'])
  if key in seen:continue
  seen.add(key)
  for _ in range(min(2,header['block_count'])):
   before();index,offset,decoded,encoded=struct.unpack('<4Q',f.read(32));expected_hash=f.read(32)
   assert 0<decoded<=4*1024**2 and 0<encoded<=8*1024**2 and encoded_read+encoded<=64*1024**2
   frame=f.read(encoded);encoded_read+=len(frame);assert len(frame)==encoded and hashlib.sha256(frame).digest()==expected_hash
   source=ctypes.create_string_buffer(frame);data=ctypes.create_string_buffer(decoded)
   assert checked(lib.ZSTD_decompress(data,decoded,source,len(frame)))==decoded
   old_columns=data.raw;canonical=columns(old_columns,header['row_bytes'],True)
   assert columns(canonical,header['row_bytes'],False)==old_columns
   predict_start=time.monotonic_ns()
   predicted,origin=predictor.forward(canonical,row_bytes=header['row_bytes'],worker=header['worker'])
   new_columns=columns(predicted,header['row_bytes'],False)
   predictor_ns=time.monotonic_ns()-predict_start
   assert predictor.inverse(predicted,row_bytes=header['row_bytes'],worker=header['worker'],origin=origin)==canonical
   digest=hashlib.sha256(canonical).hexdigest();levels=[]
   for variant,level,payload in (('baseline',3,old_columns),('clock_residual',3,new_columns),('clock_residual',9,new_columns),('clock_residual',19,new_columns)):
    data=ctypes.create_string_buffer(payload)
    before();context=lib.ZSTD_createCCtx();assert context
    try:
     for param,value in ((100,level),(400,0),(101,header['window_log']),(201,1),(200,1),(202,0)):
      checked(lib.ZSTD_CCtx_setParameter(context,param,value))
     capacity=lib.ZSTD_compressBound(decoded);output=ctypes.create_string_buffer(capacity)
     started=time.monotonic_ns();size=checked(lib.ZSTD_compress2(context,output,capacity,data,decoded));elapsed=time.monotonic_ns()-started
     reconstructed=ctypes.create_string_buffer(decoded)
     assert checked(lib.ZSTD_decompress(reconstructed,decoded,output,size))==decoded
     restored=columns(reconstructed.raw,header['row_bytes'],True)
     if variant=='clock_residual':restored=predictor.inverse(restored,row_bytes=header['row_bytes'],worker=header['worker'],origin=origin)
     assert hashlib.sha256(restored).hexdigest()==digest
     levels.append(dict(variant=variant,level=level,compressed_bytes=size,predictor_metadata_bytes=8 if variant=='clock_residual' else 0,compression_ns=elapsed,lossless_roundtrip=True,
       original_frame_identical=output.raw[:size]==frame))
    finally:checked(lib.ZSTD_freeCCtx(context))
   samples.append(dict(archive_name=epoch['archive_name'],source_archive_sha256=epoch['expected_physical']['sha256'],
    phase=key[0],worker=key[1],artifact_role=key[2],block_index=index,decoded_bytes=decoded,original_frame_bytes=encoded,
    canonical_block_sha256=digest,predictor_ns=predictor_ns,row_bytes=header['row_bytes'],levels=levels))
  after=os.fstat(f.fileno());assert stamp==[after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_nlink]
 if len(seen)==4:break
assert samples,'no eligible original raw frames sampled'
before();signal.alarm(0)
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-storage-predictor-probe/1',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 evidence_scope='READ_ONLY_EXISTING_FRAME_SOFTWARE_COMPRESSION_TIMING_NOT_RESEARCH_MEASUREMENTS',
 source_family_report_sha256=EXPECTED,predictor_profile=predictor.PROFILE,predictor_source_sha256=PREDICTOR_SOURCE_SHA,joined_metadata=joined,library=library,affinity_cpu=2,wall_cap_seconds=60,
 elapsed_ns=time.monotonic_ns()-START,compressed_frame_payload_bytes_read=encoded_read,
 samples=samples,whole_archive_reverification_performed=False,original_files_written=0,raw_payload_transferred_to_pc=False,
 new_experiment_started=False,archive_profile_changed=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
