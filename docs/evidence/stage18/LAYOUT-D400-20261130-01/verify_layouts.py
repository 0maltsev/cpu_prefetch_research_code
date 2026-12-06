"""Verify returned layout reports and refine selected historical writer models.

Private reference and sizing documents remain on the stand. This verifies
published report bindings/arithmetic, not fresh source-payloads or process RSS.
"""
import copy,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import stage18_native_memory_v1 as memory
import stage17_s180_resource_plan_v1 as old
import stage17_raw_stream_decoder_v1 as wire


def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
bindings=read(PACKET/'source-bindings.json')
for name,digest in bindings['source_modules_sha256'].items():assert sha(ROOT/'tools'/(name+'.py'))==digest
r=read(PACKET/'stand-layout-comparison.json');assert r['source_modules_sha256']==bindings['source_modules_sha256']
assert r['status']=='PASSED' and r['verified_layout_pairs']==180 and r['elapsed_ns']<180*10**9
assert r['reference_plan_sha256']=='5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190'
assert r['native_binary_sha256']=='e7caeb22079ad82e686953ea7cccd52e192be94bdc4b6f32b3b0b2e5dfacd7eb'
assert r['native_source_revision']=='ae221043cdfa04804e41c103a9abe76513142355' and r['native_source_dirty'] is False
assert r['private_reference_or_sizing_documents_transferred'] is False and r['new_research_measurements']==r['source_payload_bytes_read']==0
assert r['original_files_changed'] is False and r['baseline_reproduces_all_retained_layouts'] is True
for key in ('source_payloads_verified','hardware_state_verified','stage18_horizons_selected','writer_allocator_rss_certified','whole_resource_profile_qualified','execution_authority','phase18_authority'):assert r[key] is False
for units in (r['initial_units'],r['final_units']):
 for v in units.values():assert v['ActiveState']=='inactive' and v['MainPID']=='0' and v['NRestarts']=='0' and v['ExecMainStatus']=='0' and v['Result']=='success'
assert r['actual_rlimit_as']==[2*1024**3]*2 and r['affinity_cpus_observed']==[2]
blueprint=read(ROOT/'config/stage17/d310-s180-blueprint-v1.json');by_ordinal={c['execution_ordinal']:c for c in blueprint['captures']}
rows=r['captures'];assert len(rows)==180 and len({c['cell_ordinal'] for c in rows})==180
shared={};sources={};raw_saving=mapping_saving=0
for i,row in enumerate(rows):
 original=by_ordinal[i];assert row['execution_ordinal']==i and row['cell_ordinal']==original['cell_ordinal']
 for key in ('placement','working_set_class','load_level','package'):assert row[key]==original[key]
 before,after=row['baseline_layout'],row['candidate_layout'];page=original['requested_geometry']['base_page_bytes']
 for layout in (before,after):
  assert len(layout['region_bytes'])==9 and all(type(n) is int and n>0 and n%page==0 for n in layout['region_bytes'])
  assert layout['total_mapping_bytes']==sum(layout['region_bytes'])+layout['monitor_bytes']+3*page
 for index in (0,3,4,5,6,7,8):assert before['region_bytes'][index]==after['region_bytes'][index]
 assert after['monitor_bytes']<=before['monitor_bytes'] and after['total_mapping_bytes']<=before['total_mapping_bytes']
 assert after['workers']['schedule_offsets']==before['workers']['schedule_offsets']
 oldraw=newraw=0
 for j,n in enumerate(row['offered_counts']):
  _,pw,cw,_=wire.row_layout(original['warmup_run_id' if j==0 else 'run_id']);raw=after['workers']['phases'][j]['raw']
  assert raw==dict(producer_bytes=max(1,n)*pw,consumer_bytes=max(1,n)*cw)
  oldraw+=sum(before['workers']['phases'][j]['raw'].values());newraw+=sum(raw.values())
 assert row['raw_capacity_saving_bytes']==oldraw-newraw>=0
 assert row['mapping_saving_bytes']==before['total_mapping_bytes']-after['total_mapping_bytes']>=0
 raw_saving+=oldraw-newraw;mapping_saving+=row['mapping_saving_bytes']
 key=(row['placement'],row['working_set_class']);maps=before['region_bytes'][7:]
 if key in shared:assert shared[key]==maps
 else:shared[key]=maps
 key=key+(row['load_level'],);counts=row['offered_counts']
 if key in sources:assert sources[key]==counts
 else:sources[key]=counts
