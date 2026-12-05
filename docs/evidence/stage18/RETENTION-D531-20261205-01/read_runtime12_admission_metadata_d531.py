"""Read bounded stopped-runtime12 metadata and stat raw artifacts; never write stand state."""
import hashlib,json,os,stat,subprocess,time
from pathlib import Path
root=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12')
end=time.monotonic_ns()+60*10**9
names=('clock-qualification/completion.json', 'clock-qualification/far/result.json', 'clock-qualification/near/result.json', 'controller/attempt.json', 'controller/completion-failure.json', 'controller/grant-sent.json', 'controller/terminal.json', 'execution-admission.json', 'exit/preparation.json', 'native/s18-e0-attempt.json', 'native/s18-e0-checkpoint.json', 'native/s18-e0-native-record.json', 'native/s18-native-worker-entry.json', 'platform/normal-restoration.json', 'q15-qualification/terminal.json', 'sources/author-complete.json', 'sources/failure.json', 'sources/verified-bank.json', 'start.json')

def epoch(info):return (info.st_dev,info.st_ino,info.st_mode,info.st_uid,info.st_gid,info.st_nlink,info.st_size,info.st_mtime_ns,info.st_ctime_ns)
def record(path):
 assert time.monotonic_ns()<end
 info=path.lstat();assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and not info.st_mode&0o022 and 0<info.st_size<=2*1024**2
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 with os.fdopen(fd,'rb') as stream:
  assert epoch(os.fstat(stream.fileno()))==epoch(info)
  raw=stream.read(info.st_size+1)
  assert len(raw)==info.st_size and epoch(os.fstat(stream.fileno()))==epoch(info)==epoch(path.lstat())
 return dict(record=json.loads(raw),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(info.st_mode),uid=info.st_uid,links=info.st_nlink)
def inventory(path):
 assert time.monotonic_ns()<end
 info=path.lstat();assert stat.S_ISDIR(info.st_mode) and info.st_uid==0 and not info.st_mode&0o022
 rows={}
 with os.scandir(path) as entries:
  for entry in entries:
   assert len(rows)<256
   s=entry.stat(follow_symlinks=False);assert stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode)
   rows[entry.name]=dict(kind='directory' if stat.S_ISDIR(s.st_mode) else 'file',mode=stat.S_IMODE(s.st_mode),size_bytes=s.st_size,uid=s.st_uid,links=s.st_nlink)
 return rows
result=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-12.service','--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=20)
fields=dict(line.split('=',1) for line in result.stdout.splitlines())
assert fields==dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='1bf088adddde4a46b369cc3661d576fe',ExecMainStatus='1')
records={name:record(root/name) for name in names}
records['source-admission-12.json']=record(root.parent/'source-admission-12.json')
folders=['native','final','exit','store',*['store/'+name for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts')]]
inventories={name:inventory(root/name) for name in folders}
raw={row['file_name']:{key:row[key] for key in ('sha256','size_bytes')} for row in records['native/s18-e0-checkpoint.json']['record']['verified_capture_artifacts']}
assert len(raw)==6
for name,row in raw.items():
 info=(root/'native'/name).lstat()
 assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and info.st_size==row['size_bytes'] and stat.S_IMODE(info.st_mode)==0o400
report=dict(records=records,inventories=inventories,raw=raw,unit=fields,observed_realtime_ns=time.time_ns(),raw_payloads_read=False,raw_hashes_recomputed=False,stand_mutated=False)
encoded=json.dumps(report,sort_keys=True,indent=2)
assert len(encoded.encode())<=8*1024**2 and time.monotonic_ns()<end
print(encoded)
