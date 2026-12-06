"""Complete retained-capture cold proof, never scientific validation/admission.

All eight original identities and both joined identities are caller-pinned.
The unmodified store owns every transaction; failed directories are retained.
"""
import hashlib
import os
from pathlib import Path
import time

import stage18_cold_archive_v4 as codec_v4
import stage18_cold_store_v1 as custody
import stage18_source_recipe_v1 as source

archive=custody.archive
ROLES=('warmup_consumer','warmup_producer','measurement_consumer','measurement_producer',
       'control','node_order','warmup_schedule','measurement_schedule')
SOURCES=('node_order','warmup_schedule','measurement_schedule')
SCHEMA='cpu-prefetch-stage18-retained-capture-cold-lifecycle/1'
MAX_MANIFEST=4*1024**2


def need(value,message):archive.need(value,'capture cold lifecycle: '+message)
def frozen(value):return archive.parse(archive.canonical(value))
def sha(data):return hashlib.sha256(data).hexdigest()


def _contract(artifacts,sources,joined,prior):
    artifacts=frozen(artifacts);sources=frozen(sources);joined=frozen(joined);prior=frozen(prior)
    need(type(artifacts) is dict and set(artifacts)==set(ROLES),'all eight original roles required')
    need(type(sources) is dict and set(sources)==set(SOURCES),'all three original source identities required')
    need(type(joined) is dict and set(joined)=={'warmup','measurement'},'both original joined identities required')
    need(type(prior) is dict and set(prior)=={'record_id','size_bytes','sha256'}
         and type(prior['record_id']) is str and 0<len(prior['record_id'].encode())<=4096,'named original validation binding required')
    archive.uint(prior['size_bytes'],'validation bytes');archive.sha(prior['sha256'])
    need(prior['size_bytes']>0,'nonempty original validation binding required')
    for value in artifacts.values():archive.check_identity(value)
    ids=[a['artifact_id'] for a in artifacts.values()]
    for phase in ('warmup','measurement'):
        p,c=(artifacts[phase+'_'+w] for w in ('producer','consumer'))
        need(p['worker']=='producer' and c['worker']=='consumer'
             and p['encoding']==c['encoding']=='primary' and p['phase']==c['phase']==phase
             and p['run_id']==c['run_id'],'primary worker/run/phase differs')
        target=joined[phase]
        need(type(target) is dict and set(target)=={'artifact_id','run_id','phase','size_bytes','sha256'}
             and type(target['artifact_id']) is str and 0<len(target['artifact_id'].encode())<=4096
             and target['run_id']==p['run_id'] and target['phase']==phase,'original joined identity differs')
        archive.sha(target['sha256']);archive.uint(target['size_bytes'],'joined bytes')
        need(target['size_bytes']==c['row_count']*archive.prior.row_layout(p['run_id'])[3]
             and c['row_count']<=p['row_count'],'original joined geometry differs')
        ids.append(target['artifact_id'])
    need(artifacts['warmup_producer']['run_id']!=artifacts['measurement_producer']['run_id'],'distinct phase run IDs required')
    for role in ('control',*SOURCES):
        need(artifacts[role]['worker'] is None and artifacts[role]['encoding']=='bytes','opaque original payload required')
    for role in SOURCES:
        value=source.identity(sources[role]);payload=artifacts[role]
        need(all(value[k]==payload[k] for k in ('size_bytes','sha256','canonical_format'))
             and payload['artifact_id']==value['artifact_id']+'/payload','original source/payload binding differs')
        fmt='NODEORDER-U64LE-v1' if role=='node_order' else 'SCHEDULE-DEADLINES-U64LE-v1'
        phase=None if role=='node_order' else role.removesuffix('_schedule')
        need(value['canonical_format']==fmt and value['phase']==phase
             and value['run_id']==(None if phase is None else artifacts[phase+'_producer']['run_id']),
             'original source role/run/phase differs')
        ids.append(value['artifact_id'])
    need(len({v['context_id'] for v in sources.values()})==1
         and len({v['parent_plan_sha256'] for v in sources.values()})==1,'original source context/parent differs')
    need(len(set(ids))==len(ids),'distinct artifact identities required')
    return artifacts,sources,joined,prior


def _read(store,ref,backend):
    digest=hashlib.sha256();size=0
    blocks=store.read_archive(ref,backend=backend) if ref['kind']=='objects' else store.read_recipe(ref,backend=backend)
    for block in blocks:digest.update(block);size+=len(block)
    need(size==ref['identity']['size_bytes'] and digest.hexdigest()==ref['identity']['sha256'],'complete canonical target differs')
    return dict(artifact_id=ref['identity']['artifact_id'],backend=backend,size_bytes=size,sha256=digest.hexdigest())


