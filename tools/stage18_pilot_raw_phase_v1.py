"""Independent complete-phase raw reconciliation into D416 numerical reports.

The caller supplies declared arena/window/checksum inputs. Hardware/window release,
arena provenance, archive custody, full-capture validity and admission are separate.
Only original schedules have live D413/D414 generation authentication here.
"""
import array
from contextlib import ExitStack
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys

from jsonschema import Draft202012Validator
import stage17_s180_raw_join_v1 as kernel
import stage18_pilot_owned_sources_v1 as sources
import stage18_pilot_tail_v1 as tail

ROOT=Path(__file__).resolve().parents[1]
OBSERVATION='cpu-prefetch-stage18-phase-observation/1'
REPORT='cpu-prefetch-stage18-pilot-raw-phase/1'
RECONCILIATION='cpu-prefetch-stage18-primary-reconciliation/1'
FLAGS=('native_window_release_verified','hardware_state_verified','declared_arena_provenance_verified',
    'original_archive_custody_verified','full_capture_validity_assessed','family_validity_established',
    'resource_admission_performed','whole_process_memory_qualified','operational_window_started',
    'joined_dataset_published','next_capture_authorized','execution_authority','phase18_authority')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 raw phase: '+message)
        self.audit=dict(schema_version='cpu-prefetch-stage18-pilot-raw-phase-failure/1',status='FAILED_NO_PUBLICATION',
            reason=str(message)[:2048],partial_evidence_must_be_retained=True,
            raw_reconciliation_performed=False,**{k:False for k in FLAGS})


def need(value,message):
    if not value:raise Error(message)


def _stamp(file):
    s=os.fstat(file.fileno())
    return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


@lru_cache(maxsize=2)
def _validator(kind):
    path=ROOT/'config/schemas'/('stage18-pilot-raw-phase-'+kind+'-v1.schema.json')
    with path.open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded raw-phase schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _validate(kind,value,deadline):
    limit=tail._preencode('candidate',value,deadline)
    need(len(tail.inputs.archive.canonical(value))<=limit,'bounded raw-phase metadata required')
    error=next(_validator(kind).iter_errors(value),None)
    need(error is None,'raw-phase '+kind+' schema differs: '+('' if error is None else error.message[:256]))
    tail.policy._before(deadline)


def _verified_candidate_epoch(candidate,audit,original,deadline,raw_backend=None):
    guard=None if raw_backend is None else raw_backend._candidate_guard
    if guard is not None:
        from stage18_candidate_proofs_v1 import CandidateGuard
        need(type(guard) is CandidateGuard and guard.backend is raw_backend,'actual owned candidate proof guard required')
        return guard.verify(candidate,audit,original,deadline)
    before=_stamp(candidate)
    need(before[:2]==original[:2] and before[4]==1 and not before[2]&0o022
         and before[5]==audit['joined_size_bytes'],'private joined candidate identity/extent differs')
    position=candidate.tell();candidate.seek(0);digest=hashlib.sha256();remaining=before[5]
    try:
        while remaining:
            tail.policy._before(deadline);block=candidate.read(min(1048576,remaining))
            need(block,'short joined candidate at validation handoff');digest.update(block);remaining-=len(block)
        need(not candidate.read(1) and digest.hexdigest()==audit['joined_sha256'],'joined candidate hash differs at validation handoff')
        after=_stamp(candidate);need(after==before,'joined candidate changed during handoff verification')
    finally:candidate.seek(position)
    tail.policy._before(deadline);return after


