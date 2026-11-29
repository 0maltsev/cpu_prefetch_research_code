"""Verify all-context software proof and aggregate its measured component costs."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent

def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bindings=read(PACKET/'source-bindings.json')
for name,digest in bindings['sources'].items():assert sha(ROOT/'tools'/(name+'.py'))==digest
for name,digest in bindings['input_bindings'].items():assert sha(ROOT/name)==digest
r=read(PACKET/'stand-comparison.json');assert r['status']=='PASSED' and r['elapsed_ns']<1200*10**9
assert r['source_modules_sha256']==bindings['sources'] and r['input_bindings']==bindings['input_bindings']
assert r['native_image_sha256']==bindings['native_image_sha256'] and r['implementation_sha256']==bindings['implementation_sha256']
assert r['new_research_measurements']==0 and r['old_files_changed'] is False and r['raw_payload_transferred_to_pc'] is False
assert r['new_container_publication_performed'] is False and r['all_canonical_bytes_roundtrip'] is True
sources=r['source_archives'];assert len(sources)==72 and len({x['archive_name'] for x in sources})==72
assert {x['execution_ordinal'] for x in sources}==set(r['selected_capture_ordinals']) and len(r['selected_capture_ordinals'])==18
contexts={};total_old=total_canonical=0
for source in sources:
 cid=source['context']['context_id'];row=contexts.setdefault(cid,dict(context=source['context'],execution_ordinal=source['execution_ordinal'],streams=[]))
 assert row['execution_ordinal']==source['execution_ordinal'] and source['full_source_hashes_verified'] is True
 assert len(source['levels'])==2 and {x['level'] for x in source['levels']}=={7,9}
 for cost in source['levels']:
  assert cost['reconstructed_canonical_sha256']==source['canonical_sha256'] and cost['all_block_roundtrips_match'] is True
  assert cost['component_accounted_container_bytes']>cost['compressed_payload_bytes']>0 and cost['frames']>0 and cost['compression_call_ns']>0
 row['streams'].append(source);total_old+=source['original_physical']['size_bytes'];total_canonical+=source['canonical_bytes']
assert len(contexts)==18
for row in contexts.values():assert {(s['phase'],s['worker']) for s in row['streams']}=={(p,w) for p in ('warmup','measurement') for w in ('producer','consumer')}
aggregate=[]
for level in (7,9):
 byte_sum=ns_sum=0
 for source in sources:
  cost=next(c for c in source['levels'] if c['level']==level);byte_sum+=cost['component_accounted_container_bytes'];ns_sum+=cost['compression_call_ns']
 observed=next(x for x in r['aggregate'] if x['level']==level);assert observed['component_accounted_container_bytes']==byte_sum and observed['compression_call_ns']==ns_sum
 aggregate.append(dict(level=level,component_accounted_container_bytes=byte_sum,compression_call_ns=ns_sum,ratio_to_original=dict(numerator=byte_sum,denominator=total_old)))
print(json.dumps(dict(status='PASSED',source_comparison_sha256=sha(PACKET/'stand-comparison.json'),source_bindings_sha256=sha(PACKET/'source-bindings.json'),
 contexts=18,source_archives=72,canonical_bytes=total_canonical,original_physical_bytes=total_old,elapsed_ns=r['elapsed_ns'],profiles=aggregate,
 source_physical_and_canonical_hashes_verified=True,all_contexts_or_long_windows_production_qualified=False,new_container_publication_verified=False,
 whole_campaign_estimate_qualified=False,new_research_measurements=0,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
