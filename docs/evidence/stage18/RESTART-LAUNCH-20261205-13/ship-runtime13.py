"""Publish the clean operator transport and check it against the release inputs."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
root=Path.cwd()
build=root/'build/stage18-retention-d531'
op=json.loads((build/'deployment-inputs.json').read_bytes())
release=root/'docs/evidence/stage18/RETENTION-D531-20261205-01/deployment'
stage='/home/omaltsev/stage18-software-preparation/operator-d531-20261205-13'
opts=['-F','/dev/null','-o','ProxyCommand=none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=12']
host='root@94.126.205.83'
inputs=[build/'source.tar.gz',*sorted(release.glob('*_d531.py'))]
assert len(inputs)==7
pin={p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in inputs}
assert pin['source.tar.gz']==op['archive_sha256']
def remote(script,*args):
 return subprocess.run(['ssh',*opts,host,shlex.join(['/usr/bin/python3.14','-I','-B','-',stage,*args])],input=script,text=True,capture_output=True,check=True)
remote("""import pathlib,sys
stage=pathlib.Path(sys.argv[1])
assert stage.is_dir() and not stage.is_symlink() and stage.stat().st_uid==0
assert all(not (stage/p).exists() for p in sys.argv[2:])
""",*pin)
subprocess.run(['scp',*opts,*map(str,inputs),host+':'+stage+'/'],check=True)
r=remote("""import hashlib,json,pathlib,sys
stage=pathlib.Path(sys.argv[1])
expected=json.loads(sys.argv[2])
for n,sha in expected.items():
 p=stage/n
 assert p.is_file() and not p.is_symlink() and p.stat().st_uid==0 and not p.stat().st_mode&0o022 and p.stat().st_nlink==1
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
print(json.dumps(expected,indent=2))
""",json.dumps(pin))
(build/'transport-readback.json').write_text(r.stdout)
print(f"Verified stand copy of {len(pin)} files on clean release {op['operator_revision']}")
