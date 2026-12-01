"""Prospective D402 source/native declarations, never runnable session plans.

Explicit candidate seeds/orders/ceilings only. No random draws, schedule bytes,
namespace leases, geometry observations, native layouts or execution are made.
"""
import hashlib
import json
import re

import stage17_formal_archive_v1 as archive
import stage17_formal_plan_v1 as factors
import stage18_pilot_stability_v1 as policy

SCHEMA='cpu-prefetch-stage18-pilot-input-declaration/1'
METHOD='D402-QHCB8-PROSPECTIVE-INPUT-v1'
CELLS=tuple(sorted(factors.cells('Q16c')))
NS=10**9
MAX_U64=2**64-1
MAX_BYTES=2**63-1
CONTROL_LIMIT=2*1024**2
DECLARATION_LIMIT=16*1024**2
SOURCE_TICKS_PER_NS=1000  # Fixed logical picosecond source format, not TSC Hz.
UNQUALIFIED_FIELDS=('campaign_plan_selected','randomization_provenance_verified','seed_role_disjointness_verified',
    'namespace_reservation_verified','namespace_consumed','physical_sources_generated',
    'source_bytes_verified','accepted_generation_verified','native_input_adapter_implemented',
    'native_layouts_verified','hardware_state_verified','whole_operational_eta_qualified',
    'whole_resource_profile_qualified','storage_policy_selected','independent_review_verified',
    'operational_window_started','launch_ready','source_generation_authority','measurement_authority',
    'execution_authority','phase18_authority')


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 pilot input: '+message)


def _u(value,label,*,maximum=MAX_U64,minimum=0):
    need(type(value) is int and minimum<=value<=maximum,label+' requires bounded exact integer')
    return value


def _identity(value,label):
    need(type(value) is str and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.:-]{0,47}',value),label+' requires canonical candidate text')
    return value


def _id(value):
    need(0<len(value.encode())<=256,'derived identity exceeds native source limit')
    return value


def _strict_controls(value,deadline,maximum_nodes=100000):
    # JCS may render an integral float as an integer. Reject it before encoding,
    # and bound malformed/cyclic containers before a recursive JSON traversal.
    pending=[(value,0)];seen=0
    while pending:
        item,depth=pending.pop();seen+=1
        if seen%256==1:policy._before(deadline)
        need(depth<=32 and seen+len(pending)<=maximum_nodes,'control structure limit')
        if type(item) is dict:
            need(all(type(k) is str for k in item),'control object keys must be strings')
            need(seen+len(pending)+len(item)<=maximum_nodes,'control node limit')
            pending.extend((v,depth+1) for v in item.values())
        elif type(item) is list:
            need(seen+len(pending)+len(item)<=maximum_nodes,'control node limit')
            pending.extend((v,depth+1) for v in item)
        else:
            need(type(item) in (str,int,bool,type(None)),'exact scalar controls required; floats forbidden')


def _snapshot(blocks,limits,deadline,block_count=8):
    need(type(blocks) is list and len(blocks)==block_count and type(limits) is list and len(limits)==block_count*36,'complete blocks and all explicit phase limits required')
    value=dict(block_inputs=blocks,source_limits=limits);_strict_controls(value,deadline)
    raw=archive.canonical(value)
    need(len(raw)<=CONTROL_LIMIT,'bounded control declaration required')
    copy=archive.parse_json(raw)
    return copy['block_inputs'],copy['source_limits']


def _build(*,declaration_id,platform_id,build_id,block_inputs,source_limits,deadline_ns):
    selector,method=policy._approval(deadline_ns)
    need(method['complete_blocks']==8 and method['captures_per_block']==180 and method['maximum_captures']==1440,'approved complete matrix differs')
    return _compile(declaration_id=declaration_id,platform_id=platform_id,build_id=build_id,
        block_inputs=block_inputs,source_limits=source_limits,deadline_ns=deadline_ns,selector=selector,method=method,
        selector_sha=policy.SELECTOR_SHA,schema=SCHEMA,method_id=METHOD,namespace_stage='PILOT',run_stage='STAGE18_QUALIFICATION_PILOT')


