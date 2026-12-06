"""Guard seven original D428 files through D424/D425 and explicit cold custody.

Offline consistency/byte verification only. No source generation, data deletion,
hardware/native dispatch, admission, deadline attestation or scientific authority.
"""
from contextlib import ExitStack, contextmanager
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import stat
from types import SimpleNamespace

from jsonschema import Draft202012Validator
import stage18_pilot_family_v1 as family
import stage18_cold_store_v1 as custody
import stage18_cold_archive_v4 as codec_v4

capture=family.capture
phase=capture.phase
before=capture.controls.before
exact=capture.arena.exact
SCHEMA='cpu-prefetch-stage18-pilot-checkpoint-validation/1'
COLD='cpu-prefetch-stage18-pilot-checkpoint-custody/1'
CHECKPOINT='cpu-prefetch-stage18-pilot-capture-checkpoint/1'
FALSE_FLAGS=('native_publisher_qualified','native_layout_binding_verified','physical_cleanup_verified',
    'checkpoint_deadline_verified','operational_exit_verified','whole_process_memory_qualified',
    'complete_runtime_qualified','scientific_family_qualified','retry_authorized',
    'storage_release_authorized','execution_authority','phase18_authority')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 checkpoint: '+str(message))
        self.audit=dict(status='FAILED_NO_HANDOFF',reason=str(message)[:2048],
            partial_originals_candidates_and_archive_transactions_must_be_retained=True,
            **{k:False for k in FALSE_FLAGS})


def need(ok,message):
    if not ok:raise Error(message)


@lru_cache(maxsize=6)
def _validator(kind='original',*,demo=False):
    name={'original':'stage18-pilot-capture-checkpoint-v1','validation':'stage18-pilot-checkpoint-validation-v1','custody':'stage18-pilot-checkpoint-custody-v1'}[kind]
    if demo and kind=='original':name='stage18-demo-capture-checkpoint-v1'
    with (phase.ROOT/'config/schemas'/(name+'.schema.json')).open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded checkpoint schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _original_validator(verified):
    return _validator(demo=True) if phase.sources.layouts._demo(verified) else _validator()


def _snapshot(value,maximum_bytes,maximum_nodes,deadline):
    value,pages=capture.controls._snapshot(value,maximum_bytes,maximum_nodes,deadline)
    need(not pages,'plain checkpoint metadata required');return value


def _artifact(value,role=None,schema=None):
    phase.kernel.raw._object(value,'file_name role schema_identity media_type size_bytes sha256','checkpoint artifact')
    if role is not None:exact(value['role'],role,'artifact role')
    if schema is not None:exact(value['schema_identity'],schema,'artifact schema')
    need(value['media_type'] in ('application/json','application/octet-stream'),'explicit artifact media type')
    return phase.kernel.raw._binding(dict(path=value['file_name'],size_bytes=value['size_bytes'],
        sha256=value['sha256'],row_count=value['size_bytes']),'checkpoint original',1)


def _directory(path,label):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,'canonical '+label+' required')
    need(not any(p.is_symlink() for p in (path,*path.parents)),'symlink '+label+' ancestor')
    s=path.stat(follow_symlinks=False)
    need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o022,'private owned '+label+' required')
    return path


class _Guard:
    def __init__(self,root,fd,streams,deadline):
        self.root,self.fd,self.streams,self.deadline=root,fd,streams,deadline
        self.epochs=[phase._stamp(s.file) for s in streams]
        self.directories=[];self.active=True

    def check(self):
        need(self.active,'original checkpoint guard expired')
        _directory(self.root,'original root')
        capture.lifecycle._originals_unchanged(self.root,self.fd,self.directories,self.streams,self.epochs,self.deadline)

    def blocks(self,index):
        self.check();source=self.streams[index];offset=0;digest=hashlib.sha256()
        while offset<source.binding['size_bytes']:
            before(self.deadline);data=os.pread(source.file.fileno(),min(1024**2,source.binding['size_bytes']-offset),offset)
            need(bool(data),'short original archive read');offset+=len(data);digest.update(data);yield data
        need(digest.hexdigest()==source.binding['sha256'],'original archive bytes differ')
        self.check()


