from pathlib import Path
import json,datetime,hashlib
program=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1');family='bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6';work=program/'working'/family
out=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),family_id=family,raw_payload_read=False)
last=sorted((program/'ledger').iterdir());out['ledger_count']=len(last);out['last_ledger_name']=last[-1].name
out['codec_records']=[]
for p in last[-300:]:
 d=json.loads(p.read_bytes())
 if d['kind']=='CODEC_RESULT' and family+':s180-e178-' in (d.get('artifact_id') or ''):out['codec_records'].append(d)
out['captures']=[]
for ordinal in (0,175,176,177,178):
 base=f's180-e{ordinal}';row=dict(ordinal=ordinal)
 for key,p in [('attempt',work/(base+'-attempt.json')),('checkpoint',work/(base+'-checkpoint.json')),('custody',work/(base+'-archive-custody.json')),('parent',program/'metadata'/f's180-parent-{family}-e{ordinal}.json')]:
  raw=p.read_bytes();s=p.stat();d=json.loads(raw);row[key]=dict(file_name=p.name,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mtime_ns=s.st_mtime_ns)
  if key=='attempt':row[key]['document']=d
  if key=='checkpoint':row[key].update(native_complete=d['native_complete'],raw_artifacts=d['artifacts'])
  if key=='parent':row[key]['platform_guard']=d.get('platform_guard')
 out['captures'].append(row)
print(json.dumps(out,sort_keys=True,indent=2))
