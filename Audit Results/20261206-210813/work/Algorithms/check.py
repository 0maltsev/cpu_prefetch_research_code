from pathlib import Path
import csv, json, hashlib, re, math
from fractions import Fraction as F
from collections import defaultdict, Counter
from statistics import median
from itertools import product
import numpy as np
W=Path(__file__).parent
P=Path('/home/omaltsev/research/cpu_prefetch_research_paper/paper')
C=Path('/home/omaltsev/research/cpu_prefetch_research_code')
E=C/'docs/evidence/stage18/D532-RETAINED-20261206-01/article'
registry={}
for line in (W.parents[1]/'manifest.md').read_text().splitlines():
 m=re.fullmatch(r'- (\S+) (\d+) bytes ([a-f0-9]{64})',line)
 if m:
  name,size,h=m.groups()
  f=next(x for d in (P,P/'sections',P/'figures',E) if (x:=d/name).exists())
  raw=f.read_bytes(); assert len(raw)==int(size) and hashlib.sha256(raw).hexdigest()==h
  registry[name]=h
print('Verified manifest files',len(registry))
def read(name): return list(csv.DictReader((E/name).open()))
obs=read('observations.csv'); pair=read('within-block-ratios.csv')
factors='block requested_hardware_state package placement working_set_class load_level'.split()
rows={tuple(r[k] for k in factors):r for r in obs}; assert len(rows)==len(obs)==360
signed=defaultdict(dict); expected={}
for key,r in rows.items():
 b,h,g,*ctx=key
 for kind,h0,g0 in ([('hardware','H0',g)] if h=='H1' else [])+([('software',h,g[0]+'0')] if g in ('R1','R2','L1') else []):
  a=rows[b,h0,g0,*ctx]; expected[kind,r['ordinal'],a['ordinal']]=(r,a)
assert len(pair)==len(expected)==396
seen=set(); placements=defaultdict(list); perblock=defaultdict(list)
for row in pair:
 k=row['contrast'],row['ordinal'],row['baseline_ordinal']; assert k not in seen; seen.add(k)
 r,a=expected[k]; assert (r['status'],a['status'])==(row['status'],row['baseline_status'])
 for q in ('p50_ps','p99_ps','p999_ps'):
  v=row[q+'_ratio']
  if r[q] and a[q]: assert F(v)==F(int(r[q]),int(a[q]))
  else: assert v==''
 if v:
  f=F(v); group='hardware' if k[0]=='hardware' else r['package']
  s=(group,*[r[z] for z in factors[1:]])
  signed[s][r['block']]=f
  perblock[group,r['block']].append(f)
  if group=='hardware': placements[r['placement'],r['block']].append(f)
assert seen==expected.keys()
print('Matched and reversed',Counter(k[0] for k,v in signed.items() if len(v)==2),Counter(k[0] for k,v in signed.items() if len(v)==2 and math.prod(x-1 for x in v.values())<0))
for k,vs in sorted((placements|perblock).items()):print(k,len(vs),float(median(vs)))
m=[r for r in obs if r['p999_ps']]; assert all(0<F(r['effective_count'])<200000 and int(r['accepted'])+int(r['full'])==int(r['offered']) for r in m)
for b in sorted({r['block'] for r in m}):
 rr=[r for r in m if r['block']==b]
 print(b,len(rr),[float(median(int(r[q]) for r in rr))/1e6 for q in ('p50_ps','p99_ps','p999_ps')],min(int(r['p999_ps']) for r in rr)/1e6,max(int(r['p999_ps']) for r in rr)/1e6)
print('Exposure', [sum(int(r[q]) for r in m) for q in ('offered','accepted','full')])
print('ESS range', min(float(F(r['effective_count'])) for r in m),max(float(F(r['effective_count'])) for r in m))
B=[]
for g,h,p,w,a in product(range(5),[-.5,.5],[-1,1],range(3),range(3)):
 q=int(g>=3); x=[int(g==i) for i in [1,2,4]]
 t=[p,*[int(w==i)-int(w==2) for i in range(2)],*[int(a==i)-int(a==2) for i in range(2)]]
 B.append([1,q,h,*x,*t,*[q*z for z in t],q*h,*[h*z for z in x],*[h*z for z in t],*[v*z for v in x for z in t]])
print('Eq18 matrix shape & rank',np.shape(B),np.linalg.matrix_rank(B))
for sign in [1,-1]:
 probs=sorted((sign*F(1-k,8),F(math.comb(8,k)*7**(8-k),8**8)) for k in range(9))
 c=0
 for x,p in probs:
  c+=p
  if c>=F(95,100): print('H3 empirical centered 95th',sign,x);break
