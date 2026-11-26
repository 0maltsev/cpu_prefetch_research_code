from pathlib import Path
import importlib.util,time,json,cProfile,pstats,io,ctypes,hashlib,os
package=Path('/opt/cpu-prefetch-s180-service-7')
spec=importlib.util.spec_from_file_location('qualified_service',package/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
profile,execution,_=service.authenticate('ef7e2f8cab2cda7e6fadd92c57e1a9299ad23fea0f8d039a84c38c8bd1da2685')
raw=(execution.ROOT/'source-author/plan.json').read_bytes()
plan=execution.archive.parse_json(raw);gate=execution.resources
worker=execution.runtime.ImageBinding(service.NATIVE_RELEASE/'cpu_prefetch_runner',gate.NATIVE_SIZE,gate.NATIVE_SHA)
import stage17_s180_archive_bundle_profile_v1 as bundle
sizing_packet=json.loads((service.PACKAGE/execution.author.SIZING_PATH).read_bytes())
archive_profile=bundle.load_profile(bundle_root=service.ARCHIVE,runtime_root=Path('/'),expected=execution.archive.PhysicalBinding(7058,sizing_packet['storage']['implementation_profile_sha256']),deadline_ns=time.monotonic_ns()+60*10**9)
codec=ctypes.CDLL(str(archive_profile.decoder.zstd_library_path))
codec.ZSTD_compressBound.argtypes=[ctypes.c_size_t];codec.ZSTD_compressBound.restype=ctypes.c_size_t
rows=[]
def timeit(name,fn):
 start=time.monotonic_ns();value=fn();rows.append(dict(name=name,elapsed_ns=time.monotonic_ns()-start));return value
old=timeit('original_plan_identity',lambda:execution.author.planning.sha(execution.archive.parse_json(raw)))
new=timeit('repaired_plan_identity',lambda:hashlib.sha256(raw).hexdigest())
assert old==new
print(json.dumps(dict(software_only=True,hardware_writes=0,captures=0,source_payload_bytes_read=0,exact_plan_identity_equal=True,timings=rows),indent=2))
