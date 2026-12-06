"""Read-only prospective inputs replay; never draw entropy or generate schedules."""
import hashlib,hmac,json,sys,time
from fractions import Fraction
from pathlib import Path
root=Path(__file__).resolve().parents[4];sys.path.insert(0,str(root/'tools'))
import stage18_demo_input_v1 as inputs
home=root/'config/stage18/candidates/demo360-d532-20261205'
entropy=json.loads((home/'entropy.json').read_bytes());envelope=json.loads((home/'source-envelope.json').read_bytes())
raw=(home/'declaration.json').read_bytes();declaration=inputs.verify(json.loads(raw),deadline_ns=time.monotonic_ns()+90*10**9)
assert inputs.prior.archive.canonical(declaration)==raw
packet=Path(__file__).resolve().parent
freeze=json.loads((packet/'freeze.json').read_bytes())
for entry in freeze['files']:
 data=(root/entry['path']).read_bytes()
 assert hashlib.sha256(data).hexdigest()==entry['sha256'] and len(data)==entry['size_bytes']
key=bytes.fromhex(entropy['master_key_hex'])
receipt=json.loads((packet/'candidate-0.json').read_bytes())
assert receipt['index']==0 and receipt['passed'] and len(receipt['contexts'])==12
assert receipt['block_inputs']==declaration['block_inputs']
assert receipt['declaration_sha256']==hashlib.sha256(raw).hexdigest()
for i,b in enumerate(declaration['block_inputs']):
 assert hmac.digest(key,b'STAGE18-D532-BLOCK-SEED-v1'+bytes(5)+bytes([i]),'sha256').hex()==b['seed_hex']
for row in receipt['contexts']:
 p=row['pattern']
 assert row['passed'] and p['distinct_line_count']==p['shortest_period']==p['transition_count']
 assert 100*max(p['adjacent_line_transition_count'],p['modal_nonzero_delta_count'])<=p['transition_count']
assert sorted(j for row in receipt['contexts'] for j in row['paired_execution_ordinals'])==list(range(360))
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
