from pathlib import Path
import subprocess,json,time,datetime,os,hashlib
r=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d386-1')
now=time.time_ns();mono=time.monotonic_ns();out=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),observed_realtime_ns=now,observed_monotonic_ns=mono,root_exists=r.exists())
units={}
for unit in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service','cpu-prefetch-s180-operator-11.service','cpu-prefetch-s180-exit-11.service','cpu-prefetch-s180-operator-10.service','cpu-prefetch-s180-exit-10.service','cpu-prefetch-s180-operator-9.service','cpu-prefetch-s180-exit-9.service','cpu-prefetch-s180-operator-8.service','cpu-prefetch-s180-operator-7.service','cpu-prefetch-s180-operator-6.service','cpu-prefetch-s180-operator-5.service','cpu-prefetch-s180-operator-4.service','cpu-prefetch-s180-operator-3.service','cpu-prefetch-s180-operator-2.service','cpu-prefetch-s180-operator-1.service'):
 p=subprocess.run(['systemctl','show',unit,'--property=ActiveState,SubState,MainPID,ControlPID,NRestarts,Result,ExecMainStatus,InvocationID,ActiveEnterTimestampMonotonic,ExecMainStartTimestampMonotonic,RuntimeMaxUSec'],capture_output=True,text=True,check=True,timeout=10)
 units[unit]=dict(row.split('=',1) for row in p.stdout.strip().splitlines())
out['units']=units
names=('controller-intent.json','pre-hardware-state.json','hardware-preparation-intent.json','namespace/intent.json','namespace/reuse-intent.json','namespace/source-binding.json','source-author/intent.json','source-author/plan.json','source-author/plan-preparation.json','namespace/ready.json','source-author/completion.json','controller-failure.json','namespace/failure.json','source-author/failure.json','admission-complete.json','controller-handoff.json','compaction/owner.json','isolation')
out['exists']={name:os.path.lexists(r/name) for name in names}
out['failures']={}
for name in ('controller-failure.json','namespace/failure.json','source-author/failure.json'):
 p=r/name
 if p.is_file():
  assert p.stat().st_size<=65536;out['failures'][name]=json.loads(p.read_bytes())
if (r/'controller-intent.json').is_file():
 intent=json.loads((r/'controller-intent.json').read_bytes());out['controller_intent']=intent;window=intent['window_binding']
 out['deadline_estimated_utc_from_current_clock']=datetime.datetime.fromtimestamp((now+window['end_monotonic_ns']-mono)/10**9,datetime.timezone.utc).isoformat()
if (r/'namespace/reuse-intent.json').is_file():
 v=json.loads((r/'namespace/reuse-intent.json').read_bytes());out['retained_verification_intent']=v
 out['verification_deadline_estimated_utc_from_current_clock']=datetime.datetime.fromtimestamp((now+v['deadline_monotonic_ns']-mono)/10**9,datetime.timezone.utc).isoformat()
if (r/'source-author/intent.json').is_file():out['source_author_intent']=json.loads((r/'source-author/intent.json').read_bytes())
if (r/'namespace/ready.json').is_file():out['namespace_ready']=json.loads((r/'namespace/ready.json').read_bytes())
if (r/'source-author/completion.json').is_file():out['source_completion']=json.loads((r/'source-author/completion.json').read_bytes())
if units['cpu-prefetch-s180-operator-12.service']['ActiveState']=='failed':
 p=subprocess.run(['journalctl','-u','cpu-prefetch-s180-operator-12.service','--no-pager','-n','100','-o','short-iso'],capture_output=True,text=True,check=True,timeout=10);out['journal_tail']=p.stdout[-30000:]
print(json.dumps(out,sort_keys=True,indent=2))
