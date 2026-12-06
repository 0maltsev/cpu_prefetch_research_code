import importlib.util,subprocess,os,json,hashlib
from pathlib import Path
p=Path('/opt/cpu-prefetch-s180-service-2/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',p);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='5d918ab2e315228ad98e9eb7fbc42e5433709a92689ea7239958017030c49bcc'
profile,execution,exit_check=service.authenticate(digest)
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
units=service.service_units(digest);base=Path('/run/systemd/system');bindings=[]
old_units=service.service_units('15aeb4aae2b0cc44ba6482e0d2cb769be3493c78ead65c055df68c1013b8a956')
for name in units:
 assert (base/name).read_bytes()==old_units[name].encode()
 result=subprocess.run(['systemctl','show',name,'--property=MainPID,ControlPID,ActiveState'],capture_output=True,text=True,check=True,timeout=10)
 assert dict(row.split('=',1) for row in result.stdout.strip().splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='inactive')
for name,text in units.items():
 path=base/name;raw=text.encode();temporary=base/(name+'.d367-core-update-1');fd=os.open(temporary,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:assert os.write(fd,raw)==len(raw);os.fsync(fd)
 finally:os.close(fd)
 assert temporary.read_bytes()==raw;os.replace(temporary,path);assert path.read_bytes()==raw
 bindings.append(dict(path=str(path),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
subprocess.run(['systemctl','daemon-reload'],check=True,timeout=60,capture_output=True)
observed={}
for name in units:
 result=subprocess.run(['systemctl','show',name,'--property=LoadState,ActiveState,SubState,MainPID,ControlPID,NRestarts,NeedDaemonReload,FragmentPath,Restart,KillMode'],capture_output=True,text=True,check=True,timeout=10)
 values=dict(row.split('=',1) for row in result.stdout.strip().splitlines())
 assert values==dict(LoadState='loaded',ActiveState='inactive',SubState='dead',MainPID='0',ControlPID='0',NRestarts='0',NeedDaemonReload='no',FragmentPath=str(base/name),Restart='no',KillMode='control-group'),values
 observed[name]=values
print(json.dumps(dict(status='D367_FIXED_UNITS_INSTALLED_NOT_STARTED',source_revision=profile['source_revision'],profile_sha256=digest,units=bindings,observed=observed,operational_window_started=False,qualification_performed=False,execution_authority=False),sort_keys=True,indent=2))