assert len(shared)==6 and len(sources)==18
shared_bytes=sum(sum(v) for v in shared.values());assert shared_bytes==r['persistent_family_mapping_bytes']
for name,label in [('baseline_peak_family_mapping_bytes','baseline_layout'),('candidate_peak_family_mapping_bytes','candidate_layout')]:
 assert r[name]==shared_bytes+max(c[label]['total_mapping_bytes']-sum(c[label]['region_bytes'][7:]) for c in rows)
assert raw_saving==r['summed_raw_capacity_saving_bytes'] and mapping_saving==r['summed_mapping_saving_bytes']
assert sum(sum(v)*8 for v in sources.values())==r['historical_retained_source_vector_bytes']
inputs_path=ROOT/'docs/evidence/stage18/MEMORY-D399-20261130-01/stand-inputs.json'
assert sha(inputs_path)=='d0b4b0be59ed75f85e3032f099c71772614d1888663245fcc86286abf2b02f1f'
prior=read(inputs_path);selected=[]
for source in prior['captures']:
 case=rows[source['execution_ordinal']];before=case['baseline_layout'];expected=copy.deepcopy(source['historical_layout'])
 for phase in expected['workers']['phases']:
  phase['raw']=dict(producer_bytes=phase.pop('producer_raw_bytes'),consumer_bytes=phase.pop('consumer_raw_bytes'))
 assert before==expected
 models={}
 for label in ('baseline','candidate'):
  layout=case[label+'_layout'];meta=old.metadata_envelope(layout,source['monitoring'],source['original_resources'])
  ledger=memory.publication_ledger(layout=layout,page_bytes=source['historical_page_bytes_requested'],persistent_shared_bytes=shared_bytes,
   retained_source_vector_bytes=r['historical_retained_source_vector_bytes'],maximum_primary_copy_bytes=source['maximum_original_primary_copy_bytes'],
   control_heap_model_bytes=meta['cold_heap_model_bytes'],sink_retained_payload_bytes=0,
   external_process_caps_bytes=dict(parent_requested=4*1024**3,source_child_requested=8*1024**3,archive_broker_requested=2*1024**3,archive_codec_requested=2*1024**3,sealed_source_pages=r['historical_sealed_source_page_bytes']))
  models[label]=dict(metadata_model=meta,publication_model=ledger)
 selected.append(dict(execution_ordinal=source['execution_ordinal'],context_id=source['context_id'],models=models))
summary=dict(status='PASSED',source_report_sha256=sha(PACKET/'stand-layout-comparison.json'),source_bindings_sha256=sha(PACKET/'source-bindings.json'),
 verified_layout_pairs=180,source_study_elapsed_ns=r['elapsed_ns'],baseline_peak_family_mapping_bytes=r['baseline_peak_family_mapping_bytes'],candidate_peak_family_mapping_bytes=r['candidate_peak_family_mapping_bytes'],
 summed_raw_capacity_saving_bytes=raw_saving,summed_mapping_saving_bytes=mapping_saving,writer_model_contexts=18,
 writer_model_source_hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'tools/stage17_s180_resource_plan_v1.py',ROOT/'tools/stage17_q16c_resource_bounds_v1.py',ROOT/'tools/stage17_observation_metadata_model_v1.py']},
 selected_maximum_collection_models_bytes={label:max(x['models'][label]['publication_model']['whole_collection_model_bytes'] for x in selected) for label in ('baseline','candidate')},
 selected_maximum_control_heap_models_bytes={label:max(x['models'][label]['metadata_model']['cold_heap_model_bytes'] for x in selected) for label in ('baseline','candidate')},
 selected_writer_and_publication_models=selected,private_plan_or_sizing_transferred=False,whole_capture_memory_upper_bound_bytes=None,actual_stage18_horizons_or_source_counts_selected=False,
 writer_allocator_rss_certified=False,production_resource_profile_qualified=False,execution_authority=False)
print(json.dumps(summary,sort_keys=True,indent=2))