def _arrays(order,payloads,maximum,deadline):
    maximum=tail.inputs._u(maximum,'explicit record-count bound',minimum=1,maximum=tail.inputs.MAX_BYTES//16)
    for values in (order,payloads):
        need(type(values) is array.array and values.typecode=='Q' and values.itemsize==8,'packed uint64 arena input required')
    need(0<len(order)==len(payloads)<=maximum,'declared arena extents exceed explicit bound')
    tail.policy._before(deadline);order=array.array('Q',order);payloads=array.array('Q',payloads)
    seen=bytearray(len(order));digest=hashlib.sha256(b'D419-DECLARED-ARENA-U64BE-v1\0'+struct.pack('>Q',len(order)))
    for i,value in enumerate(order):
        if i%4096==0:tail.policy._before(deadline)
        need(value<len(order) and not seen[value],'declared record order must be a permutation')
        seen[value]=1;digest.update(struct.pack('>Q',value))
    for i,value in enumerate(payloads):
        if i%4096==0:tail.policy._before(deadline)
        digest.update(struct.pack('>Q',value))
    tail.policy._before(deadline);return order,payloads,digest.hexdigest()


def _schedule(pair,index,maximum_bytes,deadline):
    request,fds=pair.native_input(deadline_ns=deadline);row=request['sources'][index];fd=fds[index]
    maximum=tail.inputs._u(maximum_bytes,'explicit schedule-payload bound',minimum=1,maximum=tail.inputs.MAX_BYTES)
    n=row['offered_count'];need(8*n<=maximum,'original schedule payload exceeds explicit analysis bound')
    need(os.fstat(fd).st_size==8*n,'sealed original source extent differs')
    before_offsets=tuple(os.lseek(f,0,os.SEEK_CUR) for f in fds)
    values=array.array('Q');need(values.itemsize==8,'native uint64 array width unsupported')
    digest=hashlib.sha256();offset=0
    while offset<8*n:
        tail.policy._before(deadline);size=min(65536,8*n-offset);block=os.pread(fd,size,offset)
        need(len(block)==size,'short sealed source read');digest.update(block);values.frombytes(block);offset+=size
    need(not os.pread(fd,1,8*n) and digest.hexdigest()==row['canonical_sha256'],'complete original BE source hash differs')
    if sys.byteorder=='little':values.byteswap()
    pair._check();need(tuple(os.lseek(f,0,os.SEEK_CUR) for f in fds)==before_offsets,'borrowed source offsets changed')
    tail.policy._before(deadline);return values,request,row,before_offsets


def validate_phase(root,*,declaration,population,owner,pair,execution_ordinal,phase,observation,
                   record_order,payloads,maximum_record_count,maximum_schedule_payload_bytes,candidate,deadline_ns,primary_root_fd=None,raw_backend=None):
    """Complete original primary bytes only; no prefix promotion or publication.

    Candidate is a caller-owned fresh private file and stays unpublished. The
    outer must retain primaries, partial candidates and Error.audit on failure.
    This function never collects, retries, releases, deletes or admits a run.
    """
    try:
        tail.policy._before(deadline_ns)
        if raw_backend is not None:
            from stage18_reconcile_native_v1 import NativeReconciler
            need(type(raw_backend) is NativeReconciler,'actual explicit cold native raw backend required')
        need(type(owner) is sources._Owner and type(pair) is sources._Pair and pair._owner is owner,'same live D414 owner/pair required')
        pair._check();need(type(deadline_ns) is int and deadline_ns<=pair.deadline_ns,'original analysis deadline exceeds fixed pair lifetime')
        verified=tail.inputs.verify(declaration,deadline_ns=deadline_ns)
        need(type(population) is tail._Population and population._digest==tail._sha(verified)==owner._declaration_sha,'source/numerical/full declaration identity differs')
        population._check(deadline_ns);ordinal=tail.inputs._u(execution_ordinal,'capture ordinal',maximum=len(verified['captures'])-1)
        need(type(phase) is str and phase in ('WARMUP','MEASUREMENT'),'explicit phase required');index=0 if phase=='WARMUP' else 1
        capture=verified['captures'][ordinal];expected=capture['native_phase_windows'][index]
        run=capture['warmup_run_id' if index==0 else 'run_id']
        root=Path(root);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical nonsymlink raw root required')
        info=root.stat(follow_symlinks=False)
        need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and not info.st_mode&0o022,'private owned raw root required')
        declared=tail._snapshot_report(observation,deadline_ns);_validate('observation',declared,deadline_ns)
        origin=declared['clock_origin_absolute_nanoseconds'];start=declared['phase_origin_relative_picoseconds'];drain=declared['drain_deadline_ticks']
        duration=expected['duration_ticks']
        need(start%1000==0 and start+duration<drain<=kernel.U64 and origin+(drain+999)//1000<=kernel.U64,'declared phase/drain/absolute-clock endpoints differ')
        schedule,source_request,source,offsets=_schedule(pair,index,maximum_schedule_payload_bytes,deadline_ns)
        need([x['source_ordinal'] for x in source_request['sources']]==[p['source_ordinal'] for p in capture['native_phase_windows']]
             and source['source_ordinal']==expected['source_ordinal'] and source['origin_ticks']==expected['source_origin_ticks']
             and source['horizon_ticks']==expected['source_horizon_ticks'] and len(schedule)<=expected['count_ceiling'],
             'original source does not belong to required capture/phase')
        order,values,arena_digest=_arrays(record_order,payloads,maximum_record_count,deadline_ns)
        _,pb,cb,jb=kernel.codec.row_layout(run)
        streams={role:dict(kernel.raw._binding(declared['streams'][role],role,width)) for role,width in (('producer',pb),('consumer',cb))}
        need(streams['producer']['path']!=streams['consumer']['path'],'primary paths alias')
        need(streams['producer']['row_count']==len(schedule) and streams['consumer']['row_count']<=len(schedule),'complete actual source attempts required')
        candidate_before=_stamp(candidate)
        reserved={(x[0],x[1]) for x in pair._identities}|{(x[0],x[1]) for x in owner._originals.values()}
        need(candidate_before[:2] not in reserved,'candidate aliases an original source or sealed descriptor')
        contract=dict(schema_version='cpu-prefetch-stage18-primary-join-contract/1',run_id=run,phase=phase,
            clock_origin_absolute_nanoseconds=origin,phase_origin_relative_picoseconds=start,duration_ticks=duration,
            drain_deadline_ticks=drain,source_origin_ticks=source['origin_ticks'],source_horizon_ticks=source['horizon_ticks'],
            maximum_offered=expected['count_ceiling'],initial_checksum=declared['initial_checksum'],expected_checksum=declared['expected_checksum'],streams=streams)
        # Only the generic byte/ordinal/clock/checksum implementation is reused.
        # The public S180 contract parser and its fixed horizons/caps stay closed.
        with ExitStack() as descriptors:
            kernel_root=root
            if primary_root_fd is not None:
                need(type(primary_root_fd) is int and primary_root_fd>=0,'explicit original primary-root descriptor required')
                fd=os.dup(primary_root_fd);descriptors.callback(os.close,fd);pinned=os.fstat(fd)
                need(stat.S_ISDIR(pinned.st_mode) and (pinned.st_dev,pinned.st_ino)==(info.st_dev,info.st_ino),'primary root descriptor identity differs')
                kernel_root=f'/proc/self/fd/{fd}/.'
                actual=os.stat(kernel_root)
                need((actual.st_dev,actual.st_ino)==(pinned.st_dev,pinned.st_ino),'pinned primary root is unavailable')
            if raw_backend is None:
                audit,latencies=kernel._derive(kernel_root,contract,order,values,schedule,candidate,deadline_ns,pb,cb,jb)
            else:
                audit,latencies=raw_backend.derive(kernel_root,contract,order,values,schedule,candidate,deadline_ns)
        candidate_epoch=_verified_candidate_epoch(candidate,audit,candidate_before,deadline_ns,raw_backend=raw_backend);numeric=None
        if index==1:
            numeric=population.analyze_run(ordinal,latencies,maximum_samples=expected['count_ceiling'],deadline_ns=deadline_ns)
            need(numeric['tail']['raw_accepted_count']==audit['accepted_count'],'checked latency count differs from numerical report')
        reconciled={k:v for k,v in audit.items() if k!='schema_version'};reconciled['schema_version']=RECONCILIATION
        primary='NOT_EVALUATED' if numeric is None else numeric['tail']['primary_tail']['primary_200000_gate']
        gate='NOT_APPLICABLE' if numeric is None else 'FAIL' if audit['full_count'] or primary=='FAIL' else 'UNRESOLVED' if primary=='UNRESOLVED' else 'PASS'
        result=dict(schema_version=REPORT,method_id='D402-QHCB8-RAW-PHASE-v1',declaration_sha256=population._digest,
            source_bank_report_sha256=owner._report_sha,execution_ordinal=ordinal,run_id=run,phase=phase,
            source_binding={k:v for k,v in source.items() if k!='descriptor'},observation_sha256=tail._sha(declared),
            declared_arena_inputs_sha256=arena_digest,declared_record_count=len(order),declared_duration_ticks=duration,
            reconciliation=reconciled,numerical_run_report=numeric,primary_effective_count_gate=primary,measurement_estimability_gate=gate,
            original_schedule_generation_verified=True,scheduled_arrivals_reconciled_to_original_source=True,
            raw_reconciliation_performed=True,numerical_report_from_checked_raw_latencies=index==1,
            source_descriptor_offsets_preserved=True,record_index_is_event_identity=False,**{k:False for k in FLAGS})
        _validate('output',result,deadline_ns)
        pair._check();population._check(deadline_ns)
        need(_stamp(candidate)==candidate_epoch,'private joined candidate changed through numerical analysis')
        need(tuple(os.lseek(fd,0,os.SEEK_CUR) for fd in pair._fds)==offsets,'borrowed source offsets changed through raw analysis')
        tail.policy._before(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,StopIteration) as error:
        raise Error(str(error)) from error
