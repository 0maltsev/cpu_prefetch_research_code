from pathlib import Path
import datetime,json,os,re,subprocess,time
r=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d385-1')
def load(p,limit=262144):
 raw=p.read_bytes();assert len(raw)<=limit;return json.loads(raw)
plan=load(r/'source-author/plan.json',4*1024**2);family=__import__('hashlib').sha256((r/'source-author/plan.json').read_bytes()).hexdigest()
program=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1');work=program/'working'/family
files=list(work.iterdir());attempts=[];custody=[];checkpoints=[]
for p in files:
 for suffix,rows in (('attempt',attempts),('archive-custody',custody),('checkpoint',checkpoints)):
  m=re.fullmatch(r's180-e(\d+)-'+suffix+r'\.json',p.name)
  if m:rows.append((int(m[1]),p))
for rows in (attempts,custody,checkpoints):rows.sort()
assert all(n==i for i,(n,p) in enumerate(attempts))
assert all(n==i for i,(n,p) in enumerate(custody))
parent=list((program/'metadata').glob('s180-parent-'+family+'-e*.json'))
now=time.time_ns();out=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),plan_sha256=family,attempts_started=len(attempts),durable_custody_receipts=len(custody),durable_parent_receipts=len(parent),checkpoint_count=len(checkpoints),native_acknowledged_lower_bound=max(0,len(attempts)-1),planned_captures=180)
if attempts:
 n,p=attempts[-1];out['latest_attempt']=load(p);row=plan['captures'][n];bp=next(v for v in plan['blueprint']['captures'] if v['execution_ordinal']==n);out['latest_setting']={k:bp[k] for k in ('execution_ordinal','cell_ordinal','package','placement','working_set_class','load_level','requested_hardware_state')}
if checkpoints:
 n,p=checkpoints[-1];doc=load(p,2*1024**2);out['latest_checkpoint_native_complete']=doc['native_complete']
if custody:
 n,p=custody[-1];doc=load(p);out['latest_custody_summary']={k:doc[k] for k in ('execution_ordinal','continuation_allowed','scientific_validity') if k in doc};out['latest_custody_seconds_ago']=(now-p.stat().st_mtime_ns)/1e9
 out['latest_custody_bytes']=p.stat().st_size
if (work/'s180-session-result.json').is_file():out['native_session_result']=load(work/'s180-session-result.json',4*1024**2)
for name in ('q15-qualification/terminal.json','clock-qualification/completion.json'):
 doc=load(r/name);out[name]={k:doc[k] for k in ('status','failure','automatic_retries','clock_and_q15_evidence_complete','clock_pairs_qualified','completed_monotonic_ns') if k in doc}
terminal=program/'metadata'/('s180-launch-terminal-'+family+'.json')
if terminal.is_file():out['launch_terminal']=load(terminal)
if (r/'analysis').is_dir():out['analysis_files']=[p.name for p in (r/'analysis').iterdir()]
print(json.dumps(out,sort_keys=True,indent=2))