def qualify(root,*,capture_id,codec,limits,artifacts,source_identities,joined,prior_validation,block_factories,progress=None):
    """New private proof root only; eight sources consumed once, no releases.

    This qualifies archive bytes, not controls, schedules, science or D402 gates.
    The caller authenticates original source envelopes and declares finite global
    process/storage limits separately. Success never authorizes reuse as a run.
    """
    started=time.monotonic_ns()
    need(type(codec) is codec_v4.Codec and type(limits) is custody.Limits,'explicit v4 codec/limits required')
    limits.check()
    need(type(capture_id) is str and 0<len(capture_id)<=256 and len(capture_id.encode())<=4096,'bounded capture identity required')
    a,s,j,v=_contract(artifacts,source_identities,joined,prior_validation)
    need(type(block_factories) is dict and set(block_factories)==set(ROLES)
         and all(callable(f) for f in block_factories.values()),'eight original source factories required')
    factories=block_factories.copy()
    root=Path(root)
    need(root.is_absolute() and '..' not in root.parts
         and root.parent.resolve(strict=True)==root.parent,'new canonical proof root required')
    need(not any(p.is_symlink() for p in (root,*root.parents)),'symlink proof ancestor')
    root.mkdir(mode=0o700)
    directory=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        identity=(os.fstat(directory).st_dev,os.fstat(directory).st_ino)
        def guard():
            limits.check();st=root.stat(follow_symlinks=False)
            need(root.resolve(strict=True)==root and not any(p.is_symlink() for p in (root,*root.parents))
                 and (st.st_dev,st.st_ino)==identity and st.st_uid==os.geteuid() and not st.st_mode&0o077,
                 'proof directory replaced/permissions changed')
        timings=[];stage='setup';stage_start=started
        def event(message):
            nonlocal stage,stage_start
            guard();now=time.monotonic_ns()
            timings.append(dict(stage=stage,elapsed_ns=now-stage_start))
            stage,stage_start=message,now
            if progress is not None:progress(message)
        # Persist the outer directory before creating its durable child store.
        parent=os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:os.fsync(parent)
        finally:os.close(parent)
        scope=custody.Store.initialize(root/'store',store_id=capture_id,codec=codec,limits=limits)
        refs={};payloads={};joined_refs={};python_checks=[];reopened=[]
        with custody.Store(root/'store',scope_sha256=scope,codec=codec,limits=limits) as store:
            for role in ROLES:
                event('publish/'+role)
                ref=store.publish_archive(factories[role](),a[role])
                if role in SOURCES:
                    payloads[role]=ref
                    ref=store.publish_source_recipe(identity=s[role],payload=ref,prior_validation=v)
                refs[role]=ref
            for phase in ('warmup','measurement'):
                event('publish/joined/'+phase)
                joined_refs[phase]=store.publish_recipe(**j[phase],producer=refs[phase+'_producer'],consumer=refs[phase+'_consumer'],prior_validation=v)
            for phase in ('warmup','measurement'):
                event('python/joined/'+phase)
                python_checks.append(_read(store,joined_refs[phase],'python-reference'))
            # The joined oracle covers all four primary inputs. Explicitly cover
            # the other four originals, including source identity recipes.
            for role in ('control',*SOURCES):
                event('python/'+role);python_checks.append(_read(store,refs[role],'python-reference'))
            usage=store._usage()
        event('reopen')
        with custody.Store(root/'store',scope_sha256=scope,codec=codec,limits=limits) as store:
            for ref in (*refs.values(),*joined_refs.values()):
                for backend in ('native','reference'):
                    event('reopen/'+ref['identity']['artifact_id']+'/'+backend)
                    reopened.append(_read(store,ref,backend))
            need(store._usage()==usage,'reopening changed store charge/inventory')
        event('finalize/verified_bytes')
        result=dict(schema_version=SCHEMA,status='VERIFIED_BYTES',owned_worker_completion_and_successful_exit_required=True,capture_id=capture_id,scope_sha256=scope,
            stage_timings=timings,elapsed_before_manifest_publication_ns=time.monotonic_ns()-started,
            profile=codec.profile(),originals=refs,source_payloads=payloads,joined=joined_refs,
            prior_validation=v,python_qualification=python_checks,reopened_readbacks=reopened,
            source_factories_consumed=8,original_artifact_identities_verified=8,original_joined_identities_verified=2,
            canonical_original_bytes=sum(x['size_bytes'] for x in a.values()),
            canonical_joined_bytes=sum(x['size_bytes'] for x in j.values()),
            store_allocated_charge_bytes=usage[0],store_entry_count=usage[1],
            manifest_is_software_evidence_only=True,scientific_validation_performed=False,d402_diagnostics_performed=False,
            global_resource_admission_performed=False,source_generation_performed=False,new_research_measurements=0,
            release_authority=False,execution_authority=False,phase18_authority=False)
        raw=archive.canonical(result);need(len(raw)<=MAX_MANIFEST,'bounded byte-evidence manifest')
        custody._new(directory,'capture-bytes.json',raw)
        os.chmod('capture-bytes.json',0o400,dir_fd=directory,follow_symlinks=False)
        fd=os.open('capture-bytes.json',os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=directory)
        try:
            os.fsync(fd);st=os.fstat(fd)
            need(st.st_nlink==1 and st.st_size==len(raw) and os.read(fd,len(raw)+1)==raw,'byte-evidence manifest bytes differ')
        finally:os.close(fd)
        os.fsync(directory);guard()
        # A durable byte record is not a successful worker completion record.
        # Even a complete-looking file left by fsync/exit failure is insufficient.
        return result
    finally:os.close(directory)
