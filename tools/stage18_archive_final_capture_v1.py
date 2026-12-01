"""D451 final controls plus immutable pre-ACK raw analysis, no new measurements.

Reconstruct only control metadata. Raw/arena/numerical analysis is reused from
the exact durable D444 object; no raw observations, outcomes or counts change.
The caller supplies frozen prospective controls and observed shared cleanup.
This verifies recorded consistency, never native exit/admission or final custody.
"""
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
from types import SimpleNamespace

from jsonschema import Draft202012Validator
import stage18_encoded_retention_v1 as encoded
import stage18_pilot_release_v1 as release

base=release.base
controls=encoded.live.controls
checkpoint=encoded.live.checkpoint
family=checkpoint.family
SCHEMA='cpu-prefetch-stage18-archive-final-capture/1'
COMPLETION='cpu-prefetch-stage18-reconstructed-control-release/1'
FALSE_FLAGS=('execution_authority','phase18_authority','native_process_exit_verified',
             'physical_qualification_verified','final_custody_verified','raw_release_authority')
CONTROL_ARGUMENTS=tuple('declaration owner pair execution_ordinal requested_geometry resources monitoring '
    'hardware_control expected_layout phase_bounds family_context_cleanup expected_hardware_cpus capacity_policy '
    'reader_limits scratch_parent maximum_metadata_bytes maximum_metadata_nodes maximum_record_count deadline_ns'.split())
ARGUMENTS=(*CONTROL_ARGUMENTS,'population','replay')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 archive final capture: '+str(message))
        self.audit=dict(status='FAILED_RECONSTRUCTED_PREFIX_RETAINED',reason=str(message)[:2048],
            automatic_retry_allowed=False,**{k:False for k in FALSE_FLAGS})


def need(ok,message):
    if not ok:raise Error(message)


@dataclass(frozen=True)
class Limits:
    maximum_control_bytes: int
    maximum_metadata_bytes: int
    maximum_metadata_nodes: int
    metadata_quota_bytes: int
    maximum_metadata_files: int
    reserve_bytes: int
    maximum_fd_entries: int
    maximum_maps_bytes: int
    deadline_ns: int

    def check(self):
        for key,value in vars(self).items():base.archive.uint(value,key)
        need(0<self.maximum_control_bytes<=512*1024**3 and self.maximum_metadata_bytes>0
             and self.maximum_metadata_nodes>0 and self.metadata_quota_bytes>0
             and self.maximum_metadata_files>0,'finite reconstruction/metadata limits required')
        base.archive.before(self.deadline_ns)


def _copy(value,limits):
    return checkpoint._snapshot(value,limits.maximum_metadata_bytes,limits.maximum_metadata_nodes,limits.deadline_ns)


@lru_cache(maxsize=4)
def _validator(kind):
    raw=(checkpoint.phase.ROOT/'config/schemas/stage18-archive-final-capture-v1.schema.json').read_bytes()
    need(len(raw)<=1024**2,'bounded final capture schema required')
    schema=json.loads(raw);schema.pop('oneOf');schema['$ref']='#/$defs/'+kind
    Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _validate(kind,value):need(next(_validator(kind).iter_errors(value),None) is None,'final '+kind+' schema differs')


def _read(store,row,maximum,limits,guard):
    need(0<row['identity']['size_bytes']<=maximum,'archived metadata exceeds bound')
    raw=bytearray()
    with store._open(store._fds['objects'],row['file_name']) as stream:
        for block in store.codec.read(stream,row['physical'],row['identity'],backend='native',
                max_bytes=store.limits.max_object_bytes,deadline=limits.deadline_ns):
            guard();need(len(raw)+len(block)<=maximum,'metadata decode exceeded bound');raw.extend(block)
    # Metadata objects are small; independently reconstruct them too.
    reference=hashlib.sha256();size=0
    with store._open(store._fds['objects'],row['file_name']) as stream:
        for block in store.codec.read(stream,row['physical'],row['identity'],backend='reference',
                max_bytes=store.limits.max_object_bytes,deadline=limits.deadline_ns):
            guard();reference.update(block);size+=len(block);need(size<=maximum,'reference metadata bound exceeded')
    need(size==len(raw)==row['identity']['size_bytes'] and reference.hexdigest()==base.digest(raw)==row['identity']['sha256'],
         'independent metadata reconstruction differs')
    return bytes(raw)


