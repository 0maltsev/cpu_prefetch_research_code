from pathlib import Path
import json,hashlib,os,time,datetime,importlib.util,fcntl,subprocess
package=Path('/opt/cpu-prefetch-s180-service-10-sizing-1');spec=importlib.util.spec_from_file_location('qualified_s180_service',package/'stage17_s180_service_v1.py');service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
profile,execution,exit_check=service.authenticate('d7808d8f846a09fe925adb02adaf9ab394d2ad58c0b48f3ff6c0f73b8c6c3ee8')
r=execution.ROOT;reports={}
for name in ('controller-failure.json','source-author/completion.json','source-author/failure.json','clock-qualification/completion.json','isolation/restoration.json','isolation/s180-restoration.json','compaction/guard/restoration.json','compaction/normal-platform.json','pre-hardware-state.json','q15-qualification/terminal.json',
 'q15-qualification/preparation.json','q15-qualification/stage17-q15-r-result-v4.json',
 'q15-qualification/stage17-q15-w-result-v4.json','qualification-evidence/index.json'):
 if (r/name).is_file():
  raw=(r/name).read_bytes();assert len(raw)<262144;reports[name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),document=json.loads(raw))
before=reports['pre-hardware-state.json']['document'];expected=before['observation'];env=execution.environment;c=execution.compaction;core=env._load_core();deadline=time.monotonic_ns()+60*10**9
observed={'root':core.root_state(),'hardware':[],'maintenance':{},'compaction_value':c.original.LinuxControl().read()}
for row in before['hardware_prestate']:
 fd,identity=env._open_msr(row['cpu'])
 try:observed['hardware'].append(dict(cpu=row['cpu'],observed_value=env._read_msr(fd),device=list(identity)))
 finally:os.close(fd)
for name,fields in expected['maintenance'].items():
 out=c._systemctl('show',name,'--property='+','.join(fields),deadline=deadline);values=dict(line.split('=',1) for line in out.splitlines());observed['maintenance'][name]={k:values[k] for k in fields}
fd=os.open(c.original.LEASE,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
try:
 fcntl.flock(fd,fcntl.LOCK_SH|fcntl.LOCK_NB);s=os.fstat(fd);assert s.st_size==0 and os.pread(fd,1,0)==b'';observed['lease_identity']=[s.st_dev,s.st_ino]
finally:os.close(fd)
absent={str(p):not os.path.lexists(p) for p in (env.CG.parent,Path('/sys/fs/cgroup/cpu-prefetch-s180-operator-10.service'),Path('/run/systemd/system')/env.UNIT)}
restoration=(observed==expected and all(absent.values()))
names=sorted({s for entries in execution.q15.ARTIFACTS.values() for _,_,s in entries}|{'stage17-phase-action-result-v4.schema.json'})
missing=[n for n in names if not (package/'config/schemas'/n).is_file()]
inventory={str(p.relative_to(r)):p.stat().st_size for directory in ('q15-qualification','clock-qualification') if (r/directory).is_dir() for p in (r/directory).iterdir() if p.is_file()}
terminal=reports.get('q15-qualification/terminal.json',{}).get('document',{})
console=bytes.fromhex(terminal.get('console_hex','')).decode('utf-8',errors='replace')
unit=subprocess.check_output(['systemctl','show','cpu-prefetch-s180-operator-10.service','--property=ActiveState,SubState,MainPID,ControlPID,NRestarts,ExecStopPost,InactiveEnterTimestamp,ExecMainExitTimestamp'],text=True)
print(json.dumps(dict(qualification_inventory=inventory,native_console=console,unit=unit,observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),profile_authenticated=True,profile_sha256='d7808d8f846a09fe925adb02adaf9ab394d2ad58c0b48f3ff6c0f73b8c6c3ee8',reports=reports,current_controls=observed,original_controls_match=observed==expected,absent=absent,restoration_verified=restoration,missing_q15_schemas=missing,frozen_common_has_missing_schemas={n:(service.COMMON/'config/schemas'/n).is_file() for n in missing},q15_directory_exists=os.path.lexists(execution.q15.ROOT),admission_complete=os.path.lexists(r/'admission-complete.json'),automatic_retry=False,stage17_complete=False),sort_keys=True,indent=2))
assert restoration
