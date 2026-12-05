import json,os,hashlib,subprocess
from pathlib import Path
stage=Path('/home/omaltsev/stage18-software-preparation/operator-d529-20261205-12');d=stage/'failed-check-01';v=json.loads((d/'repair.json').read_bytes());before=json.loads((d/'before.json').read_bytes());unit=Path('/run/systemd/system/cpu-prefetch-stage18-demo-operator-12.service');installation=json.loads((stage/'installation.json').read_bytes())
assert unit.read_text()==installation['units'][unit.name] and hashlib.sha256(unit.read_bytes()).hexdigest()==before['unit_sha256']
with (d/'unit-check.service').open('xb') as f:f.write(unit.read_bytes());f.flush();os.fsync(f.fileno())
for n,digest in v['original_receipt_hashes'].items():assert hashlib.sha256((d/n).read_bytes()).hexdigest()==digest and not (stage/n).exists()
assert not any((stage/n).exists() for n in ('run-started.json','run-start-attempt.json','run-unit.json','successful-check.json'))
active=[]
for x in Path('/proc').iterdir():
 if x.name.isdigit():
  try:p=(x/'exe').resolve(strict=True)
  except (FileNotFoundError,PermissionError,ProcessLookupError):continue
  if p.name=='perf' or p.name in ('runtime12-q15-fault-diagnostic','runtime12-q15-fault-diagnostic-after','d529-raw-clock-diagnostic'):active.append(dict(pid=int(x.name),exe=str(p)))
assert not active,active
for p in d.iterdir():
 if p.is_file():
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);os.fsync(fd);os.close(fd)
for p in (d,stage):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
source=Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7');assert source.stat().st_nlink==1 and hashlib.sha256(source.read_bytes()).hexdigest()==v['source_after']['sha256']
print(json.dumps(dict(status='FAILED_CHECK_DURABLY_PRESERVED_DIAGNOSTICS_QUIESCENT',failed_check_invocation=v['failed_check_invocation'],preserved_files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in d.iterdir() if p.is_file()},source_links=1,production_bytes_changed=False),indent=2,sort_keys=True))
