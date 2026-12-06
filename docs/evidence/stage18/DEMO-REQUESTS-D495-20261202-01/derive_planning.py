"""Reproduce cold D495 arithmetic; no sources, hardware, grants or admission.

Run from the repository root. Read only the pinned D494 declaration and retained
D495 native description. Output describes requested ceilings and an inherited
symbolic allocation model, never a qualified whole-process resource bound.
"""
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_demo_operator_v1 as operator
import stage17_s180_resource_plan_v1 as inherited
import stage17_q16c_resource_bounds_v1 as allocation
import stage18_native_memory_v1 as memory
import stage18_cold_archive_v1 as archive

HOME=Path(__file__).resolve().parent
raw=(ROOT/'config/stage18/candidates/demo360-20261202-01/declaration.json').read_bytes()
assert len(raw)==905880 and hashlib.sha256(raw).hexdigest()=='60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97'
declaration=json.loads(raw)
contexts,captures=operator.compile_requests(declaration,declared_prestate=[dict(cpu=n,value=0) for n in (0,1,8)],
    deadline_ns=time.monotonic_ns()+120*10**9)
request=operator.owned.layouts.prepare(declaration,context_requests=contexts,capture_requests=captures,
    deadline_ns=time.monotonic_ns()+120*10**9)
request_raw=operator.archive.canonical(request)
assert len(request_raw)==6020103 and hashlib.sha256(request_raw).hexdigest()=='5dafc3afdb40fbe3d59b61fd3f1191b773812050e7f421161ccfa99c9a3349da'
proof_raw=(HOME/'development-native-layouts.json').read_bytes()
assert len(proof_raw)==264627 and hashlib.sha256(proof_raw).hexdigest()=='57e35e219f384bb3969c26b64397e84e615a4b076933217d5b8ea2cdba3e55b4'
proof=json.loads(proof_raw);report=proof['report']
assert proof['native_layouts_computed'] and not proof['native_layouts_verified'] and not proof['execution_authority']
assert proof['native_request_sha256']==hashlib.sha256(request_raw).hexdigest()
assert len(report['contexts'])==12 and len(report['captures'])==360
compress_bound=allocation.zstd_bounder('/usr/lib/libzstd.so.1.5.7')


def archive_bound(size,block):
    # Current Stage18 frame overhead is104, not the historical Stage17 64.
    full,tail=divmod(size,block)
    return 16+archive.MAX_HEADER+56+full*(104+compress_bound(block))+(104+compress_bound(tail) if tail else 0)


persistent=sum(r['records_bytes']+r['queues_bytes'] for r in report['contexts'])
vectors=sum(s['payload_ceiling_bytes'] for s in declaration['schedules'])
rows=[];cache={}
for requested,computed,declared in zip(request['captures'],report['captures'],declaration['captures'],strict=True):
    ordinal=requested['execution_ordinal'];assert ordinal==computed['execution_ordinal']==declared['execution_ordinal']
    layout=computed['expected_layout'];raw_extents=[];archive_primary=0
    for phase,run in zip(requested['phases'],(declared['warmup_run_id'],declared['run_id']),strict=True):
        _,producer,consumer,_=operator.archive.row_layout(run)
        for width in (producer,consumer):
            size=phase['count_ceiling']*width;raw_extents.append(size)
            archive_primary+=archive_bound(size,min(8192,archive.MAX_BLOCK//width)*width)
    node_bytes=8*(request['contexts'][requested['shared_context_ordinal']]['requested_geometry']['capacity']+1)
    key=operator.archive.canonical(dict(layout=layout,monitoring=requested['monitoring'],resources=requested['resources']))
    if key not in cache:cache[key]=inherited.metadata_envelope(layout,requested['monitoring'],requested['resources'])
    meta=cache[key]
    ledger=memory.publication_ledger(layout=layout,page_bytes=4096,persistent_shared_bytes=persistent,
        retained_source_vector_bytes=vectors,maximum_primary_copy_bytes=max(raw_extents),
        control_heap_model_bytes=meta['cold_heap_model_bytes'],sink_retained_payload_bytes=None,
        external_process_caps_bytes={})
    rows.append(dict(execution_ordinal=ordinal,cell_ordinal=requested['cell_ordinal'],
        raw_wire_payload_ceiling_bytes=sum(raw_extents),node_order_bytes=node_bytes,
        primary_and_node_archive_upper_bytes=archive_primary+archive_bound(node_bytes,archive.MAX_BLOCK),
        inherited_control_model_bytes=meta['control_bytes'],inherited_cold_heap_model_bytes=meta['cold_heap_model_bytes'],
        native_memory_ledger=ledger))
observed=json.loads((HOME/'stand-planning-observation.json').read_bytes())
reserved=5_000_000_000_000+512*1024**3+256*1024**3+16*1024**3
result=dict(schema_version='cpu-prefetch-stage18-demo-cold-request-planning/1',
    declaration_sha256=hashlib.sha256(raw).hexdigest(),native_request_sha256=hashlib.sha256(request_raw).hexdigest(),
    captures=360,shared_contexts=12,source_count_basis='PROSPECTIVE_UPPER_CEILINGS',
    maximum_capture_mapping_bytes=max(r['expected_layout']['total_mapping_bytes'] for r in report['captures']),
    persistent_shared_mapping_bytes=persistent,retained_source_vector_ceiling_bytes=vectors,
    raw_family_wire_payload_ceiling_bytes=sum(r['raw_wire_payload_ceiling_bytes'] for r in rows),
    primary_and_node_archive_upper_bytes=sum(r['primary_and_node_archive_upper_bytes'] for r in rows),
    maximum_primary_and_node_archive_upper_bytes=max(r['primary_and_node_archive_upper_bytes'] for r in rows),
    inherited_control_model_family_bytes=sum(r['inherited_control_model_bytes'] for r in rows),
    maximum_inherited_control_model_bytes=max(r['inherited_control_model_bytes'] for r in rows),
    maximum_inherited_cold_heap_model_bytes=max(r['inherited_cold_heap_model_bytes'] for r in rows),
    storage_policy_reservation_bytes=reserved,prior_observed_available_bytes=observed['available_bytes'],
    prior_observation_reservation_headroom_bytes=observed['available_bytes']-reserved,
    whole_control_ceiling_proved=False,whole_archive_upper_bytes=None,whole_memory_upper_bound_bytes=None,
    whole_operational_eta_qualified=False,whole_resource_profile_qualified=False,
    caveats=['Archive bound covers only four primary streams and node order per capture; no compression credit.',
        'Control and heap numbers use inherited symbolic type/allocation assumptions and fixed allowances.',
        'Stage18 fixed fields need explicit allowance coverage; sink/controller/analysis/OS resources remain separate.',
        'The Debug native image supplies cold software layouts, not current clean release or hardware qualification.',
        'Storage headroom is a prior observation, not a reservation or live launch-time sufficiency proof.'],
    rows=rows,execution_authority=False,scientific_measurements=0)
print(json.dumps(result,sort_keys=True,indent=2))
