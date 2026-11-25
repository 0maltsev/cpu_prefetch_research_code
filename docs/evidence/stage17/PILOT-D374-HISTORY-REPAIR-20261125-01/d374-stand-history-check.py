from pathlib import Path
import importlib.util,hashlib,json,subprocess,time,datetime,resource,os
root=Path('/opt/cpu-prefetch-s180-history-repair-1ce4aba-1')
spec=importlib.util.spec_from_file_location('s180_history_candidate',root/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service);service.PACKAGE=root
profile,execution,exit_check=service.authenticate('6e1905365258fbf4c13644da8c75a8101cb9fa102ac31ffbcdbba7aa40e41209')
resource.setrlimit(resource.RLIMIT_AS,(4*service.GIB,64*service.GIB));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sizing=execution.archive.parse_json((root/execution.author.SIZING_PATH).read_bytes())
started=time.monotonic_ns();result=service.history_preflight(execution,sizing)
report=execution.archive.parse_json(Path(result['report_binding']['path']).read_bytes())
assert report['schema_version']==execution.namespaces.audit.STAND_AUDIT_SCHEMA and report['status']=='PASS_SCOPED_HISTORY_AUDIT'
assert not report['errors'] and not report['matches']
assert report['retained_s180_history_review']['plan_binding']['sha256']=='217fcb12e771dbe44b9028c1158c99d993a6e7f2c868076b940f1bae45dd8122'
assert not execution.restart._WINDOW_CREATED and not os.path.lexists(execution.ROOT/'source-author')
p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-4.service','--property=ActiveState,MainPID,ControlPID,NRestarts,InvocationID,ExecStopPost'],capture_output=True,text=True,check=True,timeout=10)
state=dict(x.split('=',1) for x in p.stdout.strip().splitlines())
assert all(state[k]=='0' for k in ('MainPID','ControlPID','NRestarts')) and state['ActiveState']=='failed' and state['InvocationID']=='c886cbaa7e32478f85179ca41c2a5d74'
assert hashlib.sha256(Path('/opt/cpu-prefetch-s180-service-4/profile.json').read_bytes()).hexdigest()=='5fefe049454acecb72f68dd45ea85a783a9773e623b5ac1b32a01b48660eb9f4'
summary={k:v for k,v in report.items() if k not in ('checked_inventory','roots')}
print(json.dumps(dict(status='D374_ACTUAL_STAND_HISTORY_PREFLIGHT_PASSED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-started,profile_sha256='6e1905365258fbf4c13644da8c75a8101cb9fa102ac31ffbcdbba7aa40e41209',source_revision=profile['source_revision'],history_gate=result,report_summary=summary,failed_unit=state,production_profile_unchanged=True,source_verification_performed=False,hardware_writes=0,namespace_registered=False,operational_window_started=False,experiment_restarted=False,execution_authority=False),indent=2))
