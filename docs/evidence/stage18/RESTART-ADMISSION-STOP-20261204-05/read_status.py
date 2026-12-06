"""Read runtime05 control evidence without changing or admitting research."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

root=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-05')
operator='cpu-prefetch-stage18-demo-operator-05.service'
invocation='d8465fe54c6a4849be305ce384a5e048'


def command(argv):
    result=subprocess.run(argv,capture_output=True,text=True,timeout=30)
    assert len(result.stdout)<1024**2 and len(result.stderr)<65536
    return dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)


def unit(name):
    return command(['systemctl','show',name,
        '--property=ActiveState,SubState,MainPID,ControlPID,Result,ExecMainStatus,InvocationID,ExecMainStartTimestamp,ExecMainExitTimestamp,ExecStopPost,ControlGroup,Restart'])


observed=unit(operator)
fields=dict(line.split('=',1) for line in observed['stdout'].splitlines())
assert fields['InvocationID']==invocation
report=dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    invocation=invocation,unit=observed,observer=unit('cpu-prefetch-stage18-demo-exit-05.service'),
    records={},decoded_console={},campaign_entries=sorted(p.name for p in root.iterdir()),
    source_bank_files=len(list((root/'sources/bank').iterdir())),
    execution_admission_exists=(root/'execution-admission.json').exists(),
    native_entries=sorted(p.name for p in (root/'native').iterdir()),
    service_cgroup_exists=Path('/sys/fs/cgroup/cpu-prefetch-stage18-demo-operator-05.service').exists(),
    recovery_cgroup_exists=Path('/sys/fs/cgroup/cpu-prefetch-recovery-stage18-demo-05.service').exists(),
    compaction_control=Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip(),
    compaction_lease_bytes=Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size,
    root_isolated=Path('/sys/fs/cgroup/cpuset.cpus.isolated').read_text(),
    journal=command(['journalctl','_SYSTEMD_INVOCATION_ID='+invocation,'-n','90','--no-pager','-o','short-iso']),
    stop_journal=command(['journalctl','-u',operator,'--since','2026-12-04 00:55:30',
        '--until','2026-12-04 00:56:30','-n','50','--no-pager','-o','short-iso']))
names=('sources/failure.json','sources/verified-bank.json','clock-qualification/completion.json',
    'clock-qualification/near/result.json','clock-qualification/far/result.json',
    'q15-qualification/terminal.json','platform/normal-restoration.json',
    'isolation/restoration.json','isolation/demo-isolation-restoration.json')
for name in names:
    path=root/name
    if not path.exists():continue
    raw=path.read_bytes();assert len(raw)<512*1024
    value=json.loads(raw)
    report['records'][name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),record=value)
    if 'console_hex' in value:
        report['decoded_console'][name]=bytes.fromhex(value['console_hex']).decode(errors='replace')
print(json.dumps(report,sort_keys=True,indent=2))
