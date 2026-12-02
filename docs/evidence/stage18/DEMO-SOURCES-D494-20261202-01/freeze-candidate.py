"""Persist prospective demo inputs once; no schedule generation or run authority."""
import hashlib,json,os,time
from fractions import Fraction
from pathlib import Path
import stage18_demo_input_v1 as inputs
root=Path.cwd();home=root/'config/stage18/candidates/demo360-20261202-01';home.mkdir(parents=True,mode=0o755,exist_ok=False)
def save(name,value):
 raw=inputs.prior.archive.canonical(value);fd=os.open(home/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o444)
 try:
  view=memoryview(raw)
  while view:
   n=os.write(fd,view);assert n>0;view=view[n:]
  os.fsync(fd)
 finally:os.close(fd)
 fd=os.open(home,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 return dict(path=str((home/name).relative_to(root)),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
entropy=os.getrandom(64);assert len(entropy)==64 and entropy[:32]!=entropy[32:]
blocks=[dict(block_id=b,seed_hex=entropy[32*i:32*(i+1)].hex()) for i,b in enumerate(inputs.BLOCK_IDS)]
entropy_binding=save('entropy.json',dict(schema_version='cpu-prefetch-stage18-demo-prospective-entropy/1',source='os.getrandom(64), once',blocks=blocks,entropy_redraw_permitted=False,scientific_source_generation_performed=False,execution_authority=False))
approved,profile,science=inputs.contract.approval(time.monotonic_ns()+90*10**9)
method=json.loads((root/inputs.BASE_METHOD[0]).read_bytes());limits=[]
for block in blocks:
 for context in method['contexts']:
  rate=science['load_reference']['offered_rates'][context['load_level']]
  for phase,seconds in [('warmup',5),('measurement',1)]:
   mean=Fraction(rate['numerator']*seconds,rate['denominator']);twice=2*mean
   ceiling=(twice.numerator+twice.denominator-1)//twice.denominator+1024
   limits.append(dict(block_id=block['block_id'],context_id=context['context_id'],phase=phase,origin_ticks=0,maximum_offered_count=ceiling))
args=dict(declaration_id='DEMO360-20261202-01',platform_id='CPU-PREFETCH-V5',build_id='DEMO-01',block_inputs=blocks,source_limits=limits)
declaration=inputs.build(**args,deadline_ns=time.monotonic_ns()+90*10**9)
binding=save('declaration.json',declaration)
expected=Fraction(0);source_bytes=pair_bytes=vector_bytes=0
for r in declaration['schedules']:
 rate=r['nominal_rate_events_per_second'];expected+=Fraction(rate['numerator']*r['duration_ns'],rate['denominator']*10**9)
 source_bytes+=8*r['maximum_offered_count']
for w,m in zip(declaration['schedules'][::2],declaration['schedules'][1::2],strict=True):
 W=w['maximum_offered_count'];M=m['maximum_offered_count'];pair_bytes=max(pair_bytes,8*(W+M));vector_bytes=max(vector_bytes,16*W,8*W+16*M)
report=json.loads((root/'docs/evidence/stage18/SOURCE-POOL-D460-20261201-01/stand-reports.json').read_bytes())
row=next(r for r in report['files'] if r['name']=='scale-report.json');timing=json.loads(row['text'])
point=expected*Fraction(timing['elapsed_ns'],timing['actual_generated_events'])
envelope=dict(schema_version='cpu-prefetch-stage18-demo-prospective-source-envelope/1',declaration=binding,entropy=entropy_binding,
 platform_id_interpretation='PROSPECTIVE_LOGICAL_LABEL_NOT_CURRENT_HARDWARE_QUALIFICATION',build_id_interpretation='PROSPECTIVE_LOGICAL_LABEL_NOT_RELEASE_REVISION',
 ceiling_policy='ceil(2 * fixed_rate * phase_seconds) + 1024; capacity/stop bound only; no clipping or retry',
 expected_arrivals=dict(numerator=expected.numerator,denominator=expected.denominator),maximum_source_payload_bytes=source_bytes,
 maximum_sealed_pair_bytes=pair_bytes,maximum_vector_bytes=vector_bytes,
 source_only_d460_point_ns=dict(numerator=point.numerator,denominator=point.denominator),d460_reference=dict(path='docs/evidence/stage18/SOURCE-POOL-D460-20261201-01/stand-reports.json',member='scale-report.json',member_sha256=row['sha256']),
 point_is_bound=False,whole_campaign_eta_qualified=False,namespace_freshness_verified=False,source_generation_performed=False,
 operational_window_started=False,execution_authority=False)
save('source-envelope.json',envelope)
print(json.dumps(dict(declaration=binding,expected_arrivals=str(expected),maximum_source_payload_bytes=source_bytes,maximum_sealed_pair_bytes=pair_bytes,maximum_vector_bytes=vector_bytes,source_only_point_seconds=float(point/10**9),execution_authority=False)))
