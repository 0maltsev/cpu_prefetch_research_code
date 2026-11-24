from pathlib import Path
import importlib.util,subprocess,time,os,json,hashlib,re,datetime
p=Path('/opt/cpu-prefetch-s180-service-3/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',p);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='e1d35b195b53be4932c68f98980493100c48cc1b3a6fe676b0e927eb3c00c729'
profile,execution,exit_check=service.authenticate(digest)
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
sizing=execution.archive.parse_json((service.PACKAGE/execution.author.SIZING_PATH).read_bytes())
eligibility=execution.restart.verify_previous(hardware_prestate=sizing['hardware']['prestate'],deadline_ns=time.monotonic_ns()+120*10**9)
names=('cpu-prefetch-s180-operator-3.service','cpu-prefetch-s180-exit-3.service');base=Path('/run/systemd/system')
for name in names:
 r=subprocess.run(['systemctl','show',name,'--property=ActiveState,SubState,MainPID,ControlPID,NRestarts,NeedDaemonReload'],capture_output=True,text=True,check=True,timeout=10)
 assert dict(row.split('=',1) for row in r.stdout.strip().splitlines())==dict(ActiveState='inactive',SubState='dead',MainPID='0',ControlPID='0',NRestarts='0',NeedDaemonReload='no')
old=(base/names[0]).read_text();match=re.search(r'^RuntimeMaxSec=(\d+)$',old,re.M);assert match
assert old==service.service_units(digest,runtime_max_seconds=int(match[1]))[names[0]]
observed=time.monotonic_ns();cap=(execution.restart.WINDOW['end_monotonic_ns']-observed)//10**9-300
assert cap*10**9>execution.restart.REMAINING_CAPS_NS
units=service.service_units(digest,runtime_max_seconds=cap);raw=units[names[0]].encode()
temporary=base/(names[0]+'.d369-runtime-bound');fd=os.open(temporary,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
try:assert os.write(fd,raw)==len(raw);os.fsync(fd)
finally:os.close(fd)
os.replace(temporary,base/names[0]);fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
subprocess.run(['systemctl','daemon-reload'],capture_output=True,check=True,timeout=30)
r=subprocess.run(['systemctl','show',names[0],'--property=RuntimeMaxUSec,TimeoutStartUSec,TimeoutStopUSec,NeedDaemonReload,DropInPaths'],capture_output=True,text=True,check=True,timeout=10)
properties=dict(row.split('=',1) for row in r.stdout.strip().splitlines())
def seconds(value):
 total=0
 for token in value.split():
  m=re.fullmatch(r'(\d+)(d|h|min|s)',token);assert m,value;total+=int(m[1])*dict(d=86400,h=3600,min=60,s=1)[m[2]]
 return total
assert seconds(properties['RuntimeMaxUSec'])==cap and seconds(properties['TimeoutStartUSec'])==seconds(properties['TimeoutStopUSec'])==120
assert properties['DropInPaths']=='' and properties['NeedDaemonReload']=='no'
assert time.monotonic_ns()+(cap+240)*10**9<execution.restart.WINDOW['end_monotonic_ns']
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
requested=datetime.datetime.now(datetime.timezone.utc).isoformat();mono=time.monotonic_ns()
subprocess.run(['systemctl','start','--no-block',names[0]],capture_output=True,check=True,timeout=30)
r=subprocess.run(['systemctl','show',names[0],'--property=ActiveState,SubState,MainPID,ControlPID,NRestarts,InvocationID'],capture_output=True,text=True,check=True,timeout=10)
print(json.dumps(dict(status='D369_ONE_APPROVED_START_REQUEST_SENT',requested_at_utc=requested,requested_at_monotonic_ns=mono,
 actual_unit=dict(row.split('=',1) for row in r.stdout.strip().splitlines()),original_window=execution.restart.WINDOW,
 requested_operator_runtime_seconds=cap,loaded_runtime_properties=properties,eligibility=eligibility,
 operator_unit_sha256=hashlib.sha256(raw).hexdigest(),operator_unit_text=raw.decode(),
 estimated_elapsed_seconds_range=[43200,50400],measurement_captures_planned=180,source_generation_authorized=False,
 automatic_retry=False,deadline_reset=False),sort_keys=True,indent=2))
