"""Verify bounded SOFTWARE traces; no live hardware authority."""
import json,re,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
q=json.loads((root/'probe-before-seven.json').read_text())
first=(root/'probe-software-01-trace.txt').read_text();first_output=first[:first.index('MAPS_END')+len('MAPS_END')]
records=[dict(output=first_output,trace=first)]+q['records']
def check(record,expect):
 out=record['output'];marks=re.findall(r'pass=0 mark=\d+ name=(\S+) mono_before_ns=(\d+) mono_after_ns=(\d+)',out)
 clocks=[(int(a),int(b)) for name,a,b in marks if name=='clock_monotonic_raw']
 faults=[(int(a),int(b)) for name,a,b in marks if name=='thread_faults']
 assert len(faults)==2
 assert re.findall(r'pass=(\d+) minor_delta=(\d+) major_delta=(\d+)',out)==[('0',str(expect),'0'),('1','0','0')]
 targets=[]
 for l in record['trace'].splitlines():
  m=re.search(r' (\d+)\.(\d+): page-faults',l)
  if m:
   ns=int(m[1])*10**9+int(m[2].ljust(9,'0'))
   if clocks[0][0]<=ns<=clocks[0][1]: targets.append(l)
 if expect==2:
  assert len(clocks)==2 and len(targets)==2,targets
  assert 'clock_gettime' in targets[0] and '[vvar]' in targets[1] and '[vdso]' in targets[1]
  assert faults[0][1]<clocks[0][0]<clocks[0][1]<faults[1][0]
 else:
  assert len(clocks)==3
  assert clocks[0][1]<faults[0][0] and faults[0][1]<clocks[1][0]
 return dict(minor_delta=expect,clock_fault_samples=len(targets),clock_prepared_before_fault_bracket=expect==0)
def check_full(records, after=False):
 pids=[]
 expected=['reset_invalid_fd','thread_faults','clock_monotonic_raw','current_cpu','enable_invalid_fd','disable_invalid_fd','current_cpu','clock_monotonic_raw','thread_faults']
 if after:expected.insert(1,'clock_monotonic_raw')
 for record in records:
  assert record.get('returncode',0)==record.get('perf_script_returncode',0)==0
  out=record['output'];pids.append(int(re.search(r' pid=(\d+) pairs=1 pages=512',out)[1]))
  assert 'SOFTWARE_ONLY no_PMU no_affinity_binding no_NUMA_binding no_MSR no_acceptance_authority' in out
  for n in (0,1):
   marks=re.findall(r'pass='+str(n)+r' mark=(\d+) name=(\S+) mono_before_ns=(\d+) mono_after_ns=(\d+) errno=(\d+)',out)
   assert [name for _,name,*_ in marks]==expected
   assert [int(i) for i,*_ in marks]==list(range(len(expected)))
   assert all(int(b)<=int(e) for _,_,b,e,_ in marks)
   assert all(int(x[3])<=int(y[2]) for x,y in zip(marks,marks[1:]))
   snapshots=re.findall(r'pass='+str(n)+r' snapshot=(\d+) minor=(\d+) major=(\d+)',out)
   assert len(snapshots)==2 and [int(x[0]) for x in snapshots]==[0,1]
   delta=(int(snapshots[1][1])-int(snapshots[0][1]),int(snapshots[1][2])-int(snapshots[0][2]))
   assert delta==((0,0) if after or n==1 else (2,0))
   if after:
    assert marks[1][1]=='clock_monotonic_raw' and int(marks[1][3])<int(marks[2][2])
   for _,name,_,_,error in marks:
    if name.endswith('_invalid_fd'):assert int(error)==9
 assert len(set(pids))==len(records)
 return dict(distinct_processes=len(pids),passes_checked=2*len(pids),marker_order_and_snapshot_deltas_verified=True)
result=dict(software_only=True,hardware_authority=False,before=[check(r,2) for r in records],before_full=check_full(records))
after=root/'probe-after-eight.json'
if after.exists():
 a=json.loads(after.read_text());assert len(a['records'])==8
 result['after']=[check(r,0) for r in a['records']]
 result['after_full']=check_full(a['records'],after=True)
 result['status']='SOFTWARE_FIRST_CLOCK_FAULT_REPRODUCED_AND_REPAIRED'
else:result['status']='SOFTWARE_FIRST_CLOCK_FAULT_REPRODUCED_REPAIR_PENDING'
print(json.dumps(result,indent=2,sort_keys=True))
