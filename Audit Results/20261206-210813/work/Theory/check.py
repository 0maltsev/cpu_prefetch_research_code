from pathlib import Path
import csv, json, math, statistics as st, hashlib, re
from collections import defaultdict, Counter
from fractions import Fraction as F
from itertools import product
import numpy as np
W=Path(__file__).parent
repo=Path('/home/omaltsev/research/cpu_prefetch_research_code')
paper=repo.parent/'cpu_prefetch_research_paper/paper'
ev=repo/'docs/evidence/stage18/D532-RETAINED-20261206-01/article'
manifest=(W.parent.parent/'manifest.md').read_text()
pins={}
for name,sz,sha in re.findall(r'^- (\S+) (\d+) bytes ([0-9a-f]{64})$',manifest,re.M):
 p=next(x for x in (paper/name,paper/'sections'/name,paper/'figures'/name,ev/name) if x.is_file())
 assert p.stat().st_size==int(sz) and hashlib.sha256(p.read_bytes()).hexdigest()==sha
 pins[name]=sha
print('Pins verified',len(pins))
tex=(paper/'dissertation.tex').read_text()
src=tex+'\n'+'\n'.join((paper/(x+'.tex')).read_text() for x in re.findall(r'\\input\{(.*?)\}',tex))
print('Active source environments',Counter(re.findall(r'\\begin\{(equation|align|theorem|lemma|proof|proposition|corollary)\}',src)))
print('equation numbers',re.findall(r'\((\d+)\)\s*$',(W/'paper.txt').read_text(),re.M))
rows=list(csv.DictReader((ev/'observations.csv').open()))
valid=[r for r in rows if r['status']!='UNCOLLECTED']
keys=('requested_hardware_state','package','placement','working_set_class','load_level')
def settings(r):return tuple(r[k] for k in keys)
for block in sorted(set(r['block'] for r in rows)):
 s=[r for r in valid if r['block']==block]
 print(block,len(s),len({settings(r) for r in s}),[st.median(int(r[k]) for r in s)/1e6 for k in ('p50_ps','p99_ps','p999_ps')], [f(int(r['p999_ps']) for r in s)/1e6 for f in (min,max)])
print('offered accepted full',*[sum(int(r[k]) for r in valid) for k in ('offered','accepted','full')])
assert all(int(r['offered'])==int(r['accepted'])+int(r['full']) for r in valid)
print('special', [(i,rows[i]['full'],rows[i]['p999_ps']) for i in (11,314,353)], 'fold',F(int(rows[314]['p999_ps']),int(rows[11]['p999_ps'])))
ne=[F(r['effective_count']) for r in valid]
print('effective', min(map(float,ne)),max(map(float,ne)),sum(n<200000 for n in ne))
rat=list(csv.DictReader((ev/'within-block-ratios.csv').open()))
ratios=defaultdict(dict)
hs=defaultdict(list)
for z in rat:
 a,b=[rows[int(z[k])] for k in ('ordinal','baseline_ordinal')]
 assert a['block']==b['block'] and settings(a)[2:]==settings(b)[2:]
 if z['contrast']=='hardware':
  assert a['package']==b['package'] and a[keys[0]]=='H1' and b[keys[0]]=='H0'
  key=('H',a['package'],*settings(a)[2:])
 else:
  assert a[keys[0]]==b[keys[0]] and a['package'][0]==b['package'][0] and b['package'][1]=='0'
  key=(a['package'],a[keys[0]],*settings(a)[2:])
 if a in valid and b in valid:
  for k in ('p50_ps','p99_ps','p999_ps'):assert F(z[k+'_ratio'])==F(int(a[k]),int(b[k]))
  val=F(z['p999_ps_ratio'])
  ratios[(a['block'],key[0])][key]=val
  if key[0]=='H':hs[(a['block'],a['placement'])].append(val)
 else:assert not z['p999_ps_ratio']
for typ in ('H','R1','R2','L1'):
 a,b=[ratios[(f'S18-DEMO-00{x}',typ)] for x in (1,2)]
 print(typ,len(a),len(b),float(st.median(a.values())),float(st.median(b.values())),sum((a[k]-1)*(b[k]-1)<0 for k in a.keys()&b.keys()))
print('placement',[(k,len(v),float(st.median(v))) for k,v in sorted(hs.items())])
Z=[]
for g,h,p,w,a in product(range(5),[-.5,.5],[-1,1],range(3),range(3)):
 q=int(g in (3,4)); s=[int(g==j) for j in (1,2,4)]
 ctx=[p,*([1,0] if w==0 else [0,1] if w==1 else [-1,-1]),*([1,0] if a==0 else [0,1] if a==1 else [-1,-1])]
 Z.append([1,q,h,*s,*ctx,*[q*v for v in ctx],h*q,*[h*i for i in s],*[h*v for v in ctx],*[i*v for i in s for v in ctx]])
print('fixed columns',np.shape(Z),'rank',np.linalg.matrix_rank(Z))
dist={k:F(math.comb(8,k)*7**(8-k),8**8) for k in range(9)}
def q95(pairs):
 c=0
 for v,w in sorted(pairs):
  c+=w
  if c>=F(95,100):return v
print('H3 unscaled printed vs inverted critical',q95([(F(1-k,8),p) for k,p in dist.items()]),q95([(F(k-1,8),p) for k,p in dist.items()]))
print('D036 optimistic n',math.ceil(math.log(18000)/(2*((1-.95)/3600)**2)))
clock=json.loads((ev/'clock-qualification.json').read_text())['clock_evidence']
for place,item in clock['pair_outcomes'].items():
 widths=[w['width_picoseconds'] for direction in item['cross_core_observations'].values() for w in direction['windows']]
 print('clock',place,'widths in ns',min(widths)/1000,max(widths)/1000)
assert settings(rows[11])==settings(rows[314])
assert all(r['requested_hardware_state']=='H1' and r['block']=='S18-DEMO-002' for r in rows if r['status']=='UNCOLLECTED')
assert all(r['effective_count_status']=='DEFINED' and r['primary_200000_gate']=='FAIL' for r in valid)
