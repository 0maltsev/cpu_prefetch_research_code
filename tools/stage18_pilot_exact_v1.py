"""Exact-count layouts and source-bound templates from a live D414 owner.

Requested geometry/hardware remain unobserved. No maps, workers, namespace
claims, source generation or execution admission are created here.
"""
import os
import subprocess

import stage18_pilot_owned_sources_v1 as owned
import stage17_raw_stream_decoder_v1 as wire

layouts=owned.layouts
inputs=owned.inputs
archive=owned.archive
POLICIES=('PRESERVE_REQUESTED_BOUNDS','TIGHT_EXACT_COUNTS_V1')


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 exact capture: '+message)


def _owner(owner):
    need(type(owner) is owned._Owner,'live D414 source owner required')
    owner._check()


def _pair_numbers(value,label):
    need(type(value) is list and len(value)==2,'two '+label+' values required')
    for item in value:inputs._u(item,label)


def _accounting(layout,original,request):
    layouts._layout(layout);regions=layout['region_bytes'];workers=layout['workers']
    page=request['ceiling_request']['contexts'][original['shared_context_ordinal']]['requested_geometry']['base_page_bytes']
    resources=original['resources']
    need(layout['total_mapping_bytes']==sum(regions)+layout['monitor_bytes']+3*page
         and layout['core_bytes']==regions[5]
         and regions[:3]==[workers[k] for k in ('records_bytes','producer_bytes','consumer_bytes')]
         and regions[3:5]==[resources['workers'][k]['bytes'] for k in ('producer_stack','consumer_stack')]
         and regions[6]==resources['controller_stack']['bytes']
         and all(n%page==0 for n in [*regions,layout['monitor_bytes']]),'exact layout region/guard/stack accounting differs')


def prepare(*,owner,declaration,context_requests,capture_requests,capacity_policy,deadline_ns):
    try:
        _owner(owner);need(capacity_policy in POLICIES,'explicit capacity policy required')
        ceiling=layouts.prepare(declaration,context_requests=context_requests,capture_requests=capture_requests,deadline_ns=deadline_ns)
        proof=owner.proof()
        need(ceiling['declaration_sha256']==proof['declaration_sha256'],'source owner and complete declaration differ')
        report=archive.parse_json(owner.report())
        need(layouts.sha(report)==proof['source_bank_report_sha256'] and report['accepted_generation_verified'] is True,'live original provenance differs')
        bindings=[]
        for row in report['sources']:
            bindings.append(dict(source_ordinal=row['source_ordinal'],artifact_id=row['binary']['artifact_id'],
                namespace_id=row['namespace_id'],canonical_sha256=row['binary']['sha256'],offered_count=row['offered_count'],
                size_bytes=row['binary']['size_bytes'],origin_ticks=row['origin_ticks'],horizon_ticks=row['origin_ticks']+row['horizon_ticks']))
        source_count=72 if layouts._demo(ceiling) else 288
        need(len(bindings)==source_count and [r['source_ordinal'] for r in bindings]==list(range(source_count)),'complete original source catalog required')
        result=dict(schema_version='cpu-prefetch-stage18-exact-demo-family-input/1' if layouts._demo(ceiling) else 'cpu-prefetch-stage18-exact-pilot-family-input/1',capacity_policy=capacity_policy,
            ceiling_request=ceiling,source_bank_report_sha256=proof['source_bank_report_sha256'],source_bindings=bindings)
        result=layouts._metadata(result,deadline_ns);_owner(owner);inputs.policy._before(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,ArithmeticError) as error:
        raise Error('Stage18 exact preparation: '+str(error)) from error


