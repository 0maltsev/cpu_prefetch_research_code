"""Reproduce retained-data allocation candidates and the declared cost ledger."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import stage18_native_memory_v1 as m
import stage17_s180_resource_plan_v1 as old


def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
bindings=read(PACKET/'source-bindings.json')
for name,digest in bindings['source_modules_sha256'].items():assert sha(ROOT/'tools'/(name+'.py'))==digest
for name,digest in bindings['inputs_sha256'].items():assert sha(ROOT/name)==digest
inputs=read(PACKET/'stand-inputs.json');assert inputs['status']=='PASSED' and inputs['elapsed_ns']<180*10**9
assert inputs['source_modules_sha256']==bindings['source_modules_sha256'] and inputs['input_bindings']==bindings['inputs_sha256']
assert inputs['new_research_measurements']==0 and inputs['original_data_changed'] is False and inputs['production_profile_changed'] is False
selection=read(PACKET/'source-selection.json');census_path=ROOT/'docs/evidence/stage18/ENTRY-D394-20261129-01/archive-census.json'
assert sha(census_path)==selection['source_census_sha256'];census=read(census_path)
controls=[r for r in census['source_header_manifest'] if r['role']=='S180_CAPTURE_CONTROL']
selected=[max((r for r in controls if r['context_id']==cid),key=lambda r:(r['canonical_size_bytes'],r['archive_name'])) for cid in sorted({r['context_id'] for r in controls})]
assert selection['archives']==selected
rows=inputs['captures'];assert len(rows)==18 and {r['context_id'] for r in rows}=={r['context_id'] for r in selected}
shared={};source_vectors=source_pages=0
for r,s in zip(rows,selected,strict=True):
 assert r['archive_name']==s['archive_name'] and r['canonical_sha256']==s['canonical_sha256'] and r['original_physical']==s['source_physical']
 assert r['full_original_control_hashes_and_epochs_verified'] is True and r['source_counts_from_authenticated_plan_and_schedule_extents'] is True
 assert r['source_payloads_freshly_verified'] is False
 candidate=m.exact_capacity_candidate(resources=r['original_resources'],phases=r['original_phases'],run_ids=r['original_run_ids'],count_basis='EXACT_DECLARED_COUNTS')
 assert candidate==r['exact_capacity_candidate'] and candidate['execution_authority'] is False
 page=r['historical_page_bytes_requested'];sizes=r['historical_layout']['region_bytes'][7:];key=(r['placement'],r['working_set_class'])
 if key in shared:assert sizes==shared[key]
 else:shared[key]=sizes
 for p in r['original_phases']:
  n=p['offered_count']*8;source_vectors+=n;source_pages+=(n+page-1)//page*page
assert len(shared)==6
persistent=sum(sum(x) for x in shared.values());ledgers=[]
for r in rows:
 # The historical symbolic type/allocation model is explicitly a model, not
 # measured sizeof/allocator/RSS or a new admitted Stage18 control bound.
 model=old.metadata_envelope(r['historical_layout'],r['monitoring'],r['original_resources'])
 ledger=m.publication_ledger(layout=r['historical_layout'],page_bytes=r['historical_page_bytes_requested'],persistent_shared_bytes=persistent,
  retained_source_vector_bytes=source_vectors,maximum_primary_copy_bytes=r['maximum_original_primary_copy_bytes'],
  control_heap_model_bytes=model['cold_heap_model_bytes'],sink_retained_payload_bytes=0,
  external_process_caps_bytes=dict(parent_requested=4*1024**3,source_child_requested=8*1024**3,archive_broker_requested=2*1024**3,archive_codec_requested=2*1024**3,sealed_source_pages=source_pages))
 ledgers.append(dict(context_id=r['context_id'],historical_metadata_model=model,historical_publication_ledger=ledger,
  sink_retention_assumption='Synchronous directory sink retains no payload after return; OS file cache/external admission not certified',
  candidate_raw_buffer_saving_bytes=r['exact_capacity_candidate']['raw_buffer_saving_bytes'],candidate_native_layout=None))
state=read(PACKET/'post-study-stand-state.json')
for name,v in state['units'].items():assert v['ActiveState']=='inactive' and v['MainPID']=='0' and v['ExecMainStatus']=='0' and v['Result']=='success' and v['NRestarts']=='0'
original=sum(r['exact_capacity_candidate']['original_raw_buffer_bytes'] for r in rows);candidate=sum(r['exact_capacity_candidate']['candidate_raw_buffer_bytes'] for r in rows)
assert candidate<original
out=dict(status='PASSED',source_inputs_sha256=sha(PACKET/'stand-inputs.json'),source_bindings_sha256=sha(PACKET/'source-bindings.json'),verified_contexts=18,
 source_study_elapsed_ns=inputs['elapsed_ns'],historical_requested_native_cap_bytes=inputs['original_requested_native_cap_bytes'],
 persistent_six_context_mapping_bytes=persistent,historical_retained_source_vector_bytes=source_vectors,historical_sealed_source_page_bytes=source_pages,
 selected_captures_original_raw_capacity_sum_bytes=original,selected_captures_candidate_raw_capacity_sum_bytes=candidate,
 selected_captures_raw_capacity_saving_bytes=original-candidate,selected_captures_saving_fraction=dict(numerator=original-candidate,denominator=original),
 historical_maximum_native_control_model_bytes=max(v['historical_publication_ledger']['native_control_model_bytes'] for v in ledgers),
 historical_maximum_collection_model_bytes=max(v['historical_publication_ledger']['whole_collection_model_bytes'] for v in ledgers),
 ledger_model_sources_sha256={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'tools/stage17_s180_resource_plan_v1.py',ROOT/'tools/stage17_q16c_resource_bounds_v1.py',ROOT/'tools/stage17_observation_metadata_model_v1.py']},
 ledgers=ledgers,actual_stage18_generated_source_counts_available=False,candidate_native_layouts_recomputed_for_retained_records=False,
 production_profile_qualified=False,whole_capture_memory_upper_bound_bytes=None,scientific_design_changed=False,execution_authority=False)
print(json.dumps(out,sort_keys=True,indent=2))
