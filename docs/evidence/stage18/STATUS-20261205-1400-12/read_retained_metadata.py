import json,shutil,stat,datetime
from pathlib import Path
r=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12');c=json.loads((r/'native/s18-e0-checkpoint.json').read_bytes());rows=[]
for a in c['verified_capture_artifacts']:
 p=r/'native'/a['file_name'];s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size==a['size_bytes'];rows.append(dict(file_name=p.name,size_bytes=s.st_size,links=s.st_nlink,uid=s.st_uid))
p=Path('/opt/cpu-prefetch-stage18-demo-12/source/config/stage18/candidates/demo360-restart12-20261205/service-plan.json');plan=json.loads(p.read_bytes());a=plan['analysis'];assert a['maximum_checkpoint_bytes']==16777216 and a['maximum_metadata_bytes']==8388608
print(json.dumps(dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_files=rows,raw_total_bytes=sum(x['size_bytes'] for x in rows),free_bytes=shutil.disk_usage(r).free,analysis_limits=a,raw_payloads_read=False,raw_hashes_recomputed=False),indent=2,sort_keys=True))
