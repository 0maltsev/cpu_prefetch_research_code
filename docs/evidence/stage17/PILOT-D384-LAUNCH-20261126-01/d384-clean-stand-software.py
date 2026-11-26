from pathlib import Path
import subprocess,os,stat,json,hashlib,shutil,datetime
root=Path('/tmp/cpu-prefetch-d384-software-1');fixtures={
'/tmp/cpu-prefetch-d384-channel-fixture140':'8a9d8be9c437920faabc2c3f7e6fb362560c633ff55f3ee7ef6bec4ae7e6ee85',
'/tmp/cpu-prefetch-d384-channel-fixture':'f44e57365d9d5b9e6aac63232c31923214165e9a607d140dae093342a96cb0e0'}
assert root.parent==Path('/tmp') and root.is_dir() and not root.is_symlink()
revision=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip();assert revision=='f418e006f36580fc5d7c6650bed94ba8a8fb2298'
for p in Path('/proc').iterdir():
 if not p.name.isdecimal():continue
 for name in ('exe','cwd'):
  try:target=os.readlink(p/name)
  except (FileNotFoundError,PermissionError,ProcessLookupError):continue
  assert not (target==str(root) or target.startswith(str(root)+'/') or target in fixtures),'software fixture still active'
rows=[];dirs=[];device=root.stat().st_dev
for current,subdirs,files in os.walk(root,followlinks=False):
 dirs.append(Path(current))
 for name in (*subdirs,*files):
  p=Path(current)/name;s=p.lstat();assert s.st_dev==device
  assert stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode) or stat.S_ISLNK(s.st_mode)
  if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
  rows.append(dict(path=str(p.relative_to(root)),mode=s.st_mode,size_bytes=s.st_size))
  assert len(rows)<20000
extra=[]
for name,digest in fixtures.items():
 p=Path(name);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==0
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
 extra.append(dict(path=name,size_bytes=s.st_size,sha256=digest))
for p in dirs:p.chmod(0o700)
shutil.rmtree(root)
for row in extra:Path(row['path']).unlink()
assert not root.exists() and not any(Path(name).exists() for name in fixtures)
print(json.dumps(dict(status='VERIFIED_TEMPORARY_SOFTWARE_REMOVED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),software_root=str(root),source_revision=revision,objects=len(rows),inventory_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest(),logical_bytes=sum(r['size_bytes'] for r in rows),fixtures=extra,research_raw_deleted=False,original_evidence_deleted=False),sort_keys=True,indent=2))
