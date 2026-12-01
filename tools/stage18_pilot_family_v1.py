"""Bounded recorded Stage18 family lineage/restoration/recovery, offline only.

Frame/original custody and native publication remain caller-authenticated. Metadata
consistency never grants empirical qualification, a retry, release or execution.
"""
from functools import lru_cache
import hashlib
import json

from jsonschema import Draft202012Validator
import stage18_pilot_capture_v1 as capture

FRAME='cpu-prefetch-stage18-pilot-family-capture/1'
NATIVE='cpu-prefetch-stage18-pilot-family-observations/1'
SCHEMA='cpu-prefetch-stage18-pilot-family/1'
FAILURE='cpu-prefetch-stage18-pilot-family-failure/1'
BINDING=tuple('cell_ordinal temporal_block_ordinal block_id whole_plot_ordinal requested_hardware_state placement working_set_class load_level context_id shared_context_ordinal arena_namespace node_order_namespace warmup_ns measurement_ns'.split())
FALSE_FLAGS=('original_capture_frame_custody_verified','all_actual_captures_revalidated','native_publisher_qualified',
    'native_layout_binding_verified','physical_geometry_verified','hardware_state_verified','physical_shared_lifetime_verified',
    'unobserved_prepared_context_cleanup_qualified','live_environment_restoration_verified','operational_exit_verified',
    'scientific_family_qualified','recovery_order_effect_qualified','whole_process_memory_qualified','resource_admission_performed',
    'complete_runtime_qualified','operational_window_started','retry_authorized','storage_release_authorized','execution_authority','phase18_authority')
