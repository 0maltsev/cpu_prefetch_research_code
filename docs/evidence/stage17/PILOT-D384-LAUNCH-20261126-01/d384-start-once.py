from pathlib import Path
import importlib.util,subprocess,time,os,json,hashlib,re,datetime
path=Path('/opt/cpu-prefetch-s180-service-10-sizing-1/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',path);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='d7808d8f846a09fe925adb02adaf9ab394d2ad58c0b48f3ff6c0f73b8c6c3ee8'
profile,execution,exit_check=service.authenticate(digest)
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
sizing=execution.archive.parse_json((service.PACKAGE/execution.author.SIZING_PATH).read_bytes())
proof=execution.restart.verify_previous(hardware_prestate=sizing['hardware']['prestate'],deadline_ns=time.monotonic_ns()+120*10**9)
cap=86100;assert cap>execution.restart.REMAINING_CAPS_NS//10**9+300
units=service.service_units(digest,runtime_max_seconds=cap);base=Path('/run/systemd/system')
def properties(name,keys):
 p=subprocess.run(['systemctl','show',name,'--property='+keys],capture_output=True,text=True,timeout=10)
 values=dict(row.split('=',1) for row in p.stdout.strip().splitlines());return values
def seconds(value):
 total=0
 for token in value.split():
  m=re.fullmatch(r'(\d+)(d|h|min|s)',token);assert m,value;total+=int(m[1])*dict(d=86400,h=3600,min=60,s=1)[m[2]]
 return total
for name,body in units.items():
 assert (base/name).read_text()==body
 v=properties(name,'MainPID,ControlPID,ActiveState,SubState,NRestarts,InvocationID,NeedDaemonReload,DropInPaths')
 assert v==dict(MainPID='0',ControlPID='0',ActiveState='inactive',SubState='dead',NRestarts='0',InvocationID='',NeedDaemonReload='no',DropInPaths=''),v
requested=datetime.datetime.now(datetime.timezone.utc).isoformat();mono=time.monotonic_ns()
subprocess.run(['systemctl','start','--no-block','cpu-prefetch-s180-operator-10.service'],capture_output=True,check=True,timeout=30)
print(json.dumps(dict(status='D384_ONE_APPROVED_START_REQUEST_SENT',requested_at_utc=requested,requested_at_monotonic_ns=mono,unit=properties('cpu-prefetch-s180-operator-10.service','MainPID,ControlPID,ActiveState,SubState,NRestarts,InvocationID'),old_failed_eligibility=proof,source_revision=profile['source_revision'],profile_sha256=digest,estimated_elapsed_seconds_range=[43200,50400],measurement_captures_planned=180,source_generation_authorized=False,automatic_retry=False,maximum_new_window_seconds=86400,operator_runtime_seconds=cap),indent=2))
