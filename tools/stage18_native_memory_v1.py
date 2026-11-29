"""Cold Stage18 allocation candidates and liveness ledger, never admission.

An authenticated record's declared source count is not fresh payload verification.
No sources are generated/changed, no active plan is returned, and allocator/RSS
or whole-resource certification cannot be obtained from this arithmetic.
"""
import copy
import re
import stage17_raw_stream_decoder_v1 as wire

MAX=(1<<63)-1


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 native memory: '+message)


def integer(n,label,minimum=0):
    need(type(n) is int and minimum<=n<=MAX,label+' requires bounded integer');return n


def add(*values):return integer(sum(values),'computed extent')


def exact_capacity_candidate(*,resources,phases,run_ids,count_basis):
    need(count_basis=='EXACT_DECLARED_COUNTS','prospective ceilings are not realized source counts')
    need(type(resources) is dict and type(phases) is list and len(phases)==2,'two explicit phases/resources required')
    caps=resources.get('phase_capacity');need(type(caps) is list and len(caps)==2,'two original capacities required')
    need(type(run_ids) is list and len(run_ids)==2 and run_ids[0]!=run_ids[1],'distinct original run identities required')
    result=copy.deepcopy(resources);out_phases=copy.deepcopy(phases);rows=[];old_total=new_total=0
    for i,(p,cap,run) in enumerate(zip(phases,caps,run_ids,strict=True)):
        need(type(p) is dict and type(cap) is dict and set(cap)=={'producer_primary_rows','consumer_primary_rows'},'phase/capacity fields differ')
        n=integer(p.get('offered_count'),'declared offered count',0 if i==0 else 1)
        limit=integer(p.get('producer_attempt_limit'),'producer attempt ceiling');need(n<=limit,'source exceeds attempt ceiling')
        ref=p.get('source_artifact')
        need(type(ref) is dict and set(ref)=={'artifact_id','sha256'} and type(ref['artifact_id']) is str
             and 0<len(ref['artifact_id'].encode())<=4096 and type(ref['sha256']) is str
             and re.fullmatch('[0-9a-f]{64}',ref['sha256']) is not None,'original source binding required')
        need(type(run) is str and 0<len(run.encode())<=4096,'bounded original run identity required')
        _,pw,cw,_=wire.row_layout(run)
        oldp=integer(cap.get('producer_primary_rows'),'producer capacity');oldc=integer(cap.get('consumer_primary_rows'),'consumer capacity')
        need(n<=min(oldp,oldc),'source exceeds an original raw capacity')
        allocated=max(1,n)  # Native service requires a positive attempt bound even for empty warmup.
        need(allocated<=min(oldp,oldc),'original capacities cannot cover positive native bound')
        old_total=add(old_total,oldp*pw,oldc*cw);new_total=add(new_total,allocated*pw,allocated*cw)
        result['phase_capacity'][i]=dict(producer_primary_rows=allocated,consumer_primary_rows=allocated)
        out_phases[i]['producer_attempt_limit']=allocated
        rows.append(dict(phase='warmup' if i==0 else 'measurement',run_id=run,source_artifact=copy.deepcopy(ref),
            declared_offered_count=n,producer_row_bytes=pw,consumer_row_bytes=cw,original_raw_bytes=oldp*pw+oldc*cw,allocated_row_capacity=allocated,candidate_raw_bytes=allocated*(pw+cw)))
    return dict(schema_version='cpu-prefetch-stage18-exact-raw-capacity-candidate/1',resources_candidate=result,phases_candidate=out_phases,phases=rows,
        original_raw_buffer_bytes=old_total,candidate_raw_buffer_bytes=new_total,raw_buffer_saving_bytes=old_total-new_total,
        input_count_basis=count_basis,source_payload_verification_performed=False,source_verification_required=True,
        native_layout_recalculation_required=True,scientific_or_production_admission=False,execution_authority=False)


def publication_ledger(*,layout,page_bytes,persistent_shared_bytes,retained_source_vector_bytes,
                       maximum_primary_copy_bytes,control_heap_model_bytes,sink_retained_payload_bytes,
                       external_process_caps_bytes):
    page=integer(page_bytes,'explicit page bytes',1);need(page&(page-1)==0,'power-of-two page bytes required')
    need(type(layout) is dict,'explicit native layout required');regions=layout.get('region_bytes')
    need(type(regions) is list and len(regions)==9,'nine native regions required')
    for size in regions:integer(size,'region bytes',1);need(size%page==0,'whole page region required')
    monitor=integer(layout.get('monitor_bytes'),'monitor bytes',1);total=integer(layout.get('total_mapping_bytes'),'total mapping bytes',1)
    need(monitor%page==0 and total==add(*regions,monitor,3*page),'native total/guard-page accounting differs')
    persistent=integer(persistent_shared_bytes,'family shared mappings');need(persistent>=sum(regions[7:]),'family omits capture shared mappings')
    vectors=integer(retained_source_vector_bytes,'retained native source vectors');copy_bytes=integer(maximum_primary_copy_bytes,'one raw publication copy')
    if control_heap_model_bytes is not None:integer(control_heap_model_bytes,'control heap model')
    if sink_retained_payload_bytes is not None:integer(sink_retained_payload_bytes,'retained sink payload bound')
    need(type(external_process_caps_bytes) is dict,'explicit external process caps required')
    for name,n in external_process_caps_bytes.items():
        need(type(name) is str and name,'external component name required');integer(n,'external process cap')
    base=add(total-sum(regions[7:]),persistent,vectors)
    raw_peak=None if sink_retained_payload_bytes is None else add(base,copy_bytes,sink_retained_payload_bytes)
    control_peak=None if control_heap_model_bytes is None or sink_retained_payload_bytes is None else add(base,control_heap_model_bytes,sink_retained_payload_bytes)
    model=None if raw_peak is None or control_peak is None else add(max(raw_peak,control_peak),*external_process_caps_bytes.values())
    return dict(schema_version='cpu-prefetch-stage18-publication-memory-ledger/1',native_family_mapping_bytes=total-sum(regions[7:])+persistent,
        native_mapping_plus_source_vector_bytes=base,native_raw_publication_logical_bytes=raw_peak,native_control_model_bytes=control_peak,
        external_requested_caps_bytes=copy.deepcopy(external_process_caps_bytes),whole_collection_model_bytes=model,
        raw_publication_logical_floor_bytes=add(base,copy_bytes),whole_memory_upper_bound_bytes=None,
        allocator_rss_certified=False,whole_resource_profile_qualified=False,execution_authority=False)
