"""Original-derived live raw/arena feedback, before persistent-context cleanup.

No native dispatch, final control/custody validation, fsync/retention attestation,
shared-context release or execution authority. The owning parent supplies its live
source owner/pair, deterministic replay, frozen phase bounds and fresh candidates.
Only the selected control projection is checked; full controls remain a later gate.
"""
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import os
import stat

import stage18_pilot_checkpoint_v1 as checkpoint
import stage18_pilot_arena_v1 as arena

phase=arena.phase
controls=checkpoint.capture.controls
reader=controls.reader
FALSE_FLAGS=tuple(dict.fromkeys((*checkpoint.FALSE_FLAGS,*arena.FALSE_FLAGS,
    'full_capture_validated','final_custody_verified','durable_original_retention_verified',
    'native_capture_worker_exit_verified','controller_exit_verified','release_authority')))
CONTROL_FIELDS=('schema_version','method_id','declaration_sha256','execution_ordinal',
    'prospective_capture','requested_geometry','completion_rule','execution_authority',
    'inferential_validity_established','phase18_authority','cleanup_observation_scope',
    'native_result_before_publication_returns','phases','arena','node_order',
    'node_order_count','shared_data','regions')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 live analysis: '+str(message))
        self.audit=dict(status='FAILED_NO_LIVE_ANALYSIS',reason=str(message)[:2048],primary_gate=None,
            partial_originals_and_candidates_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(ok,message):
    if not ok:raise Error(message)


@dataclass(frozen=True)
class CaptureOutcome:
    native_complete: bool
    measurement_offered: int
    measurement_accepted: int
    measurement_full: int


@dataclass(frozen=True)
class LiveAnalysisResult:
    """Owned metadata snapshots, not authority or an active original-file lease.

    Nested dictionaries remain mutable. All file guards expire on function return;
    the parent bridge must keep/reacquire guards for these exact original identities
    through actual consumption and separately establish durable original retention.
    """
    outcome: CaptureOutcome
    primary_gate: str
    binding: dict
    originals: tuple
    arena_report: dict
    claims: dict


@contextmanager
def validated_capture(root,*,declaration,population,owner,pair,execution_ordinal,replay,
                    checkpoint_artifact,phase_bounds,capacity_policy,reader_limits,scratch_parent,
                    maximum_checkpoint_bytes,maximum_original_bytes,maximum_metadata_bytes,
                    maximum_metadata_nodes,maximum_record_count,maximum_schedule_payload_bytes,
                    candidates,deadline_ns,raw_backend=None):
    """Guard live analysis and the caller's pending retention publication.

    Phase bounds/policy are the caller's frozen engineering request, never inferred
    from observed counts. All seven originals and both candidates remain retained
    on failure. Success proves live analysis only; durable original retention must
    be established separately. The parent must withhold its continuation ACK until
    this context exits successfully. A yielded result alone is not qualified feedback.
    Original-file guards expire on return; this snapshot grants no continuation
    authority and must not replace the parent's guards at actual consumption.
    """
    guard=None
    try:
        checkpoint.before(deadline_ns)
        for value in (maximum_checkpoint_bytes,maximum_original_bytes,maximum_metadata_bytes,
                      maximum_metadata_nodes,maximum_record_count,maximum_schedule_payload_bytes):
            checkpoint.family.uint(value,'explicit live analysis quota',minimum=1,maximum=2**63-1)
        need(maximum_checkpoint_bytes<=min(maximum_original_bytes,maximum_metadata_bytes),'checkpoint byte quota exceeded')
        need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,
             'same live original source owner/pair required')
        pair._check();need(deadline_ns<=pair.deadline_ns,'fixed original pair deadline required')
        need(type(reader_limits) is reader.Limits and reader_limits.deadline_ns==deadline_ns,'one reader/analysis deadline required')
        need(type(replay) is arena._Replay,'owned deterministic replay required');replay.check(deadline_ns)
        need(replay._meta['geometry']['capacity']<=maximum_record_count,'explicit record quota exceeded')
        # Snapshot mutable identities and configured controls before parsing/analysis.
        verified=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns)
        ordinal=checkpoint.family.uint(execution_ordinal,'capture ordinal',maximum=len(verified['captures'])-1)
        declaration_sha=checkpoint.family.sha(verified);prospective=verified['captures'][ordinal]
        arena.exact(declaration_sha,owner._declaration_sha,'source declaration')
        source_bank_sha=owner._report_sha
        def snapshot(value):return checkpoint._snapshot(value,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        artifact=snapshot(checkpoint_artifact);bounds=snapshot(phase_bounds);policy=snapshot(capacity_policy)
        need(type(candidates) is list and len(candidates)==2,'two owned candidates required');outputs=list(candidates)
        binding=checkpoint._artifact(artifact,'STAGE18_CAPTURE_CHECKPOINT',checkpoint.CHECKPOINT)
        need(artifact['media_type']=='application/json' and 0<binding['size_bytes']<=maximum_checkpoint_bytes,'checkpoint extent/media type differs')
        root=checkpoint._directory(root,'original root');scratch=checkpoint._directory(scratch_parent,'scratch root')
        need(not scratch.is_relative_to(root) and not root.is_relative_to(scratch),'separate scratch/original namespaces required')
        need(not any(scratch.is_relative_to(p.parent) for p in owner._originals),'scratch aliases original source namespace')
        with ExitStack() as stack:
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,fd)
            original=phase.kernel.raw._open_stream(stack,fd,binding,'original checkpoint');epoch=phase._stamp(original.file)
            limits=reader.Limits(maximum_checkpoint_bytes,0,0,reader_limits.drain_row_bytes,deadline_ns)
            with reader.open_control(original,expected_size=binding['size_bytes'],expected_sha256=binding['sha256'],limits=limits,scratch_parent=scratch) as parsed:
                original.finish();saved=snapshot(parsed.document)
            need(next(checkpoint._original_validator(verified).iter_errors(saved),None) is None,'original checkpoint schema differs')
            need(saved['native_complete'] is True and saved['native_returned'] is True and saved['native_exception'] is False
                 and saved['callback_invocations']==1 and saved['callback_succeeded'] is True and saved['publication_write_attempts']==6
                 and saved['unconfirmed_capture_write_may_exist'] is False,'incomplete/uncertain checkpoint retained without live gate')
            for key,expected in (('execution_ordinal',ordinal),('declaration_sha256',declaration_sha),('prospective_capture',prospective)):
                arena.exact(saved[key],expected,'checkpoint '+key)
            refs=saved['verified_capture_artifacts'];need(len(refs)==6,'six original publication receipts required')
            streams=[original];names={artifact['file_name']};control_refs=[];total=binding['size_bytes']
            for ref in refs:
                raw=checkpoint._artifact(ref);total+=raw['size_bytes']
                need(total<=maximum_original_bytes,'total original byte quota exceeded')
                need(ref['file_name'] not in names,'original filename reused');names.add(ref['file_name'])
                streams.append(phase.kernel.raw._open_stream(stack,fd,raw,'original capture artifact'))
                if ref['role']=='STAGE18_CAPTURE_CONTROL':control_refs.append((ref,streams[-1]))
            need(len(control_refs)==1,'one original control required')
            guard=checkpoint._Guard(root,fd,streams,deadline_ns)
            guard.directories=checkpoint.capture.lifecycle._directories(stack,fd,streams)
            need(guard.epochs[0]==epoch,'checkpoint changed during parsing')
            identities={e[:2] for e in guard.epochs}
            source_ids={e[:2] for e in owner._originals.values()}|{e[:2] for e in pair._identities}
            need(len(identities)==7 and not identities&source_ids,'seven distinct originals without source aliases required')
            for e in guard.epochs:
                need(stat.S_ISREG(e[2]) and e[3]==os.geteuid() and e[4]==1 and not e[2]&0o022,'private singly-linked originals required')
            candidate_epochs=[phase._stamp(c) for c in outputs]
            need(len({e[:2] for e in candidate_epochs})==2,'distinct candidates required')
            for c,e in zip(outputs,candidate_epochs,strict=True):
                need(e[:2] not in identities|source_ids and stat.S_ISREG(e[2]) and e[3]==os.geteuid()
                     and e[4]==1 and not e[2]&0o022 and e[5]==0 and c.tell()==0,'fresh private owned candidate required')
            if raw_backend is not None:
                from stage18_candidate_proofs_v1 import CandidateGuard
                stack.enter_context(CandidateGuard(raw_backend,deadline_ns))
            guard.check();control_ref,control_stream=control_refs[0]
            need(control_ref['schema_identity']==controls.CONTROL and control_ref['media_type']=='application/json','original control schema/media type differs')
            with reader.open_control(control_stream,expected_size=control_ref['size_bytes'],expected_sha256=control_ref['sha256'],limits=reader_limits,scratch_parent=scratch) as parsed:
                control_stream.finish();control=snapshot({k:parsed.document[k] for k in CONTROL_FIELDS})
                for key,expected in (('schema_version',controls.CONTROL),('method_id',controls.METHOD),
                        ('execution_ordinal',ordinal),('declaration_sha256',declaration_sha),('prospective_capture',prospective),
                        ('completion_rule','SCHEDULE-ONCE-IMMEDIATE-FINISHED-NORMAL-DRAIN-D036-v1'),
                        ('cleanup_observation_scope','BEFORE_PRIVATE_CLEANUP_FAMILY_CLEANUP_REQUIRES_SEPARATE_EVIDENCE')):
                    arena.exact(control[key],expected,'control '+key)
                for flag in ('execution_authority','inferential_validity_established','phase18_authority'):
                    arena.exact(control[flag],False,'control grants no '+flag)
                if phase.sources.layouts._demo(verified):
                    import stage18_demo_retained_compaction_v1 as demo_compaction
                    demo_compaction.verify_original(parsed.document)
                pubs=control['phases'];need(type(pubs) is list and len(pubs)==2,'two original phase publications required')
                expected=[dict(p[w],media_type='application/octet-stream') for p in pubs for w in ('producer','consumer')]
                expected.extend([dict(control['node_order'],media_type='application/octet-stream'),control_ref])
                arena.exact(refs,expected,'all checkpoint receipts match original control')
                geometry={k:control['requested_geometry'][k] for k in ('capacity','cache_line_bytes','base_page_bytes')}
                arena.exact(geometry,replay._meta['geometry'],'original control/replay geometry')
                shared=control['shared_data'];mappings=shared['mappings'];regions=control['regions']
                need(type(mappings) is list and len(mappings)==2 and type(regions) is list and len(regions)==9,'two shared mappings/nine regions required')
                g=control['requested_geometry'];derived=[]
                for i,mapping in enumerate(mappings):
                    controls.legacy._uncleaned(mapping)
                    plan=dict(bytes=regions[7+i]['bytes'],verified_base_page_bytes=g['base_page_bytes'],owner_cpu=g['producer_cpu'],requested_node=g['shared_node'])
                    region,_=controls.legacy.common.validate_mapping(mapping,plan,readonly=i==0);derived.append(region)
                arena.exact(derived,regions[7:],'original shared mapping regions')
                caps=[{w+'_primary_rows':p[w+'_snapshot']['row_capacity'] for w in ('producer','consumer')} for p in pubs]
                initial=pubs[0]['initial_checksum'];arena.exact(pubs[1]['initial_checksum'],initial,'same original private reset checksum')
                guard.check()
                report=arena.validate_capture(root,declaration=verified,population=population,owner=owner,pair=pair,execution_ordinal=ordinal,replay=replay,
                    native_before=control['native_result_before_publication_returns'],native_final=saved['native_result_after_private_cleanup'],
                    phase_bounds=bounds,phase_publications=pubs,phase_capacities=caps,capacity_policy=policy,initial_consumer_state=initial,
                    arena_publication=control['arena'],shared_publication=shared,declared_shared_regions=derived,
                    node_order_artifact=control['node_order'],node_order_count=control['node_order_count'],
                    maximum_schedule_payload_bytes=maximum_schedule_payload_bytes,candidates=outputs,deadline_ns=deadline_ns,primary_root_fd=fd,raw_backend=raw_backend)
            report=snapshot(report)
            need(next(arena._validator().iter_errors(report),None) is None,'live arena report schema differs')
            for key,expected in (('execution_ordinal',ordinal),('declaration_sha256',declaration_sha),('run_id',prospective['run_id'])):
                arena.exact(report[key],expected,'live arena '+key)
            life=report['publication_report']['lifecycle_report'];phases=life['phase_reports']
            for r in (report['publication_report'],life):arena.exact(r['source_bank_report_sha256'],source_bank_sha,'live source bank')
            measurement=phases[1];audit=measurement['reconciliation'];primary=measurement['primary_effective_count_gate']
            need(primary in ('PASS','FAIL','UNRESOLVED'),'true primary effective-count gate required')
            arena.exact(primary,measurement['numerical_run_report']['tail']['primary_tail']['primary_200000_gate'],'same numerical primary gate')
            for i,p in enumerate(phases):
                a=p['reconciliation'];native=saved['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][i]
                run=prospective['warmup_run_id' if i==0 else 'run_id']
                for r in (p,a):arena.exact(r['run_id'],run,'live phase run identity')
                for key,expected in (('execution_ordinal',ordinal),('declaration_sha256',declaration_sha),('source_bank_report_sha256',source_bank_sha)):
                    arena.exact(p[key],expected,'live phase '+key)
                for key,field in (('attempted','attempted_count'),('accepted','accepted_count'),('full','full_count')):
                    arena.exact(native['producer'][key],a[field],'original native/raw '+key)
                arena.exact(a['offered_count'],a['attempted_count'],'all original arrivals attempted')
                phase._verified_candidate_epoch(outputs[i],a,candidate_epochs[i],deadline_ns,raw_backend=raw_backend)
            result=LiveAnalysisResult(CaptureOutcome(True,audit['offered_count'],audit['accepted_count'],audit['full_count']),primary,
                snapshot(dict(declaration_sha256=declaration_sha,execution_ordinal=ordinal,run_id=prospective['run_id'],warmup_run_id=prospective['warmup_run_id'],
                    prospective_capture_sha256=checkpoint.family.sha(prospective),checkpoint_sha256=artifact['sha256'],control_sha256=control_ref['sha256'],
                    source_bank_report_sha256=source_bank_sha,phase_bounds_sha256=checkpoint.family.sha(bounds))),
                tuple(dict(ref,device=e[0],inode=e[1]) for ref,e in zip([artifact,*refs],guard.epochs,strict=True)),report,{k:False for k in FALSE_FLAGS})
            def result_document():
                outcome=result.outcome
                return dict(outcome=dict(native_complete=outcome.native_complete,
                    measurement_offered=outcome.measurement_offered,
                    measurement_accepted=outcome.measurement_accepted,
                    measurement_full=outcome.measurement_full),primary_gate=result.primary_gate,
                    binding=result.binding,originals=list(result.originals),
                    arena_report=result.arena_report,claims=result.claims)
            seal=checkpoint.family.sha(snapshot(result_document()))
            def final_guards():
                # Hash all seven pinned originals, including metadata, through
                # pending retention. Do not equate stat-only checks with bytes.
                for i in range(7):
                    for _ in guard.blocks(i):pass
                replay.check(deadline_ns);pair._check();population._check(deadline_ns)
                for i,p in enumerate(phases):phase._verified_candidate_epoch(outputs[i],p['reconciliation'],candidate_epochs[i],deadline_ns,raw_backend=raw_backend)
                need(checkpoint.family.sha(snapshot(result_document()))==seal,'live result mutated during retention')
                guard.check();checkpoint.before(deadline_ns)
            final_guards()
            yield result
            final_guards()
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
    finally:
        if guard is not None:guard.active=False


def analyze_capture(root,**arguments):
    """Return a checked metadata snapshot; its file guards expire on return.

    Use validated_capture when consuming the result for a retention/continuation
    handoff. This convenience result is not a live capability or custody receipt.
    """
    with validated_capture(root,**arguments) as result:return result