before=capture.controls.before
exact=capture.arena.exact
sha=capture.phase.tail._sha
uint=capture.phase.tail.inputs._u
obj=capture.phase.kernel.raw._object


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 family: '+str(message))
        self.audit=dict(schema_version=FAILURE,status='FAILED_NO_PUBLICATION',reason=str(message)[:2048],
            partial_evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(value,message):
    if not value:raise Error(message)


@lru_cache(maxsize=3)
def _validator(kind):
    name=('stage18-demo-family-v1.schema.json' if kind=='demo-family' else
          'stage18-pilot-family-'+('capture-v1.schema.json' if kind=='frame' else 'v1.schema.json'))
    with (capture.phase.ROOT/'config/schemas'/name).open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded family schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _copy(value,maximum_bytes,maximum_nodes,deadline):
    for v,label in ((maximum_bytes,'metadata byte limit'),(maximum_nodes,'metadata node limit')):uint(v,label,minimum=1,maximum=2**63-1)
    value,pages=capture.controls._snapshot(value,maximum_bytes,maximum_nodes,deadline)
    need(not pages,'plain family metadata required');return value


def _capture_frame(e,binding,maximum_family_metadata_bytes,maximum_family_metadata_nodes,deadline):
    c=e.control;p=e.parameters;r=e.report;life=r['arena_report']['publication_report']['lifecycle_report'];origin=c['native_result_before_publication_returns']['clock_origin']['absolute_nanoseconds']
    phases=life['phase_reports'];start=min(capture.controls.legacy.common.clock(row['begin'],origin,'family first residency') for row in c['residency'])
    private=[];page=p['geometry']['base_page_bytes']
    for i,region in enumerate(r['controls_report']['regions'][:7]):
        guard=page if i in (3,4,6) else 0
        private.append(dict(address=region['address']-guard,bytes=region['bytes']+guard))
    monitor=p['final']['monitor_mapping'];private.append(dict(address=monitor['mapping']['address'],bytes=monitor['requested']['bytes']))
    frame=dict(schema_version=FRAME,family_id=binding['family_id'],boot_id=binding['boot_id'],
        observation_binding_scope='CALLER_AUTHENTICATES_ORIGINAL_CAPTURE_HOST_FAMILY_AND_BOOT',
        execution_ordinal=r['execution_ordinal'],run_id=r['run_id'],declaration_sha256=r['declaration_sha256'],
        prospective_capture_sha256=sha(e.capture),capture_binding={k:e.capture[k] for k in BINDING},
        original_control_artifact=r['original_control_artifact'],combined_capture_report_sha256=sha(r),original_control_derived=True,
        source_bank_report_sha256=r['controls_report']['source_bank_report_sha256'],requested_geometry=p['geometry'],hardware_control=p['hardware'],
        recorded_readback_state=r['controls_report']['recorded_readback_state'],shared_data=c['shared_data'],family_context_cleanup=p['cleanup'],
        shared_regions=r['controls_report']['regions'][7:],private_intervals=private,node_order_sha256=e.selected['node_order']['sha256'],
        replay_binding_sha256=r['arena_report']['replay_binding_sha256'],phase_sources=[v['source_binding'] for v in phases],
        phase_counts=[dict(offered=v['reconciliation']['offered_count'],accepted=v['reconciliation']['accepted_count'],full=v['reconciliation']['full_count']) for v in phases],
        measurement_estimability_gate=r['measurement_estimability_gate'],observed_begin_absolute_nanoseconds=origin+start//1000,
        observed_end_absolute_nanoseconds=origin+life['drain_checkpoints_ticks'][1]//1000,
        phase_windows=[dict(begin_absolute_nanoseconds=origin+w['phase_origin']['relative_picoseconds']//1000,
            checkpoint_absolute_nanoseconds=origin+life['drain_checkpoints_ticks'][i]//1000,duration_ticks=w['duration_ticks']) for i,w in enumerate(r['controls_report']['phase_windows'])],
        recorded_residency_queries_checked=54,execution_authority=False,phase18_authority=False)
    frame['shared_identity_sha256']=sha(dict(shared_data=frame['shared_data'],geometry=frame['requested_geometry'],node_sha256=frame['node_order_sha256'],replay_binding_sha256=frame['replay_binding_sha256']))
    frame=_copy(frame,maximum_family_metadata_bytes,maximum_family_metadata_nodes,deadline)
    need(next(_validator('frame').iter_errors(frame),None) is None,'family capture schema differs')
    return frame


def validate_family_capture(root,*,observation_binding,maximum_family_metadata_bytes,maximum_family_metadata_nodes,**arguments):
    try:
        deadline=arguments['deadline_ns'];before(deadline)
        binding=_copy(observation_binding,maximum_family_metadata_bytes,maximum_family_metadata_nodes,deadline)
        obj(binding,'family_id boot_id','caller-authenticated capture host binding')
        for value in binding.values():need(type(value) is str and 0<len(value)<=256,'explicit capture family/boot identity required')
        with capture._validated_capture(root,**arguments) as e:
            frame=_capture_frame(e,binding,maximum_family_metadata_bytes,maximum_family_metadata_nodes,deadline)
        before(deadline);return frame
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error


def _hardware(value):
    obj(value,'identity prestate software_prefetch_mapping_id','family hardware')
    exact(value['identity'],dict(family=6,model=62),'family stand identity')
    exact(value['software_prefetch_mapping_id'],'X86-64-PREFETCHT0-ONLY-v1','family emitter mapping')
    need(type(value['prestate']) is list and value['prestate'],'explicit nonempty CPU/prestate required');seen=set()
    for row in value['prestate']:
        obj(row,'cpu value','full prestate');cpu=uint(row['cpu'],'prestate CPU',maximum=2**32-1);v=uint(row['value'],'full prestate')
        need(cpu not in seen and v&15==0,'unique CPU/H0 baseline required');seen.add(cpu)
    return value['prestate']


def _interval(region):
    obj(region,'address bytes','address interval');a=uint(region['address'],'region address',minimum=1);b=uint(region['bytes'],'region bytes',minimum=1)
    need(a+b<=2**64-1,'address interval overflow');return a,a+b


def _overlap(a,b):return a[0]<b[1] and b[0]<a[1]


def _validate_family(*,declaration,frames,native_result,hardware_control,maximum_frame_bytes,maximum_metadata_bytes,
                    maximum_metadata_nodes,maximum_total_frame_bytes,deadline_ns,_demo=False):
    try:
        before(deadline_ns);uint(maximum_total_frame_bytes,'total frame byte budget',minimum=1,maximum=2**63-1)
        uint(maximum_frame_bytes,'frame byte budget',minimum=1,maximum=2**63-1)
        declaration=capture.phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns);digest=sha(declaration)
        is_demo=declaration['schema_version']=='cpu-prefetch-stage18-demo-input-declaration/1'
        need(is_demo is _demo,'family public profile/declaration differs')
        captures=len(declaration['captures']);context_count=len(declaration['shared_contexts'])
        plots_count=len(declaration['whole_plots']);source_count=len(declaration['schedules'])
        native_schema='cpu-prefetch-stage18-demo-family-observations/1' if _demo else NATIVE
        meta=_copy(native_result,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        hardware=_copy(hardware_control,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns);prestate=_hardware(hardware)
        obj(meta,'schema_version declaration_sha256 family_id boot_id clock_suite_id status whole_plots contexts execution_authority phase18_authority','family observations')
        exact(meta['schema_version'],native_schema,'family original format');exact(meta['declaration_sha256'],digest,'family declaration')
        exact(meta['clock_suite_id'],capture.phase.kernel.raw.CLOCK_SUITE_ID,'one MONOTONIC_RAW clock domain')
        for k in ('family_id','boot_id'):need(type(meta[k]) is str and 0<len(meta[k])<=256,'explicit family/boot identity required')
        for k in ('execution_authority','phase18_authority'):exact(meta[k],False,'family observations grant no authority')
        need(meta['status'] in ('COMPLETE','STOPPED'),'explicit complete/stopped status required')
        need(type(meta['whole_plots']) is list and len(meta['whole_plots'])<=plots_count and type(meta['contexts']) is list and len(meta['contexts'])<=context_count,'bounded plot/context observations required')
        contexts={}
        for c in meta['contexts']:
            obj(c,'shared_context_ordinal begin_absolute_nanoseconds release_begin_absolute_nanoseconds release_end_absolute_nanoseconds cleanup','context lifetime')
            i=uint(c['shared_context_ordinal'],'context ordinal',maximum=context_count-1);need(i not in contexts,'duplicate context lifetime')
            times=[uint(c[k],k) for k in ('begin_absolute_nanoseconds','release_begin_absolute_nanoseconds','release_end_absolute_nanoseconds')]
            need(times[0]<times[1]<=times[2],'context lifetime/release clock order differs');contexts[i]=c
        plots={};previous_restore=None
        for i,p in enumerate(meta['whole_plots']):
            obj(p,'whole_plot_ordinal block_id requested_hardware_state recovery restore_begin_absolute_nanoseconds restore_end_absolute_nanoseconds apply_readbacks restore_readbacks independent_restore_observations','plot observations')
            expected=declaration['whole_plots'][i]
            for k in ('whole_plot_ordinal','block_id','requested_hardware_state'):exact(p[k],expected[k],'plot '+k)
            recovery=p['recovery'];obj(recovery,'begin_absolute_nanoseconds end_absolute_nanoseconds begin_status end_status','recovery clock')
            for k in ('begin_status','end_status'):exact(recovery[k],0,'recovery sample status')
            a=uint(recovery['begin_absolute_nanoseconds'],'recovery begin');b=uint(recovery['end_absolute_nanoseconds'],'recovery end')
            need(b-a>=expected['recovery_before_ns'],'observed recovery shorter than approved60s')
            if previous_restore is not None:need(a>=previous_restore,'recovery precedes previous plot restoration')
            restore=[uint(p[k],k) for k in ('restore_begin_absolute_nanoseconds','restore_end_absolute_nanoseconds')]
            need(b<=restore[0]<=restore[1],'restore/recovery clock order differs');previous_restore=restore[1]
            h1=p['requested_hardware_state']=='H1'
            exact(p['apply_readbacks'],[dict(cpu=r['cpu'],complete_value=r['value']|15) for r in prestate] if h1 else [],'complete per-plot apply readbacks')
            exact(p['restore_readbacks'],[dict(cpu=r['cpu'],complete_value=r['value']) for r in reversed(prestate)] if h1 else [],'reverse complete per-plot restore readbacks')
            exact(p['independent_restore_observations'],[dict(cpu=r['cpu'],requested_prestate=r['value'],observed_value=r['value'],read_succeeded=True) for r in prestate],'independent full-value restoration')
            plots[i]=p
        if plots:
            start=plots[0]['recovery']['begin_absolute_nanoseconds']
            end=max([p['restore_end_absolute_nanoseconds'] for p in plots.values()]+[c['release_end_absolute_nanoseconds'] for c in contexts.values()])
            need(end-start<=declaration['operational_cap_ns'],'recorded family span exceeds prospective cap')
        seen={};sources={};plot_bounds={};control_hashes=set();capture_hashes=set();replay_contexts={};previous_end=None;count=total=unresolved=0;failed=None;first_estimability_failure=None;failed_estimability=0;source_bank=None
        stream_hash=hashlib.sha256();totals=[dict(offered=0,accepted=0,full=0) for _ in range(2)];warm_loss=0
        iterator=iter(frames)
        while True:
            before(deadline_ns)
            try:frame=next(iterator)
            except StopIteration:break
            before(deadline_ns);need(count<captures,'extra capture after full matrix');need(failed is None,'capture after first known failed measurement gate')
            frame=_copy(frame,maximum_frame_bytes,maximum_metadata_nodes,deadline_ns)
            need(next(_validator('frame').iter_errors(frame),None) is None,'family frame schema differs')
            raw=capture.phase.tail.inputs.archive.canonical(frame);total+=len(raw);need(total<=maximum_total_frame_bytes,'total frame byte budget exceeded')
            stream_hash.update(len(raw).to_bytes(8,'big'));stream_hash.update(raw)
            row=declaration['captures'][count]
            for k,v in dict(execution_ordinal=count,run_id=row['run_id'],declaration_sha256=digest,prospective_capture_sha256=sha(row),family_id=meta['family_id'],boot_id=meta['boot_id'],capture_binding={k:row[k] for k in BINDING},hardware_control=hardware,recorded_readback_state=row['requested_hardware_state']).items():exact(frame[k],v,'family frame '+k)
            control_hash=frame['original_control_artifact']['sha256'];report_hash=frame['combined_capture_report_sha256']
            need(control_hash not in control_hashes and report_hash not in capture_hashes,'original control/combined capture receipt reused across distinct captures')
            control_hashes.add(control_hash);capture_hashes.add(report_hash)
            bank=frame['source_bank_report_sha256']
            if source_bank is None:source_bank=bank
            exact(bank,source_bank,'one complete original source bank')
            g=frame['requested_geometry'];need(g['shared_node']==g['producer_node'] and ((g['producer_node']==g['consumer_node'])==(row['placement']=='NEAR')),'shared geometry/placement differs')
            need(g['producer_cpu']!=g['consumer_cpu'] and {g['producer_cpu'],g['consumer_cpu']}<={r['cpu'] for r in prestate},'complete distinct worker CPU prestate required')
            context=row['shared_context_ordinal'];need(context in contexts,'missing context cleanup/lifetime');life=contexts[context]
            replay_hash=frame['replay_binding_sha256']
            need(replay_hash not in replay_contexts or replay_contexts[replay_hash]==context,'context-bound replay digest reused by another shared context')
            replay_contexts[replay_hash]=context
            exact(frame['family_context_cleanup'],life['cleanup'],'same original context cleanup')
            exact(life['cleanup']['binding'],{k:row[k] for k in ('shared_context_ordinal','block_id','arena_namespace','node_order_namespace')},'context cleanup binding')
            shared_regions,_=capture.controls.legacy._shared(dict(shared_data=frame['shared_data']),dict(row,requested_geometry=g),dict(region_bytes=[0]*7+[r['bytes'] for r in frame['shared_regions']]),life['cleanup']['mappings'])
            exact(shared_regions,frame['shared_regions'],'shared mapping regions')
            identity=sha(dict(shared_data=frame['shared_data'],geometry=g,node_sha256=frame['node_order_sha256'],replay_binding_sha256=frame['replay_binding_sha256']))
            exact(frame['shared_identity_sha256'],identity,'complete shared identity digest')
            begin=frame['observed_begin_absolute_nanoseconds'];end=frame['observed_end_absolute_nanoseconds']
            need(begin<=end and life['begin_absolute_nanoseconds']<=begin and end<=life['release_begin_absolute_nanoseconds'],'capture outside recorded context lifetime')
            if previous_end is not None:need(begin>=previous_end,'overlapping/reordered capture observations')
            previous_end=end
            if context in seen:exact(seen[context]['identity'],identity,'unchanged persistent context across all paired captures');seen[context]['count']+=1
            else:seen[context]=dict(identity=identity,count=1,regions=shared_regions)
            windows=frame['phase_windows'];need(begin<=windows[0]['begin_absolute_nanoseconds']<=windows[0]['checkpoint_absolute_nanoseconds']<=windows[1]['begin_absolute_nanoseconds']<=windows[1]['checkpoint_absolute_nanoseconds']==end,'family phase chronology differs')
            for i,(source,counts,window) in enumerate(zip(frame['phase_sources'],frame['phase_counts'],windows,strict=True)):
                scheduled=declaration['schedules'][row['native_phase_windows'][i]['source_ordinal']]
                for k in ('source_ordinal','artifact_id','phase','origin_ticks','horizon_ticks'):exact(source[k],scheduled[k],'original paired source '+k)
                exact(source['offered_count'],counts['offered'],'source offered count');need(counts['offered']==counts['accepted']+counts['full'] and counts['offered']<=scheduled['maximum_offered_count'],'phase accepted/FULL/count ceiling differs')
                if i==1:need(counts['offered']>0,'native scheduled measurement cannot be empty')
                exact(window['duration_ticks'],row['native_phase_windows'][i]['duration_ticks'],'fixed declared phase duration')
                sid=source['source_ordinal']
                if sid in sources:exact(sources[sid],source,'same original schedule across package/hardware pairs')
                else:sources[sid]=source
                for k in totals[i]:totals[i][k]+=counts[k]
            plot=row['whole_plot_ordinal'];need(plot in plots,'missing actual plot observations')
            p=plots[plot];need(p['recovery']['end_absolute_nanoseconds']<=begin and end<=p['restore_begin_absolute_nanoseconds'],'capture outside recovered/restored plot interval')
            plot_bounds[plot]=end
            for region in frame['private_intervals']:
                private=_interval(region)
                for ci,lifetime in contexts.items():
                    if _overlap((begin,end+1),(lifetime['begin_absolute_nanoseconds'],lifetime['release_end_absolute_nanoseconds'])):
                        for mapping in lifetime['cleanup']['mappings'].values():
                            need(not _overlap(private,_interval(dict(address=mapping['mapping']['address'],bytes=mapping['requested']['bytes']))),'private/guard/monitor overlaps a live persistent context')
            gate=frame['measurement_estimability_gate'];full=frame['phase_counts'][1]['full']
            if full:exact(gate,'FAIL','measurement FULL fails separate gate')
            if gate=='FAIL':
                if first_estimability_failure is None:first_estimability_failure=count
                failed_estimability+=1
                if not _demo or full:failed=count
            if gate=='UNRESOLVED':unresolved+=1
            if frame['phase_counts'][0]['full']:warm_loss+=1
            count+=1
        exact(set(contexts),set(seen),'all and only observed contexts');exact(set(plots),set(plot_bounds),'all and only observed plots')
        if meta['status']=='COMPLETE':
            need(count==captures and failed is None,'complete matrix requires all captures without a stopping gate')
            need(len(contexts)==context_count and len(plots)==plots_count and len(sources)==source_count and all(c['count']==30 for c in seen.values()),'complete paired population differs')
        else:need(count<captures or failed==captures-1,'stopped status requires incomplete prefix or terminal failure')
        for i,ci in contexts.items():
            for j,cj in contexts.items():
                if j<=i:continue
                if _overlap((ci['begin_absolute_nanoseconds'],ci['release_end_absolute_nanoseconds']),(cj['begin_absolute_nanoseconds'],cj['release_end_absolute_nanoseconds'])):
                    for a in seen[i]['regions']:
                        for b in seen[j]['regions']:need(not _overlap(_interval(dict(address=a['address'],bytes=a['bytes'])),_interval(dict(address=b['address'],bytes=b['bytes']))),'simultaneous shared contexts overlap')
        result=dict(schema_version='cpu-prefetch-stage18-demo-family/1' if _demo else SCHEMA,status=meta['status'],declaration_sha256=digest,family_observations_sha256=sha(meta),
            family_id=meta['family_id'],boot_id=meta['boot_id'],capture_frame_stream_sha256=stream_hash.hexdigest(),capture_frame_bytes=total,
            captures_checked=count,contexts_checked=len(contexts),whole_plots_checked=len(plots),paired_sources_checked=len(sources),
            phase_count_totals=totals,unresolved_estimability_count=unresolved,warmup_full_capture_count=warm_loss,first_failed_gate_ordinal=failed,
            recorded_family_consistency_verified=True,recorded_context_lifetime_consistency_verified=True,recorded_restore_readbacks_verified=True,
            recorded_recovery_intervals_verified=True,**{k:False for k in FALSE_FLAGS})
        if _demo:
            result.update(exploratory_only=True,formal_d402_credit=False,
                first_failed_estimability_ordinal=first_estimability_failure,failed_estimability_count=failed_estimability)
        need(next(_validator('demo-family' if _demo else 'family').iter_errors(result),None) is None,'family result schema differs');before(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error


def validate_family(*,declaration,frames,native_result,hardware_control,maximum_frame_bytes,maximum_metadata_bytes,
                    maximum_metadata_nodes,maximum_total_frame_bytes,deadline_ns):
    return _validate_family(declaration=declaration,frames=frames,native_result=native_result,
        hardware_control=hardware_control,maximum_frame_bytes=maximum_frame_bytes,
        maximum_metadata_bytes=maximum_metadata_bytes,maximum_metadata_nodes=maximum_metadata_nodes,
        maximum_total_frame_bytes=maximum_total_frame_bytes,deadline_ns=deadline_ns,_demo=False)
