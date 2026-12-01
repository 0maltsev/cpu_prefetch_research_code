"""Cold D402 native layouts from replayed D411 declarations and explicit requests.

These are ceiling projections, never source bindings or executable session plans.
Requested page sizes and hypothetical MSR values are not hardware observations.
"""
import contextlib
import hashlib
import os
import selectors
import subprocess
import time

import stage17_formal_archive_v1 as archive
import stage17_formal_archive_runtime_v1 as runtime
import stage18_pilot_input_v1 as inputs

REQUEST='cpu-prefetch-stage18-pilot-native-layout-request/1'
REPORT='cpu-prefetch-stage18-pilot-native-layouts/1'
PROOF='cpu-prefetch-stage18-pilot-layout-proof/1'
DEMO_REQUEST='cpu-prefetch-stage18-demo-native-layout-request/1'
DEMO_REPORT='cpu-prefetch-stage18-demo-native-layouts/1'
DEMO_PROOF='cpu-prefetch-stage18-demo-layout-proof/1'


def _demo(declaration):
    # Call only after strict input replay, or for matching a prepared request.
    return declaration['schema_version'] in ('cpu-prefetch-stage18-demo-input-declaration/1',DEMO_REQUEST)

METADATA_LIMIT=16*1024**2
STDERR_LIMIT=65536
MAX_IMAGE=256*1024**2


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 native layout: '+message)


def sha(document):return hashlib.sha256(archive.canonical(document)).hexdigest()


def _fields(value,expected):
    need(type(value) is dict and set(value)==set(expected),'explicit field set differs')


def _metadata(value,deadline):
    inputs._strict_controls(value,deadline,maximum_nodes=500000)
    # Bound the aggregate escaped representation before the encoder allocates it.
    pending=[value];budget=0
    def string_bytes(text):
        need(len(text)<=METADATA_LIMIT,'metadata text byte bound exceeded')
        return 2+len(text.encode())+text.count('"')+text.count('\\')+sum(text.count(chr(i))*5 for i in range(32))
    while pending:
        inputs.policy._before(deadline)
        item=pending.pop()
        if type(item) is dict:
            budget+=2+max(0,len(item)-1)+len(item)
            for key in item:
                budget+=string_bytes(key)
                need(budget<=METADATA_LIMIT,'metadata aggregate byte bound exceeded')
            pending.extend(item.values())
        elif type(item) is list:
            budget+=2+max(0,len(item)-1);pending.extend(item)
        elif type(item) is str:budget+=string_bytes(item)
        elif type(item) is int:
            inputs._u(item,'metadata scalar');budget+=len(str(item))
        else:budget+=5 if item is False else 4
        need(budget<=METADATA_LIMIT,'metadata aggregate byte bound exceeded')
    raw=archive.canonical(value)
    need(len(raw)<=METADATA_LIMIT,'metadata byte bound exceeded')
    return archive.parse_json(raw)


def _uint_fields(row,names):
    _fields(row,names)
    for name in names:inputs._u(row[name],'native '+name)


def _layout(row):
    _fields(row,('core_bytes','monitor_bytes','total_mapping_bytes','region_bytes','workers'))
    for key in ('core_bytes','monitor_bytes','total_mapping_bytes'):inputs._u(row[key],'native '+key,minimum=1)
    need(type(row['region_bytes']) is list and len(row['region_bytes'])==9,'nine native layout regions required')
    for n in row['region_bytes']:inputs._u(n,'native region bytes',minimum=1)
    workers=row['workers']
    _fields(workers,('records_bytes','producer_bytes','consumer_bytes','schedule_offsets','emitter_object','package_object','phases'))
    for key in ('records_bytes','producer_bytes','consumer_bytes','emitter_object','package_object'):inputs._u(workers[key],'native '+key)
    need(type(workers['schedule_offsets']) is list and len(workers['schedule_offsets'])==2,'two native schedule offsets required')
    for n in workers['schedule_offsets']:inputs._u(n,'native schedule offset')
    need(type(workers['phases']) is list and len(workers['phases'])==2,'two native phase layouts required')
    for phase in workers['phases']:
        _fields(phase,('producer_object','producer_raw','consumer_object','consumer_raw','raw'))
        for key in ('producer_object','producer_raw','consumer_object','consumer_raw'):inputs._u(phase[key],'native '+key)
        _uint_fields(phase['raw'],('producer_bytes','consumer_bytes'))


