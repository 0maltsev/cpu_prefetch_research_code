"""Offline original-control mapping/residency/MSR/cleanup evidence adapter.

Original publisher/custody, layout selection, recovery/restoration, raw/arena and
whole-family qualification remain separate. No hardware access or execution.
"""
from contextlib import ExitStack, contextmanager
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
from types import SimpleNamespace

from jsonschema import Draft202012Validator
import stage17_s180_capture_controls_v1 as legacy
import stage18_control_reader_v1 as reader
import stage18_pilot_lifecycle_v1 as lifecycle
import stage18_pilot_layout_v1 as layouts

phase=lifecycle.phase
CONTROL='cpu-prefetch-stage18-pilot-capture-control/1'
METHOD='D402-QHCB8-RETAINED-CONTROLS-v1'
SCHEMA='cpu-prefetch-stage18-pilot-controls/1'
FAILURE='cpu-prefetch-stage18-pilot-controls-failure/1'
FALSE_FLAGS=('hardware_state_verified','native_layout_binding_verified','native_publisher_qualified',
    'original_native_artifact_custody_verified','raw_reconciliation_performed','immutable_arena_verified',
    'complete_family_lineage_verified','run_validity_assessed','recovery_verified','restoration_verified',
    'resource_admission_performed','whole_process_memory_qualified','operational_window_started','execution_authority','phase18_authority')
