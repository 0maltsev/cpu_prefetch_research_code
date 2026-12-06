"""Read runtime12 control metadata only; never change live research state."""
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

root=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12')
operator='cpu-prefetch-stage18-demo-operator-12.service'
invocation='1bf088adddde4a46b369cc3661d576fe'

def command(argv):
    result=subprocess.run(argv,capture_output=True,text=True,timeout=20)
    assert len(result.stdout)<=1024**2 and len(result.stderr)<=65536
    return dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)

unit=command(['systemctl','show',operator,'--property=ActiveState,SubState,MainPID,ControlPID,Result,ExecMainStatus,InvocationID,ExecMainStartTimestamp,ExecMainExitTimestamp,ControlGroup,Restart'])
fields=dict(line.split('=',1) for line in unit['stdout'].splitlines())
assert fields['InvocationID']==invocation,'Wrong runtime12 invocation'
controller=root/'controller';native=root/'native';store=root/'store'
report=dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),invocation=invocation,unit=unit,
    campaign_entries=sorted(p.name for p in root.iterdir()),records={},
    execution_admission_exists=(root/'execution-admission.json').exists(),
    native_entries=sorted(p.name for p in native.iterdir()) if native.exists() else [],
    captures=sorted((int(m.group(1)) for p in controller.iterdir()
        if (m:=re.fullmatch(r'capture-(\d+)\.json',p.name))),key=int) if controller.exists() else [],
    store_counts={kind:sum(1 for _ in (store/kind).iterdir()) if (store/kind).exists() else 0
        for kind in ('manifests','receipts','release-intents','release-receipts')},
    service_cgroup_exists=Path('/sys/fs/cgroup/'+operator).exists(),
    recovery_cgroup_exists=Path('/sys/fs/cgroup/cpu-prefetch-recovery-stage18-demo-12.service').exists(),
    compaction_control=Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip(),
    compaction_lease_bytes=Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size,
    root_isolated=Path('/sys/fs/cgroup/cpuset.cpus.isolated').read_text(),
    journal=command(['journalctl','_SYSTEMD_INVOCATION_ID='+invocation,'-n','45','--no-pager','-o','short-iso']))
names=('sources/preparation.json','sources/author-complete.json','sources/failure.json','sources/verified-bank.json','clock-qualification/completion.json',
    'clock-qualification/failure.json','clock-qualification/near/result.json','clock-qualification/far/result.json',
    'q15-qualification/terminal.json','execution-admission.json','controller/terminal.json',
    'controller/completion-failure.json','platform/normal-restoration.json','platform/normal-platform.json','isolation/normal-restoration.json','final/terminal.json','exit/preparation.json','exit/completion.json','controller/grant-sent.json','native/s18-e0-checkpoint.json','native/s18-e0-native-record.json','native/s18-native-session-ledger.json')
for name in names:
    path=root/name
    if path.exists():
        raw=path.read_bytes();assert len(raw)<=512*1024
        report['records'][name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),record=json.loads(raw))
if report['captures']:
    name='controller/capture-'+str(report['captures'][-1])+'.json';raw=(root/name).read_bytes()
    assert len(raw)<=512*1024
    report['records'][name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),record=json.loads(raw))
print(json.dumps(report,sort_keys=True,indent=2))