def _validate_family(report,request,deadline):
    inputs._strict_controls(report,deadline,maximum_nodes=500000)
    layouts._fields(report,('schema_version','declaration_sha256','native_request_sha256','source_count_basis',
        'geometry_status','source_status','hardware_status','source_generation_performed','session_admission_performed',
        'hardware_state_verified','whole_process_memory_qualified','execution_authority','phase18_authority','contexts','captures',
        'ceiling_request_sha256','source_bank_report_sha256','capacity_policy','native_compatible_captures',
        'all_captures_native_compatible','accepted_generation_verified','native_capture_plan_prepared'))
    need(report['schema_version']==('cpu-prefetch-stage18-exact-demo-family/1' if layouts._demo(request['ceiling_request']) else 'cpu-prefetch-stage18-exact-pilot-family/1')
         and report['native_request_sha256']==layouts.sha(request)
         and report['ceiling_request_sha256']==layouts.sha(request['ceiling_request'])
         and report['declaration_sha256']==request['ceiling_request']['declaration_sha256']
         and report['source_bank_report_sha256']==request['source_bank_report_sha256']
         and report['capacity_policy']==request['capacity_policy'],'native exact family binding differs')
    for key,value in dict(source_count_basis='EXACT_ORIGINAL_COUNTS_PARENT_PROVENANCE',geometry_status='REQUESTED_NOT_VERIFIED',
        source_status='DECLARED_BINDINGS_NATIVE_BYTES_NOT_YET_LOADED',hardware_status='DECLARED_NOT_OBSERVED').items():
        need(report[key]==value,'native exact family scope differs')
    for key in ('source_generation_performed','session_admission_performed','hardware_state_verified','whole_process_memory_qualified',
                'execution_authority','phase18_authority','accepted_generation_verified','native_capture_plan_prepared'):
        need(report[key] is False,'native family falsely asserts authority/provenance')
    need(type(report['contexts']) is list and len(report['contexts'])==len(request['ceiling_request']['contexts']) and type(report['captures']) is list and len(report['captures'])==len(request['ceiling_request']['captures']),'complete exact family required')
    for i,row in enumerate(report['contexts']):
        layouts._uint_fields(row,('shared_context_ordinal','records_bytes','queues_bytes'))
        need(row['shared_context_ordinal']==i and row['records_bytes']>0 and row['queues_bytes']>0,'exact context order/positive size differs')
    compatible=0
    for i,(row,original) in enumerate(zip(report['captures'],request['ceiling_request']['captures'],strict=True)):
        layouts._fields(row,('execution_ordinal','cell_ordinal','source_ordinals','offered_counts','producer_attempt_limits',
            'phase_capacity','status','expected_layout'))
        need(type(row['execution_ordinal']) is int and row['execution_ordinal']==i and type(row['cell_ordinal']) is int
             and row['cell_ordinal']==original['cell_ordinal'],'exact capture order differs')
        ordinals=[p['source_ordinal'] for p in original['phases']];counts=[request['source_bindings'][j]['offered_count'] for j in ordinals]
        for field in ('source_ordinals','offered_counts','producer_attempt_limits'):_pair_numbers(row[field],field)
        need(type(row['phase_capacity']) is list and len(row['phase_capacity'])==2,'two raw capacities required')
        for cap in row['phase_capacity']:layouts._uint_fields(cap,('producer_primary_rows','consumer_primary_rows'))
        need(row['source_ordinals']==ordinals and row['offered_counts']==counts,'exact source membership/count differs')
        expected_attempts=[];expected_caps=[]
        for phase,n in enumerate(counts):
            if request['capacity_policy']=='TIGHT_EXACT_COUNTS_V1':
                bound=max(1,n);expected_attempts.append(bound);expected_caps.append(dict(producer_primary_rows=bound,consumer_primary_rows=bound))
            else:
                expected_attempts.append(original['phases'][phase]['producer_attempt_limit'])
                expected_caps.append(original['resources']['phase_capacity'][phase])
        need(row['producer_attempt_limits']==expected_attempts and row['phase_capacity']==expected_caps,'unselected raw/attempt capacity change')
        if counts[1]==0:
            need(row['status']=='INCOMPATIBLE_EMPTY_MEASUREMENT' and row['expected_layout'] is None,'empty measurement must remain explicitly incompatible')
            continue
        compatible+=1;need(row['status']=='NATIVE_LAYOUT_COMPUTED','nonempty native row status differs')
        layout=row['expected_layout'];_accounting(layout,original,request)
        page=request['ceiling_request']['contexts'][original['shared_context_ordinal']]['requested_geometry']['base_page_bytes']
        shared=report['contexts'][original['shared_context_ordinal']];regions=layout['region_bytes']
        need(layout['total_mapping_bytes']==sum(regions)+layout['monitor_bytes']+3*page
             and regions[7:]==[shared['records_bytes'],shared['queues_bytes']],'exact shared/private accounting differs')
        for phase,run in enumerate((original['warmup_run_id'],original['run_id'])):
            _,pw,cw,_=wire.row_layout(run);raw=layout['workers']['phases'][phase]['raw']
            need(raw['producer_bytes']==expected_caps[phase]['producer_primary_rows']*pw
                 and raw['consumer_bytes']==expected_caps[phase]['consumer_primary_rows']*cw,'exact native raw bytes differ from wire geometry')
    need(type(report['native_compatible_captures']) is int and report['native_compatible_captures']==compatible
         and report['all_captures_native_compatible'] is (compatible==len(request['ceiling_request']['captures'])),'exact compatibility summary differs')


def describe(*,owner,image,deadline_ns,**kwargs):
    try:
        request=prepare(owner=owner,deadline_ns=deadline_ns,**kwargs)
        report=layouts._run(image,archive.canonical(request),deadline_ns)
        _owner(owner);inputs.policy._before(deadline_ns);_validate_family(report,request,deadline_ns)
        _owner(owner);inputs.policy._before(deadline_ns)
        return dict(schema_version='cpu-prefetch-stage18-demo-exact-family-software-proof/1' if layouts._demo(request['ceiling_request']) else 'cpu-prefetch-stage18-exact-family-software-proof/1',native_image_sha256=image.sha256,
            live_owner_d413_provenance_verified=True,report=report,native_capture_plan_prepared=False,
            resource_admission_performed=False,execution_authority=False,phase18_authority=False)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,ArithmeticError,subprocess.TimeoutExpired) as error:
        raise Error('Stage18 exact family: '+str(error)) from error


