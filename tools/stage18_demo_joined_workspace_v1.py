"""Owned demo joined scratch, retired only after live verified byte custody.

This component supplies no execution/release admission and no ACK. Failure keeps
its directory/prefix; reopening cannot adopt, retry or delete an earlier attempt.
"""
from dataclasses import dataclass
from functools import lru_cache
import json
import os
from pathlib import Path
import stat
import threading
import time

from jsonschema import Draft202012Validator
import stage18_demo_store_v1 as demo
import stage18_encoded_retention_v1 as encoded
import stage18_pilot_release_v1 as release

base=release.base
PHASES=('warmup','measurement')
FLAGS=dict(execution_authority=False,phase18_authority=False,checkpoint_ack_authority=False,
           raw_release_authority=False,automatic_retry_allowed=False)


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 demo joined workspace: '+str(message))
        self.audit=dict(status='FAILED_NO_SCRATCH_COMPLETION',reason=str(message)[:2048],
                        uncertain_prefix_must_be_retained=True,**FLAGS)


def need(ok,message):
    if not ok:raise Error(message)


@lru_cache(maxsize=1)
def _validator():
    path=encoded.live.phase.ROOT/'config/schemas/stage18-demo-joined-retirement-v1.schema.json'
    raw=path.read_bytes();need(len(raw)<=1024**2,'bounded scratch schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _validate(value):need(next(_validator().iter_errors(value),None) is None,'strict scratch record schema differs')


@dataclass(frozen=True)
class Limits:
    maximum_candidate_bytes: int
    maximum_metadata_bytes: int
    maximum_metadata_nodes: int
    metadata_quota_bytes: int
    reserve_bytes: int
    maximum_fd_entries: int
    maximum_maps_bytes: int
    deadline_ns: int

    def check(self):
        for k,v in vars(self).items():base.archive.uint(v,k)
        need(0<self.maximum_candidate_bytes<=256*1024**3
             and 0<self.maximum_metadata_bytes<=8*1024**2
             and self.maximum_metadata_nodes>0
             and self.maximum_metadata_bytes<=self.metadata_quota_bytes<=32*1024**2,
             'finite accepted scratch and metadata bounds required')
        release.aliases.Limits(self.maximum_fd_entries,self.maximum_maps_bytes,self.deadline_ns).check()


class Workspace:
    """One private empty namespace, two owned unbuffered files, one attempt."""
    def __init__(self,root,*,limits):
        need(type(limits) is Limits,'actual workspace limits required');limits.check()
        self.root=encoded._directory(root);info=self.root.stat(follow_symlinks=False)
        need(stat.S_IMODE(info.st_mode)==0o700 and not list(self.root.iterdir()),
             'fresh empty owner-only scratch directory required')
        self._identity=(info.st_dev,info.st_ino);self.limits=limits
        self._pid=os.getpid();self._thread=threading.get_ident();self._last=0
        self._fd=None;self._files=[];self._live={};self._records={};self._record_epochs={}
        self._failed=False;self._closed=False;self._attempted=False;self._retired=False
        self._capture=None;self._store=None;self._busy=False
        self._seal=base.digest(base.archive.canonical(dict(root=str(self.root),identity=list(self._identity),limits=vars(limits))))
        try:
            self._fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            self._guard()
            for phase in PHASES:
                name=phase+'.joined'
                fd=os.open(name,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=self._fd)
                file=os.fdopen(fd,'w+b',buffering=0);self._files.append(file)
                self._live[name]=base.stamp(os.fstat(file.fileno()))
            os.fsync(self._fd);self._guard()
        except BaseException as error:
            self._failed=True
            try:self.close()
            except OSError as cleanup:error.add_note('workspace close also failed: '+str(cleanup))
            raise

    def __enter__(self):self._guard();return self
    def __exit__(self,kind,error,traceback):
        try:self.close()
        except OSError as cleanup:
            if error is None:raise
            error.add_note('workspace close also failed: '+str(cleanup))
        return False

    def close(self):
        # Closing descriptors never unlinks failed/unfinished data.
        if self._closed:return
        self._closed=True;first=None
        for f in self._files:
            try:f.close()
            except OSError as e:
                if first is None:first=e
        if self._fd is not None:
            fd=self._fd;self._fd=None
            try:os.close(fd)
            except OSError as e:
                if first is None:first=e
        if first is not None:self._failed=True;raise first

    def _guard(self,*,epochs=True):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,
             'workspace belongs to another process/thread')
        need(not self._failed and not self._closed,'workspace is stopped')
        self.limits.check();now=time.monotonic_ns()
        need(self._last<=now<self.limits.deadline_ns,'original scratch clock/deadline differs');self._last=now
        need(self._seal==base.digest(base.archive.canonical(dict(root=str(self.root),identity=list(self._identity),limits=vars(self.limits)))),
             'owned workspace metadata changed')
        encoded._directory_guard(self.root,self._fd,self._identity)
        names=set(os.listdir(self._fd))
        need(names==set(self._live)|set(self._records),'unexpected scratch file or lost evidence')
        if epochs:
            for name,epoch in self._live.items():
                need(base.stamp(os.stat(name,dir_fd=self._fd,follow_symlinks=False))==epoch,
                     'joined scratch identity/epoch changed')
        for name,ref in self._records.items():
            with release.aliases._descriptor(os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=self._fd)) as fd:
                s=os.fstat(fd);base._regular(s)
                need(stat.S_IMODE(s.st_mode)==0o400 and 0<s.st_size<=self.limits.maximum_metadata_bytes
                     and s.st_size==ref['size_bytes'] and base.stamp(s)==self._record_epochs[name],
                     'scratch record identity/size changed')
                raw=os.pread(fd,s.st_size+1,0)
                need(len(raw)==s.st_size and base.digest(raw)==ref['sha256']
                     and base.stamp(os.fstat(fd))==base.stamp(os.stat(name,dir_fd=self._fd,follow_symlinks=False))==self._record_epochs[name],
                     'scratch record bytes/epoch changed')

    def _write(self,name,value):
        self._guard()
        value=encoded.live.checkpoint._snapshot(value,self.limits.maximum_metadata_bytes,
            self.limits.maximum_metadata_nodes,self.limits.deadline_ns)
        _validate(value);raw=base.archive.canonical(value)
        need(0<len(raw)<=self.limits.maximum_metadata_bytes,'scratch metadata bound exceeded')
        used=sum(max(s.st_size,s.st_blocks*512) for s in
                 (os.stat(n,dir_fd=self._fd,follow_symlinks=False) for n in self._records))
        space=os.fstatvfs(self._fd);unit=max(4096,space.f_frsize)
        charge=((len(raw)+unit-1)//unit+1)*unit
        need(used+charge<=self.limits.metadata_quota_bytes and space.f_favail>0
             and space.f_bavail*space.f_frsize>=charge+self.limits.reserve_bytes,'scratch metadata/free space exhausted')
        base.Store._create(self._fd,name,raw)
        ref=dict(file_name=name,size_bytes=len(raw),sha256=base.digest(raw));self._records[name]=ref
        self._record_epochs[name]=base.stamp(os.stat(name,dir_fd=self._fd,follow_symlinks=False))
        self._guard();return ref

    def retain(self,original_root,*,store,feedback_root,scope,analysis_arguments,
               maximum_metadata_bytes,maximum_metadata_nodes,metadata_quota_bytes,reserve_bytes):
        """Own the exact candidates through all existing final guards/readbacks."""
        try:
            self._guard();need(not self._attempted and not self._busy,'one scratch attempt only')
            self._attempted=True;self._busy=True
            need(type(store) is demo.Store and store._operation_limits is not None,
                 'actual demo Store in its bounded operation required')
            self._store=store
            need(store.limits.deadline_ns==self.limits.deadline_ns,'one original operation deadline required')
            for path in (original_root,store.root,feedback_root):
                need(encoded._separate(self.root,base._path(path)),'joined scratch overlaps original/archive/feedback namespace')
            args=dict(analysis_arguments);need('candidates' not in args,'workspace supplies its own candidates')
            need(args['deadline_ns']==self.limits.deadline_ns,'analysis extends original scratch deadline')
            pair=args['pair'];need(type(pair) is encoded.live.phase.sources._Pair and pair._owner is args['owner'],
                                     'actual matching live source pair required')
            request,_=pair.native_input(deadline_ns=self.limits.deadline_ns)
            need(request['schema_version']=='cpu-prefetch-stage18-demo-source-pair-native-input/1',
                 'demo source pair required')
            row=args['declaration']['captures'][args['execution_ordinal']]
            worst=0
            for i,run in enumerate((row['warmup_run_id'],row['run_id'])):
                worst+=request['sources'][i]['offered_count']*base.archive.prior.row_layout(run)[3]
            need(worst<=self.limits.maximum_candidate_bytes,'complete joined candidates exceed scratch budget')
            fs=os.fstatvfs(self._fd)
            need(fs.f_bavail*fs.f_frsize>=worst+self.limits.metadata_quota_bytes+self.limits.reserve_bytes,
                 'whole joined scratch/reserve unavailable')
            args['candidates']=list(self._files)
            capture=encoded.retain_capture(original_root,store=store,feedback_root=feedback_root,scope=scope,
                analysis_arguments=args,maximum_metadata_bytes=maximum_metadata_bytes,maximum_metadata_nodes=maximum_metadata_nodes,
                metadata_quota_bytes=metadata_quota_bytes,reserve_bytes=reserve_bytes)
            need(type(capture) is encoded.EncodedCapture,'actual live encoded capture required')
            facts=capture.snapshot();manifest=capture._retained.snapshot()['manifest']
            need(len(manifest['joined'])==2,'both independently reconstructed joined targets required')
            lease=capture._joined_lease()
            need(all(a is b for a,(b,_) in zip(self._files,lease,strict=True)),
                 'owned workspace differs from actual guarded joined candidates')
            self._targets=[]
            for i,(name,file) in enumerate(zip((p+'.joined' for p in PHASES),self._files,strict=True)):
                epoch=base.stamp(os.fstat(file.fileno()));target=manifest['joined'][i]
                need(epoch==lease[i][1],'joined candidate changed after final guard retirement')
                need(epoch[:2]==self._live[name][:2] and epoch[4]==1 and not epoch[2]&0o022
                     and target['phase']==PHASES[i] and epoch[5]==target['size_bytes'],
                     'actual verified joined candidate differs')
                self._live[name]=epoch
                self._targets.append(dict(file_name=name,epoch=list(epoch),target=target))
            # EncodedCapture is constructed only after successful original/candidate
            # final guards and both archive sweeps. No JSON can replace that exit.
            self._capture=capture;self._facts=base.archive.canonical(facts)
            self._targets_seal=base.digest(base.archive.canonical(self._targets))
            self._guard();return capture
        except BaseException as e:
            self._failed=True
            if type(store) is demo.Store:store.failed=True
            if isinstance(e,(KeyboardInterrupt,SystemExit,Error)):raise
            raise Error(str(e)) from e
        finally:self._busy=False

    def _authorized(self,admission,probe,*,require_operation=True):
        self._guard()
        need(type(admission) is release.ExactReleaseAdmission and type(probe) is release.aliases.RetirementProbe,
             'actual exact admission and live retirement probe required')
        need(type(self._capture) is encoded.EncodedCapture and admission._store is self._store,
             'workspace has no matching retained capture')
        facts=self._capture.snapshot()
        need(base.archive.canonical(facts)==self._facts and self._targets_seal==base.digest(base.archive.canonical(self._targets)),
             'retained workspace/target metadata changed')
        release._guard(admission,self._capture,probe,facts)
        need(not self._store._busy and self.limits.deadline_ns==admission._deadline,
             'scratch retirement requires an idle Store and original capture deadline')
        if require_operation or self._store._operation_limits is not None:
            need(self._store._operation_limits is not None
                 and self._store.limits.deadline_ns==self.limits.deadline_ns,
                 'scratch retirement requires the same bounded operation')
        else:
            need(self._retired and self._store.limits.deadline_ns>=self.limits.deadline_ns,
                 'only completed scratch may be checked after operation exit')
        return facts

    def _observe(self,admission,probe,*,require_operation=True):
        self._authorized(admission,probe,require_operation=require_operation);probe.observe()
        limits=release.aliases.Limits(self.limits.maximum_fd_entries,self.limits.maximum_maps_bytes,self.limits.deadline_ns)
        targets=frozenset(tuple(v['epoch'][:2]) for v in self._targets)
        need(len(targets)==2,'two distinct physical joined candidates required')
        parent=release.aliases.observe_process(self._pid,targets=targets,expected_start_ticks=probe._parent_start,
            allowed_children=(admission._worker.pid,),limits=limits)
        quiescent=admission._worker.observe_quiescence()
        native=release.aliases.observe_process(admission._worker.pid,targets=targets,
            expected_start_ticks=admission._worker.start_ticks,allowed_children=(),limits=limits)
        need(quiescent==admission._worker.observe_quiescence(),'native state changed during scratch observation')
        self._authorized(admission,probe,require_operation=require_operation)
        return dict(parent=parent,native=native)

    def retire(self,*,admission,probe):
        """Close/census, durable intent, quarantine/unlink/fsync, durable receipt."""
        try:
            self._guard();need(not self._retired and not self._busy,'scratch retirement repeated/reentered')
            self._busy=True
            facts=self._authorized(admission,probe)
            for file in self._files:file.close()
            self._guard();before=self._observe(admission,probe)
            binding=dict(checkpoint_binding=facts['checkpoint_binding'],transaction_id=facts['transaction_id'],
                store_scope_sha256=facts['store_scope_sha256'],execution_admission_sha256=admission._admission_sha256,
                manifest=facts['manifest_ref'],verification=facts['verification_ref'],workspace_root=str(self.root),
                workspace_identity=list(self._identity),deadline_ns=self.limits.deadline_ns)
            intent=self._write('retirement-intent.json',dict(schema_version='cpu-prefetch-stage18-demo-joined-retirement-intent/1',
                **binding,joined=self._targets,before_aliases=before,failure_outcome='UNCERTAIN_UNTIL_DURABLE_RECEIPT',**FLAGS))
            for phase in PHASES:
                name=phase+'.joined';held=phase+'.held';self._observe(admission,probe)
                original=self._live[name]
                release._move(self._fd,name,self._fd,held)
                # Rename may change ctime only. Keep the actual new epoch pinned.
                moved=base.stamp(os.stat(held,dir_fd=self._fd,follow_symlinks=False))
                need(moved[:7]==original[:7],'joined scratch changed during quarantine')
                del self._live[name];self._live[held]=moved;os.fsync(self._fd)
                self._observe(admission,probe);self._guard()
                os.unlink(held,dir_fd=self._fd);del self._live[held];os.fsync(self._fd)
            after=self._observe(admission,probe)
            receipt=dict(schema_version='cpu-prefetch-stage18-demo-joined-retirement/1',**binding,
                intent=intent,joined=self._targets,after_aliases=after,joined_scratch_retired=True,
                workspace_directory_fsync_completed=True,**FLAGS)
            self._receipt=self._write('retirement-receipt.json',receipt);self._retired=True
            return self.snapshot(admission=admission,probe=probe)
        except BaseException as e:
            self._failed=True
            if self._store is not None:self._store.failed=True
            if type(admission) is release.ExactReleaseAdmission:admission._failed=True
            if isinstance(e,(KeyboardInterrupt,SystemExit,Error)):raise
            raise Error(str(e)) from e
        finally:self._busy=False

    def snapshot(self,*,admission,probe):
        try:
            self._authorized(admission,probe,require_operation=False)
            need(self._retired and not self._live and all(f.closed for f in self._files),'scratch completion unavailable')
            self._observe(admission,probe,require_operation=False)
            result=dict(schema_version='cpu-prefetch-stage18-live-demo-joined-retirement/1',
                checkpoint_binding=self._capture.snapshot()['checkpoint_binding'],receipt=self._receipt.copy(),
                workspace_root=str(self.root),workspace_identity=list(self._identity),joined_scratch_retired=True,**FLAGS)
            _validate(result);return result
        except BaseException as e:
            self._failed=True
            if self._store is not None:self._store.failed=True
            if type(admission) is release.ExactReleaseAdmission:admission._failed=True
            if isinstance(e,(KeyboardInterrupt,SystemExit,Error)):raise
            raise Error(str(e)) from e
