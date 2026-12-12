"""Read-only report-level audit, run with Python 3 from any directory."""
from pathlib import Path
import csv, json, hashlib, re
from collections import Counter, defaultdict
from statistics import median
from fractions import Fraction as F
work=Path(__file__).resolve().parent
repo=Path('/home/omaltsev/research/cpu_prefetch_research_code')
paper=repo.with_name('cpu_prefetch_research_paper')/'paper'
ev=repo/'docs/evidence/stage18/D532-RETAINED-20261206-01/article'
manifest=(work.parents[1]/'manifest.md').read_text()
for name,size,digest in re.findall(r'^- (\S+) (\d+) bytes ([a-f0-9]{64})$',manifest,re.M):
    paths=[k/name for k in (paper,paper/'sections',paper/'figures',ev) if (k/name).exists()]
    assert len(paths)==1
    data=paths[0].read_bytes()
    assert len(data)==int(size) and hashlib.sha256(data).hexdigest()==digest
    print('PIN',name,digest)
rows=list(csv.DictReader((ev/'observations.csv').open()))
pairs=list(csv.DictReader((ev/'within-block-ratios.csv').open()))
dec=json.loads((repo/'config/stage18/candidates/demo360-d532-20261205/declaration.json').read_bytes())
receipt=json.loads((ev/'receipt.json').read_bytes())
assert hashlib.sha256((repo/'config/stage18/candidates/demo360-d532-20261205/declaration.json').read_bytes()).hexdigest()==receipt['scope']['declaration_sha256']
metrics=['p50_ps','p99_ps','p999_ps']
fields=['requested_hardware_state','package','placement','working_set_class','load_level']
design={}
ids=[]
for i,(r,c) in enumerate(zip(rows,dec['captures'],strict=True)):
    assert int(r['ordinal'])==i==c['execution_ordinal'] and r['block']==c['block_id'] and r['run_id']==c['run_id']
    assert all(r[k]==c[k] for k in fields)
    assert c['measurement_ns']==10**9 and c['warmup_ns']==5*10**9
    ids.append(r['run_id'])
    key=tuple(r[k] for k in fields)
    assert (i//180,key) not in design
    design[i//180,key]=i
    assert (i>=354)==(r['status']=='UNCOLLECTED')
    if i<354:
        assert int(r['offered'])==int(r['accepted'])+int(r['full'])
        assert sorted(int(r[k]) for k in metrics)==[int(r[k]) for k in metrics]
        assert all(.27<=int(r[k])/1e6<=5400 for k in metrics)
        assert r['effective_count_status']=='DEFINED' and 0<F(r['effective_count'])<200000
        assert r['primary_200000_gate']==r['measurement_estimability_gate']=='FAIL'
    else:
        assert all(not r[k] for k in [*metrics,'accepted','offered','full','effective_count'])
assert len(ids)==len(set(ids))==360
valid=rows[:354]
print('Counts',Counter(r['status'] for r in rows),[sum(int(r[k]) for r in valid) for k in ('offered','accepted','full')])
print('Cases',[(i,rows[i]['p999_ps'],rows[i]['offered'],rows[i]['full']) for i in [11,314,353]])
print('min/max effective',[(i,float(F(r['effective_count']))) for i,r in sorted(enumerate(valid),key=lambda x:F(x[1]['effective_count']))[::353]])
for b in (0,1):
    rr=valid[b*180:(b+1)*180]
    print('Block',b+1,[median(int(r[k]) for r in rr)/1e6 for k in metrics],tuple(f(int(r['p999_ps']) for r in rr)/1e6 for f in (min,max)))
print('missing',[(r['ordinal'],*[r[k] for k in fields]) for r in rows[354:]])
table={}
for (b,(h,g,p,w,a)),i in design.items():
    expected=[]
    if h=='H1':expected.append(('hardware',design[b,('H0',g,p,w,a)]))
    if g in ('R1','R2','L1'):expected.append(('software',design[b,(h,g[0]+'0',p,w,a)]))
    for op,j in expected:
        table[(op,i,j)]=None
seen=set()
levels=defaultdict(dict)
for x in pairs:
    i,j=int(x['ordinal']),int(x['baseline_ordinal'])
    k=(x['contrast'],i,j)
    assert k in table and k not in seen
    seen.add(k)
    a,b=rows[i],rows[j]
    assert x['status']==a['status'] and x['baseline_status']==b['status']
    for metric in metrics:
        s=x[metric+'_ratio']
        assert F(s)==F(int(a[metric]),int(b[metric])) if i<354 and j<354 else not s
    if i<354 and j<354:
        assert a['offered']==b['offered']
        cell=tuple(a[k] for k in fields)
        group='HW' if k[0]=='hardware' else a['package']
        levels[group,i//180][cell]=F(x['p999_ps_ratio'])
assert seen==set(table) and len(seen)==396
for name in ['HW','R1','R2','L1']:
    aa,bb=levels[name,0],levels[name,1]
    overlap=sorted(aa.keys()&bb.keys())
    rev=[(aa[k],bb[k]) for k in overlap if (aa[k]-1)*(bb[k]-1)<0]
    lo,hi=F(20,21),F(21,20)
    across=sum(min(x,y)<lo and max(x,y)>hi for x,y in rev)
    inside=sum(lo<=min(x,y)<=max(x,y)<=hi for x,y in rev)
    ties=sum(aa[k]==1 or bb[k]==1 for k in overlap)
    print('Ratios',name,len(aa),float(median(aa.values())),len(bb),float(median(bb.values())),len(rev),across,inside,ties)
    if name=='HW':
        for p in ('NEAR','FAR'):
            print('Placement',p,[(len(v),float(median(v))) for v in ([v for k,v in aa.items() if k[2]==p],[aa[k] for k in overlap if k[2]==p],[bb[k] for k in overlap if k[2]==p])])
clock=json.loads((ev/'clock-qualification.json').read_bytes())
assert clock['final_terminal_sha256']==receipt['final_terminal_sha256']
for which,r in clock['clock_evidence']['pair_outcomes'].items():
    widths=[w['width_picoseconds']/1000 for d in r['cross_core_observations'].values() for w in d['windows']]
    assert r['selected_pair_passed'] and r['strict_cross_core_passed']==(which=='near')
    assert all(x['strict_passed'] for x in r['per_core_outcomes'].values())
    print('Clock ns',which,widths)
print('Offered counts min/max',min(int(r['offered']) for r in valid),max(int(r['offered']) for r in valid))
print('Accepted counts min/max',min(int(r['accepted']) for r in valid),max(int(r['accepted']) for r in valid))
print('Rates',sorted({(s['load_level'],str(s['nominal_rate_events_per_second'])) for s in dec['schedules']}))
# Validate actual vector point centers in the supplied figure against the source CSV.
import zlib,math
fig=(paper/'figures/d532-latency.pdf').read_bytes()
series=None
for stream in re.findall(rb'stream\r?\n(.*?)\r?\nendstream',fig,re.S):
    try:
        content=zlib.decompress(stream)
    except zlib.error:
        continue
    if content.count(b' Do')>=1062:
        series=content
        break
assert series
for group,metric in enumerate(metrics):
    offsets=re.findall(rb'1 0 0 1 ([-\d.]+) ([-\d.]+) cm /M'+str(group).encode()+rb' Do',series)
    assert len(offsets)>=354
    x=y=0
    worst=0
    for i,(dx,dy) in enumerate(offsets[:354]):
        x+=float(dx);y+=float(dy)
        targetx=49.43774+(i+2)/363*516.8685908974
        targety=34.00024+math.log(int(valid[i][metric])/1e6/.27)/math.log(5400/.27)*220.8843456187
        worst=max(worst,abs(x-targetx),abs(y-targety))
    assert worst<.00001
    print('PDF points',metric,len(offsets[:354]),'maximum axis-coordinate error (pt)',worst)
