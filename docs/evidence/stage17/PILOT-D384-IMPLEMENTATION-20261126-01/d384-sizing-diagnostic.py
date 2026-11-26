from pathlib import Path
import importlib.util,json,time,ctypes
p=Path('/opt/cpu-prefetch-s180-service-10/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',p);s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
profile,e,_=s.authenticate('b9640ee2fa739e32b3c6d10c86f1c6da624518bc51918f02247cf10648c485e9')
sizing=json.loads((s.PACKAGE/e.author.SIZING_PATH).read_bytes());deadline=time.monotonic_ns()+300*10**9
native=e.runtime.ImageBinding(s.NATIVE_RELEASE/'cpu_prefetch_runner',e.compaction.NATIVE_SIZE,e.compaction.NATIVE_SHA)
report=e.author.planning.native_layouts(sizing,worker=native,deadline_ns=deadline)
import stage17_s180_archive_bundle_profile_v2 as bundle
prof=bundle.load_profile(bundle_root=s.ARCHIVE,runtime_root=Path('/'),expected=e.archive.PhysicalBinding(8621,sizing['storage']['implementation_profile_sha256']),deadline_ns=deadline)
codec=ctypes.CDLL(str(prof.decoder.zstd_library_path));codec.ZSTD_compressBound.argtypes=[ctypes.c_size_t];codec.ZSTD_compressBound.restype=ctypes.c_size_t
bounded,envelope=e.budgets.bound_packet(sizing,report,compress_bound=codec.ZSTD_compressBound)
diffs=[]
def compare(a,b,path=''):
 if type(a) is dict:
  assert set(a)==set(b)
  for k in a:compare(a[k],b[k],path+'/'+k)
 elif type(a) is list:
  assert len(a)==len(b)
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif a!=b:diffs.append(dict(path=path,stored=a,computed=b))
compare(sizing,bounded)
print(json.dumps(dict(differences=diffs,bounded_sizing=bounded,envelope=envelope,operational_window_started=False,hardware_writes=0),sort_keys=True))
