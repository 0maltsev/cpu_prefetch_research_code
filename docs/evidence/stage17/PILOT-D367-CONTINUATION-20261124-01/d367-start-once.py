from pathlib import Path
import subprocess,json,time,datetime,hashlib,os
root=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d367-1')
assert not os.path.lexists(root) and not os.path.lexists('/run/cpu-prefetch-s180-operator-2')
profile=Path('/opt/cpu-prefetch-s180-service-2/profile.json')
assert hashlib.sha256(profile.read_bytes()).hexdigest()=='5d918ab2e315228ad98e9eb7fbc42e5433709a92689ea7239958017030c49bcc'
for name,digest in [('cpu-prefetch-s180-operator-2.service','102ad0dc637ce97568c0a5bb9f4cceb8d2720698cfcc99656dfbe0d15613e5a8'),('cpu-prefetch-s180-exit-2.service','0d7326f5adbd2c9f07a12ed5fca0efb6df90ea0eb766c74874eaec6d322f60e0')]:
 p=Path('/run/systemd/system')/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
 r=subprocess.run(['systemctl','show',name,'--property=ActiveState,MainPID,ControlPID,NRestarts,NeedDaemonReload'],capture_output=True,text=True,check=True,timeout=10)
 assert dict(row.split('=',1) for row in r.stdout.strip().splitlines())==dict(ActiveState='inactive',MainPID='0',ControlPID='0',NRestarts='0',NeedDaemonReload='no')
requested=datetime.datetime.now(datetime.timezone.utc).isoformat();mono=time.monotonic_ns()
subprocess.run(['systemctl','start','--no-block','cpu-prefetch-s180-operator-2.service'],capture_output=True,check=True,timeout=30)
r=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-2.service','--property=ActiveState,SubState,MainPID,ControlPID,NRestarts,InvocationID'],capture_output=True,text=True,check=True,timeout=10)
print(json.dumps(dict(status='D367_ONE_START_REQUEST_SENT',requested_at_utc=requested,requested_at_monotonic_ns=mono,
 actual_unit=dict(row.split('=',1) for row in r.stdout.strip().splitlines()),estimated_elapsed_seconds_range=[43200,50400],
 automatic_retry=False,source_generation_authorized=False,measurement_captures_planned=180,window_started_observation_pending=True),sort_keys=True,indent=2))
