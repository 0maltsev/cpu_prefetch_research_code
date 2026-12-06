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
def timed(name,call):
    profiler=cProfile.Profile();start=time.monotonic_ns();profiler.enable()
    result=call();profiler.disable()
    output=io.StringIO();pstats.Stats(profiler,stream=output).sort_stats('cumulative').print_stats(15)
    rows.append(dict(name=name,elapsed_ns=time.monotonic_ns()-start,profile=output.getvalue()))
    return result
deadline=time.monotonic_ns()+300*10**9
sizing=timed('exact_sizing',lambda:gate._sizing(plan))
report=timed('cold_native_layouts',lambda:gate.planning.native_layouts(sizing,worker=worker,deadline_ns=deadline))
envelope,process,timing=timed('resource_arithmetic',lambda:gate._arithmetic(plan,report,compress_bound=codec.ZSTD_compressBound))
timed('plan_canonical_roundtrip',lambda:gate.archive.parse_json(gate.archive.canonical(plan)))
print(json.dumps(dict(software_only=True,qualification_performed=False,capture_performed=False,original_plan_sha256=hashlib.sha256(raw).hexdigest(),timings=rows),sort_keys=True,indent=2))
