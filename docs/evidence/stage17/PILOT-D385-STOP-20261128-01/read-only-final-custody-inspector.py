from pathlib import Path
import hashlib,json,datetime
root=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1');family='bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6';work=root/'working'/family
paths=[work/'s180-e178-checkpoint.json',work/'s180-e178-archive-custody.json',root/'metadata'/('s180-parent-'+family+'-e178.json')]
rows={}
for p in paths:
 raw=p.read_bytes();assert len(raw)<262144;rows[p.name]=dict(path=str(p),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),document=json.loads(raw))
print(json.dumps(dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=rows,raw_payload_read=False),sort_keys=True,indent=2))