@contextmanager
def validated_capture(root,*,checkpoint_artifact,maximum_checkpoint_bytes,maximum_original_bytes,
                      observation_binding=None,**arguments):
    """The caller retains all evidence/candidates; yielding grants no authority."""
    guard=None
    try:
        deadline=arguments['deadline_ns'];before(deadline)
        need(not {'final','control_artifact','_checkpoint_artifacts'}&arguments.keys(),'final/control must derive from original checkpoint')
        maximum=arguments['maximum_metadata_bytes'];nodes=arguments['maximum_metadata_nodes']
        for value,label in ((maximum_checkpoint_bytes,'checkpoint bytes'),(maximum_original_bytes,'original bytes'),(maximum,'metadata bytes'),(nodes,'metadata nodes')):
            family.uint(value,label,minimum=1,maximum=2**63-1)
        root=_directory(root,'original root');scratch=_directory(arguments['scratch_parent'],'scratch root')
        need(not scratch.is_relative_to(root),'scratch must be outside original root')
        owner=arguments['owner'];pair=arguments['pair']
        need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,'same live original source owner/pair required')
        pair._check();need(deadline<=pair.deadline_ns,'fixed original pair deadline required')
        declaration=phase.tail.inputs.verify(arguments['declaration'],deadline_ns=deadline)
        exact(family.sha(declaration),owner._declaration_sha,'checkpoint source declaration')
        ordinal=phase.tail.inputs._u(arguments['execution_ordinal'],'checkpoint ordinal',maximum=len(declaration['captures'])-1)
        need(type(arguments['reader_limits']) is capture.controls.reader.Limits and arguments['reader_limits'].deadline_ns==deadline,'one checkpoint/control/analysis deadline required')
        need(not any(scratch.is_relative_to(Path(p).parent) for p in owner._originals),'scratch aliases original source namespace')
        artifact=_snapshot(checkpoint_artifact,maximum,nodes,deadline)
        binding=_artifact(artifact,'STAGE18_CAPTURE_CHECKPOINT',CHECKPOINT)
        exact(artifact['media_type'],'application/json','checkpoint media type')
        need(0<binding['size_bytes']<=maximum_checkpoint_bytes<=min(maximum_original_bytes,maximum),'checkpoint byte quota exceeded')
        observation=_snapshot(observation_binding,maximum,nodes,deadline)
        if observation is not None:
            family.obj(observation,'family_id boot_id','caller-authenticated capture host binding')
            need(all(type(v) is str and 0<len(v)<=256 for v in observation.values()),'explicit capture family/boot binding required')
        with ExitStack() as stack:
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,fd)
            original=phase.kernel.raw._open_stream(stack,fd,binding,'original checkpoint')
            checkpoint_epoch=phase._stamp(original.file)
            limits=capture.controls.reader.Limits(maximum_checkpoint_bytes,0,0,arguments['reader_limits'].drain_row_bytes,deadline)
            with capture.controls.reader.open_control(original,expected_size=binding['size_bytes'],expected_sha256=binding['sha256'],limits=limits,scratch_parent=scratch) as parsed:
                original.finish();checkpoint=_snapshot(parsed.document,maximum,nodes,deadline)
            need(next(_original_validator(declaration).iter_errors(checkpoint),None) is None,'original checkpoint schema differs')
            need(checkpoint['native_complete'] is True and checkpoint['native_returned'] is True and checkpoint['native_exception'] is False
                 and checkpoint['callback_invocations']==1 and checkpoint['callback_succeeded'] is True and checkpoint['publication_write_attempts']==6
                 and checkpoint['unconfirmed_capture_write_may_exist'] is False,'incomplete/uncertain checkpoint retained without validation handoff')
            exact(checkpoint['execution_ordinal'],ordinal,'checkpoint ordinal')
            exact(checkpoint['declaration_sha256'],family.sha(declaration),'checkpoint declaration')
            exact(checkpoint['prospective_capture'],declaration['captures'][ordinal],'full prospective capture')
            refs=checkpoint['verified_capture_artifacts'];need(len(refs)==6,'six originals required')
            streams=[original];names={artifact['file_name']};controls=[]
            total=binding['size_bytes']
            for ref in refs:
                raw=_artifact(ref);total+=raw['size_bytes'];need(total<=maximum_original_bytes,'total original byte quota exceeded')
                need(ref['file_name'] not in names,'original path reused');names.add(ref['file_name'])
                streams.append(phase.kernel.raw._open_stream(stack,fd,raw,'checkpoint capture original'))
                if ref['role']=='STAGE18_CAPTURE_CONTROL':controls.append(ref)
            need(len(controls)==1,'one original control required')
            guard=_Guard(root,fd,streams,deadline);guard.directories=capture.lifecycle._directories(stack,fd,streams)
            need(guard.epochs[0]==checkpoint_epoch,'checkpoint changed during parsing')
            identities={e[:2] for e in guard.epochs};need(len(identities)==7,'seven physically distinct originals required')
            for e in guard.epochs:
                need(stat.S_ISREG(e[2]) and e[3]==os.geteuid() and e[4]==1 and not e[2]&0o022,'private singly-linked original required')
            owner=arguments['owner'];pair=arguments['pair']
            need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,'same live original source owner/pair required')
            pair._check();source_ids={e[:2] for e in owner._originals.values()}|{e[:2] for e in pair._identities}
            need(not identities&source_ids,'checkpoint originals alias source bank/sealed pair')
            need(type(arguments['candidates']) is list and len(arguments['candidates'])==2,'two private candidates required')
            need(all(phase._stamp(c)[:2] not in identities|source_ids for c in arguments['candidates']),'candidate aliases original checkpoint/source')
            guard.check()
            control={k:v for k,v in controls[0].items() if k!='media_type'}
            with capture._validated_capture(root,**arguments,control_artifact=control,final=checkpoint['native_result_after_private_cleanup'],_checkpoint_artifacts=refs) as e:
                expected=[]
                for publication in e.selected['phases']:
                    for role in ('producer','consumer'):expected.append(dict(publication[role],media_type='application/octet-stream'))
                expected.extend([dict(e.selected['node_order'],media_type='application/octet-stream'),dict(control,media_type='application/json')])
                exact(refs,expected,'all checkpoint receipts match original control raw/node/control bindings')
                frame=None if observation is None else family._capture_frame(e,observation,maximum,nodes,deadline)
                report=dict(schema_version=SCHEMA,execution_ordinal=ordinal,declaration_sha256=checkpoint['declaration_sha256'],
                    original_checkpoint_artifact=artifact,original_control_artifact=control,original_count=7,
                    checkpoint_final_result_used=True,checkpoint_original_bindings_checked=True,
                    capture_report=e.report,family_capture_frame=frame,**{k:False for k in FALSE_FLAGS})
                report=_snapshot(report,maximum,nodes,deadline)
                need(next(_validator('validation').iter_errors(report),None) is None,'checkpoint validation report schema differs')
                yield SimpleNamespace(report=report,evidence=e,guard=guard,checkpoint=checkpoint,refs=[artifact,*refs])
                guard.check()
            guard.check()
        before(deadline)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
    finally:
        if guard is not None:guard.active=False


