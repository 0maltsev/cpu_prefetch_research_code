from pathlib import Path
import json,os,time,datetime,hashlib,subprocess
base=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32')
r=base/'s180-d381-1'
out={'observed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'observed_realtime_ns':time.time_ns(),'observed_monotonic_ns':time.monotonic_ns()}
p=Path('/proc/448778/stat')
if p.exists():
 fields=p.read_text().rsplit(')',1)[1].split()
 out['process']={'pid':448778,'state':fields[0],'user_ticks':int(fields[11]),'system_ticks':int(fields[12]),'start_ticks':int(fields[19]),'rss_pages':int(fields[21]),'clock_ticks_per_second':os.sysconf('SC_CLK_TCK'),'page_bytes':os.sysconf('SC_PAGE_SIZE')}
 out['cgroup']=Path('/proc/448778/cgroup').read_text()
reports=sorted(base.glob('s180-history-preflight-*/stand-history.json'),key=lambda p:p.stat().st_mtime_ns,reverse=True)
if reports:
 p=reports[0];raw=p.read_bytes();doc=json.loads(raw)
 out['latest_history_report']={'path':str(p),'size_bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'summary':{k:v for k,v in doc.items() if not isinstance(v,(dict,list))}}
 out['history_top_keys']=list(doc)
for name in ('namespace/intent.json','namespace/reuse-intent.json','source-author/intent.json','source-author/plan-preparation.json'):
 p=r/name
 if p.is_file() and p.stat().st_size<65536:out[name]=json.loads(p.read_bytes())
print(json.dumps(out,sort_keys=True,indent=2))
