"""Recorded native phase publication into both original-source raw joins.

This is offline evidence consistency. Original native artifact custody, publisher,
layout/arena/hardware/control qualification and execution admission are separate.
"""
from contextlib import ExitStack
from functools import lru_cache
import io
import json
import os
from pathlib import Path
import stat

from jsonschema import Draft202012Validator
import stage17_formal_service_capture_validation_v1 as native
import stage18_pilot_lifecycle_v1 as lifecycle

phase=lifecycle.phase
SCHEMA='cpu-prefetch-stage18-pilot-publication/1'
FAILURE='cpu-prefetch-stage18-pilot-publication-failure/1'
FALSE_FLAGS=lifecycle.FALSE_FLAGS+('native_layout_binding_verified','full_native_control_verified')
FIELDS=tuple('producer_available consumer_available producer consumer producer_snapshot consumer_snapshot '
    'producer_layout consumer_layout producer_last_append consumer_last_append producer_stopped consumer_stopped '
    'requests retained_attempts accepted full retained_consumed_including_drain polls empty initial_checksum checksum '
    'producer_current consumer_current consumer_last_join'.split())


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 publication: '+str(message))
        self.audit=dict(schema_version=FAILURE,status='FAILED_NO_PUBLICATION',reason=str(message)[:2048],
            partial_evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(value,message):
    if not value:raise Error(message)


exact=lifecycle.exact


@lru_cache(maxsize=1)
def _validator():
    with (phase.ROOT/'config/schemas/stage18-pilot-publication-v1.schema.json').open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded publication schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _prepare(capture,before,publications,capacities,bounds,source_rows,policy,initial):
    need(type(policy) is str and policy in ('TIGHT_EXACT_COUNTS_V1','PRESERVE_REQUESTED_BOUNDS'),'explicit D415 capacity policy required')
    for items in (publications,capacities,bounds):need(type(items) is list and len(items)==2,'both native phases and capacity/bound declarations required')
    exact(before['clock_origin']['status'],0,'native clock origin status')
    origin=phase.tail.inputs._u(before['clock_origin']['absolute_nanoseconds'],'native clock origin')
    states=before['session']['scheduled']['lifecycle']['phases']
    need(type(states) is list and len(states)==2,'two native lifecycle phases required')
    observations=[];checksums=[];bindings=[]
    runs=dict(warmup=dict(run_id=capture['warmup_run_id']),measurement=dict(run_id=capture['run_id']))
    for i,(p,cap,bound,state,source) in enumerate(zip(publications,capacities,bounds,states,source_rows,strict=True)):
        phase.kernel.raw._object(p,' '.join(FIELDS),'native phase publication')
        phase.kernel.raw._object(cap,'producer_primary_rows consumer_primary_rows','explicit native row capacities')
        phase.kernel.raw._object(bound,'producer_attempt_limit consumer_poll_limit drain_duration_ticks','explicit native phase bounds')
        attempts=phase.tail.inputs._u(bound['producer_attempt_limit'],'prospective producer limit',minimum=1)
        for value in cap.values():need(phase.tail.inputs._u(value,'declared raw capacity',minimum=1)>=attempts,'native raw capacity below prospective attempt limit')
        if policy=='TIGHT_EXACT_COUNTS_V1':
            expected=max(1,source['offered_count'])
            exact(attempts,expected,'D415 exact producer limit')
            exact(cap,dict(producer_primary_rows=expected,consumer_primary_rows=expected),'D415 exact raw capacities')
        selected=native._primary_bindings(p,runs,dict(phase_capacity=capacities),i,'STAGE18')
        for key in ('requests','retained_attempts','accepted','full','retained_consumed_including_drain','polls','empty','initial_checksum','checksum'):
            phase.tail.inputs._u(p[key],'native publication '+key)
        exact(p['requests'],source['offered_count'],'complete published requests')
        exact(p['retained_attempts'],p['requests'],'published request/retained equality')
        exact(p['accepted']+p['full'],p['retained_attempts'],'published producer equation')
        exact(p['retained_consumed_including_drain'],p['accepted'],'published drain equation')
        exact(p['polls'],p['accepted']+p['empty'],'published consumer equation')
        exact(selected['producer']['row_count'],p['retained_attempts'],'published producer row count')
        exact(selected['consumer']['row_count'],p['retained_consumed_including_drain'],'published consumer row count')
        for role,fields in (('producer',('attempted','accepted','full')),('consumer',('polls','consumed_including_drain','empty'))):
            for name in fields:
                key={'attempted':'retained_attempts','consumed_including_drain':'retained_consumed_including_drain'}.get(name,name)
                exact(p[key],state[role][name],'native publication/lifecycle '+name)
        exact(p['initial_checksum'],initial,'published private reset checksum')
        exact(p['consumer_last_join'],dict(status=1,matched=p['accepted'],failed_producer_row=None),'native full primary join')
        # Consumer last_append/current belong to the final EMPTY poll, not the last accepted row.
        native._current(p,None) if selected['producer']['row_count']==0 else exact(p['consumer_current'],
            dict(status=1,failed_boundary=None,clock_status=0,record_status=0,observation=None),'terminal EMPTY current')
        sample=state['origin_sample'];drain=state['window']['drain_deadline_ticks']
        observations.append(dict(schema_version=phase.OBSERVATION,clock_suite_id=phase.kernel.raw.CLOCK_SUITE_ID,
            time_unit=phase.kernel.raw.TIME_UNIT,ticks_per_second=phase.kernel.raw.TICKS_PER_SECOND,
            clock_origin_absolute_nanoseconds=origin,phase_origin_relative_picoseconds=sample['relative_picoseconds'],
            drain_deadline_ticks=drain,initial_checksum=p['initial_checksum'],expected_checksum=p['checksum'],streams=selected))
        checksums.append(dict(initial_checksum=p['initial_checksum'],checksum=p['checksum']));bindings.extend(selected.values())
    return observations,checksums,bindings


def validate_capture(root,*,declaration,population,owner,pair,execution_ordinal,native_before,native_final,
                     phase_bounds,phase_publications,phase_capacities,capacity_policy,initial_consumer_state,
                     record_order,payloads,maximum_record_count,maximum_schedule_payload_bytes,candidates,deadline_ns,primary_root_fd=None,raw_backend=None):
    """Reconcile original bytes, then cross-check final original producer rows.

    All inputs/candidates remain unpublished and retained on failure. No source
    generation, native dispatch, archive release, retry or capture advancement.
    """
    try:
        phase.tail.policy._before(deadline_ns)
        need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,'same live original source owner/pair required')
        pair._check();need(type(deadline_ns) is int and deadline_ns<=pair.deadline_ns,'fixed original pair deadline required')
        verified=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns)
        need(type(population) is phase.tail._Population and population._digest==phase.tail._sha(verified)==owner._declaration_sha,'full original declaration differs')
        ordinal=phase.tail.inputs._u(execution_ordinal,'capture ordinal',maximum=1439);capture=verified['captures'][ordinal]
        before=lifecycle._projection(native_before,deadline_ns);final=lifecycle._projection(native_final,deadline_ns)
        publications=phase.tail._snapshot_report(phase_publications,deadline_ns)
        capacities=phase.tail._snapshot_report(phase_capacities,deadline_ns);bounds=phase.tail._snapshot_report(phase_bounds,deadline_ns)
        initial=phase.tail.inputs._u(initial_consumer_state,'explicit initial consumer checksum')
        request,_=pair.native_input(deadline_ns=deadline_ns)
        observations,checksums,bindings=_prepare(capture,before,publications,capacities,bounds,request['sources'],capacity_policy,initial)
        root=Path(root);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical nonsymlink raw root required')
        info=root.stat(follow_symlinks=False);need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and not info.st_mode&0o022,'private owned raw root required')
        need(type(candidates) is list and len(candidates)==2,'two fresh private candidates required')
        with ExitStack() as stack:
            if primary_root_fd is None:fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            else:
                need(type(primary_root_fd) is int and primary_root_fd>=0,'explicit original primary-root descriptor required')
                fd=os.dup(primary_root_fd)
            stack.callback(os.close,fd);pinned=os.fstat(fd)
            need(stat.S_ISDIR(pinned.st_mode) and (pinned.st_dev,pinned.st_ino)==(info.st_dev,info.st_ino),'primary root descriptor identity differs')
            streams=[phase.kernel.raw._open_stream(stack,fd,b,'native publication') for b in bindings]
            epochs=[phase._stamp(s.file) for s in streams];directories=lifecycle._directories(stack,fd,streams)
            originals={e[:2] for e in epochs}
            need(len(originals)==4,'the four original primary artifacts must be physically distinct')
            reserved=originals|{e[:2] for e in owner._originals.values()}|{e[:2] for e in pair._identities}
            outputs=[phase._stamp(c) for c in candidates]
            need(len({e[:2] for e in outputs})==2 and not any(e[:2] in reserved for e in outputs),
                 'candidate aliases an outer original, source or other output')
            for c,e in zip(candidates,outputs,strict=True):
                need(stat.S_ISREG(e[2]) and e[3]==os.geteuid() and e[4]==1 and e[5]==0
                     and not e[2]&0o022 and c.tell()==0,'fresh private empty phase candidate required')
            report=lifecycle.validate_capture(root,declaration=verified,population=population,owner=owner,pair=pair,execution_ordinal=ordinal,
                native_before=before,native_final=final,phase_bounds=bounds,phase_observations=observations,native_phase_checksums=checksums,
                initial_consumer_state=initial,record_order=record_order,payloads=payloads,maximum_record_count=maximum_record_count,
                maximum_schedule_payload_bytes=maximum_schedule_payload_bytes,candidates=candidates,deadline_ns=deadline_ns,primary_root_fd=fd,raw_backend=raw_backend)
            joined_epochs=[phase._stamp(c) for c in candidates]
            lifecycle._originals_unchanged(root,fd,directories,streams,epochs,deadline_ns)
            for i,p in enumerate(publications):
                audit=report['phase_reports'][i]['reconciliation']
                for key,wanted in (('requests','offered_count'),('retained_attempts','attempted_count'),('accepted','accepted_count'),
                        ('full','full_count'),('retained_consumed_including_drain','consumed_count'),('checksum','payload_checksum')):
                    exact(p[key],audit[wanted],'publication/checked original raw '+key)
                count=bindings[2*i]['row_count'];last=None
                if count:
                    run=capture['warmup_run_id' if i==0 else 'run_id'];_,width,_,_=phase.kernel.codec.row_layout(run)
                    raw=os.pread(streams[2*i].file.fileno(),width,(count-1)*width)
                    need(len(raw)==width,'short final original producer row')
                    last=phase.kernel.codec._row(io.BytesIO(raw),width,run,15,'final original producer row')
                native._current(p,last)
            result=dict(schema_version=SCHEMA,execution_ordinal=ordinal,run_id=capture['run_id'],declaration_sha256=population._digest,
                source_bank_report_sha256=owner._report_sha,phase_publications_sha256=phase.tail._sha(publications),
                declared_phase_capacities_sha256=phase.tail._sha(capacities),capacity_policy=capacity_policy,
                capacity_selection_scope='CALLER_AUTHENTICATES_PROSPECTIVE_CAPACITY_SELECTION',
                phase_publication_evidence_verified=True,raw_snapshots_and_current_events_verified=True,
                native_publication_projection_only=True,lifecycle_report=report,
                measurement_estimability_gate=report['measurement_estimability_gate'],**{k:False for k in FALSE_FLAGS})
            phase.tail._preencode('candidate',result,deadline_ns)
            need(next(_validator().iter_errors(result),None) is None,'native publication output schema differs')
            for i,c in enumerate(candidates):phase._verified_candidate_epoch(c,report['phase_reports'][i]['reconciliation'],joined_epochs[i],deadline_ns,raw_backend=raw_backend)
            need([phase._stamp(c) for c in candidates]==joined_epochs,'joined candidate changed through publication validation')
            lifecycle._originals_unchanged(root,fd,directories,streams,epochs,deadline_ns)
            pair._check();population._check(deadline_ns);phase.tail.policy._before(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
