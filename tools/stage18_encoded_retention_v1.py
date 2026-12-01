"""D444 synchronous original-derived analysis and verified encoded retention.

No dispatch, unlink, ACK, admission, full-control validation or final custody.
The caller retains source/pair/replay/population ownership through the call.
An owned Store's fixed deadline must fit this capture's original deadline;
this slice does not provide a persistent session-store deadline lifecycle.
"""
from dataclasses import dataclass
import fcntl
import os
import re
import stat
import threading
import time
import weakref

import stage18_session_archive_v1 as live
import stage18_pilot_store_v1 as pilot

archive=pilot.archive
ANALYSIS='cpu-prefetch-stage18-encoded-analysis/1'
SNAPSHOT='cpu-prefetch-stage18-encoded-retention/1'
FALSE_FLAGS=tuple(dict.fromkeys((*live.FALSE_FLAGS,*pilot.FLAGS,
    'raw_release_authority','admission_authority','ack_authority')))
ARGUMENTS=tuple('declaration population owner pair execution_ordinal replay checkpoint_artifact phase_bounds capacity_policy reader_limits scratch_parent maximum_checkpoint_bytes maximum_original_bytes maximum_metadata_bytes maximum_metadata_nodes maximum_record_count maximum_schedule_payload_bytes candidates deadline_ns'.split())
_TOKEN=object()
_ACTIVE=weakref.WeakKeyDictionary()
_NAME=re.compile(r's18-e(0|[1-9][0-9]{0,3})-encoded-analysis\.json\Z')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 encoded retention: '+str(message))
        self.audit=dict(status='FAILED_NO_ENCODED_CAPTURE',reason=str(message)[:2048],
            partial_evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(ok,message):
    if not ok:raise Error(message)


@dataclass(frozen=True)
class _Bounds:
    maximum: int
    nodes: int
    quota: int
    reserve: int
    deadline: int

    def copy(self,value):
        return live.checkpoint._snapshot(value,self.maximum,self.nodes,self.deadline)


def _separate(a,b):
    return not a.is_relative_to(b) and not b.is_relative_to(a)


def _directory(path):
    return live.checkpoint._directory(path,'encoded-retention namespace')


def _directory_guard(root,fd,identity):
    current=_directory(root).stat(follow_symlinks=False);held=os.fstat(fd)
    need(stat.S_IMODE(current.st_mode)==0o700 and
         (current.st_dev,current.st_ino)==identity==(held.st_dev,held.st_ino),
         'feedback directory identity/permissions changed')


@dataclass
class _Flight:
    start: int
    deadline: int
    last: int | None = None
    failed: bool = False
    sources: object = None

    def clock(self):
        value=time.monotonic_ns()
        if self.failed or (self.last is not None and value<self.last) or not self.start<=value<self.deadline:
            self.failed=True
            raise Error('original capture window/clock failed')
        self.last=value


def _operation_guard(store,flight):
    flight.clock()
    if flight.sources is not None:flight.sources.check()
    store._guard();flight.clock()
    if flight.sources is not None:flight.sources.check()


class _Sources:
    def __init__(self,owner,pair,scope,arguments,bounds):
        self.owner,self.pair,self.bounds=owner,pair,bounds
        self.raw=owner.report()
        need(type(self.raw) is bytes and 0<len(self.raw)<=bounds.maximum
             and pilot.digest(self.raw)==scope['source_bank_report_sha256'],
             'authenticated canonical source-bank report required')
        report=bounds.copy(archive.prior.parse_json(self.raw))
        verified=live.phase.tail.inputs.verify(arguments['declaration'],deadline_ns=bounds.deadline)
        need(live.checkpoint.family.sha(verified)==scope['declaration_sha256']==report['declaration_sha256'],
             'authenticated source declaration differs')
        arguments['declaration']=verified
        ordinal=live.checkpoint.family.uint(arguments['execution_ordinal'],'capture ordinal',maximum=len(verified['captures'])-1)
        windows=verified['captures'][ordinal]['native_phase_windows']
        rows=report['sources']
        source_count=72 if live.phase.sources.layouts._demo(verified) else 288
        need(report['source_count']==len(rows)==source_count and {r['source_ordinal'] for r in rows}==set(range(source_count)),
             'complete authenticated source bank required')
        indexed={r['source_ordinal']:r for r in rows}
        selected=[indexed[w['source_ordinal']] for w in windows]
        need(len(selected)==2 and selected[1]['source_ordinal']==selected[0]['source_ordinal']+1,
             'exact original capture source pair required')
        self.rows=bounds.copy(selected);self.row_bytes=archive.canonical(self.rows)
        self.bindings=[];self.phases=None
        for row,window,phase in zip(self.rows,windows,('warmup','measurement'),strict=True):
            need(row['phase']==phase and row['origin_ticks']==window['source_origin_ticks']
                 and row['origin_ticks']+row['horizon_ticks']==window['source_horizon_ticks']
                 and row['offered_count']<=window['count_ceiling'],
                 'authenticated source window differs from verified capture')
            binary=row['binary']
            need(binary['size_bytes']==row['offered_count']*8,'authenticated BE source extent differs')
            self.bindings.append(dict(source_ordinal=row['source_ordinal'],phase=phase,artifact_id=binary['artifact_id'],
                canonical_sha256=binary['sha256'],offered_count=row['offered_count'],origin_ticks=row['origin_ticks'],
                horizon_ticks=row['origin_ticks']+row['horizon_ticks']))
        self.check()

    def check(self):
        need(self.pair._owner is self.owner,'source pair owner changed')
        self.pair._check()
        need(self.owner.report()==self.raw,'authenticated source-bank report changed')
        need(type(self.pair._rows) is tuple and len(self.pair._rows)==2 and
             archive.canonical(self.bounds.copy(list(self.pair._rows)))==self.row_bytes,
             'authenticated full source pair rows changed')
        if self.phases is not None:
            need(len(self.phases)==2 and all(self.bounds.copy(phase['source_binding'])==binding
                 for phase,binding in zip(self.phases,self.bindings,strict=True)),
                 'original phase source binding differs from authenticated pair')

    def dependencies(self):
        self.check()
        return [dict(path=row['binary']['path'],artifact_id=row['binary']['artifact_id'],
            size_bytes=row['binary']['size_bytes'],sha256=row['binary']['sha256'],
            canonical_format='SCHEDULE-ABS-U64BE-v1') for row in self.rows]


def _read_record(root,fd,identity,ref,bounds,epoch=None):
    live.checkpoint.before(bounds.deadline);_directory_guard(root,fd,identity)
    handle=os.open(ref['file_name'],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=fd)
    try:
        info=os.fstat(handle);pilot._regular(info);before=pilot.stamp(info)
        need(stat.S_IMODE(info.st_mode)==0o400 and info.st_size==ref['size_bytes']
             and 0<info.st_size<=bounds.maximum,'immutable analysis record extent differs')
        if epoch is not None:need(before==epoch,'analysis record epoch changed')
        raw=bytearray()
        while len(raw)<info.st_size:
            live.checkpoint.before(bounds.deadline)
            data=os.read(handle,min(archive.MAX_BLOCK,info.st_size-len(raw)))
            need(data,'short analysis record');raw.extend(data)
        need(archive.prior.canonical(archive.prior.parse_json(bytes(raw)))==bytes(raw)
             and pilot.digest(raw)==ref['sha256'],'analysis record bytes differ')
        value=bounds.copy(archive.prior.parse_json(bytes(raw)))
        need(pilot.stamp(os.fstat(handle))==before==pilot.stamp(os.stat(ref['file_name'],dir_fd=fd,follow_symlinks=False)),
             'analysis record changed during read')
        _directory_guard(root,fd,identity);live.checkpoint.before(bounds.deadline)
        return value,before
    finally:os.close(handle)


def _publish_analysis(root,fd,identity,name,document,bounds,store,flight):
    _operation_guard(store,flight)
    _directory_guard(root,fd,identity);raw=archive.canonical(bounds.copy(document))
    used=max(os.fstat(fd).st_size,os.fstat(fd).st_blocks*512);seen=set();count=0
    with os.scandir(fd) as entries:
        for entry in entries:
            live.checkpoint.before(bounds.deadline);count+=1
            match=_NAME.fullmatch(entry.name)
            need(count<=store.CAPTURE_COUNT and match is not None and int(match[1])<store.CAPTURE_COUNT,
                 'unexpected feedback namespace entry')
            info=entry.stat(follow_symlinks=False);pilot._regular(info)
            need(stat.S_IMODE(info.st_mode)==0o400 and (info.st_dev,info.st_ino) not in seen,
                 'feedback record writable/aliased')
            seen.add((info.st_dev,info.st_ino));used+=max(info.st_size,info.st_blocks*512)
    fs=os.fstatvfs(fd);unit=max(4096,fs.f_frsize)
    charge=((len(raw)+unit-1)//unit+1)*unit
    need(used+charge<=bounds.quota,'feedback metadata quota exceeded')
    need(fs.f_bavail*fs.f_frsize>=charge+bounds.reserve and fs.f_favail>=1,
         'feedback free space/inodes/reserve exceeded')
    live.checkpoint.before(bounds.deadline)
    _operation_guard(store,flight)
    pilot.Store._create(fd,name,raw)
    _operation_guard(store,flight)
    ref=dict(file_name=name,size_bytes=len(raw),sha256=pilot.digest(raw))
    read,epoch=_read_record(root,fd,identity,ref,bounds)
    need(read==document,'durable analysis record differs')
    return ref,epoch


def _outcome(result):
    value=result.outcome
    return dict(native_complete=value.native_complete,measurement_offered=value.measurement_offered,
        measurement_accepted=value.measurement_accepted,measurement_full=value.measurement_full)


def _archive_inputs(root,result):
    binding=result.binding;run=binding['run_id'];rows=list(result.originals)
    ordinal=binding['execution_ordinal'];base='s18-e'+str(ordinal)
    expected=[(base+'-checkpoint.json','STAGE18_CAPTURE_CHECKPOINT',None,None)]
    expected.extend((base+'-'+phase+'-'+worker+'.bin','STAGE18_PRIMARY_RAW',phase,worker)
        for phase in ('warmup','measurement') for worker in ('producer','consumer'))
    expected.extend([(base+'-node-order.bin','STAGE18_NODE_ORDER',None,None),
                     (base+'-control.json','STAGE18_CAPTURE_CONTROL',None,None)])
    need(len(rows)==7,'seven verified originals required')
    originals=[];refs=[]
    for row,(name,role,phase,worker) in zip(rows,expected,strict=True):
        need(row['file_name']==name and row['role']==role,'fixed original order/name/role differs')
        fields={} if worker is None else dict(worker=worker,phase=phase,
            run_id=binding['warmup_run_id' if phase=='warmup' else 'run_id'])
        identity=archive.identity(artifact_id=run+'/original/'+name,size_bytes=row['size_bytes'],
            sha256=row['sha256'],canonical_format=row['schema_identity'],**fields)
        path=root/name;info=path.stat(follow_symlinks=False)
        need((info.st_dev,info.st_ino)==(row['device'],row['inode']),'guarded original inode differs')
        originals.append(dict(path=str(path),identity=identity));refs.append(dict(row,path=str(path)))
    phases=result.arena_report['publication_report']['lifecycle_report']['phase_reports']
    need(type(phases) is list and len(phases)==2,'two original-derived phase reconciliations required')
    joined=[]
    for i,phase in enumerate(('warmup','measurement')):
        audit=phases[i]['reconciliation'];run_id=binding['warmup_run_id' if i==0 else 'run_id']
        producer,consumer=(originals[1+i*2+j]['identity'] for j in range(2))
        need(phases[i]['run_id']==audit['run_id']==run_id and
             producer['row_count']==audit['offered_count'] and consumer['row_count']==audit['accepted_count'],
             'original primary identity/count differs from reconciliation')
        joined.append(dict(artifact_id=run+'/joined/'+phase,run_id=run_id,phase=phase,
            size_bytes=audit['joined_size_bytes'],sha256=audit['joined_sha256'],
            producer_artifact_id=producer['artifact_id'],consumer_artifact_id=consumer['artifact_id']))
    return originals,joined,refs


class EncodedCapture:
    """Live owner-bound capability, created only after successful D436 exit.

    It retains the D443 handle and metadata snapshots, never original-file guards.
    The Store must remain open and within its unchanged fixed deadline.
    """
    def __init__(self,token,store,retained,root,identity,ref,epoch,document,bounds,last,joined_candidates=()):
        need(token is _TOKEN,'only successful guarded retention constructs a handle')
        self._pid=os.getpid();self._thread=threading.get_ident();self._failed=False
        self._store=store;self._retained=retained;self._root=root;self._identity=identity
        self._ref=bounds.copy(ref);self._epoch=epoch;self._document=bounds.copy(document);self._bounds=bounds
        self._joined_candidates=tuple((f,tuple(e)) for f,e in joined_candidates)
        self._clock=_Flight(document['binding']['window_start_monotonic_ns'],bounds.deadline,last)
        self._retained_seal=pilot.digest(archive.canonical(bounds.copy(retained.snapshot())))
        self._seal=pilot.digest(archive.canonical(self._state()))

    def _state(self):
        return dict(root=str(self._root),root_identity=list(self._identity),analysis_ref=self._ref,
            analysis_epoch=list(self._epoch),analysis=self._document,bounds=vars(self._bounds),
            clock_start=self._clock.start,clock_deadline=self._clock.deadline,
            retained_sha256=self._retained_seal,
            joined_candidate_epochs=[list(e) for _,e in self._joined_candidates])

    def _joined_lease(self):
        """Actual objects/epochs bridged across all final guard exits, never JSON."""
        self.snapshot()
        need(len(self._joined_candidates)==2,'complete guarded candidate lease unavailable')
        for file,epoch in self._joined_candidates:
            need(live.phase._stamp(file)==epoch,'guarded joined candidate changed after retention')
        return self._joined_candidates

    def snapshot(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'handle belongs to another PID/thread')
        try:
            need(not self._failed,'encoded capture is stopped')
            self._clock.clock()
            need(pilot.digest(archive.canonical(self._bounds.copy(self._state())))==self._seal,
                 'owned encoded metadata changed')
            need(type(self._retained) is pilot.VerifiedTransaction and self._retained._store is self._store,
                 'actual owned D443 verification handle required')
            retained=self._bounds.copy(self._retained.snapshot())
            need(pilot.digest(archive.canonical(retained))==self._retained_seal,'D443 transaction changed')
            fd=os.open(self._root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            try:document,_=_read_record(self._root,fd,self._identity,self._ref,self._bounds,self._epoch)
            finally:os.close(fd)
            need(document==self._document,'owned live analysis changed')
            self._clock.clock()
            manifest=retained['manifest']
            return self._bounds.copy(dict(schema_version=SNAPSHOT,status='VERIFIED_ENCODED_BYTES_AND_LIVE_ANALYSIS',
                binding=document['binding'],checkpoint_binding=document['checkpoint_binding'],
                original_root=document['original_root'],original_root_identity=document['original_root_identity'],
                deadline_monotonic_ns=self._bounds.deadline,
                outcome=document['outcome'],primary_gate=document['primary_gate'],originals=document['originals'],
                analysis_ref=self._ref,analysis_epoch=list(self._epoch),feedback_root=str(self._root),
                feedback_root_identity=list(self._identity),store_scope_sha256=manifest['scope_sha256'],
                transaction_id=manifest['transaction_id'],manifest_ref=retained['manifest_ref'],
                verification_ref=retained['verification_ref'],original_guards_retired=True,
                validated_capture_context_exit_succeeded=True,claims={k:False for k in FALSE_FLAGS}))
        except BaseException:self._failed=True;raise


def retain_capture(original_root,*,store,feedback_root,scope,analysis_arguments,
                   maximum_metadata_bytes,maximum_metadata_nodes,metadata_quota_bytes,reserve_bytes):
    """Retain eight objects while D436 originals are guarded; never retry.

    The separate existing owner-only feedback directory is append-only. Every
    failure retains its prefix and poisons this Store owner; no ACK is emitted.
    """
    from stage18_pilot_store_v2 import is_release_store
    need(type(store) is pilot.Store or is_release_store(store),'actual owned pilot Store required');store._identity()
    if store in _ACTIVE:
        _ACTIVE[store].failed=True;store.failed=True
        raise Error('reentrant encoded retention poisons the outer operation')
    flight=_Flight(0,0);_ACTIVE[store]=flight
    fd=None;primary=None
    try:
        store._guard();need(not store._busy and store._pending is None,'store is busy/unverified')
        need(type(analysis_arguments) is dict and set(analysis_arguments) in
             (set(ARGUMENTS),set(ARGUMENTS)|{'raw_backend'}),
             'exact fixed D436 analysis arguments with optional owned cold backend required')
        if 'raw_backend' in analysis_arguments:
            from stage18_reconcile_native_v1 import NativeReconciler
            need(type(analysis_arguments['raw_backend']) is NativeReconciler,
                 'actual explicit cold native raw backend required')
        arguments=dict(analysis_arguments);deadline=arguments['deadline_ns']
        for key,value in dict(maximum_metadata_bytes=maximum_metadata_bytes,maximum_metadata_nodes=maximum_metadata_nodes,
                metadata_quota_bytes=metadata_quota_bytes,reserve_bytes=reserve_bytes,deadline_ns=deadline).items():
            archive.uint(value,key)
        need(min(maximum_metadata_bytes,maximum_metadata_nodes,metadata_quota_bytes,deadline)>0,
             'finite positive retention bounds required')
        bounds=_Bounds(maximum_metadata_bytes,maximum_metadata_nodes,metadata_quota_bytes,reserve_bytes,deadline)
        live.checkpoint.before(deadline)
        need(store.limits.deadline_ns<=deadline,'Store deadline exceeds exact capture deadline')
        scope=store.binding_scope(bounds.copy(scope),store.limits)
        need(scope==store.scope['binding_scope'],'Store/retention scope differs')
        need(scope['window_start_monotonic_ns']<=time.monotonic_ns()<deadline<=scope['window_end_monotonic_ns'],
             'capture deadline outside original window')
        flight.start=scope['window_start_monotonic_ns'];flight.deadline=deadline
        _operation_guard(store,flight)
        root=_directory(original_root);feedback=_directory(feedback_root);scratch=_directory(arguments['scratch_parent'])
        original_info=root.stat(follow_symlinks=False);original_identity=[original_info.st_dev,original_info.st_ino]
        roots=[root,feedback,scratch,store.root]
        need(all(_separate(a,b) for i,a in enumerate(roots) for b in roots[i+1:]),
             'separate original/feedback/scratch/archive namespaces required')
        owner=arguments['owner'];pair=arguments['pair']
        need(type(owner) is live.phase.sources._Owner and type(pair) is live.phase.sources._Pair and pair._owner is owner,
             'actual same original source owner/pair required')
        pair._check()
        need(all(_separate(path.parent,p) for path in owner._originals for p in roots),
             'retention namespace aliases source namespace')
        need(scope['declaration_sha256']==owner._declaration_sha and scope['source_bank_report_sha256']==owner._report_sha,
             'source owner/scope differs')
        flight.sources=_Sources(owner,pair,scope,arguments,bounds)
        _operation_guard(store,flight)
        fd=os.open(feedback,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        info=os.fstat(fd);identity=(info.st_dev,info.st_ino);_directory_guard(feedback,fd,identity)
        with live.validated_capture(root,**arguments) as result:
            _operation_guard(store,flight)
            need(type(result) is live.LiveAnalysisResult,'actual guarded D436 result required')
            binding=bounds.copy(dict(scope,**{k:v for k,v in result.binding.items() if k not in scope}))
            need(result.binding['declaration_sha256']==scope['declaration_sha256'] and
                 result.binding['source_bank_report_sha256']==scope['source_bank_report_sha256'],
                 'original-derived analysis/scope differs')
            originals,joined,refs=_archive_inputs(root,result)
            flight.sources.phases=result.arena_report['publication_report']['lifecycle_report']['phase_reports']
            _operation_guard(store,flight)
            document=bounds.copy(dict(schema_version=ANALYSIS,binding=binding,deadline_monotonic_ns=deadline,
                checkpoint_binding={k:binding[k] for k in pilot.BINDING},original_root=str(root),original_root_identity=original_identity,
                outcome=_outcome(result),primary_gate=result.primary_gate,originals=refs,arena_report=result.arena_report,
                observation_scope='D436_GUARDED_SELECTED_CONTROL_PROJECTION_BEFORE_CONTEXT_EXIT',
                claims={k:False for k in FALSE_FLAGS}))
            name='s18-e'+str(binding['execution_ordinal'])+'-encoded-analysis.json'
            ref,epoch=_publish_analysis(feedback,fd,identity,name,document,bounds,store,flight)
            _operation_guard(store,flight)
            originals.append(dict(path=str(feedback/name),identity=archive.identity(
                artifact_id=binding['run_id']+'/encoded-analysis',size_bytes=ref['size_bytes'],sha256=ref['sha256'],canonical_format=ANALYSIS)))
            dependencies=flight.sources.dependencies()
            transaction=store.publish(binding={k:binding[k] for k in pilot.BINDING},originals=originals,
                joined=joined,source_dependencies=dependencies)
            _operation_guard(store,flight)
            retained=store.verify(transaction)
            _operation_guard(store,flight)
            need(type(retained) is pilot.VerifiedTransaction and retained._store is store,'actual D443 retained handle required')
            retained_snapshot=retained.snapshot()
            _operation_guard(store,flight)
            need(retained_snapshot['manifest']['binding']=={k:binding[k] for k in pilot.BINDING},'verified transaction binding differs')
            _read_record(feedback,fd,identity,ref,bounds,epoch)
            # Pin the actual file objects/epochs before final full readbacks and
            # require exactly those epochs afterward. No new byte-read pass.
            joined_candidates=tuple((f,live.phase._stamp(f)) for f in arguments['candidates'])
        need(all(live.phase._stamp(f)==e for f,e in joined_candidates),
             'joined candidate changed across final guard retirement')
        # No capability exists until D436's final byte/metadata/source checks and
        # ExitStack retirement have completed successfully.
        live.checkpoint.before(deadline);_read_record(feedback,fd,identity,ref,bounds,epoch)
        _operation_guard(store,flight)
        original_info=root.stat(follow_symlinks=False)
        need([original_info.st_dev,original_info.st_ino]==original_identity,'original root identity changed during retention')
        closing=fd;fd=None;os.close(closing)
        handle=EncodedCapture(_TOKEN,store,retained,feedback,identity,ref,epoch,document,bounds,flight.last,joined_candidates)
        _operation_guard(store,flight)
        handle.snapshot();_operation_guard(store,flight);return handle
    except BaseException as error:
        store.failed=True
        if isinstance(error,(KeyboardInterrupt,SystemExit,Error)):
            primary=error;raise
        if isinstance(error,live.Error) and isinstance(error.__cause__,Error):
            primary=error.__cause__;raise primary from None
        primary=Error(str(error));raise primary from error
    finally:
        del _ACTIVE[store]
        if fd is not None:
            try:os.close(fd)
            except OSError as cleanup:
                store.failed=True
                diagnostic=('feedback descriptor close failed: '+str(cleanup))[:2048]
                if primary is None:raise Error(diagnostic) from cleanup
                primary.add_note(diagnostic)
                if isinstance(primary,Error):primary.audit['cleanup_errors']=[diagnostic]