def validate_capture(root,**arguments):
    with validated_capture(root,**arguments) as checked:return checked.report


def archive_capture(root,*,store_root,scope_sha256,codec,store_limits,progress=None,**arguments):
    """Explicit v4 append-only byte custody. No source, working or failed deletion."""
    try:
        need(type(codec) is codec_v4.Codec and type(store_limits) is custody.Limits,'explicit v4 codec/store limits required')
        exact(store_limits.deadline_ns,arguments['deadline_ns'],'one archive/validation deadline')
        store_limits.check();original=_directory(root,'original root');store_root=_directory(store_root,'store root')
        scratch=_directory(arguments['scratch_parent'],'scratch root')
        need(not store_root.is_relative_to(original) and not original.is_relative_to(store_root)
             and not scratch.is_relative_to(store_root) and not store_root.is_relative_to(scratch),'separate original/store/scratch namespaces required')
        need(type(arguments['owner']) is phase.sources._Owner,'live source owner required before store access')
        need(not any(store_root.is_relative_to(Path(p).parent) or Path(p).is_relative_to(store_root) for p in arguments['owner']._originals),'store aliases original source namespace')
        with validated_capture(root,**arguments) as checked:
            def event(stage):
                _directory(store_root,'store root');_directory(scratch,'scratch root')
                checked.guard.check()
                if progress is not None:progress(stage)
                _directory(store_root,'store root');_directory(scratch,'scratch root')
                checked.guard.check()
            refs={};joins={};report=checked.report;capture_id=checked.evidence.capture['run_id']
            raw=custody.archive.canonical(report)
            need(len(raw)<=arguments['maximum_metadata_bytes'],'validation record byte quota exceeded')
            prior=dict(record_id=capture_id+'/checkpoint-validation',size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            with custody.Store(store_root,scope_sha256=scope_sha256,codec=codec,limits=store_limits) as store:
                for i,ref in enumerate(checked.refs):
                    event('publish/'+ref['file_name']);fields={}
                    if ref['role']=='STAGE18_PRIMARY_RAW':
                        index=next(j for j,p in enumerate(checked.evidence.selected['phases']) if ref['file_name'] in (p['producer']['file_name'],p['consumer']['file_name']))
                        publication=checked.evidence.selected['phases'][index];role='producer' if ref['file_name']==publication['producer']['file_name'] else 'consumer'
                        fields=dict(worker=role,phase=('warmup','measurement')[index],run_id=checked.evidence.capture['warmup_run_id' if index==0 else 'run_id'])
                    ident=custody.archive.identity(artifact_id=capture_id+'/original/'+ref['file_name'],size_bytes=ref['size_bytes'],sha256=ref['sha256'],canonical_format=ref['schema_identity'],**fields)
                    refs[ref['file_name']]=store.publish_archive(checked.guard.blocks(i),ident)
                event('publish/validation')
                validation=store.publish_archive(iter([raw]),custody.archive.identity(artifact_id=prior['record_id'],size_bytes=len(raw),sha256=prior['sha256'],canonical_format=SCHEMA))
                phases=checked.evidence.report['arena_report']['publication_report']['lifecycle_report']['phase_reports']
                for i,p in enumerate(checked.evidence.selected['phases']):
                    kind=('warmup','measurement')[i];audit=phases[i]['reconciliation'];event('publish/joined/'+kind)
                    joins[kind]=store.publish_recipe(artifact_id=capture_id+'/joined/'+kind,run_id=checked.evidence.capture['warmup_run_id' if i==0 else 'run_id'],phase=kind,
                        size_bytes=audit['joined_size_bytes'],sha256=audit['joined_sha256'],producer=refs[p['producer']['file_name']],consumer=refs[p['consumer']['file_name']],prior_validation=prior)
                usage=store._usage()
            event('reopen');readbacks=[]
            with custody.Store(store_root,scope_sha256=scope_sha256,codec=codec,limits=store_limits) as store:
                for ref in [*refs.values(),validation,*joins.values()]:
                    for backend in ('native','reference','python-reference'):
                        event('readback/'+ref['identity']['artifact_id']+'/'+backend)
                        digest=hashlib.sha256();count=0
                        blocks=store.read_archive(ref,backend=backend) if ref['kind']=='objects' else store.read_recipe(ref,backend=backend)
                        for block in blocks:before(arguments['deadline_ns']);digest.update(block);count+=len(block)
                        need(count==ref['identity']['size_bytes'] and digest.hexdigest()==ref['identity']['sha256'],'complete reopened archive/join bytes differ')
                        readbacks.append(dict(artifact_id=ref['identity']['artifact_id'],backend=backend,size_bytes=count,sha256=digest.hexdigest()))
                need(store._usage()==usage,'store charge changed during readback')
            event('finalize')
            result=dict(schema_version=COLD,status='VERIFIED_BYTES_AND_RECORDED_CONSISTENCY',scope_sha256=scope_sha256,
                checkpoint_validation_sha256=prior['sha256'],validation=validation,originals=refs,joined=joins,reopened_readbacks=readbacks,
                original_archives=7,validation_archives=1,joined_recipes=2,source_bank_republished=False,
                owned_worker_completion_and_successful_exit_required=True,custody_result_durably_published=False,
                measurement_estimability_gate=report['capture_report']['measurement_estimability_gate'],
                store_allocated_charge_bytes=usage[0],store_entry_count=usage[1],**{k:False for k in FALSE_FLAGS})
            result=_snapshot(result,arguments['maximum_metadata_bytes'],arguments['maximum_metadata_nodes'],arguments['deadline_ns'])
            need(next(_validator('custody').iter_errors(result),None) is None,'checkpoint custody report schema differs')
        before(arguments['deadline_ns']);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
