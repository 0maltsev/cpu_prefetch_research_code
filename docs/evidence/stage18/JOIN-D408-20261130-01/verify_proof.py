"""Recompute exact retained-capture custody/timing evidence, not run admission."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


b=read(PACKET/'source-bindings.json')
for name,digest in b['sources'].items():assert sha(ROOT/'tools'/(name+'.py'))==digest,name
closure={key:b[key] for key in ('sources','native_image_sha256','zigzag_image_sha256','zigzag_implementation_sha256','reference_image_sha256','reference_implementation_sha256','joined_image_sha256','joined_implementation_sha256')}
assert hashlib.sha256(json.dumps(closure,sort_keys=True,separators=(',',':')).encode()).hexdigest()==b['implementation_sha256']
for name,field in (('probe-body.py','probe_body_sha256'),('probe-launcher.py','probe_launcher_sha256')):
    assert sha(PACKET/name)==b[field]
assert sha(ROOT/'tools/stage18_zigzag_byteplanes_native_v1.cpp')==b['zigzag_native_source_sha256']
assert sha(ROOT/'tools/stage18_archive_predictor_native_v1.cpp')==b['predictor_native_source_sha256']
for name,field in (('predictor','native_image_sha256'),('zigzag','zigzag_image_sha256'),('reference','reference_image_sha256'),('join','joined_image_sha256')):
    assert sha(ROOT/f'build/stage17-s180-native/dev-gcc16/libcpu_prefetch_stage18_{name}_native.so')==b[field]
baseline_path=PACKET.parent/'REFERENCE-D407-20261130-01/stand-proof.json'
assert sha(baseline_path)==b['baseline_capture_proof_sha256']
old=read(baseline_path);r=read(PACKET/'stand-proof.json')
assert r['status']=='PASSED' and r['execution_ordinal']==0 and r['elapsed_ns']<720*10**9
assert r['source_bindings']==b['sources']
for field in ('implementation_sha256','native_image_sha256','zigzag_image_sha256','zigzag_implementation_sha256','reference_image_sha256','reference_implementation_sha256','joined_image_sha256','joined_implementation_sha256'):
    assert r[field]==b[field],field
for field in ('source_family_report_sha256','source_publication_sha256','source_capture_validation_sha256'):
    assert r[field]==old[field],field
assert r['scope']['profile']==r['profile']
assert r['scope']['schema_version']=='cpu-prefetch-stage18-software-custody/2'
assert r['profile']['codec_id']=='CP18-CLOCKRESIDUAL-MODDELTA8192-ZIGZAG-BYTEPLANES8-ZSTD157-L3-W22-REFNATIVE-NATIVEJOIN-v4'
assert r['profile']['native_image_sha256']==b['native_image_sha256']
assert r['profile']['zigzag_image_sha256']==b['zigzag_image_sha256']
assert r['profile']['implementation_sha256']==b['implementation_sha256']
assert r['primary_qualification_files_written']==4 and r['joined_recipes_written']==2
assert r['joined_payload_files_written']==r['new_research_measurements']==0
assert r['old_data_deleted'] is False and r['raw_copied_to_pc'] is False
assert r['hardware_controls_changed'] is False and r['run_validity_reassessed'] is False
for item in (r,r['scope']):
    for key in ('release_authority','phase18_authority'):assert item[key] is False
assert r['scope']['execution_authority'] is False
assert r['affinity_cpu_requested']==2 and r['affinity_cpus_verified']==[2]
assert r['quota_bytes']==4*1024**3 and r['minimum_free_reserve_bytes']==16*1024**3
assert r['maximum_object_bytes']==2*1024**3 and r['maximum_entries']==256
assert r['store_allocated_charge_bytes']<=r['quota_bytes']
assert r['filesystem_before']['device']==r['filesystem_after']['device']
assert r['filesystem_after']['free_bytes']>=r['minimum_free_reserve_bytes']
assert len(r['sources'])==4 and len(r['archives'])==4 and len(r['recipes'])==2
originals={(s['phase'],s['worker']):s for s in old['sources']}
canonical=0
for source in r['sources']:
    prior=originals[(source['phase'],source['worker'])]
    for key in ('original_archive_name','original_physical','canonical_bytes','canonical_sha256','rows','frames'):
        assert source[key]==prior[key],key
    assert source['full_source_hashes_verified'] is True and source['publication_elapsed_ns']>0
    canonical+=source['canonical_bytes']
    ref=next(x for x in r['archives'] if (x['identity']['phase'],x['identity']['worker'])==(source['phase'],source['worker']))
    assert ref['identity']['size_bytes']==source['canonical_bytes'] and ref['identity']['sha256']==source['canonical_sha256']
    assert ref['scope_sha256']==r['scope_sha256'] and ref['kind']=='objects'
for ref in r['recipes']:
    prior=next(x for x in old['recipes'] if x['identity']['phase']==ref['identity']['phase'])
    for key in ('phase','run_id','size_bytes','sha256'):assert ref['identity'][key]==prior['identity'][key]
    assert ref['kind']=='recipes' and ref['scope_sha256']==r['scope_sha256']
assert len(r['reopened_readbacks'])==4
assert {(x['phase'],x['backend']) for x in r['reopened_readbacks']}=={
    (p,w) for p in ('warmup','measurement') for w in ('native','reference')}
for row in r['reopened_readbacks']:
    ref=next(x for x in r['recipes'] if x['identity']['phase']==row['phase'])
    assert row['size_bytes']==ref['identity']['size_bytes'] and row['sha256']==ref['identity']['sha256']
    assert row['matches_original_joined'] is True and row['elapsed_ns']>0
for unit in r['post_study_units']:
    assert all(k in unit.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0'))
assert r['profile']['reference_image_sha256']==b['reference_image_sha256']
assert r['profile']['reference_implementation_sha256']==b['reference_implementation_sha256']
assert sha(ROOT/'tools/stage18_reference_decoder_native_v1.cpp')==b['reference_native_source_sha256']
assert hashlib.sha256((ROOT/'tools/stage18_reference_decoder_native_v1.cpp').read_bytes()+(ROOT/'tools/stage18_reference_decoder_v1.py').read_bytes()).hexdigest()==b['reference_implementation_sha256']
python_checks=r['python_qualification_readbacks'];assert len(python_checks)==2
assert {x['phase'] for x in python_checks}=={'warmup','measurement'}
for row in python_checks:
    target=next(x['identity'] for x in r['recipes'] if x['identity']['phase']==row['phase'])
    assert row['complete'] is True and row['canonical_bytes']==target['size_bytes'] and row['canonical_sha256']==target['sha256']
    assert row['elapsed_ns']>0
assert r['profile']['joined_image_sha256']==b['joined_image_sha256']
assert r['profile']['joined_implementation_sha256']==b['joined_implementation_sha256']
assert r['profile']['joined_reconstruction_profile']=='STAGE18-JOINED-FROM-S180-PRIMARY-NATIVE-v1'
assert sha(ROOT/'tools/stage18_join_native_v1.cpp')==b['joined_native_source_sha256']
assert sha(ROOT/'tools/stage18_join_native_v1.hpp')==b['joined_native_header_sha256']
assert hashlib.sha256((ROOT/'tools/stage18_join_native_v1.cpp').read_bytes()+(ROOT/'tools/stage18_join_native_v1.hpp').read_bytes()+(ROOT/'tools/stage18_join_native_v1.py').read_bytes()).hexdigest()==b['joined_implementation_sha256']
timings=r['codec_timings'];assert all(t['complete'] is True for t in timings)
writes=[t for t in timings if t['operation']=='codec_write']
reads=[t for t in timings if t['operation']=='codec_read']
joins=[t for t in timings if t['operation']=='publish_joined']
assert len(writes)==4 and len(reads)==28 and len(joins)==2 and len(timings)==34
assert sum(t['canonical_bytes'] for t in writes)==canonical
backend=[]
for name in ('native','reference','python-reference'):
    selected=[t for t in reads if t['backend']==name]
    passes=1 if name=='python-reference' else 3
    assert len(selected)==4*passes and sum(t['canonical_bytes'] for t in selected)==passes*canonical
    backend.append(dict(backend=name,calls=4*passes,canonical_bytes=passes*canonical,active_ns=sum(t['active_ns'] for t in selected)))
total_primary_bytes=sum(x['physical']['size_bytes'] for x in r['archives'])
for name,key in (('fresh-process-body.py','fresh_process_body_sha256'),('fresh-process-launcher.py','fresh_process_launcher_sha256'),('fresh-process-input.json','fresh_process_input_sha256')):
    assert sha(PACKET/name)==b[key]
fresh=read(PACKET/'fresh-process-proof.json');inputs=read(PACKET/'fresh-process-input.json')
assert fresh['status']=='PASSED' and fresh['elapsed_ns']<180*10**9
assert fresh['source_proof_sha256']==sha(PACKET/'stand-proof.json')==inputs['proof_sha256']
assert fresh['scope_sha256']==r['scope_sha256']==inputs['scope_sha256']
assert fresh['qualification_root']==r['qualification_root']==inputs['root']
assert fresh['profile']==r['profile'] and fresh['implementation_sha256']==b['implementation_sha256']
assert fresh['metadata_references_replayed']==6 and fresh['fully_read_recipe_count']==1
assert fresh['store_usage']==inputs['usage']==[r['store_allocated_charge_bytes'],r['store_entry_count']]
assert fresh['data_files_written']==fresh['new_research_measurements']==0
assert fresh['execution_authority'] is False and fresh['release_authority'] is False
assert fresh['affinity_requested']==2 and fresh['affinity_verified']==[2]
assert len(fresh['readbacks'])==3 and {x['backend'] for x in fresh['readbacks']}=={'native','reference','python-reference'}
for row in fresh['readbacks']:
    assert row['canonical_bytes']==inputs['reference']['identity']['size_bytes']
    assert row['canonical_sha256']==inputs['reference']['identity']['sha256']
for unit in fresh['post_study_units']:
    assert all(k in unit.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0'))
print(json.dumps(dict(status='PASSED',stand_proof_sha256=sha(PACKET/'stand-proof.json'),
    source_bindings_sha256=sha(PACKET/'source-bindings.json'),elapsed_ns=r['elapsed_ns'],
    source_archives=4,fresh_process_elapsed_ns=fresh['elapsed_ns'],fresh_process_metadata_references_replayed=6,
    fresh_process_fully_read_recipe_count=1,fresh_process_complete_readbacks=3,primary_canonical_bytes=canonical,new_primary_container_bytes=total_primary_bytes,
    joined_recipe_count=2,joined_canonical_bytes=sum(x['identity']['size_bytes'] for x in r['recipes']),
    reopened_complete_joined_readbacks=4,store_allocated_charge_bytes=r['store_allocated_charge_bytes'],
    source_publication_elapsed_ns=sum(x['publication_elapsed_ns'] for x in r['sources']),
    python_qualification_elapsed_ns=sum(x['elapsed_ns'] for x in python_checks),python_qualification_complete_joined_streams=2,python_qualification_source_archives_verified=4,
    core_proof_excluding_extra_python_qualification_elapsed_ns=r['elapsed_ns']-sum(x['elapsed_ns'] for x in python_checks),
    write_with_source_walk_elapsed_ns=sum(t['elapsed_ns'] for t in writes),
    publish_joined_elapsed_ns=sum(t['elapsed_ns'] for t in joins),
    reopened_joined_elapsed_ns=sum(t['elapsed_ns'] for t in r['reopened_readbacks']),
    active_read_times=backend,write_and_read_times_are_nested_not_additive=True,
    complete_physical_and_canonical_hashes_verified=True,new_research_measurements=0,
    whole_capture_matrix_or_future_budget_qualified=False,execution_authority=False,
    release_authority=False),sort_keys=True,indent=2))
