from pathlib import Path
import json,os,hashlib,subprocess,datetime,time,fcntl
root=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d383-1')
program=root.parents[1]/'local-authoring-cpuprefetchv5-23/formal-archive-program-1'
family='8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d'
now=time.time_ns();mono=time.monotonic_ns()
out=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),observed_realtime_ns=now,observed_monotonic_ns=mono,documents={},bindings={},missing=[])
paths=[root/p for p in ('clock-qualification/completion.json','q15-qualification/terminal.json','admission-complete.json','compaction/guard/restoration.json','compaction/normal-platform.json','compaction/recovery-failure.json','isolation/restoration.json','isolation/s180-restoration.json')]
paths += [program/'metadata'/('s180-launch-terminal-'+family+'.json')]
for p in paths:
 if not p.exists():out['missing'].append(str(p));continue
 raw=p.read_bytes();assert len(raw)<=1024*1024
 out['bindings'][str(p)]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mtime_ns=p.stat().st_mtime_ns)
 out['documents'][str(p)]=json.loads(raw)
p=root/'pilot-authorization.json';doc=json.loads(p.read_bytes());working=Path(doc['evidence_root_binding']['absolute_path']);out['working_directory']=str(working)
out['working_files']=[dict(name=p.name,size_bytes=p.stat(follow_symlinks=False).st_size,is_file=p.is_file()) for p in sorted(working.iterdir())][:100]
p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-9.service','--property=ActiveState,SubState,MainPID,ControlPID,NRestarts,ExecStopPost,Result,ControlGroup'],capture_output=True,text=True,check=True,timeout=10);out['service_properties']=p.stdout
out['current_compaction']=Path('/proc/sys/vm/compaction_proactiveness').read_text().strip()
out['current_msr']={}
for cpu in (0,1,8):
 fd=os.open('/dev/cpu/'+str(cpu)+'/msr',os.O_RDONLY)
 try:out['current_msr'][str(cpu)]=int.from_bytes(os.pread(fd,8,0x1a4),'little')
 finally:os.close(fd)
print(json.dumps(out,sort_keys=True,indent=2))
