"""Check proof/source bindings and independently calculate boundary extents."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent

def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
bindings=read(PACKET/'source-bindings.json')
for name,digest in bindings['source_modules_sha256'].items():assert sha(ROOT/'tools'/(name+'.py'))==digest
for name,digest in bindings['inputs_sha256'].items():assert sha(ROOT/name)==digest
selection=read(PACKET/'source-selection.json');census_path=ROOT/'docs/evidence/stage18/ENTRY-D394-20261129-01/archive-census.json'
assert sha(census_path)==selection['source_census_sha256']
controls=[r for r in read(census_path)['source_header_manifest'] if r['role']=='S180_CAPTURE_CONTROL'];assert len(controls)==180
selected=max(controls,key=lambda r:(r['canonical_size_bytes'],r['archive_name']));assert selection['archives']==[selected]
proof=read(PACKET/'stand-proof.json');assert proof['status']=='PASSED'
assert proof['source_modules_sha256']==bindings['source_modules_sha256'] and proof['input_bindings']==bindings['inputs_sha256']
assert proof['elapsed_ns']<600*10**9 and proof['peak_rss_bytes']<proof['address_space_cap_bytes']==1024**3
assert proof['new_research_measurements']==0 and proof['original_data_changed'] is False and proof['execution_authority'] is False
assert proof['scratch_cleaned'] is True and proof['scratch_payload_transferred_to_pc'] is False
assert proof['scientific_schema_admission'] is False and proof['writer_qualified'] is False
actual,=proof['retained_controls'];assert actual['archive_name']==selected['archive_name']
assert actual['canonical_sha256']==selected['canonical_sha256'] and actual['canonical_bytes']==selected['canonical_size_bytes']==85886343
assert actual['original_physical']==selected['source_physical'] and actual['full_original_hashes_and_epochs_verified'] is True
assert actual['all_metadata_and_values_equal_independent_standard_json'] is True
assert actual['usage']['original_hash_verified'] is True and actual['usage']['input_bytes']==actual['canonical_bytes']
assert actual['usage']['page_arrays']==108 and actual['usage']['scratch_bytes']<=actual['usage']['scratch_payload_quota_bytes']
expected={'CANONICAL_EXTENT_ABOVE_256MIB':('page_addresses',20,256*1024**2//21+1),
 'PACKED_PAYLOAD_ABOVE_256MIB':('page_status',1,256*1024**2//8+1)}
assert len(proof['synthetic_boundary_cases'])==2
for row in proof['synthetic_boundary_cases']:
 key,width,n=expected.pop(row['case']);assert row['values_checked']==n and row['every_value_exact'] is True
 extent=len('{"'+key+'":[')+(width+1)*n-1+2
 assert row['input_bytes']==row['usage']['input_bytes']==extent and row['usage']['scratch_bytes']==row['usage']['scratch_payload_quota_bytes']==n*8
 assert row['usage']['original_hash_verified'] is True and row['usage']['execution_authority'] is False
 assert row['old_profile_failure_proven_by_extent_or_payload_floor'] is True and row['original_scientific_observations'] is False
 if width==20:assert extent>256*1024**2
 else:assert n*8>256*1024**2
assert not expected
state=read(PACKET/'post-proof-stand-state.json')
for name,v in state['units'].items():assert v['ActiveState']=='inactive' and v['MainPID']=='0' and v['Result']=='success' and v['ExecMainStatus']=='0' and v['NRestarts']=='0'
# Stage17 behavior/scientific sources are byte-identical to the source base.
unchanged=['tools/stage17_discovery_validation_v3.py','tools/stage17_s180_capture_validation_v1.py','tools/stage17_s180_capture_controls_v1.py','tools/stage17_s180_resource_plan_v1.py','src/runner/stage17_discovery_publication.cpp','config/stage18/selected-science-d388-d389-d394-v1.json']
for name in unchanged:assert (ROOT/name).read_bytes()==subprocess.run(['git','show','bf5c3aa:'+name],cwd=ROOT,check=True,capture_output=True).stdout
print(json.dumps(dict(status='PASSED',proof_sha256=sha(PACKET/'stand-proof.json'),source_bindings_sha256=sha(PACKET/'source-bindings.json'),
 retained_control_bytes=actual['canonical_bytes'],retained_page_arrays=actual['usage']['page_arrays'],retained_spool_payload_bytes=actual['usage']['scratch_bytes'],
 retained_all_fields_and_values_match=True,synthetic_input_bytes=[r['input_bytes'] for r in proof['synthetic_boundary_cases']],
 synthetic_values_checked=sum(r['values_checked'] for r in proof['synthetic_boundary_cases']),
 synthetic_spool_payload_bytes=[r['usage']['scratch_bytes'] for r in proof['synthetic_boundary_cases']],
 elapsed_ns=proof['elapsed_ns'],peak_rss_bytes_including_standard_json_reference=proof['peak_rss_bytes'],
 scratch_cleaned=True,legacy_and_scientific_sources_unchanged=True,writer_qualified=False,scientific_profile_admitted=False,execution_authority=False),sort_keys=True,indent=2))
