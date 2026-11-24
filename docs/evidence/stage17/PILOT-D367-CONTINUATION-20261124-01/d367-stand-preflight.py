import importlib.util,json,os,resource,time,tempfile,shutil,subprocess,hashlib
from pathlib import Path
path=Path('/opt/cpu-prefetch-s180-service-2/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',path);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='15aeb4aae2b0cc44ba6482e0d2cb769be3493c78ead65c055df68c1013b8a956'
profile,execution,exit_check=service.authenticate(digest)
resource.setrlimit(resource.RLIMIT_AS,(4*service.GIB,64*service.GIB))
resource.setrlimit(resource.RLIMIT_MEMLOCK,(64*service.GIB,64*service.GIB))
resource.setrlimit(resource.RLIMIT_NOFILE,(1024,1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
started=time.monotonic_ns();inputs,report=service.preflight(execution,profile)
base=inputs['base_owner'].view();family=execution.author.planning.sha(inputs['sizing'])
owner=execution.compatibility.verify(base_validation=base,plan_sha256=family,
 original_bundle=Path(base.resolutions['S17-EXT-006'].semantic_context['archive_bundle_root']),
 source_root=inputs['native_source_root'],release_root=inputs['native_release_root'],codegen_report=inputs['codegen_report'])
proof=owner.proof(base_validation=base,plan_sha256=family,for_execution=True)
assert proof['software_compatibility_verified'] is True and proof['current_source_revision']==execution.environment.NATIVE_REVISION
real_runtime=service.RUN
with tempfile.TemporaryDirectory(prefix='cpu-prefetch-s180-d367-runtime-copy-',dir='/run') as name:
 service.RUN=Path(name)
 try:
  service.prepare_runtime(execution)
  for relative in ('tools/stage17_s180_compaction_v1.py','tools/stage17_s180_environment_v1.py','tools/stage17_s180_source_author_v1.py','config/stage17/d367-s180-retained-sizing-v1.json'):
   assert (service.RUN/relative).read_bytes()==(service.PACKAGE/relative).read_bytes()
  copied=len([p for p in service.RUN.rglob('*') if p.is_file()])
 finally:
  for p in service.RUN.rglob('*'):
   if p.is_dir():p.chmod(0o700)
  service.RUN=real_runtime
assert not os.path.lexists(real_runtime) and not os.path.lexists(execution.ROOT)
old=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-1.service','--property=ActiveState,MainPID,NRestarts'],capture_output=True,text=True,check=True,timeout=10)
properties=dict(row.split('=',1) for row in old.stdout.strip().splitlines())
assert properties==dict(ActiveState='failed',MainPID='0',NRestarts='0')
report.update(status='D367_FULL_READONLY_STAND_PREFLIGHT_PASSED',source_revision=profile['source_revision'],profile_sha256=digest,
 actual_calibration_software_edge_verified=True,compatibility_metadata_files=len(proof['files']),
 actual_full_recovery_copy_files=copied,fixed_runtime_directory_created=False,old_operator=properties,
 elapsed_ns=time.monotonic_ns()-started,source_payload_bytes_read=0,source_provenance_verified=False,
 source_generation_repeated=False,pilot_captures_collected=0,hardware_writes=0)
print(json.dumps(report,sort_keys=True,indent=2))
