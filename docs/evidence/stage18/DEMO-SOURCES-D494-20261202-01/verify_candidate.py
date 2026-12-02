"""Read-only prospective inputs replay; never draw entropy or generate schedules."""
import hashlib,json,sys,time
from fractions import Fraction
from pathlib import Path
root=Path(__file__).resolve().parents[4];sys.path.insert(0,str(root/'tools'))
import stage18_demo_input_v1 as inputs
home=root/'config/stage18/candidates/demo360-20261202-01'
entropy=json.loads((home/'entropy.json').read_bytes());envelope=json.loads((home/'source-envelope.json').read_bytes())
raw=(home/'declaration.json').read_bytes();declaration=inputs.verify(json.loads(raw),deadline_ns=time.monotonic_ns()+90*10**9)
assert inputs.prior.archive.canonical(declaration)==raw
assert declaration['block_inputs']==entropy['blocks'] and entropy['entropy_redraw_permitted'] is False
assert len({r['seed_hex'] for r in entropy['blocks']})==2 and all(len(bytes.fromhex(r['seed_hex']))==32 for r in entropy['blocks'])
assert [len(declaration[k]) for k in ('captures','schedules','shared_contexts','whole_plots')]==[360,72,12,4]
mean=Fraction(0);source_bytes=pair_bytes=vector_bytes=0
for r in declaration['schedules']:
 rate=r['nominal_rate_events_per_second'];expected=Fraction(rate['numerator']*r['duration_ns'],rate['denominator']*10**9)
 limit=2*expected;assert r['maximum_offered_count']==-(-limit.numerator//limit.denominator)+1024
 assert r['origin_ticks']==0
 mean+=expected;source_bytes+=8*r['maximum_offered_count']
for w,m in zip(declaration['schedules'][::2],declaration['schedules'][1::2],strict=True):
 W=w['maximum_offered_count'];M=m['maximum_offered_count'];pair_bytes=max(pair_bytes,8*(W+M));vector_bytes=max(vector_bytes,16*W,8*W+16*M)
assert mean==180421668 and envelope['expected_arrivals']==dict(numerator=mean.numerator,denominator=mean.denominator)
assert source_bytes==envelope['maximum_source_payload_bytes']==2887336704
assert pair_bytes==envelope['maximum_sealed_pair_bytes']==120297504
assert vector_bytes==envelope['maximum_vector_bytes']==200484912
for key in ('declaration','entropy'):
 binding=envelope[key];data=(root/binding['path']).read_bytes()
 assert len(data)==binding['size_bytes'] and hashlib.sha256(data).hexdigest()==binding['sha256']
assert all(envelope[k] is False for k in ('point_is_bound','whole_campaign_eta_qualified','namespace_freshness_verified','source_generation_performed','operational_window_started','execution_authority'))
reference=envelope['d460_reference'];packet=json.loads((root/reference['path']).read_bytes())
row=next(r for r in packet['files'] if r['name']==reference['member']);assert hashlib.sha256(row['text'].encode()).hexdigest()==reference['member_sha256']
timing=json.loads(row['text']);point=mean*Fraction(timing['elapsed_ns'],timing['actual_generated_events'])
assert envelope['source_only_d460_point_ns']==dict(numerator=point.numerator,denominator=point.denominator)
print(json.dumps(dict(status='PROSPECTIVE_INPUT_REPLAY_PASSED_NOT_ADMISSION',captures=360,sources=72,expected_arrivals=mean.numerator,maximum_source_payload_bytes=source_bytes,execution_authority=False)))
