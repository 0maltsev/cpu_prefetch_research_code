"""Read-only historical-schema repair evidence."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())
for r in v['files']:
 raw=subprocess.check_output(['git','show',a.revision+':'+r['path']],cwd=root) if a.revision else (root/r['path']).read_bytes()
 assert len(raw)==r['size_bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
for name in ('debug.log','demo-debug.log'):
 s=(home/name).read_text();assert 'Ran 16 tests' in s and '\nOK\n' in s
assert v['production_changed'] is False and v['scientific_measurements']==0
print(json.dumps(dict(status=v['status'],authority_cases=16,demo_compatibility_cases=16)))
