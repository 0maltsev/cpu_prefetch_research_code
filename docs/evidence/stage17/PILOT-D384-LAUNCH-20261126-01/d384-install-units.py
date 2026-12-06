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
bindings=[]
for name,body in units.items():
 assert not os.path.lexists(base/name)
 state=properties(name,'MainPID,ControlPID,ActiveState,InvocationID')
 assert state==dict(MainPID='0',ControlPID='0',ActiveState='inactive',InvocationID=''),state
for name,body in units.items():
 raw=body.encode();p=base/name;fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:
  view=memoryview(raw)
  while view:
   n=os.write(fd,view);assert n>0;view=view[n:]
  os.fsync(fd)
 finally:os.close(fd)
 assert p.read_bytes()==raw;bindings.append(dict(path=str(p),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=body))
fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
subprocess.run(['systemctl','daemon-reload'],capture_output=True,check=True,timeout=30)
observed={}
for name in units:
 v=properties(name,'LoadState,ActiveState,SubState,MainPID,ControlPID,NRestarts,NeedDaemonReload,Restart,KillMode,RuntimeMaxUSec,TimeoutStartUSec,TimeoutStopUSec,DropInPaths,InvocationID')
 for key,value in dict(LoadState='loaded',ActiveState='inactive',SubState='dead',MainPID='0',ControlPID='0',NRestarts='0',NeedDaemonReload='no',Restart='no',KillMode='control-group',DropInPaths='',InvocationID='').items():assert v[key]==value,(key,v)
 assert seconds(v['RuntimeMaxUSec'])==(cap if 'operator' in name else 1800)
 assert seconds(v['TimeoutStartUSec'])==seconds(v['TimeoutStopUSec'])==120
 observed[name]=v
proof=execution.restart.verify_previous(hardware_prestate=sizing['hardware']['prestate'],deadline_ns=time.monotonic_ns()+120*10**9)
print(json.dumps(dict(status='D384_FIXED_UNITS_INSTALLED_NOT_STARTED',source_revision=profile['source_revision'],profile_sha256=digest,units=bindings,observed=observed,old_failed_eligibility=proof,operator_runtime_seconds=cap,operational_window_started=False),indent=2))