def prepare_pair_templates(*,owner,pair,image,deadline_ns,**kwargs):
    try:
        _owner(owner);need(type(pair) is owned._Pair and pair._owner is owner,'pair must belong to the same live owner')
        request=prepare(owner=owner,deadline_ns=deadline_ns,**kwargs)
        source_pair,fds=pair.native_input(deadline_ns=deadline_ns)
        native=dict(schema_version='cpu-prefetch-stage18-capture-templates-input/1',family_input=request,source_pair=source_pair)
        native=layouts._metadata(native,deadline_ns);owner._fd_budget(12)
        offsets=tuple(os.lseek(fd,0,os.SEEK_CUR) for fd in fds)
        report=owned._run(image,archive.canonical(native),deadline_ns,fds)
        pair._check();_owner(owner);inputs.policy._before(deadline_ns)
        need(offsets==tuple(os.lseek(fd,0,os.SEEK_CUR) for fd in fds),'capture template loader changed borrowed offsets')
        inputs._strict_controls(report,deadline_ns)
        layouts._fields(report,('schema_version','native_request_sha256','exact_family_request_sha256','declaration_sha256',
            'source_bank_report_sha256','capacity_policy','captures','accepted_generation_verified','hardware_state_verified',
            'native_capture_ready','session_admission_performed','whole_process_memory_qualified','execution_authority','phase18_authority'))
        need(report['schema_version']=='cpu-prefetch-stage18-source-bound-capture-templates/1'
             and report['native_request_sha256']==layouts.sha(native) and report['exact_family_request_sha256']==layouts.sha(request)
             and report['declaration_sha256']==request['ceiling_request']['declaration_sha256']
             and report['source_bank_report_sha256']==request['source_bank_report_sha256']
             and report['capacity_policy']==request['capacity_policy'],'capture template binding differs')
        for key in ('accepted_generation_verified','hardware_state_verified','native_capture_ready','session_admission_performed',
                    'whole_process_memory_qualified','execution_authority','phase18_authority'):
            need(report[key] is False,'capture template falsely asserts authority')
        ordinal=source_pair['sources'][0]['source_ordinal']
        expected=[r for r in request['ceiling_request']['captures'] if r['phases'][0]['source_ordinal']==ordinal]
        need(type(report['captures']) is list and len(report['captures'])==len(expected)==10,'all ten paired settings required')
        counts=[r['offered_count'] for r in source_pair['sources']]
        for row,original in zip(report['captures'],expected,strict=True):
            layouts._fields(row,('execution_ordinal','cell_ordinal','offered_counts','expected_layout','source_bound_template_prepared',
                                'shared_arena_bound','empty_shared_view_rejected'))
            _pair_numbers(row['offered_counts'],'template offered counts')
            need(type(row['execution_ordinal']) is int and row['execution_ordinal']==original['execution_ordinal']
                 and type(row['cell_ordinal']) is int and row['cell_ordinal']==original['cell_ordinal']
                 and row['offered_counts']==counts,'capture template membership/count differs')
            _accounting(row['expected_layout'],original,request)
            limits=[max(1,n) for n in counts] if request['capacity_policy']=='TIGHT_EXACT_COUNTS_V1' else None
            for phase,run in enumerate((original['warmup_run_id'],original['run_id'])):
                _,pw,cw,_=wire.row_layout(run)
                cap=original['resources']['phase_capacity'][phase]
                p=limits[phase] if limits else cap['producer_primary_rows'];c=limits[phase] if limits else cap['consumer_primary_rows']
                raw=row['expected_layout']['workers']['phases'][phase]['raw']
                need(raw['producer_bytes']==p*pw and raw['consumer_bytes']==c*cw,'template raw bytes differ from source capacity policy')
            need(row['source_bound_template_prepared'] is True and row['shared_arena_bound'] is False
                 and row['empty_shared_view_rejected'] is True,'capture template preparation status differs')
        pair._check();_owner(owner);inputs.policy._before(deadline_ns)
        return dict(schema_version='cpu-prefetch-stage18-owned-capture-templates-proof/1',native_image_sha256=image.sha256,
            native_report=report,live_owner_d413_provenance_verified=True,native_templates_retained_after_child_exit=False,
            native_capture_ready=False,resource_admission_performed=False,execution_authority=False,phase18_authority=False)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,ArithmeticError,subprocess.TimeoutExpired) as error:
        raise Error('Stage18 exact capture templates: '+str(error)) from error