OBS_FIELDS=tuple('schema_version method_id declaration_sha256 execution_ordinal prospective_capture requested_geometry '
    'completion_rule execution_authority inferential_validity_established phase18_authority '
    'native_result_before_publication_returns cleanup_observation_scope shared_data layout worker_mappings worker_stacks '
    'regions core monitor_arena worker_preparation tls_snapshots hardware_preparation thread_preparations controls residency '
    'environment_group_order environment_preparations environment_samples'.split())


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 controls: '+str(message))
        self.audit=dict(schema_version=FAILURE,status='FAILED_NO_PUBLICATION',reason=str(message)[:2048],
            original_evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(value,message):
    if not value:raise Error(message)


exact=legacy.exact
uint=legacy.uint
before=phase.tail.policy._before


@lru_cache(maxsize=1)
def _validator():
    with (phase.ROOT/'config/schemas/stage18-pilot-controls-v1.schema.json').open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded controls schema required')
    value=json.loads(raw);Draft202012Validator.check_schema(value);return Draft202012Validator(value)


def _snapshot(value,maximum_bytes,maximum_nodes,deadline):
    """Copy bounded metadata while retaining only live disk-backed page vectors."""
    charged=nodes=0;stores=[]
    def copy(item,depth=0):
        nonlocal charged,nodes
        nodes+=1
        if nodes%256==1:before(deadline)
        need(nodes<=maximum_nodes and depth<=48,'control metadata structure limit exceeded')
        if type(item) is reader.PageValues:
            item._store.check();stores.append(item);charged+=128;result=item
        elif type(item) is dict:
            need(all(type(k) is str for k in item),'control metadata keys differ')
            charged+=2+len(item);result={}
            for k,v in item.items():charged+=6*len(k)+3;need(charged<=maximum_bytes,'control metadata byte budget exceeded');result[k]=copy(v,depth+1)
        elif type(item) is list:
            charged+=2+len(item);result=[copy(v,depth+1) for v in item]
        else:
            need(type(item) in (str,int,bool,type(None)),'exact control scalar required')
            if type(item) is int:need(-(2**63)<=item<=2**64-1,'bounded control integer required')
            charged+=6*len(item)+2 if type(item) is str else 21;result=item
        need(charged<=maximum_bytes,'control metadata byte budget exceeded');return result
    result=copy(value);before(deadline);return result,stores


def _resource_view(capture,g,resources,monitoring,hardware,layout,bounds,sources,cpus,capacity_policy):
    phase.kernel.raw._object(g,'producer_cpu consumer_cpu producer_node consumer_node shared_node capacity cache_line_bytes base_page_bytes','explicit requested geometry')
    for k,v in g.items():phase.tail.inputs._u(v,'geometry '+k)
    n=g['capacity'];page=g['base_page_bytes'];line=g['cache_line_bytes']
    need(n>=8 and not n&(n-1) and 64<=line<=page and not line&(line-1) and not page&(page-1),'native power-of-two geometry required')
    need(g['producer_cpu']!=g['consumer_cpu'],'distinct worker CPUs required')
    need(g['shared_node']==g['producer_node'] and ((g['producer_node']==g['consumer_node'])==(capture['placement']=='NEAR')),'declared placement/node relationship differs')
    for k in ('producer_cpu','consumer_cpu'):need(g[k]<=2**32-1,'native uint32 CPU range exceeded')
    for k in ('producer_node','consumer_node','shared_node'):need(g[k]<64,'native x86-64 LP64 NUMA mask exceeded')
    phase.kernel.raw._object(resources,'workers controller_stack tls_module_capacity thread_stat_bytes thread_status_bytes thread_affinity_words initial_consumer_state phase_capacity','native resource declaration')
    phase.kernel.raw._object(resources['workers'],'producer_stack consumer_stack','native worker stack pair')
    phase.kernel.raw._object(monitoring,'during_first_page during_page_count during_offset_ticks observer_wait_poll_limit control_region_index counter_limits environment_sources','native monitoring declaration')
    for k in ('tls_module_capacity','thread_stat_bytes','thread_status_bytes','thread_affinity_words'):need(uint(resources[k],k)>0,'positive thread scratch required')
    uint(resources['initial_consumer_state'],'initial consumer state')
    words=resources['thread_affinity_words'];need(words<=(2**32-1)//8,'native affinity byte-count range exceeded')
    need(g['producer_cpu']<64*words and g['consumer_cpu']<64*words,'worker CPU outside declared affinity storage')
    controller=resources['controller_stack']
    phase.kernel.raw._object(controller,'bytes verified_base_page_bytes owner_cpu requested_node','controller stack declaration')
    need(type(controller['owner_cpu']) is int and 0<=controller['owner_cpu']<=2**32-1 and controller['owner_cpu'] not in (g['producer_cpu'],g['consumer_cpu']),'three distinct native CPU indices required')
    need(type(controller['requested_node']) is int and 0<=controller['requested_node']<64,'native controller NUMA mask exceeded')
    layouts._layout(layout);regions=layout['region_bytes'];workers=layout['workers']
    need(layout['core_bytes']==regions[5] and regions[:3]==[workers[k] for k in ('records_bytes','producer_bytes','consumer_bytes')]
        and layout['total_mapping_bytes']==sum(regions)+layout['monitor_bytes']+3*page,'declared layout accounting differs')
    for size in [*regions,layout['monitor_bytes']]:need(size>0 and size%page==0,'declared page extent differs')
    for i,role in enumerate(('producer','consumer')):
        stack=resources['workers'][role+'_stack']
        phase.kernel.raw._object(stack,'bytes verified_base_page_bytes owner_cpu requested_node','native worker stack')
        exact(stack['owner_cpu'],g[role+'_cpu'],'stack owner CPU');exact(stack['requested_node'],g[role+'_node'],'stack requested node')
        exact(stack['verified_base_page_bytes'],page,'stack declared page');exact(stack['bytes'],regions[3+i],'stack extent')
        need(0<stack['bytes']<=2**63-1-page,'native worker stack extent exceeded')
    exact(resources['controller_stack']['bytes'],regions[6],'controller stack extent')
    exact(resources['controller_stack']['verified_base_page_bytes'],page,'controller page extent')
    need(0<controller['bytes']<=2**63-1-page,'native controller stack extent exceeded')
    need(type(resources['phase_capacity']) is list and len(resources['phase_capacity'])==2 and type(bounds) is list and len(bounds)==2,'two capacity/bound pairs required')
    need(capacity_policy in ('TIGHT_EXACT_COUNTS_V1','PRESERVE_REQUESTED_BOUNDS'),'explicit D415 capacity policy required')
    raw_extents={'producer':[],'consumer':[]};schedule_extents=[]
    for i,(cap,bound,source) in enumerate(zip(resources['phase_capacity'],bounds,sources,strict=True)):
        phase.kernel.raw._object(cap,'producer_primary_rows consumer_primary_rows','phase capacity')
        phase.kernel.raw._object(bound,'producer_attempt_limit consumer_poll_limit drain_duration_ticks','phase bounds')
        for k in bound:need(uint(bound[k],k)>0,'positive phase watchdog/drain required')
        for k in cap:need(uint(cap[k],k)>=bound['producer_attempt_limit'],'raw capacity below frozen attempt bound')
        if capacity_policy=='TIGHT_EXACT_COUNTS_V1':
            target=max(1,source['offered_count']);exact(bound['producer_attempt_limit'],target,'exact source attempt bound')
            exact(cap,dict(producer_primary_rows=target,consumer_primary_rows=target),'exact source row capacities')
        run=capture['warmup_run_id' if i==0 else 'run_id'];_,pb,cb,_=phase.kernel.codec.row_layout(run)
        phase_layout=workers['phases'][i]
        for role,width,region in (('producer',pb,regions[1]),('consumer',cb,regions[2])):
            extent=cap[role+'_primary_rows']*width;exact(phase_layout['raw'][role+'_bytes'],extent,'declared raw wire extent')
            offset=phase_layout[role+'_raw'];need(offset%8==0 and offset+extent<=region,'raw extent escapes owner mapping')
            raw_extents[role].append((offset,offset+extent))
            need(phase_layout[role+'_object']<region,'phase object escapes owner mapping')
        offset=workers['schedule_offsets'][i];extent=8*source['offered_count']
        need(offset%8==0 and offset+extent<=regions[0],'source vector escapes records mapping');schedule_extents.append((offset,offset+extent))
    for extents in [*raw_extents.values(),schedule_extents]:need(extents[0][1]<=extents[1][0] or extents[1][1]<=extents[0][0],'declared phase extents overlap')
    for k in ('emitter_object','package_object'):need(workers[k]<regions[1],'private object escapes producer mapping')
    need(type(cpus) is list and cpus and all(type(c) is int and 0<=c<=2**32-1 for c in cpus) and len(set(cpus))==len(cpus),'explicit unique bounded hardware CPU set required')
    need({g['producer_cpu'],g['consumer_cpu']}<=set(cpus),'hardware CPU set omits a worker')
    phase.kernel.raw._object(hardware,'identity prestate software_prefetch_mapping_id','hardware declaration')
    exact(hardware['identity'],dict(family=6,model=62),'approved stand identity')
    exact(hardware['software_prefetch_mapping_id'],'X86-64-PREFETCHT0-ONLY-v1','approved emitter mapping')
    need(type(hardware['prestate']) is list,'explicit prestate list required')
    prestate=[]
    for row in hardware['prestate']:
        phase.kernel.raw._object(row,'cpu value','full MSR prestate');uint(row['cpu'],'prestate CPU');uint(row['value'],'full MSR prestate')
        prestate.append(dict(cpu=row['cpu'],complete_value_hex=f'{row["value"]:016x}'))
    exact([r['cpu'] for r in hardware['prestate']],cpus,'declared complete MSR CPU set')
    for k in ('during_first_page','during_page_count'):need(type(monitoring[k]) is list and len(monitoring[k])==9,'nine monitoring ranges required')
    need(type(monitoring['during_offset_ticks']) is list and len(monitoring['during_offset_ticks'])==2,'two DURING offsets required')
    for i,w in enumerate(capture['native_phase_windows']):need(uint(monitoring['during_offset_ticks'][i],'DURING offset')<w['duration_ticks'],'DURING offset outside fixed phase')
    for i,size in enumerate(regions):
        first=uint(monitoring['during_first_page'][i],'first queried page');count=uint(monitoring['during_page_count'][i],'queried page count')
        need(count>0 and first+count<=size//page,'DURING pages escape region')
    need(uint(monitoring['control_region_index'],'control region')<9 and uint(monitoring['observer_wait_poll_limit'],'observer watchdog')>0,'finite monitor attachment/watchdog required')
    need(type(monitoring['counter_limits']) is list and len(monitoring['counter_limits'])==2,'two counter-limit phases required')
    for limits in monitoring['counter_limits']:
        need(type(limits) is list and len(limits)==2,'two worker counter limits required')
        for row in limits:
            phase.kernel.raw._object(row,'minor_faults major_faults voluntary_switches involuntary_switches','frozen counter limits')
            for value in row.values():
                if value is not None:uint(value,'counter limit')
    return dict(resources,**{k:layout[k] for k in ('core_bytes','monitor_bytes','total_mapping_bytes','region_bytes')}),dict(monitoring,hardware_identity=hardware['identity']),dict(mapping_id='INTEL-06_3EH-MSR-1A4-DISABLE-0_3-v1',prestate=prestate)


@contextmanager
def _validated_control_file(root,*,declaration,owner,pair,execution_ordinal,control_artifact,final,requested_geometry,resources,
                          monitoring,hardware_control,expected_layout,phase_bounds,family_context_cleanup,expected_hardware_cpus,
                          capacity_policy,reader_limits,scratch_parent,maximum_metadata_bytes,maximum_metadata_nodes,maximum_record_count,deadline_ns):
    try:
        before(deadline_ns);need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,'same live original source owner/pair required')
        pair._check();need(type(deadline_ns) is int and deadline_ns<=pair.deadline_ns,'fixed original pair deadline required')
        need(type(reader_limits) is reader.Limits and reader_limits.deadline_ns==deadline_ns,'one absolute reader/analysis deadline required')
        for v,label in ((maximum_metadata_bytes,'metadata bytes'),(maximum_metadata_nodes,'metadata nodes'),(maximum_record_count,'record count')):phase.tail.inputs._u(v,label,minimum=1,maximum=phase.tail.inputs.MAX_BYTES)
        verified=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns);exact(phase.tail._sha(verified),owner._declaration_sha,'full source declaration')
        ordinal=phase.tail.inputs._u(execution_ordinal,'capture ordinal',maximum=len(verified['captures'])-1);capture=verified['captures'][ordinal]
        parameters,unused=_snapshot(dict(final=final,geometry=requested_geometry,resources=resources,monitoring=monitoring,hardware=hardware_control,
            layout=expected_layout,bounds=phase_bounds,cleanup=family_context_cleanup,cpus=expected_hardware_cpus,capacity_policy=capacity_policy),maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        need(not unused,'file-backed vectors outside original control are forbidden')
        g=parameters['geometry'];need(uint(g['capacity'],'record count')<=maximum_record_count,'record count exceeds explicit bound')
        cleanup=parameters['cleanup'];phase.kernel.raw._object(cleanup,'binding mappings','bound shared-context cleanup')
        exact(cleanup['binding'],{k:capture[k] for k in ('shared_context_ordinal','block_id','arena_namespace','node_order_namespace')},'exact shared cleanup context')
        request,fds=pair.native_input(deadline_ns=deadline_ns);offsets=tuple(os.lseek(fd,0,os.SEEK_CUR) for fd in fds)
        resource_view,monitor_view,hardware_view=_resource_view(capture,g,parameters['resources'],parameters['monitoring'],parameters['hardware'],parameters['layout'],parameters['bounds'],request['sources'],parameters['cpus'],capacity_policy)
        artifact=phase.tail._snapshot_report(control_artifact,deadline_ns)
        binding=phase.kernel.raw._binding(dict(path=artifact['file_name'],size_bytes=artifact['size_bytes'],sha256=artifact['sha256'],row_count=artifact['size_bytes']),'original native control',1)
        phase.kernel.raw._object(artifact,'file_name role schema_identity size_bytes sha256','control artifact')
        exact(artifact['role'],'STAGE18_CAPTURE_CONTROL','native control role');exact(artifact['schema_identity'],CONTROL,'native control format')
        root=Path(root);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical original control root required')
        s=root.stat(follow_symlinks=False);need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o022,'private original control root required')
        scratch=Path(scratch_parent);need(scratch.is_absolute() and scratch.resolve(strict=True)==scratch and not scratch.is_relative_to(root),'scratch must be canonical and outside original namespace')
        with ExitStack() as stack:
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,fd)
            source=phase.kernel.raw._open_stream(stack,fd,binding,'original Stage18 control');epochs=[phase._stamp(source.file)];dirs=lifecycle._directories(stack,fd,[source])
            with reader.open_control(source,expected_size=binding['size_bytes'],expected_sha256=binding['sha256'],limits=reader_limits,scratch_parent=scratch) as parsed:
                source.finish();document=parsed.document;need(type(document) is dict,'native control object required')
                control,pages=_snapshot({k:document[k] for k in OBS_FIELDS},maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
                exact(control['schema_version'],CONTROL,'distinct Stage18 control header');exact(control['method_id'],METHOD,'Stage18 control method')
                exact(control['declaration_sha256'],owner._declaration_sha,'control declaration binding');exact(control['execution_ordinal'],ordinal,'control capture ordinal')
                exact(control['prospective_capture'],capture,'complete prospective capture');exact(control['requested_geometry'],g,'distinct requested geometry')
                exact(control['completion_rule'],'SCHEDULE-ONCE-IMMEDIATE-FINISHED-NORMAL-DRAIN-D036-v1','scheduled cohort')
                for flag in ('execution_authority','inferential_validity_established','phase18_authority'):exact(control[flag],False,'native control grants no '+flag)
                pre=control['native_result_before_publication_returns'];post=parameters['final']
                exact(pre['worker_mappings'],None,'returned mappings unavailable before callback returns');exact(pre['worker_stacks'],None,'returned stacks unavailable before callback returns')
                observations=[]
                for i,state in enumerate(pre['session']['scheduled']['lifecycle']['phases']):
                    observations.append(dict(clock_origin_absolute_nanoseconds=pre['clock_origin']['absolute_nanoseconds'],
                        phase_origin_relative_picoseconds=state['origin_sample']['relative_picoseconds'],drain_deadline_ticks=state['window']['drain_deadline_ticks'],initial_checksum=resource_view['initial_consumer_state']))
                session,schedules,checkpoints=lifecycle._session(lifecycle._projection(pre,deadline_ns),lifecycle._projection(post,deadline_ns),capture,parameters['bounds'],observations,request['sources'],resource_view['initial_consumer_state'])
                for i,sched in enumerate(schedules):
                    row=request['sources'][i];n=row['offered_count'];raw=os.pread(fds[i],8,8*(n-1)) if n else b''
                    need(len(raw)==(8 if n else 0),'short original final schedule word')
                    mapped=None if not n else session['phases'][i]['observed_origin']+struct.unpack('>Q',raw)[0]-row['origin_ticks']
                    exact(sched['mapped_last_deadline'],mapped,'exact original mapped last deadline')
                    if mapped is not None:
                        need(all(session['phases'][i][role]['last_observed_tick']>=mapped for role in ('producer','consumer')),'native owner completion precedes final original due arrival')
                capture_view=dict(capture,requested_geometry=g)
                shared_regions,shared=legacy._shared(control,capture_view,resource_view,cleanup['mappings'])
                for mapping in (*control['worker_mappings'],*control['worker_stacks'],pre['controller_stack'],pre['core_mapping'],pre['monitor_mapping']):legacy._uncleaned(mapping)
                workers=parameters['layout']['workers'];expected_workers={k:v for k,v in workers.items() if k!='phases'}
                expected_workers['phases']=[dict(producer_object=p['producer_object'],consumer_object=p['consumer_object'],producer_raw=p['producer_raw'],consumer_raw=p['consumer_raw'],producer_raw_bytes=p['raw']['producer_bytes'],consumer_raw_bytes=p['raw']['consumer_bytes']) for p in workers['phases']]
                exact(control['layout']['workers'],expected_workers,'declared cold worker layout')
                equivalent=dict(origins=[s['observed_origin'] for s in session['phases']])
                for name,state in zip(('warmup','measurement'),session['phases'],strict=True):equivalent[name]=[state['producer'],state['consumer']]
                view=dict(control,schema_version=legacy.CONTROL,session=equivalent)
                for k in ('controller_stack','core_mapping','monitor_mapping','clock_origin','publication_attempted','publication_succeeded'):view[k]=pre[k]
                final_view=dict(post,session=equivalent)
                namespace=SimpleNamespace(geometry=SimpleNamespace(**g),measurement_ns=capture['measurement_ns'],hardware_state=capture['requested_hardware_state'])
                regions=legacy.common.validate_controls(view,final_view,namespace,resource_view,monitor_view,hardware_view,s180_shared_regions=shared_regions)
                if layouts._demo(verified):
                    import stage18_demo_retained_compaction_v1 as demo_compaction
                    demo_compaction.verify(control,parameters['monitoring']['environment_sources'])
                origin=pre['clock_origin']['absolute_nanoseconds']
                for i,state in enumerate(session['phases']):
                    ends=[legacy.common.clock(r['end'],origin,'AFTER query') for r in control['residency'] if r['request']['phase']==i and r['request']['moment']==2]
                    need(checkpoints[i]>=max(ends),'checkpoint precedes completed AFTER observations')
                    if i==0:
                        starts=[legacy.common.clock(r['begin'],origin,'measurement BEFORE query') for r in control['residency'] if r['request']['phase']==1 and r['request']['moment']==0]
                        need(min(starts)>=checkpoints[0],'measurement BEFORE precedes warmup checkpoint')
                need(len(pages)==108 and all(type(p) is reader.PageValues for p in pages),'all108 original residency page arrays required')
                for p in pages:
                    for _ in p:pass
                windows=[dict(clock_origin_absolute_nanoseconds=origin,phase_origin=s['origin_sample'],duration_ticks=capture['native_phase_windows'][i]['duration_ticks']) for i,s in enumerate(session['phases'])]
                result=dict(schema_version=SCHEMA,execution_ordinal=ordinal,run_id=capture['run_id'],declaration_sha256=owner._declaration_sha,source_bank_report_sha256=owner._report_sha,
                    original_control_artifact=artifact,requested_hardware_state=capture['requested_hardware_state'],recorded_readback_state=capture['requested_hardware_state'],
                    layout_selection_scope='CALLER_AUTHENTICATES_D415_CAPTURE_LAYOUT_AND_INPUTS',hardware_cpu_selection_scope='CALLER_AUTHENTICATES_TOPOLOGY_AND_PREFLIGHT',
                    prospective_inputs_sha256=phase.tail._sha(parameters),recorded_residency_queries_checked=54,recorded_environment_groups_checked=6,
                    recorded_mapping_and_cleanup_evidence_verified=True,recorded_hardware_readbacks_verified=True,recorded_environment_page_policy_verified=True,
                    native_control_projection_only=True,regions=regions,phase_windows=windows,reader_usage=dict(parsed.usage),**{k:False for k in FALSE_FLAGS})
                phase.tail._preencode('candidate',result,deadline_ns);need(next(_validator().iter_errors(result),None) is None,'controls output schema differs')
                # D424 composes original raw/node evidence before releasing reader scratch.
                yield SimpleNamespace(report=result,document=document,control=control,parameters=parameters,root_fd=fd)
                for p in pages:p._store.check()
                pair._check();before(deadline_ns)
                lifecycle._originals_unchanged(root,fd,dirs,[source],epochs,deadline_ns)
                for p in pages:p._store.check()
                current=os.stat(root,follow_symlinks=False)
                need((current.st_dev,current.st_ino)==lifecycle._fd_epoch(fd)[:2]
                     and phase._stamp(source.file)==epochs[0] and all(lifecycle._fd_epoch(d)==epoch for d,epoch in dirs),'original control epoch changed through final scratch check')
                need(tuple(os.lseek(f,0,os.SEEK_CUR) for f in fds)==offsets,'borrowed original source offsets changed')
                before(deadline_ns)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error


def validate_control_file(root,**arguments):
    with _validated_control_file(root,**arguments) as evidence:return evidence.report