def _compile(*,declaration_id,platform_id,build_id,block_inputs,source_limits,deadline_ns,selector,method,
             selector_sha,schema,method_id,namespace_stage,run_stage):
    # Private common encoding only. Public full/demo builders obtain their own
    # exact frozen approvals; public full build accepts no method override.
    policy._before(deadline_ns)
    block_count=method['complete_blocks']
    for value,label in ((declaration_id,'declaration ID'),(platform_id,'platform ID'),(build_id,'build ID')):_identity(value,label)
    blocks,limits=_snapshot(block_inputs,source_limits,deadline_ns,block_count)
    need(block_count>0 and method['captures_per_block']==180 and method['maximum_captures']==180*block_count,'approved matrix dimensions differ')
    science=json.loads(policy._bound_file(**dict(path=selector['previous_selected_science']['path'],
        size=selector['previous_selected_science']['size_bytes'],digest=selector['previous_selected_science']['sha256'])))
    rates=science['load_reference']['offered_rates']
    contexts=method['contexts'];by_context={c['context_id']:c for c in contexts}
    need(len(contexts)==len(by_context)==18,'exact approved contexts required')
    block_ids=[b['block_id'] for b in method['blocks']]
    cell_map={c[0]:c for c in CELLS};allowed={h:{c[0] for c in CELLS if c[1]==h} for h in ('H0','H1')}
    seeds=set()
    for i,b in enumerate(blocks):
        need(type(b) is dict and set(b)=={'block_id','seed_hex','cell_orders'} and b['block_id']==block_ids[i],'approved block identity/order differs')
        seed=b['seed_hex']
        need(type(seed) is str and re.fullmatch('[0-9a-f]{64}',seed) and seed not in seeds,'eight distinct explicit32-byte candidate seeds required')
        seeds.add(seed);orders=b['cell_orders']
        need(type(orders) is dict and set(orders)=={'H0','H1'},'both candidate whole-plot cell orders required')
        for h,order in orders.items():
            need(type(order) is list and len(order)==90 and all(type(c) is int for c in order)
                 and set(order)==allowed[h],'exact90-cell order for requested hardware state required')
    indexed={}
    for row in limits:
        need(type(row) is dict and set(row)=={'block_id','context_id','phase','origin_ticks','maximum_offered_count'},'phase source-limit fields differ')
        key=(row['block_id'],row['context_id'],row['phase'])
        need(key[0] in block_ids and key[1] in by_context and key[2] in ('warmup','measurement') and key not in indexed,'unknown/duplicate source coordinates')
        _u(row['origin_ticks'],'source origin')
        _u(row['maximum_offered_count'],'source ceiling',minimum=1,maximum=MAX_BYTES//16)
        indexed[key]=row
    need(len(indexed)==block_count*18*2,'complete per-block source limits required; no broadcast')
    shared=[];schedules=[];whole_plots=[];captures=[];normalized_limits=[]
    shared_slots={};source_slots={};retained=vector_peak=pair_peak=windows=0
    for bi,block in enumerate(blocks):
        policy._before(deadline_ns)
        prefix=f'2.0.0-pre.3/STAGE18/{namespace_stage}/{platform_id}/{build_id}/{declaration_id}/{block["block_id"]}'
        for placement in ('NEAR','FAR'):
            for working in ('L2_RESIDENT','LLC_RESIDENT','BEYOND_LLC'):
                ordinal=len(shared);key=(bi,placement,working);shared_slots[key]=ordinal
                arena=_id(prefix+'/ARENA/'+placement+'/'+working)
                node=_id(prefix+'/NODE_ORDER/'+placement+'/'+working)
                shared.append(dict(shared_context_ordinal=ordinal,block_id=block['block_id'],placement=placement,
                    working_set_class=working,arena_namespace=arena,node_order_namespace=node,
                    arena_seed_id=_id(arena+'/SEED'),node_order_seed_id=_id(node+'/SEED'),
                    requested_geometry=None,verified_geometry=None,node_order_artifact=None))
        for context in contexts:
            pair=[]
            for phase in ('warmup','measurement'):
                limit=indexed[(block['block_id'],context['context_id'],phase)];normalized_limits.append(limit)
                duration=method['warmup']['duration_ns'] if phase=='warmup' else context['measurement_horizon_ns']
                ticks=_u(duration*SOURCE_TICKS_PER_NS,'logical source duration',minimum=1)
                end=_u(limit['origin_ticks']+ticks,'source endpoint overflow',minimum=1)
                ceiling=limit['maximum_offered_count'];payload=8*ceiling
                vector_peak=max(vector_peak,retained+16*ceiling);retained+=payload
                _u(vector_peak,'all-retained source model',maximum=MAX_BYTES)
                namespace=_id(prefix+'/SCHEDULE/'+context['placement']+'/'+context['working_set_class']+'/'+context['load_level']+'/'+phase.upper())
                ordinal=len(schedules);source_slots[(bi,context['context_id'],phase)]=ordinal
                schedules.append(dict(source_ordinal=ordinal,block_id=block['block_id'],context_id=context['context_id'],
                    placement=context['placement'],working_set_class=context['working_set_class'],load_level=context['load_level'],phase=phase,
                    namespace_id=namespace,parent_namespace_id=_id(prefix+'/'+phase.upper()),seed_id=_id(namespace+'/SEED'),
                    artifact_id=_id(namespace+':deadlines'),source_artifact_format='SCHEDULE-ABS-U64BE-v1',
                    seed_role='WARMUP' if phase=='warmup' else 'PILOT',nominal_rate_events_per_second=rates[context['load_level']],
                    origin_ticks=limit['origin_ticks'],horizon_ticks=end,duration_ticks=ticks,duration_ns=duration,
                    maximum_offered_count=ceiling,payload_ceiling_bytes=payload,offered_count=None,canonical_sha256=None))
                pair.append(ceiling)
            pair_peak=max(pair_peak,16*pair[0],8*pair[0]+16*pair[1])
        order=method['blocks'][bi]
        for plot_index,h in enumerate((order['hardware_first'],order['hardware_second'])):
            plot_ordinal=len(whole_plots)
            whole_plots.append(dict(whole_plot_ordinal=plot_ordinal,block_id=block['block_id'],requested_hardware_state=h,
                verified_hardware_state=None,recovery_before_ns=method['recovery']['duration_ns'],first_execution_ordinal=len(captures)))
            for cell in block['cell_orders'][h]:
                _,state,package,placement,working,load=cell_map[cell]
                context=next(c for c in contexts if (c['placement'],c['working_set_class'],c['load_level'])==(placement,working,load))
                shared_ordinal=shared_slots[(bi,placement,working)];common=shared[shared_ordinal]
                run=_id(prefix+f'/{state}/{package}/{placement}/{working}/{load}/RUN000')
                phase_rows=[]
                for phase in ('warmup','measurement'):
                    ordinal=source_slots[(bi,context['context_id'],phase)];s=schedules[ordinal]
                    phase_rows.append(dict(phase=phase,source_ordinal=ordinal,duration_ticks=s['duration_ticks'],
                        source_origin_ticks=s['origin_ticks'],source_horizon_ticks=s['horizon_ticks'],
                        count_ceiling=s['maximum_offered_count'],offered_count=None,source_artifact=None,
                        producer_attempt_limit=None,raw_capacity_rows=None))
                captures.append(dict(execution_ordinal=len(captures),cell_ordinal=cell,temporal_block_ordinal=bi,
                    block_id=block['block_id'],repetition_ordinal=bi,whole_plot_ordinal=plot_ordinal,
                    requested_hardware_state=state,verified_hardware_state=None,package=package,
                    placement=placement,working_set_class=working,load_level=load,context_id=context['context_id'],
                    run_id=run,warmup_run_id=_id(run+':WARMUP'),
                    run_identity=dict(protocol_version='2.0.0-pre.3',stage=run_stage,platform_id=platform_id,
                        build_id=build_id,block_id=block['block_id'],block_role=method['block_role'],hardware_whole_plot=plot_ordinal,
                        package=package,placement=placement,working_set_class=working,load_level=load,within_cell_run_ordinal=0),
                    shared_context_ordinal=shared_ordinal,arena_namespace=common['arena_namespace'],node_order_namespace=common['node_order_namespace'],
                    warmup_ns=method['warmup']['duration_ns'],measurement_ns=context['measurement_horizon_ns'],
                    warmup_regime=method['warmup']['regime'],native_phase_windows=phase_rows,
                    requested_geometry=None,verified_geometry=None,native_layout=None))
                windows+=method['warmup']['duration_ns']+context['measurement_horizon_ns']
    identifiers=[s['namespace_id'] for s in schedules]+[v[k] for v in shared for k in ('arena_namespace','node_order_namespace')]
    need(len(set(identifiers))==48*block_count,'source/shared namespace alias')
    minimum=_u(windows+sum(p['recovery_before_ns'] for p in whole_plots),'window/recovery floor')
    result=dict(schema_version=schema,method_id=method_id,approved_selector_sha256=selector_sha,
        approved_method_contract_sha256=selector['approved_method_contract']['sha256'],
        declaration_id=declaration_id,platform_id=platform_id,build_id=build_id,block_role=method['block_role'],
        block_inputs=blocks,source_limits=normalized_limits,captures=captures,shared_contexts=shared,schedules=schedules,whole_plots=whole_plots,
        source_count_basis='PROSPECTIVE_CEILINGS_ONLY',source_tick_domain='LOGICAL_PICOSECONDS_NOT_HARDWARE_TSC',verified_tsc_hz=None,
        source_ceiling_model=dict(basis='ALL_DECLARED_SCHEDULE_VECTORS_RETAINED_WITH_16N_TRANSIENT_LOAD_MODEL',
            payload_bytes=retained,all_retained_vector_load_peak_bytes=vector_peak,one_pair_vector_load_peak_bytes=pair_peak,
            fixed_loader_state_and_other_memory_included=False,whole_process_memory_qualified=False),
        minimum_windows_and_recovery_ns=minimum,operational_cap_ns=method['prospective_operational_cap_seconds']*NS,
        measurement_cohort=method['measurement_cohort'],window_start_monotonic_ns=None,window_end_monotonic_ns=None,
        **{k:False for k in UNQUALIFIED_FIELDS})
    policy._before(deadline_ns)
    need(len(archive.canonical(result))<=DECLARATION_LIMIT,'compiled declaration byte ceiling exceeded')
    policy._before(deadline_ns);return result


def build(**kwargs):
    try:return _build(**kwargs)
    except Error:raise
    except (policy.Error,ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:
        raise Error('Stage18 pilot input: '+str(error)) from error


def verify(document,*,deadline_ns):
    """Full canonical replay; candidate orders remain unverified as random draws."""
    try:
        policy._before(deadline_ns)
        if type(document) is dict and document.get('schema_version')=='cpu-prefetch-stage18-demo-input-declaration/1':
            import stage18_demo_input_v1 as demo
            return demo.verify(document,deadline_ns=deadline_ns)
        if type(document) is dict and document.get('schema_version')=='cpu-prefetch-stage18-pilot-input-declaration/2':
            import stage18_pilot_input_v2 as compact
            return compact.verify(document,deadline_ns=deadline_ns)
        need(type(document) is dict and document.get('schema_version')==SCHEMA,'distinct Stage18 declaration schema required')
        _strict_controls(document,deadline_ns,maximum_nodes=500000)
        raw=archive.canonical(document);need(len(raw)<=DECLARATION_LIMIT,'bounded declaration required')
        expected=build(**{k:document[k] for k in ('declaration_id','platform_id','build_id','block_inputs','source_limits')},deadline_ns=deadline_ns)
        need(raw==archive.canonical(expected),'complete declaration drift; not a runnable plan')
        policy._before(deadline_ns);return expected
    except Error:raise
    except (policy.Error,ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:
        raise Error('Stage18 pilot input: '+str(error)) from error
