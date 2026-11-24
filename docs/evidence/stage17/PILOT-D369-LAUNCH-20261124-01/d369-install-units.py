from pathlib import Path
import importlib.util,subprocess,time,os,json,hashlib,re
p=Path('/opt/cpu-prefetch-s180-service-3/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',p);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='e1d35b195b53be4932c68f98980493100c48cc1b3a6fe676b0e927eb3c00c729'
profile,execution,exit_check=service.authenticate(digest)
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
assert execution.environment._boot()==execution.restart.WINDOW['boot_id']
observed=time.monotonic_ns();cap=(execution.restart.WINDOW['end_monotonic_ns']-observed)//10**9-300
assert cap*10**9>execution.restart.REMAINING_CAPS_NS
units=service.service_units(digest,runtime_max_seconds=cap);base=Path('/run/systemd/system');bindings=[]
old_body=(base/'cpu-prefetch-s180-operator-3.service').read_text()
match=re.search(r'^RuntimeMaxSec=(\d+)$',old_body,re.M);assert match
old_units=service.service_units('961e009a709b3874807bf7ccd201bb306fe6ebbeb02babf25459daa09e34336a',runtime_max_seconds=int(match[1]))
for name in units:
 assert (base/name).read_text()==old_units[name]
 p=subprocess.run(['systemctl','show',name,'--property=ActiveState,MainPID,ControlPID,InvocationID'],capture_output=True,text=True,check=True,timeout=10)
 assert dict(row.split('=',1) for row in p.stdout.strip().splitlines())==dict(ActiveState='inactive',MainPID='0',ControlPID='0',InvocationID='')
for name,body in units.items():
 raw=body.encode();path=base/name;temporary=base/(name+'.d369-guard-update');fd=os.open(temporary,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:assert os.write(fd,raw)==len(raw);os.fsync(fd)
 finally:os.close(fd)
 assert temporary.read_bytes()==raw;os.replace(temporary,path);assert path.read_bytes()==raw;bindings.append(dict(path=str(path),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
subprocess.run(['systemctl','daemon-reload'],capture_output=True,check=True,timeout=30)
def seconds(text):
 factors={'d':86400,'h':3600,'min':60,'s':1};total=0
 for token in text.split():
  match=re.fullmatch(r'(\d+)(d|h|min|s)',token);assert match,text;total+=int(match[1])*factors[match[2]]
 return total
observations={}
for name in units:
 r=subprocess.run(['systemctl','show',name,'--property=LoadState,ActiveState,SubState,MainPID,ControlPID,NRestarts,NeedDaemonReload,Restart,KillMode,RuntimeMaxUSec,TimeoutStartUSec,TimeoutStopUSec,DropInPaths'],capture_output=True,text=True,check=True,timeout=10)
 values=dict(row.split('=',1) for row in r.stdout.strip().splitlines())
 for key,value in dict(LoadState='loaded',ActiveState='inactive',SubState='dead',MainPID='0',ControlPID='0',NRestarts='0',NeedDaemonReload='no',Restart='no',KillMode='control-group',DropInPaths='').items():assert values[key]==value,(key,values)
 assert seconds(values['RuntimeMaxUSec'])==(cap if 'operator' in name else 1800)
 assert seconds(values['TimeoutStartUSec'])==seconds(values['TimeoutStopUSec'])==120
 observations[name]=values
sizing=execution.archive.parse_json((service.PACKAGE/execution.author.SIZING_PATH).read_bytes())
proof=execution.restart.verify_previous(hardware_prestate=sizing['hardware']['prestate'],deadline_ns=time.monotonic_ns()+120*10**9)
print(json.dumps(dict(eligibility_after_daemon_reload=proof,status='D369_FIXED_UNITS_INSTALLED_NOT_STARTED',source_revision=profile['source_revision'],profile_sha256=digest,
 requested_operator_runtime_seconds=cap,observed_monotonic_ns=observed,original_window=execution.restart.WINDOW,
 startup_reserve_seconds=120,stop_reserve_seconds=120,publication_reserve_seconds=60,
 units=bindings,observed=observations,restart_started=False,execution_authority=False),sort_keys=True,indent=2))