def _publish(root,fd,name,value,limits,guard):
    guard();raw=base.archive.canonical(_copy(value,limits));used=0;count=0
    with os.scandir(root) as entries:
        for entry in entries:
            guard();count+=1;need(count<limits.maximum_metadata_files,'final metadata file quota exceeded')
            s=entry.stat(follow_symlinks=False);base._regular(s);used+=max(s.st_size,s.st_blocks*512)
    space=os.fstatvfs(fd);unit=max(4096,space.f_frsize);charge=((len(raw)+unit-1)//unit+1)*unit
    need(used+charge<=limits.metadata_quota_bytes and space.f_bavail*space.f_frsize>=charge+limits.reserve_bytes
         and space.f_favail>0,'final metadata quota/free space/reserve exceeded')
    guard();base.Store._create(fd,name,raw);guard()
    return dict(file_name=name,size_bytes=len(raw),sha256=base.digest(raw))


def finalize_capture(*,store,transaction_id,workspace_root,feedback_root,limits,analysis_arguments,observation_binding):
    need(release.storage.is_release_store(store) and type(limits) is Limits,'actual owned Store2 and limits required')
    store._identity();work_fd=feedback_fd=None;primary=None
    try:
        limits.check();store._guard()
        need(re.fullmatch('[0-9a-f]{32}',transaction_id) is not None,'exact transaction required')
        need(not store._busy and store._pending is None and not store._unreleased,'Store has unfinished capture')
        need(type(analysis_arguments) is dict and set(analysis_arguments)==set(ARGUMENTS),'exact final-control arguments required')
        analysis_arguments=dict(analysis_arguments)
        need(type(analysis_arguments['owner']) is checkpoint.phase.sources._Owner
             and type(analysis_arguments['pair']) is checkpoint.phase.sources._Pair
             and analysis_arguments['pair']._owner is analysis_arguments['owner']
             and type(analysis_arguments['population']) is checkpoint.phase.tail._Population
             and type(analysis_arguments['replay']) is checkpoint.capture.arena._Replay,
             'actual owned source pair, numerical population and replay required')
        # D411 owns the separate bounded whole-family declaration. Do not charge
        # all1440 prospective rows to the small per-capture metadata snapshot.
        analysis_arguments['declaration']=checkpoint.phase.tail.inputs.verify(
            analysis_arguments['declaration'],deadline_ns=limits.deadline_ns)
        plain=[k for k in CONTROL_ARGUMENTS if k not in ('declaration','owner','pair','reader_limits','scratch_parent')]
        analysis_arguments.update(_copy({k:analysis_arguments[k] for k in plain},limits))
        need(analysis_arguments['deadline_ns']==limits.deadline_ns==store.limits.deadline_ns,
             'one bounded final operation deadline required')
        store._busy=True
        flight=encoded._Flight(store.scope['binding_scope']['window_start_monotonic_ns'],limits.deadline_ns)
        def guard():flight.clock();limits.check();store._guard();flight.clock()
        name=transaction_id+'.json';manifest=store._record('manifests',name);verification=store._record('receipts',name)
        intent=store._record('release-intents',name);completion=store._record('release-receipts',name)
        # Recheck completed release lineage without applying credits a second time.
        need(verification['manifest']==release.storage.reference(manifest)
             and completion['manifest']==release.storage.reference(manifest)
             and completion['verification']==release.storage.reference(verification)
             and completion['intent']==release.storage.reference(intent)
             and completion['release_completed'] is True,'archive/verification/release lineage differs')
        binding=manifest['binding'];ordinal=analysis_arguments['execution_ordinal'];prefix='s18-e'+str(ordinal)
        need(binding['execution_ordinal']==ordinal and {k:binding[k] for k in base.SCOPE_FIELDS}==store.scope['binding_scope'],
             'original scope/ordinal differs')
        originals=release.storage.release_originals(manifest)
        need(completion['originals']==intent['originals']==originals,'released original identities differ')
        for original in originals:need(not os.path.lexists(original['path']),'released original name reappeared')
        rows={Path(r['original']['path']).name:r for r in manifest['objects']}
        need(len(rows)==8,'exact eight archived objects required')
        checkpoint_row=rows[prefix+'-checkpoint.json'];analysis_row=rows[prefix+'-encoded-analysis.json']
        # Original native metadata need not use the archive ledger's canonical
        # serialization. Preserve its exact archived bytes; reject duplicate
        # keys and nonexact scalar controls before applying the original schema.
        checkpoint_doc=_copy(json.loads(_read(store,checkpoint_row,limits.maximum_metadata_bytes,limits,guard).decode('utf-8'),
            object_pairs_hook=base.archive.prior._pairs),limits)
        need(next(checkpoint._original_validator(analysis_arguments['declaration']).iter_errors(checkpoint_doc),None) is None,'archived checkpoint schema differs')
        need(checkpoint_doc['native_complete'] is True and checkpoint_doc['native_returned'] is True
             and checkpoint_doc['native_exception'] is False and checkpoint_doc['callback_invocations']==1
             and checkpoint_doc['callback_succeeded'] is True and checkpoint_doc['publication_write_attempts']==6
             and checkpoint_doc['unconfirmed_capture_write_may_exist'] is False,'incomplete/uncertain checkpoint retained')
        analysis=_copy(base.archive.prior.parse_json(_read(store,analysis_row,limits.maximum_metadata_bytes,limits,guard)),limits)
        schema=json.loads((checkpoint.phase.ROOT/'config/schemas/stage18-encoded-retention-v1.schema.json').read_bytes())
        Draft202012Validator(dict(schema,**{'$ref':'#/$defs/analysis'})).validate(analysis)
        need(analysis['checkpoint_binding']==binding and analysis['binding']['checkpoint_sha256']==checkpoint_row['identity']['sha256'],
             'archived raw-analysis/checkpoint binding differs')
        need(analysis['original_root']==intent['original_root']
             and analysis['original_root_identity']==intent['original_root_identity'],
             'archived analysis/original release root differs')
        need(store.scope['binding_scope']['window_start_monotonic_ns']<analysis['deadline_monotonic_ns']
             <=store.scope['binding_scope']['window_end_monotonic_ns'], 'retained capture deadline outside original window')
        for observed in (intent['before_aliases'],completion['after_aliases']):
            need(observed['checkpoint_binding']==binding and observed['transaction_id']==transaction_id
                 and observed['observed_monotonic_ns']<analysis['deadline_monotonic_ns'],
                 'retained original release exceeded capture deadline or binding')
        need(len(analysis['originals'])==7,'seven retained original identities required')
        by_path={r['original']['path']:r for r in manifest['objects']}
        for original in analysis['originals']:
            row=by_path.get(original['path']);need(row is not None,'retained original missing from archive manifest')
            need(all(original[k]==row['original'][k] for k in ('path','device','inode','size_bytes'))
                 and original['sha256']==row['identity']['sha256']
                 and original['schema_identity']==row['identity']['canonical_format'],
                 'retained original byte/physical identity differs')
        declaration=analysis_arguments['declaration']
        prospective=declaration['captures'][ordinal]
        need(checkpoint_doc['prospective_capture']==prospective and checkpoint_doc['execution_ordinal']==ordinal
             and checkpoint_doc['declaration_sha256']==binding['declaration_sha256']==family.sha(declaration),
             'original checkpoint/declaration differs')
        bounds=encoded._Bounds(limits.maximum_metadata_bytes,limits.maximum_metadata_nodes,
                               limits.metadata_quota_bytes,limits.reserve_bytes,limits.deadline_ns)
        source=encoded._Sources(analysis_arguments['owner'],analysis_arguments['pair'],store.scope['binding_scope'],analysis_arguments,bounds)
        arena_report=analysis['arena_report'];life=arena_report['publication_report']['lifecycle_report']
        need(life['both_original_raw_phases_reconciled'] is True and
             all(r['raw_reconciliation_performed'] is r['scheduled_arrivals_reconciled_to_original_source'] is
                 r['original_schedule_generation_verified'] is True for r in life['phase_reports']),
             'missing retained original raw/source reconciliation')
        source.phases=life['phase_reports'];source.check()
        for dep in source.dependencies():
            found=[r for r in manifest['source_dependencies'] if all(r.get(k)==v for k,v in dep.items())]
            need(len(found)==1,'archived source dependency differs from live original bank')
        replay=analysis_arguments['replay'];population=analysis_arguments['population']
        need(type(replay) is checkpoint.capture.arena._Replay,'actual owned replay required')
        replay.check(limits.deadline_ns);population._check(limits.deadline_ns)
        need(arena_report['replay_binding_sha256']==family.sha(replay._meta)
             and analysis['binding']['phase_bounds_sha256']==family.sha(analysis_arguments['phase_bounds']),
             'archived arena/phase controls differ')
        population._validated(ordinal,life['phase_reports'][1]['numerical_run_report'],limits.deadline_ns)
        workspace=base._path(workspace_root);feedback=base._path(feedback_root)
        for path in (workspace,feedback):
            s=path.stat();need(s.st_uid==os.geteuid() and not s.st_mode&0o077 and s.st_dev==store._root_identity[0],
                              'private same-device final namespace required')
        need(encoded._separate(workspace,feedback) and encoded._separate(workspace,store.root)
             and encoded._separate(feedback,store.root),'final namespaces overlap')
        need(all(encoded._separate(p,Path(analysis['original_root'])) for p in (workspace,feedback)),
             'reconstructed metadata must not occupy the original native namespace')
        for path in analysis_arguments['owner']._originals:
            need(encoded._separate(workspace,Path(path).parent) and encoded._separate(feedback,Path(path).parent),
                 'final namespace aliases source bank')
        root=workspace/transaction_id;root.mkdir(mode=0o700) # Never adopt/retry a failed reconstruction.
        work_fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        work_identity=(os.fstat(work_fd).st_dev,os.fstat(work_fd).st_ino)
        feedback_fd=os.open(feedback,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        feedback_identity=(os.fstat(feedback_fd).st_dev,os.fstat(feedback_fd).st_ino)
        old_guard=guard
        def guard():
            old_guard();encoded._directory_guard(root,work_fd,work_identity);encoded._directory_guard(feedback,feedback_fd,feedback_identity);source.check()
        refs=checkpoint_doc['verified_capture_artifacts']
        control_refs=[r for r in refs if r['role']=='STAGE18_CAPTURE_CONTROL'];need(len(control_refs)==1,'one control required')
        control_ref=control_refs[0];control_row=rows[control_ref['file_name']]
        need(control_row['identity']['size_bytes']==control_ref['size_bytes'] and control_row['identity']['sha256']==control_ref['sha256'],
             'control archive/checkpoint differs')
        need(control_ref['size_bytes']<=limits.maximum_control_bytes,'control reconstruction workspace exceeded')
        free=os.fstatvfs(work_fd);need(free.f_bavail*free.f_frsize>=control_ref['size_bytes']+limits.reserve_bytes,
                                    'control workspace/reserve exhausted')
        # Stream the potentially large control, retaining every failed prefix.
        output=os.open(control_ref['file_name'],os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=work_fd)
        try:
            with store._open(store._fds['objects'],control_row['file_name']) as stream:
                for block in store.codec.read(stream,control_row['physical'],control_row['identity'],backend='native',
                        max_bytes=store.limits.max_object_bytes,deadline=limits.deadline_ns):
                    view=memoryview(block)
                    while view:
                        guard();n=os.write(output,view);need(n>0,'short control reconstruction');view=view[n:]
            os.fchmod(output,0o400);os.fsync(output)
        finally:os.close(output)
        os.fsync(work_fd);guard()
        reference=hashlib.sha256();size=0
        with store._open(store._fds['objects'],control_row['file_name']) as stream:
            for block in store.codec.read(stream,control_row['physical'],control_row['identity'],backend='reference',
                    max_bytes=store.limits.max_object_bytes,deadline=limits.deadline_ns):
                guard();reference.update(block);size+=len(block)
        need(size==control_ref['size_bytes'] and reference.hexdigest()==control_ref['sha256'],'reference control reconstruction differs')
        info=(root/control_ref['file_name']).stat(follow_symlinks=False)
        regenerated=dict(path=str(root/control_ref['file_name']),device=info.st_dev,inode=info.st_ino,
            size_bytes=info.st_size,sha256=control_ref['sha256'])
        epoch=release._read_original(work_fd,control_ref['file_name'],regenerated,limits.deadline_ns)
        kwargs={k:analysis_arguments[k] for k in CONTROL_ARGUMENTS}
        kwargs.update(control_artifact={k:v for k,v in control_ref.items() if k!='media_type'},
                      final=checkpoint_doc['native_result_after_private_cleanup'])
        with controls._validated_control_file(root,**kwargs) as checked:
            guard();doc=checked.document;pre=doc['native_result_before_publication_returns'];post=kwargs['final']
            for field,value in [('native_before_projection_sha256',family.sha(checkpoint.capture.lifecycle._projection(pre,limits.deadline_ns))),
                                ('native_final_projection_sha256',family.sha(checkpoint.capture.lifecycle._projection(post,limits.deadline_ns))),
                                ('phase_bounds_sha256',family.sha(kwargs['phase_bounds']))]:
                need(life[field]==value,'retained raw analysis/original control projection differs: '+field)
            need(arena_report['arena_publication_sha256']==family.sha(doc['arena'])
                 and arena_report['shared_publication_projection_sha256']==family.sha({k:doc['shared_data'][k] for k in checkpoint.capture.arena.SHARED_FIELDS}),
                 'retained arena/shared publication differs from archived control')
            need(checkpoint_doc['verified_capture_artifacts']==[
                *[dict(p[w],media_type='application/octet-stream') for p in doc['phases'] for w in ('producer','consumer')],
                dict(doc['node_order'],media_type='application/octet-stream'),control_ref],
                'all original control/checkpoint publication identities differ')
            shared={k:doc['shared_data'][k] for k in checkpoint.capture.arena.SHARED_FIELDS}
            checkpoint.capture.arena._metadata(replay,doc['arena'],shared,checked.report['regions'][7:])
            need(arena_report['original_node_artifact']==doc['node_order']
                 and doc['node_order']['sha256']==replay._meta['original_node_sha256'],
                 'retained original node order/replay identity differs')
            request,_=analysis_arguments['pair'].native_input(deadline_ns=limits.deadline_ns)
            _,_,raw_bindings=checkpoint.capture.arena.publication._prepare(prospective,
                checkpoint.capture.lifecycle._projection(pre,limits.deadline_ns),doc['phases'],
                checked.parameters['resources']['phase_capacity'],kwargs['phase_bounds'],request['sources'],
                kwargs['capacity_policy'],checked.parameters['resources']['initial_consumer_state'])
            for i,phase in enumerate(life['phase_reports']):
                audit=phase['reconciliation'];pub=doc['phases'][i]
                need(audit['primary_streams']=={w:raw_bindings[2*i+j] for j,w in enumerate(('producer','consumer'))},
                     'retained original primary byte identities differ from checked publication')
                for field,key in [('requests','offered_count'),('retained_attempts','attempted_count'),('accepted','accepted_count'),
                                  ('full','full_count'),('retained_consumed_including_drain','consumed_count'),('checksum','payload_checksum')]:
                    need(pub[field]==audit[key],'retained raw/native count or checksum differs')
            measured=life['phase_reports'][1]
            need(analysis['outcome']==dict(native_complete=True,measurement_offered=measured['reconciliation']['offered_count'],
                 measurement_accepted=measured['reconciliation']['accepted_count'],measurement_full=measured['reconciliation']['full_count'])
                 and analysis['primary_gate']==measured['primary_effective_count_gate'],'retained independent outcome differs')
            report=dict(schema_version=checkpoint.capture.SCHEMA,execution_ordinal=ordinal,run_id=prospective['run_id'],
                declaration_sha256=binding['declaration_sha256'],original_control_artifact=kwargs['control_artifact'],
                combined_recorded_capture_evidence_verified=True,raw_reconciliation_performed=True,
                controls_report=checked.report,arena_report=arena_report,
                measurement_estimability_gate=arena_report['measurement_estimability_gate'],**{k:False for k in checkpoint.capture.FALSE_FLAGS})
            need(next(checkpoint.capture._validator().iter_errors(report),None) is None,'combined final capture schema differs')
            selected={k:doc[k] for k in ('phases','arena','node_order','node_order_count')}
            frame=family._capture_frame(SimpleNamespace(control=checked.control,parameters=checked.parameters,report=report,
                selected=selected,capture=prospective),_copy(observation_binding,limits),limits.maximum_metadata_bytes,
                limits.maximum_metadata_nodes,limits.deadline_ns)
            result=_copy(dict(schema_version=SCHEMA,binding=binding,transaction_id=transaction_id,store_scope_sha256=store.scope_sha256,
                manifest=release.storage.reference(manifest),verification=release.storage.reference(verification),
                original_release=release.storage.reference(completion),retained_analysis_artifact=analysis_row['identity'],
                reconstructed_control=regenerated,original_control_identity=control_row['original'],
                raw_reconciliation_reused_from_verified_d444=True,raw_analyses_performed_during_final_validation=0,
                capture_report=report,family_capture_frame=frame,**{k:False for k in FALSE_FLAGS}),limits)
        _validate('validation',result)
        # D423 guards/readers have exited successfully before workspace cleanup.
        guard();release._read_original(work_fd,control_ref['file_name'],regenerated,limits.deadline_ns,epoch)
        probe_limits=release.aliases.Limits(limits.maximum_fd_entries,limits.maximum_maps_bytes,limits.deadline_ns)
        start=release.aliases._identity(os.getpid())[1]
        def aliases():return release.aliases.observe_process(os.getpid(),targets={(info.st_dev,info.st_ino)},
            expected_start_ticks=start,allowed_children=(),limits=probe_limits)
        before=aliases();ref=_publish(feedback,feedback_fd,prefix+'-archive-final.json',result,limits,guard)
        intent_doc=dict(schema_version=COMPLETION,status='INTENT',validation=ref,reconstructed_control=regenerated,
            epoch=list(epoch),before_aliases=before,**{k:False for k in FALSE_FLAGS})
        _validate('intent',intent_doc)
        intent_ref=_publish(feedback,feedback_fd,prefix+'-reconstruction-release-intent.json',intent_doc,limits,guard)
        guard();release._read_original(work_fd,control_ref['file_name'],regenerated,limits.deadline_ns,epoch);aliases()
        os.unlink(control_ref['file_name'],dir_fd=work_fd);os.fsync(work_fd);guard()
        after=aliases();done=dict(schema_version=COMPLETION,status='COMPLETED',validation=ref,intent=intent_ref,
            reconstructed_control=regenerated,reconstructed_workspace_unlinked=True,workspace_directory_fsync_completed=True,
            after_aliases=after,**{k:False for k in FALSE_FLAGS})
        _validate('completion',done)
        done_ref=_publish(feedback,feedback_fd,prefix+'-reconstruction-release-completion.json',done,limits,guard)
        replay.check(limits.deadline_ns);population._check(limits.deadline_ns);guard()
        returned=_copy(dict(validation=ref,completion=done_ref,family_capture_frame=frame,
                          original_archives_preserved=True,reconstructed_control_released=True,**{k:False for k in FALSE_FLAGS}),limits)
        _validate('result',returned);guard();return returned
    except BaseException as error:
        store.failed=True
        if isinstance(error,(KeyboardInterrupt,SystemExit,GeneratorExit,Error)):
            primary=error;raise
        primary=Error(str(error));raise primary from error
    finally:
        store._busy=False
        cleanup_failure=None
        for fd in (work_fd,feedback_fd):
            if fd is not None:
                try:os.close(fd)
                except OSError as cleanup:
                    store.failed=True
                    message='final workspace descriptor close also failed: '+str(cleanup)
                    if primary is not None:primary.add_note(message)
                    elif cleanup_failure is None:cleanup_failure=Error(message)
                    else:cleanup_failure.add_note(message)
        if cleanup_failure is not None:raise cleanup_failure
