from pathlib import Path
import json,hashlib,datetime
base=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32')
reports=sorted(base.glob('s180-history-preflight-*/stand-history.json'),key=lambda p:p.stat().st_mtime_ns,reverse=True)
x={'observed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'new_run_root_exists':(base/'s180-d381-1').exists()}
if reports:
 p=reports[0];raw=p.read_bytes();d=json.loads(raw)
 x.update(path=str(p),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),reported_at_utc=d['observed_at_utc'],status=d['status'],checked_files=d['checked_files'],errors=d['errors'],collisions=len(d['matches']),retained_originals=len(d.get('retained_s180_history_reviews',[])))
print(json.dumps(x,sort_keys=True,indent=2))
