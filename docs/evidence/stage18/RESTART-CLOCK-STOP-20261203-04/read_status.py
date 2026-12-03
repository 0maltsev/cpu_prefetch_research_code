"""Read bounded runtime04 status and retained control records; change nothing."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

root = Path('/var/lib/cpu-prefetch-stage18/stage18-demo-04')


def command(argv):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=30)
    assert len(result.stdout) < 1024 * 1024 and len(result.stderr) < 65536
    return dict(returncode=result.returncode, stdout=result.stdout, stderr=result.stderr)


def unit(name):
    return command(['systemctl', 'show', name,
        '--property=ActiveState,SubState,MainPID,ControlPID,Result,ExecMainStatus,InvocationID,ExecMainStartTimestamp,ExecMainExitTimestamp,ExecStopPost,ControlGroup,Restart'])


report = dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    unit=unit('cpu-prefetch-stage18-demo-operator-04.service'),
    observer=unit('cpu-prefetch-stage18-demo-exit-04.service'), records={}, decoded_console={},
    source_bank_files=len(list((root/'sources/bank').iterdir())),
    execution_admission_exists=(root/'execution-admission.json').exists(),
    q15_exists=(root/'q15-qualification').exists(),
    campaign_entries=sorted(p.name for p in root.iterdir()),
    native_exists=(root/'native').exists(),
    native_entries=sorted(p.name for p in (root/'native').iterdir()) if (root/'native').exists() else [],
    service_cgroup_exists=Path('/sys/fs/cgroup/cpu-prefetch-stage18-demo-operator-04.service').exists(),
    recovery_cgroup_exists=Path('/sys/fs/cgroup/cpu-prefetch-recovery-stage18-demo-04.service').exists(),
    compaction_control=Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip(),
    compaction_lease_bytes=Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size,
    root_isolated=Path('/sys/fs/cgroup/cpuset.cpus.isolated').read_text(),
    journal=command(['journalctl','_SYSTEMD_INVOCATION_ID=24e8c0dc63a14b4695ddfef4d9edf325',
                     '-n','90','--no-pager','-o','short-iso']))
names=('sources/failure.json','sources/verified-bank.json','clock-qualification/attempt.json',
       'clock-qualification/failure.json','clock-qualification/near/result.json',
       'clock-qualification/far/result.json','platform/normal-restoration.json',
       'isolation/restoration.json','isolation/demo-isolation-restoration.json')
for name in names:
    path=root/name
    if not path.exists():continue
    raw=path.read_bytes();assert len(raw)<512*1024
    value=json.loads(raw)
    report['records'][name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),record=value)
    if 'console_hex' in value:
        report['decoded_console'][name]=bytes.fromhex(value['console_hex']).decode()
print(json.dumps(report,sort_keys=True,indent=2))
