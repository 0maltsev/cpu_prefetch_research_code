from pathlib import Path
import importlib.util,json,resource,time,os
path=Path('/opt/cpu-prefetch-s180-service-7/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',path);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='ef7e2f8cab2cda7e6fadd92c57e1a9299ad23fea0f8d039a84c38c8bd1da2685'
profile,execution,exit_check=service.authenticate(digest)
resource.setrlimit(resource.RLIMIT_AS,(4*service.GIB,64*service.GIB));resource.setrlimit(resource.RLIMIT_MEMLOCK,(64*service.GIB,64*service.GIB))
resource.setrlimit(resource.RLIMIT_NOFILE,(1024,1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
started=time.monotonic_ns();inputs,report=service.preflight(execution,profile)
base=inputs['base_owner'].view();family=execution.author.planning.sha(inputs['sizing'])
owner=execution.compatibility.verify(base_validation=base,plan_sha256=family,
 original_bundle=Path(base.resolutions['S17-EXT-006'].semantic_context['archive_bundle_root']),
 source_root=inputs['native_source_root'],release_root=inputs['native_release_root'],codegen_report=inputs['codegen_report'])
proof=owner.proof(base_validation=base,plan_sha256=family,for_execution=True)
bank=json.loads((execution.retained.ROOT/'source-author/bank.json').read_bytes())
exact,records=execution.author._realize(inputs['sizing'],execution.author.requirements(inputs['sizing']),bank,
 source_directory=execution.retained.ROOT/'namespace/sources')
plan,layout=execution.author.planning.prepare(exact,worker=inputs['native_image'],deadline_ns=time.monotonic_ns()+120*10**9)
assert len(plan['captures'])==180 and layout['execution_authority'] is False
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
report.update(status='D380_LITERAL_FIXED_PATH_PREFLIGHT_PASSED',source_revision=profile['source_revision'],profile_sha256=digest,
 actual_calibration_software_edge_verified=proof['software_compatibility_verified'],actual_retained_bank_cold_layouts=180,
 actual_source_payload_bytes_read=0,source_provenance_verified=False,elapsed_ns=time.monotonic_ns()-started,
 restart_started=False,hardware_writes=0,pilot_captures_collected=0)
import contextlib,subprocess
with contextlib.ExitStack() as stack:
 executable=execution.runtime._pin_image(inputs['native_image'],time.monotonic_ns()+120*10**9,stack)
 result=subprocess.run([f'/proc/self/fd/{executable}','--stage17-s180-runtime-identity-v1'],pass_fds=(executable,),capture_output=True,check=True,timeout=30)
 assert len(result.stdout)<16384 and len(result.stderr)<16384
 identity=execution.archive.parse_json(result.stdout.strip())
 execution.launcher._check_identity(identity,dict(runtime_binding=report['runtime_identity_bridge_check']['bridge']['pilot_runtime_binding'],plan=plan))
report['actual_bridged_native_identity']=identity
print(json.dumps(report,sort_keys=True,indent=2))
