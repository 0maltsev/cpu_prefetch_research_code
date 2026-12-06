from pathlib import Path
import json,datetime,time,os
root=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d383-1');program=root.parents[1]/'local-authoring-cpuprefetchv5-23/formal-archive-program-1'
f='8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d'
now=time.time_ns();mono=time.monotonic_ns()
out=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),observed_realtime_ns=now,observed_monotonic_ns=mono,documents={})
for p in (root/'compaction/guard/intent.json',program/'working'/f/'s180-e0-checkpoint.json',program/'working'/f/'s180-e0-attempt.json'):
 raw=p.read_bytes();assert len(raw)<=65536;out['documents'][str(p)]=json.loads(raw)
out['family_metadata']=[dict(name=p.name,size_bytes=p.stat().st_size) for p in sorted((program/'metadata').iterdir()) if f in p.name][:120]
out['current_compaction']=Path('/proc/sys/vm/compaction_proactiveness').read_text().strip()
out['cgroup_root']={n:(Path('/sys/fs/cgroup')/n).read_text().strip() for n in ('cgroup.subtree_control','cpuset.cpus.effective','cpuset.cpus.isolated','cpuset.mems.effective')}
plan=json.loads((root/'source-author/plan.json').read_bytes());out['first_execution_budget']=plan['captures'][0]['execution_budget'];out['first_setting']=plan['captures'][0]
print(json.dumps(out,sort_keys=True,indent=2))
