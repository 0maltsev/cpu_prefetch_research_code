"""Two original raw phases bound to a recorded native lifecycle projection.

Offline only. Caller authenticates native artifact custody. Mapping/residency,
hardware, arena reconstruction, recovery/restoration and full validity are separate.
"""
from contextlib import ExitStack
from functools import lru_cache
import json
from jsonschema import Draft202012Validator
import os
from pathlib import Path
import stat

import stage18_pilot_raw_phase_v1 as phase
import stage17_discovery_validation_v3 as common

SCHEMA='cpu-prefetch-stage18-pilot-lifecycle/1'
FAILURE='cpu-prefetch-stage18-pilot-lifecycle-failure/1'
SCOPE='PRIVATE_CAPTURE_ONLY_SHARED_DATA_REMAINS_FAMILY_OWNED'
PROJECTION=('stop','cleanup_scope','publication_attempted','publication_succeeded','clock_origin','session')
FALSE_FLAGS=phase.FLAGS+('original_native_artifact_custody_verified','native_publisher_qualified',
    'residency_observations_verified','private_cleanup_verified','shared_cleanup_verified',
    'immutable_arena_verified','recovery_verified','restoration_verified','run_validity_assessed')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 lifecycle: '+str(message))
        self.audit=dict(schema_version=FAILURE,status='FAILED_NO_PUBLICATION',reason=str(message)[:2048],
            partial_evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(value,message):
    if not value:raise Error(message)


exact=common.exact


@lru_cache(maxsize=1)
def _validator():
    path=phase.ROOT/'config/schemas/stage18-pilot-lifecycle-v1.schema.json'
    with path.open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded lifecycle schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _projection(result,deadline):
    need(type(result) is dict,'native result object required')
    return phase.tail._snapshot_report({k:result[k] for k in PROJECTION},deadline)


def _session(before,final,capture,bounds,observations,source_rows,initial):
    uint,clock=common.uint,common.clock
    for value in (before,final):
        exact(value['stop'],14,'native lifecycle complete')
        exact(value['cleanup_scope'],SCOPE,'native private cleanup scope')
        exact(value['publication_attempted'],True,'native publication entered')
    exact(before['publication_succeeded'],False,'native callback has not returned')
    exact(final['publication_succeeded'],True,'native callback returned')
    exact(final['clock_origin'],before['clock_origin'],'unchanged native clock origin')
    exact(final['session'],before['session'],'unchanged native session')
    exact(before['clock_origin']['status'],0,'native clock status')
    origin=uint(before['clock_origin']['absolute_nanoseconds'],'native absolute origin')
    pilot=before['session'];exact(pilot['initial_queue_reset'],True,'initial queue reset')
    scheduled=pilot['scheduled'];session=scheduled['lifecycle']
    exact(session['clock_origin'],dict(absolute_nanoseconds=origin),'lifecycle clock origin')
    exact(session['stop'],1,'successful lifecycle')
    exact(session['prepared'],[True,True],'both owners prepared')
    exact(session['private_reset'],[True,True],'both private states reset')
    exact(session['queue_reset'],True,'interphase queue reset')
    need(type(session['phases']) is list and len(session['phases'])==2
         and type(scheduled['schedules']) is list and len(scheduled['schedules'])==2,'two native phases and schedules required')
    checkpoints=[]
    for i,(state,bound,observation,source) in enumerate(zip(session['phases'],bounds,observations,source_rows,strict=True)):
        expected=capture['native_phase_windows'][i];duration=expected['duration_ticks']
        if i==1:need(source['offered_count']>0,'empty measurement is incompatible with native scheduled lifecycle')
        phase.kernel.raw._object(bound,'producer_attempt_limit consumer_poll_limit drain_duration_ticks','explicit native watchdog/drain bounds')
        for name in ('producer_attempt_limit','consumer_poll_limit','drain_duration_ticks'):
            need(uint(bound[name],name)>0,'finite positive native phase bounds required')
        sample=phase.kernel.raw._object(state['origin_sample'],'absolute_nanoseconds relative_picoseconds','actual phase origin')
        phase.kernel.raw._clock_pair(sample['absolute_nanoseconds'],sample['relative_picoseconds'],origin,'native phase origin')
        begin=sample['relative_picoseconds']
        exact(state['origin_status'],0,'phase origin status');exact(state['observed_origin'],begin,'released phase origin')
        end=begin+duration;drain=end+bound['drain_duration_ticks']
        need(drain<=phase.kernel.U64 and origin+(drain+999)//1000<=phase.kernel.U64,'native phase endpoint overflow')
        exact(state['window'],dict(origin_ticks=begin,duration_ticks=duration,producer_deadline_ticks=end,drain_deadline_ticks=drain),'native fixed window')
        if checkpoints:need(begin>=checkpoints[-1],'measurement precedes warmup checkpoint')
        for name in ('released','before_observed','during_observed','after_observed','validated'):exact(state[name],True,'phase '+name)
        exact(observation['clock_origin_absolute_nanoseconds'],origin,'raw/native absolute origin')
        exact(observation['phase_origin_relative_picoseconds'],begin,'raw/native phase origin')
        exact(observation['drain_deadline_ticks'],drain,'raw/native drain deadline')
        exact(observation['initial_checksum'],initial,'recorded private checksum reset')
        producer,consumer=state['producer'],state['consumer']
        exact(producer['arrivals_finished_published'],True,'immediate arrivals finished')
        exact(consumer['drained'],True,'normal terminal drain')
        for owner,names in ((producer,('attempted','accepted','full')),(consumer,('polls','consumed_including_drain','empty'))):
            exact(owner['last_clock_status'],0,'last owner clock status')
            tick=uint(owner['last_observed_tick'],'last owner tick');need(begin<=tick<drain,'owner completion outside native phase/drain')
            for name in names:uint(owner[name],name)
        exact(producer['attempted'],producer['accepted']+producer['full'],'native producer equation')
        exact(producer['attempted'],source['offered_count'],'complete actual original source')
        exact(consumer['consumed_including_drain'],producer['accepted'],'native full drain count')
        exact(consumer['polls'],consumer['consumed_including_drain']+consumer['empty'],'native consumer equation')
        need(consumer['empty']>=1,'terminal EMPTY required')
        need(producer['attempted']<=bound['producer_attempt_limit'] and consumer['polls']<=bound['consumer_poll_limit'],'native watchdog exceeded')
        exact(producer['deadline_reached'],producer['last_observed_tick']>=end,'literal producer horizon observation')
        schedule=scheduled['schedules'][i]
        for name,key in (('offered','offered_count'),('source_origin_ticks','origin_ticks'),('source_horizon_ticks','horizon_ticks')):
            exact(schedule[name],source[key],'native original schedule '+name)
        exact(source['source_ordinal'],expected['source_ordinal'],'original source membership')
        exact(source['origin_ticks'],expected['source_origin_ticks'],'original source origin')
        exact(source['horizon_ticks'],expected['source_horizon_ticks'],'original source horizon')
        exact(schedule['mapped_schedule_validated'],True,'native mapped schedule validation')
        exact(schedule['all_arrivals_attempted'],True,'native schedule completion')
        uint(schedule['producer_wait_polls'],'native schedule wait polls')
        exact(clock(schedule['producer_completion'],origin,'scheduled producer completion'),producer['last_observed_tick'],'same producer completion sample')
        if not source['offered_count']:exact(schedule['mapped_last_deadline'],None,'empty original has no last deadline')
        else:need(begin<=uint(schedule['mapped_last_deadline'],'mapped last deadline')<end,'mapped last deadline outside phase')
        checkpoint=clock(state['drain_checkpoint'],origin,'drain checkpoint')
        need(checkpoint>=max(producer['last_observed_tick'],consumer['last_observed_tick']),'checkpoint precedes owner completion')
        checkpoints.append(checkpoint)
    return session,scheduled['schedules'],checkpoints


def _fd_epoch(fd):
    s=os.fstat(fd)
    return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


def _directories(stack,root_fd,streams):
    directories={():root_fd}
    for stream in streams:
        parts=stream.binding['path'].split('/')[:-1]
        for count in range(1,len(parts)+1):
            key=tuple(parts[:count])
            if key not in directories:
                fd=os.open(key[-1],os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=directories[key[:-1]])
                stack.callback(os.close,fd);directories[key]=fd
    return [(fd,_fd_epoch(fd)) for fd in directories.values()]


def _originals_unchanged(root,root_fd,directories,streams,epochs,deadline):
    phase.tail.policy._before(deadline)
    need(all(_fd_epoch(fd)==epoch for fd,epoch in directories),'original primary directory namespace changed')
    info=os.stat(root,follow_symlinks=False)
    need((info.st_dev,info.st_ino)==_fd_epoch(root_fd)[:2],'original raw root pathname identity changed')
    need([phase._stamp(s.file) for s in streams]==epochs,'primary artifact changed through paired analysis')
    with ExitStack() as check:
        for stream,epoch in zip(streams,epochs,strict=True):
            reopened=phase.kernel.raw._open_stream(check,root_fd,stream.binding,stream.label)
            need(phase._stamp(reopened.file)==epoch,'original primary pathname identity changed')
    need(all(_fd_epoch(fd)==epoch for fd,epoch in directories),'original primary directory namespace changed during check')
    phase.tail.policy._before(deadline)


def validate_capture(root,*,declaration,population,owner,pair,execution_ordinal,native_before,native_final,
                     phase_bounds,phase_observations,native_phase_checksums,initial_consumer_state,record_order,payloads,
                     maximum_record_count,maximum_schedule_payload_bytes,candidates,deadline_ns,primary_root_fd=None,raw_backend=None):
    """Two complete raw joins, with recorded native lifecycle consistency only.

    All artifacts/candidates stay retained and unpublished. This does not validate
    native cleanup merely because stop/publication metadata says it succeeded.
    """
    try:
        phase.tail.policy._before(deadline_ns)
        need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,'same live original source owner/pair required')
        pair._check();need(type(deadline_ns) is int and deadline_ns<=pair.deadline_ns,'original pair deadline exceeded')
        verified=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns)
        need(type(population) is phase.tail._Population and population._digest==phase.tail._sha(verified)==owner._declaration_sha,'full source/numerical declaration differs')
        ordinal=phase.tail.inputs._u(execution_ordinal,'capture ordinal',maximum=len(verified['captures'])-1);capture=verified['captures'][ordinal]
        initial=phase.tail.inputs._u(initial_consumer_state,'explicit initial consumer checksum')
        before=_projection(native_before,deadline_ns);final=_projection(native_final,deadline_ns)
        bounds=phase.tail._snapshot_report(phase_bounds,deadline_ns);observations=phase.tail._snapshot_report(phase_observations,deadline_ns)
        need(type(bounds) is list and len(bounds)==2 and type(observations) is list and len(observations)==2,'both raw phases and explicit bounds required')
        for observation in observations:phase._validate('observation',observation,deadline_ns)
        checksums=phase.tail._snapshot_report(native_phase_checksums,deadline_ns)
        need(type(checksums) is list and len(checksums)==2,'both native-published phase checksum records required')
        for row,observation in zip(checksums,observations,strict=True):
            phase.kernel.raw._object(row,'initial_checksum checksum','native-published checksum record')
            exact(row['initial_checksum'],initial,'native-published private checksum reset')
            exact(row['checksum'],observation['expected_checksum'],'raw/native-published checksum')
        order,values,arena_digest=phase._arrays(record_order,payloads,maximum_record_count,deadline_ns)
        request,fds=pair.native_input(deadline_ns=deadline_ns)
        session,schedules,checkpoints=_session(before,final,capture,bounds,observations,request['sources'],initial)
        need(type(candidates) is list and len(candidates)==2,'two fresh private candidates required')
        root=Path(root);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical raw root required')
        info=root.stat(follow_symlinks=False);need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and not info.st_mode&0o022,'private owned raw root required')
        with ExitStack() as stack:
            if primary_root_fd is None:root_fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC|os.O_NOFOLLOW)
            else:
                need(type(primary_root_fd) is int and primary_root_fd>=0,'explicit original primary-root descriptor required')
                root_fd=os.dup(primary_root_fd)
            stack.callback(os.close,root_fd);pinned=os.fstat(root_fd)
            need(stat.S_ISDIR(pinned.st_mode) and (pinned.st_dev,pinned.st_ino)==(info.st_dev,info.st_ino),'primary root descriptor identity differs')
            streams=[]
            for i,observation in enumerate(observations):
                run=capture['warmup_run_id' if i==0 else 'run_id'];_,pb,cb,_=phase.kernel.codec.row_layout(run)
                for role,width in (('producer',pb),('consumer',cb)):
                    binding=phase.kernel.raw._binding(observation['streams'][role],role,width)
                    streams.append(phase.kernel.raw._open_stream(stack,root_fd,binding,role))
            originals={phase._stamp(s.file)[:2] for s in streams}
            need(len(originals)==4,'the four phase primary artifacts must be physically distinct')
            reserved=originals|{v[:2] for v in owner._originals.values()}|{v[:2] for v in pair._identities}
            candidate_epochs=[phase._stamp(c) for c in candidates]
            need(len({e[:2] for e in candidate_epochs})==2 and not any(e[:2] in reserved for e in candidate_epochs),'candidate aliases a source, primary artifact or other phase output')
            for c,e in zip(candidates,candidate_epochs,strict=True):
                need(stat.S_ISREG(e[2]) and e[3]==os.geteuid() and e[4]==1 and e[5]==0 and not e[2]&0o022 and c.tell()==0,'fresh private empty phase candidate required')
            stream_epochs=[phase._stamp(s.file) for s in streams];directories=_directories(stack,root_fd,streams)
            reports=[];joined_epochs=[]
            for i,(observation,candidate) in enumerate(zip(observations,candidates,strict=True)):
                _originals_unchanged(root,root_fd,directories,streams,stream_epochs,deadline_ns)
                report=phase.validate_phase(root,declaration=verified,population=population,owner=owner,pair=pair,
                    execution_ordinal=ordinal,phase=('WARMUP','MEASUREMENT')[i],observation=observation,
                    record_order=order,payloads=values,maximum_record_count=maximum_record_count,
                    maximum_schedule_payload_bytes=maximum_schedule_payload_bytes,candidate=candidate,deadline_ns=deadline_ns,primary_root_fd=root_fd,raw_backend=raw_backend)
                _originals_unchanged(root,root_fd,directories,streams,stream_epochs,deadline_ns)
                joined_epochs.append(phase._stamp(candidate))
                audit=report['reconciliation'];state=session['phases'][i]
                for field,key in (('attempted','attempted_count'),('accepted','accepted_count'),('full','full_count')):
                    exact(state['producer'][field],audit[key],'raw/native producer '+field)
                exact(state['consumer']['consumed_including_drain'],audit['consumed_count'],'raw/native consumed')
                need(state['producer']['last_observed_tick']>=audit['producer_last_completion_ticks']
                     and state['consumer']['last_observed_tick']>=audit['consumer_last_action_ticks'],'native owner clock precedes raw completion')
                source=verified['captures'][ordinal]['native_phase_windows'][i]
                schedule_values,_,_,_=phase._schedule(pair,i,maximum_schedule_payload_bytes,deadline_ns)
                mapped=None if not schedule_values else observation['phase_origin_relative_picoseconds']+schedule_values[-1]-source['source_origin_ticks']
                exact(schedules[i]['mapped_last_deadline'],mapped,'exact original last mapped deadline')
                reports.append(report)
            need([phase._stamp(c) for c in candidates]==joined_epochs,'joined candidate changed through paired analysis')
            for i,candidate in enumerate(candidates):
                phase._verified_candidate_epoch(candidate,reports[i]['reconciliation'],candidate_epochs[i],deadline_ns,raw_backend=raw_backend)
            need([phase._stamp(c) for c in candidates]==joined_epochs,'joined candidate changed through final verification')
            need([phase._stamp(s.file) for s in streams]==stream_epochs,'primary artifact changed through paired analysis')
            pair._check();population._check(deadline_ns);phase.tail.policy._before(deadline_ns)
            result=dict(schema_version=SCHEMA,execution_ordinal=ordinal,run_id=capture['run_id'],declaration_sha256=population._digest,
                source_bank_report_sha256=owner._report_sha,native_before_projection_sha256=phase.tail._sha(before),
                native_final_projection_sha256=phase.tail._sha(final),phase_bounds_sha256=phase.tail._sha(bounds),
                phase_observations_sha256=phase.tail._sha(observations),native_phase_checksums_sha256=phase.tail._sha(checksums),
                declared_arena_inputs_sha256=arena_digest,initial_consumer_state=initial,
                native_result_projection_only=True,recorded_lifecycle_consistency_verified=True,
                both_original_raw_phases_reconciled=True,native_phase_counts_checksums_and_windows_crosschecked=True,
                drain_checkpoints_ticks=checkpoints,phase_reports=reports,
                measurement_estimability_gate=reports[1]['measurement_estimability_gate'],**{k:False for k in FALSE_FLAGS})
            phase.tail._preencode('candidate',result,deadline_ns)
            need(next(_validator().iter_errors(result),None) is None,'lifecycle output schema differs')
            need([phase._stamp(c) for c in candidates]==joined_epochs,'joined candidate changed through receipt validation')
            _originals_unchanged(root,root_fd,directories,streams,stream_epochs,deadline_ns)
            pair._check();population._check(deadline_ns);phase.tail.policy._before(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
