import datetime,json,os,pathlib,subprocess
root=pathlib.Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
fs=os.statvfs(root)
units={}
for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service'):
 result=subprocess.run(['systemctl','show',unit,'--property=ActiveState,SubState,Result,ExecMainStatus,NRestarts,MainPID'],capture_output=True,text=True,check=True,timeout=10)
 units[unit]=dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)
mem={}
for line in pathlib.Path('/proc/meminfo').read_text().splitlines():
 key,value=line.split(':',1)
 if key in ('MemTotal','MemAvailable'):mem[key+'_bytes']=int(value.split()[0])*1024
print(json.dumps(dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),boot_id=pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),filesystem=dict(path=str(root),free_bytes_for_unprivileged=fs.f_bavail*fs.f_frsize,total_bytes=fs.f_blocks*fs.f_frsize),memory=mem,units=units,stand_controls_changed=False,raw_payload_bytes_read=0,stage18_execution_started=False),sort_keys=True,indent=2))
