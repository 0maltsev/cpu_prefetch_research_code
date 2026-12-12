"""Independent report-level replay. Run in pinned code repo. No stand calls."""
import csv, hashlib, itertools, json, os, platform, re, subprocess, sys
from pathlib import Path
from statistics import median
from fractions import Fraction as F
from collections import defaultdict, Counter
from datetime import datetime, timezone
from time import perf_counter
t=perf_counter()
W=Path(__file__).resolve().parent
P=Path('../cpu_prefetch_research_paper/paper').resolve()
E=Path('docs/evidence/stage18/D532-RETAINED-20261206-01/article')
C=Path('config/stage18/candidates/demo360-d532-20261205')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def csvrows(p):return list(csv.DictReader(p.open()))
print('time UTC',datetime.now(timezone.utc).isoformat(),'interpreter',sys.executable,sys.version,'platform',platform.platform(),platform.machine())
m=(W.parents[1]/'manifest.md').read_text()
files={p.name:p for d in (P,P/'sections',P/'figures',E) for p in d.iterdir() if p.is_file()}
for name,size,digest in re.findall(r'^- (\S+) (\d+) bytes ([0-9a-f]{64})$',m,re.M):
 p=files[name];assert int(size)==p.stat().st_size and sha(p)==digest;print('pin',name,size,digest)
for repo in (P,Path.cwd()):
 head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip();assert head in m;print('HEAD',repo,head)
obs=csvrows(E/'observations.csv');ratio=csvrows(E/'within-block-ratios.csv')
decl=read(C/'declaration.json'); receipt=read(E/'receipt.json')
assert sha(C/'declaration.json')==receipt['scope']['declaration_sha256']
keys=('requested_hardware_state','package','placement','working_set_class','load_level')
def key(r):return tuple(r[k] for k in ('block',*keys))
a={key(r):r for r in obs}
assert len(obs)==len(a)==360 and len({r['run_id'] for r in obs})==360
for i,(r,d) in enumerate(zip(obs,decl['captures'],strict=True)):
 assert (int(r['ordinal']),r['block'],r['run_id'],*(r[k] for k in keys))==(d['execution_ordinal'],d['block_id'],d['run_id'],*(d[k] for k in keys)) and i==int(r['ordinal'])
 assert d['warmup_ns']==5*10**9 and d['measurement_ns']==10**9
 assert (r['status']=='UNCOLLECTED')==(i>=354)
 if i>=354:assert r[keys[0]]=='H1' and all(not r[k] for k in ('offered','accepted','full','p50_ps','p99_ps','p999_ps','effective_count'))
 else:
  assert int(r['offered'])==int(r['accepted'])+int(r['full'])
  assert (int(r['full'])!=0)==(i==353)
  assert 0<F(r['effective_count'])<200000 and r['effective_count_status']=='DEFINED' and r['primary_200000_gate']==r['measurement_estimability_gate']=='FAIL'
print('schedule phases',len(decl['schedules']),'shared contexts',len(decl['shared_contexts']),'plots',[(x['block_id'],x['requested_hardware_state']) for x in decl['whole_plots']])
print('offer/accepted/FULL',*(sum(int(r[k]) for r in obs[:354]) for k in ('offered','accepted','full')))
for i in [11,314,353]:print('specific',i,key(obs[i]),*(obs[i][k] for k in ('offered','accepted','full','p999_ps')))
print('loss%',100*762/int(obs[353]['offered']))
for block,rs in itertools.groupby(obs[:354],key=lambda r:r['block']):
 rows=list(rs);q=[int(r['p999_ps']) for r in rows];print(block,len(rows),[median([int(r[k]) for r in rows])/1e6 for k in ('p50_ps','p99_ps','p999_ps')],[min(q)/1e6,max(q)/1e6])
eff=[F(r['effective_count']) for r in obs[:354]];print('all effective counts defined fail; min/max',float(min(eff)),float(max(eff)))
pairs={(r['contrast'],int(r['ordinal'])):r for r in ratio};assert len(pairs)==len(ratio)==396
used=set();groups=defaultdict(dict);place=defaultdict(list)
for (b,h,g,p,w,l),r in a.items():
 for take,h0,g0,kind,name in [(h=='H1','H0',g,'hardware','H'),(g in ('R1','R2','L1'),h,g[0]+'0','software',g)]:
  if not take:continue
  base=a[b,h0,g0,p,w,l]; idx=(kind,int(r['ordinal'])); v=pairs[idx];used.add(idx)
  assert (v['baseline_ordinal'],v['status'],v['baseline_status'])==(base['ordinal'],r['status'],base['status'])
  for k in ('p50_ps','p99_ps','p999_ps'):
   z=F(int(r[k]),int(base[k])) if r[k] and base[k] else None
   assert v[k+'_ratio']==('' if z is None else str(z))
  if z is not None:
   groups[b,name][h,g,p,w,l]=z
   if name=='H':place[b,p].append(z)
assert used==set(pairs)
for n in ('H','R1','R2','L1'):
 u,v=(groups[b,n] for b in sorted({r['block'] for r in obs})); shared=u.keys()&v.keys();print(n,'block counts and medians',len(u),float(median(u.values())),len(v),float(median(v.values())),'reversed',sum((u[x]-1)*(v[x]-1)<0 for x in shared),'/',len(shared))
for k,v in sorted(place.items()):print('placement',k,len(v),float(median(v)))
c=read(E/'clock-qualification.json');assert c['final_terminal_sha256']==receipt['final_terminal_sha256']
e=c['clock_evidence'];assert e['clock_policy']==read(C/'service-plan.json')['clock_policy']
for place,v in e['pair_outcomes'].items():
 for who,y in v['per_core_observations'].items():
  assert y['delta_count']==10**7 and y['regression_count']==0 and y['strict_passed'] and all(y[k]<=lim for k,lim in e['clock_policy']['strict_per_core_policy_limits'].items())
 width=[]
 for x in v['cross_core_observations'].values():
  assert x['exchange_count_per_window']==100000 and x['causal_regressions']==0
  for z in x['windows']:
   assert z['upper_picoseconds']-z['lower_picoseconds']==z['width_picoseconds'] and z['interval_nonempty']
   width.append(z['width_picoseconds'])
 print('clock',place,min(width)/1000,max(width)/1000,v['strict_pair_passed'],v['selected_pair_passed'])
print('elapsed seconds',perf_counter()-t)