def prepare(declaration,*,context_requests,capture_requests,deadline_ns):
    """Replay D411 and project only declared ceilings; no count/seed selection."""
    try:
        verified=inputs.verify(declaration,deadline_ns=deadline_ns)
        requested=_metadata(dict(contexts=context_requests,captures=capture_requests),deadline_ns)
        contexts=requested['contexts'];captures=requested['captures']
        need(type(contexts) is list and len(contexts)==len(verified['shared_contexts']),'complete explicit contexts required')
        need(type(captures) is list and len(captures)==len(verified['captures']),'complete explicit controls required')
        out_contexts=[];out_captures=[]
        for ordinal,(row,request) in enumerate(zip(verified['shared_contexts'],contexts,strict=True)):
            _fields(request,('shared_context_ordinal','requested_geometry','r2_distance'))
            need(type(request['shared_context_ordinal']) is int and request['shared_context_ordinal']==ordinal,'requested context order differs')
            out_contexts.append(dict(shared_context_ordinal=ordinal,block_ordinal=ordinal//6,
                seed_hex=verified['block_inputs'][ordinal//6]['seed_hex'],
                **{k:row[k] for k in ('placement','working_set_class','arena_namespace','node_order_namespace')},
                requested_geometry=request['requested_geometry'],r2_distance=request['r2_distance']))
        for ordinal,(row,request) in enumerate(zip(verified['captures'],captures,strict=True)):
            inputs.policy._before(deadline_ns)
            _fields(request,('execution_ordinal','resources','monitoring','hardware','phases','barrier_poll_limit'))
            need(type(request['execution_ordinal']) is int and request['execution_ordinal']==ordinal,'requested capture order differs')
            need(type(request['phases']) is list and len(request['phases'])==2,'two explicit phase controls required')
            phases=[]
            for window,controls in zip(row['native_phase_windows'],request['phases'],strict=True):
                _fields(controls,('producer_attempt_limit','consumer_poll_limit','drain_duration_ticks'))
                source=verified['schedules'][window['source_ordinal']]
                # The generic layout API's offered_count is populated internally
                # from this ceiling. No actual offered count is manufactured.
                phases.append(dict(**{k:window[k] for k in ('source_ordinal','source_origin_ticks','source_horizon_ticks','count_ceiling')},
                    schedule_id=source['artifact_id'],namespace_id=source['namespace_id'],**controls))
            out_captures.append(dict(**{k:row[k] for k in ('execution_ordinal','cell_ordinal','shared_context_ordinal',
                'package','requested_hardware_state','run_id','warmup_run_id','warmup_ns','measurement_ns')},
                block_ordinal=row['temporal_block_ordinal'],phases=phases,
                **{k:request[k] for k in ('resources','monitoring','hardware','barrier_poll_limit')}))
        result=dict(schema_version=DEMO_REQUEST if _demo(verified) else REQUEST,approved_selector_sha256=verified['approved_selector_sha256'],
            approved_method_contract_sha256=verified['approved_method_contract_sha256'],declaration_sha256=sha(verified),
            source_count_basis='PROSPECTIVE_CEILINGS_ONLY',contexts=out_contexts,captures=out_captures)
        if _demo(verified):result['demo_first_hardware_state']=verified['whole_plots'][0]['requested_hardware_state']
        result=_metadata(result,deadline_ns);inputs.policy._before(deadline_ns)
        return result
    except Error:raise
    except (inputs.Error,inputs.policy.Error,ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:
        raise Error('Stage18 native layout: '+str(error)) from error


def _run(image,raw,deadline):
    """Pinned image/input and bounded pipes under one absolute deadline."""
    need(type(image) is runtime.ImageBinding and type(image.size_bytes) is int
         and 0<image.size_bytes<=MAX_IMAGE,'bounded explicit native image binding required')
    process=None
    with contextlib.ExitStack() as stack:
        executable=runtime._pin_image(image,deadline,stack)
        control=runtime._sealed_input(raw,'stage18-native-layout-request')
        stack.callback(os.close,control)
        try:
            inputs.policy._before(deadline)
            process=subprocess.Popen([f'/proc/self/fd/{executable}',f'/proc/self/fd/{control}'],
                pass_fds=(executable,control),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                shell=False,close_fds=True,env={'PATH':'/usr/bin:/bin','LC_ALL':'C','TZ':'UTC',
                    'ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1'})
            output=[bytearray(),bytearray()];bounds=(METADATA_LIMIT,STDERR_LIMIT)
            with selectors.DefaultSelector() as selector:
                for i,stream in enumerate((process.stdout,process.stderr)):
                    os.set_blocking(stream.fileno(),False);selector.register(stream,selectors.EVENT_READ,i)
                while selector.get_map():
                    inputs.policy._before(deadline)
                    for key,_ in selector.select(min(.05,max(0,(deadline-time.monotonic_ns())/1e9))):
                        i=key.data
                        chunk=os.read(key.fd,min(65536,bounds[i]-len(output[i])+1))
                        if not chunk:selector.unregister(key.fileobj)
                        else:
                            output[i].extend(chunk)
                            need(len(output[i])<=bounds[i],'native console byte bound exceeded')
            inputs.policy._before(deadline)
            process.wait(timeout=max(.001,(deadline-time.monotonic_ns())/1e9))
            need(process.returncode==0,'native description failed: '+output[1][:1024].decode(errors='replace'))
            inputs.policy._before(deadline)
            return archive.parse_json(bytes(output[0]).strip())
        finally:
            if process is not None:
                if process.poll() is None:process.kill()
                process.wait()
                process.stdout.close();process.stderr.close()


def describe(declaration,*,context_requests,capture_requests,image,deadline_ns):
    """Compute real native layouts; return bound software evidence only."""
    try:
        request=prepare(declaration,context_requests=context_requests,capture_requests=capture_requests,deadline_ns=deadline_ns)
        report=_run(image,archive.canonical(request),deadline_ns)
        need(type(report) is dict and report.get('schema_version')==(DEMO_REPORT if _demo(request) else REPORT),'native report schema differs')
        _fields(report,('schema_version','declaration_sha256','native_request_sha256','source_count_basis',
            'geometry_status','source_status','hardware_status','source_generation_performed','session_admission_performed',
            'hardware_state_verified','whole_process_memory_qualified','execution_authority','phase18_authority','contexts','captures'))
        need(report['declaration_sha256']==request['declaration_sha256'] and report['native_request_sha256']==sha(request),
             'native report input binding differs')
        for key,value in dict(geometry_status='REQUESTED_NOT_VERIFIED',source_status='CEILINGS_ONLY_NO_SOURCE_BYTES',
                hardware_status='DECLARED_NOT_OBSERVED',source_count_basis='PROSPECTIVE_CEILINGS_ONLY').items():
            need(report[key]==value,'native scope differs')
        for key in ('source_generation_performed','session_admission_performed','hardware_state_verified',
                'whole_process_memory_qualified','execution_authority','phase18_authority'):
            need(report[key] is False,'native authority/scope differs')
        need(type(report['contexts']) is list and len(report['contexts'])==len(request['contexts'])
             and type(report['captures']) is list and len(report['captures'])==len(request['captures']),'native complete matrix differs')
        for i,row in enumerate(report['contexts']):
            _uint_fields(row,('shared_context_ordinal','records_bytes','queues_bytes'))
            need(row['shared_context_ordinal']==i and row['records_bytes']>0 and row['queues_bytes']>0,'native context order/layout differs')
        for i,(row,expected) in enumerate(zip(report['captures'],request['captures'],strict=True)):
            _fields(row,('execution_ordinal','cell_ordinal','expected_layout'));_layout(row['expected_layout'])
            need(type(row['execution_ordinal']) is int and row['execution_ordinal']==i
                 and type(row['cell_ordinal']) is int and row['cell_ordinal']==expected['cell_ordinal'],
                 'native capture order differs')
            measured=row['expected_layout'];regions=measured['region_bytes'];workers=measured['workers']
            page=request['contexts'][expected['shared_context_ordinal']]['requested_geometry']['base_page_bytes']
            shared=report['contexts'][expected['shared_context_ordinal']]
            need(measured['total_mapping_bytes']==sum(regions)+measured['monitor_bytes']+3*page
                 and measured['core_bytes']==regions[5] and regions[:3]==[workers[k] for k in ('records_bytes','producer_bytes','consumer_bytes')]
                 and regions[7:]==[shared['records_bytes'],shared['queues_bytes']], 'native layout accounting differs')
        inputs.policy._before(deadline_ns)
        return dict(schema_version=DEMO_PROOF if _demo(request) else PROOF,declaration_sha256=request['declaration_sha256'],native_request_sha256=sha(request),
            native_image_sha256=image.sha256,native_image_size_bytes=image.size_bytes,report=report,
            **{key:False for key in inputs.UNQUALIFIED_FIELDS if key!='native_input_adapter_implemented'},
            native_input_adapter_implemented=True,native_layouts_computed=True,
            source_payload_verification_performed=False,hardware_observation_performed=False)
    except Error:raise
    except (inputs.Error,inputs.policy.Error,ValueError,TypeError,KeyError,OSError,ArithmeticError,
            RuntimeError,subprocess.TimeoutExpired) as error:
        raise Error('Stage18 native layout: '+str(error)) from error
