"""Preserve an unstarted partial package and its exclusive loader receipt."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

assert os.getresuid()==(0,0,0) and __debug__
stage=Path('/home/omaltsev/stage18-software-preparation/operator-d523-20261204-07')
package=Path('/opt/cpu-prefetch-stage18-demo-07')
target=Path('/opt/cpu-prefetch-stage18-demo-07-incomplete-receipt-20261204')
failed=stage/'installation-failed-custody-01'
data=Path('/var/lib/cpu-prefetch-stage18')
assert not target.exists() and not failed.exists()
assert not (stage/'installation.json').exists() and not (stage/'retained-predecessor-readonly.json').exists()
assert not (data/'stage18-demo-07').exists() and not (data/'source-admission-07.json').exists()
assert not Path('/run/cpu-prefetch-stage18-demo-operator-07').exists()
unit=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-07.service',
    '--property=LoadState,ActiveState,MainPID,ControlPID,InvocationID'],check=True,
    capture_output=True,text=True,timeout=30).stdout
assert dict(line.split('=',1) for line in unit.splitlines())==dict(
    LoadState='not-found',ActiveState='inactive',MainPID='0',ControlPID='0',InvocationID='')
raw=(package/'profile.json').read_bytes();profile=json.loads(raw)
digest=hashlib.sha256(raw).hexdigest()
assert digest=='0da1b50752494921fec73898880bf493d52a3a3edf2c2c1ee84337e79f040efd'
for row in profile['files']:
    p=package/row['path'];value=p.read_bytes()
    assert not p.is_symlink() and len(value)==row['size_bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
assert {str(p.relative_to(package)) for p in package.rglob('*') if p.is_file()}=={
    row['path'] for row in profile['files']}|{'profile.json'}
loader=stage/'private-runtime-loader.json';info=loader.lstat();loader_raw=loader.read_bytes()
assert info.st_uid==0 and not info.st_mode&0o022 and info.st_nlink==1 and not loader.is_symlink()
records=json.loads(loader_raw)
assert {r['image'] for r in records}=={'cpu_prefetch_q15_clock_qualification_tool','cpu_prefetch_runner'}
assert all(r['returncode']==0 and '/opt/cpu-prefetch-stage18-demo-07/native/runtime' in r['environment']['LD_LIBRARY_PATH'] for r in records)
failed.mkdir(mode=0o700)
loader.rename(failed/loader.name)
package.rename(target)
report=dict(status='UNSTARTED_PARTIAL_INSTALLATION_AND_RECEIPT_PRESERVED',
    package=str(target),loader_receipt=str(failed/loader.name),loader_sha256=hashlib.sha256(loader_raw).hexdigest(),
    profile_sha256=digest,profile_file_count=len(profile['files']),
    scientific_measurements=0,window_started=False,qualified_code_changed=False,
    historical_evidence_deleted=False,realtime_ns=time.time_ns())
fd=os.open(stage/'incomplete-installation-preserved.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o400)
with os.fdopen(fd,'w') as stream:
    json.dump(report,stream,sort_keys=True,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
for p in (stage,failed,target.parent):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
print(json.dumps(report))
