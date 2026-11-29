"""Reproduce exact source-bound accounting from retained metadata, no raw data."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import stage18_control_budget_v1 as budget

def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
bindings=read(PACKET/'source-bindings.json')
for name,digest in bindings['source_modules_sha256'].items():assert sha(ROOT/'tools'/(name+'.py'))==digest
for name,digest in bindings['inputs_sha256'].items():assert sha(ROOT/name)==digest
study=read(PACKET/'stand-study.json');selection=read(PACKET/'source-selection.json')
census_path=ROOT/'docs/evidence/stage18/ENTRY-D394-20261129-01/archive-census.json'
assert sha(census_path)==selection['source_census_sha256'];census=read(census_path)
# Independently reproduce the predeclared largest-control selection per context.
controls=[r for r in census['source_header_manifest'] if r['role']=='S180_CAPTURE_CONTROL']
expected=[]
for cid in sorted({r['context_id'] for r in controls}):
 expected.append(max((r for r in controls if r['context_id']==cid),key=lambda r:(r['canonical_size_bytes'],r['archive_name'])))
assert expected==selection['archives'] and len(expected)==18
assert study['status']=='PASSED' and study['elapsed_ns']<180*10**9 and study['peak_rss_bytes']<study['address_space_cap_bytes']
assert study['source_modules_sha256']==bindings['source_modules_sha256'] and study['input_bindings']==bindings['inputs_sha256']
assert study['new_research_measurements']==0 and study['old_files_changed'] is False and study['raw_payload_transferred_to_pc'] is False
rows=study['controls'];assert len(rows)==18 and {r['context_id'] for r in rows}=={r['context_id'] for r in expected}
for r,selected in zip(rows,expected,strict=True):
 assert r['context_id']==selected['context_id'] and r['canonical_control_bytes']==selected['canonical_size_bytes']
 assert r['canonical_sha256']==selected['canonical_sha256'] and r['original_physical']==selected['source_physical']
 assert r['full_original_hashes_and_epochs_verified'] is True and r['largest_array_pair_serialization_matches'] is True
 assert r['historical_page_observation']==dict(return_value=r['historical_page_bytes_requested'],error_number=0)
 b=budget.residency_bounds(r['region_bytes'],r['historical_page_bytes_requested'],r['during_page_counts'])
 assert b==r['residency_bounds'] and b['packed_heap_bytes_required']==r['packed_heap_bytes_required'] and b['queried_page_pairs']==r['queried_page_pairs']
 assert r['exact_page_array_json_bytes']+r['nonarray_residual_bytes']==r['canonical_control_bytes']
 assert 0<r['nonarray_residual_bytes'] and b['array_json_lower_bound_bytes']<=r['exact_page_array_json_bytes']<=b['array_json_upper_bound_bytes']
 assert budget.raw_buffer_floor(r['conditional_d326_phases'],r['historical_page_bytes_requested'],control_limit_bytes=study['legacy_control_limit_bytes'],packed_limit_bytes=study['legacy_packed_limit_bytes'])==r['conditional_raw_floor']
 assert r['whole_control_upper_bound_bytes'] is None and r['whole_capture_memory_upper_bound_bytes'] is None and r['execution_authority'] is False
state=read(PACKET/'post-study-stand-state.json')
for unit,v in state['units'].items():assert v['ActiveState']=='inactive' and v['MainPID']=='0' and v['Result']=='success' and v['ExecMainStatus']=='0' and v['NRestarts']=='0'
arrays=sum(r['exact_page_array_json_bytes'] for r in rows);total=sum(r['canonical_control_bytes'] for r in rows)
assert total==study['total_canonical_control_bytes']==1033943072
out=dict(status='PASSED',source_study_sha256=sha(PACKET/'stand-study.json'),source_bindings_sha256=sha(PACKET/'source-bindings.json'),
 verified_contexts=len(rows),verified_snapshots=len(rows)*54,canonical_control_bytes=total,page_array_json_bytes=arrays,
 page_array_fraction=dict(numerator=arrays,denominator=total),nonarray_residual_bytes=total-arrays,
 observed_control_extent_range_bytes=[min(r['canonical_control_bytes'] for r in rows),max(r['canonical_control_bytes'] for r in rows)],
 calculated_legacy_packed_heap_range_bytes=[min(r['packed_heap_bytes_required'] for r in rows),max(r['packed_heap_bytes_required'] for r in rows)],
 conditional_legacy_control_limit_failure_contexts=[r['context_id'] for r in rows if r['conditional_raw_floor']['control_extent_provably_exceeds_limit']],
 conditional_legacy_packed_limit_failure_contexts=[r['context_id'] for r in rows if r['conditional_raw_floor']['packed_heap_provably_exceeds_limit']],
 conditional_raw_floor_max_bytes=max(r['conditional_raw_floor']['raw_buffer_bytes'] for r in rows),elapsed_ns=study['elapsed_ns'],peak_rss_bytes=study['peak_rss_bytes'],
 whole_control_budget_established=False,whole_capture_memory_upper_bound_established=False,scientific_horizon_or_count_selected=False,execution_authority=False)
assert len(out['conditional_legacy_control_limit_failure_contexts'])==5 and len(out['conditional_legacy_packed_limit_failure_contexts'])==7
print(json.dumps(out,sort_keys=True,indent=2))
