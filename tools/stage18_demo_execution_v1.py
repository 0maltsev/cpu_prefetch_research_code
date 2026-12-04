"""Fixed demo cold driver: grant, source, checkpoint, release, reap, restore.

No public admission issuer or CLI. Only the future qualified outer may construct
Session with the private token, after exact clean-release, namespace, resource,
signed readiness and complete measured ETA admission. Constructor bindings and
the physical subset below do not replace those checks. Tests use the private
boundary on constructed SOFTWARE observations and explicit qualification doubles.
"""
from dataclasses import replace
from weakref import WeakKeyDictionary
import os
from pathlib import Path
import re
import select
import signal
import socket
import stat
import threading
import time

import stage18_demo_native_process_v1 as native
import stage18_demo_channels_v1 as channels
import stage18_demo_channel_guard_v1 as guards
import stage18_demo_checkpoint_cycle_v1 as cycle
import stage18_demo_q15_session_v1 as qualification

base=native.base
_TOKEN=object()
_COMPLETIONS=WeakKeyDictionary()
SCHEMA='cpu-prefetch-stage18-demo-execution/3'
RECOVERY_NS=60*10**9
# One normal child grace, owned-family cleanup and final console allowance;
# platform restoration has a separate fixed 240-second supervisor allowance.
EXIT_RESERVE_NS=native.supervision.WAIT_NS+2*native.supervision.CLEANUP_NS+240*10**9
FLAGS=dict(final_custody_verified=False,formal_d402_credit=False,
           execution_authority=False,automatic_retry_allowed=False)


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo execution: '+message)


def _directory(path):
    path=base._path(path);info=path.stat(follow_symlinks=False)
    need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and stat.S_IMODE(info.st_mode)==0o700,
         'actual private controller directory required')
    return path,(info.st_dev,info.st_ino)


def _analysis_binding(args):
    held=('population','replay','reader_limits')
    return dict(metadata={k:v for k,v in args.items() if k not in held},
        population=id(args['population']),replay=id(args['replay']),reader=vars(args['reader_limits']))


def _raw_binding(backend):
    if backend is None:return None
    from stage18_reconcile_native_v1 import NativeReconciler
    need(type(backend) is NativeReconciler,'actual owned native raw reconciler required')
    need(type(backend.maximum_array_bytes) is int and 0<backend.maximum_array_bytes<=256*1024**3,
         'bounded native packed-copy allowance required')
    need(backend.image_sha256==backend._image.image_sha256,'native raw image binding changed')
    return dict(owner=id(backend),image=id(backend._image),image_sha256=backend.image_sha256,
        maximum_array_bytes=backend.maximum_array_bytes,entry=id(backend._run),
        descriptor=backend._image.descriptor,epoch=list(base.stamp(os.fstat(backend._image.descriptor))))


def _native_return(output,*,acknowledged,full):
    raw=output['stdout'].encode();need(raw.endswith(b'\n'),'terminated native return required')
    summary=base.archive.prior.parse_json(raw[:-1])
    native._validate('return',summary)
    need(raw==base.archive.canonical(summary)+b'\n','one canonical native return required')
    need(summary['stop']==(8 if full else 1)
         and summary['synthetic_test_only'] is False
         and all(summary[k]==acknowledged for k in ('attempted','retained','analyzed'))
         and summary['completed']==acknowledged-int(full)
         and all(summary[k] is True for k in ('restoration_verified','cleanup_verified','final_publication_succeeded'))
         and output['returncode']==(1 if full else 0),'native stop/counts/exit/restoration differs')
    need(full or acknowledged==360,'complete fixed matrix required')
    return summary


def _completion_inventory(session):
    """Seal only bounded remaining publications, never reread archived raw data."""
    p=session.waiting._preparation;root=execution_root=p._root
    need(_directory(root)[1]==p._output and _directory(session.root)[1]==session._root_identity,
         'original completion directories required')
    capsule=session.platform.raw
    need(base.archive.canonical(session.platform.owner)==capsule
         and base.digest(capsule)==channels._PLATFORM_BINDINGS[session.checkpoint].capsule,
         'original guarded platform capsule changed')
    platform=guards.platform
    paths=[(session.root/'terminal.json',platform.LIMIT),
           (platform.ROOT/'owner.json',platform.LIMIT),(platform.ROOT/'normal-restoration.json',platform.LIMIT)]
    paths.extend((session.root/f'capture-{i}.json',platform.LIMIT) for i in range(session._completed))
    for path in root.iterdir():
        if path.name=='s18-native-worker-entry.json':maximum=65536
        elif path.name=='s18-native-session-ledger.json':maximum=session._budgets['ledger_bytes']
        else:
            match=re.fullmatch(r's18-e([0-9]{1,3})-(attempt|native-record)\.json',path.name)
            need(match is not None and int(match[1])<session._completed,'unexpected remaining native publication')
            maximum=session._budgets['attempt_bytes' if match[2]=='attempt' else 'capture_record_bytes']
        paths.append((path,maximum))
    snapshots=[]
    for path,maximum in paths:
        path=base._path(path)
        with path.open('rb') as stream:
            info=os.fstat(stream.fileno());base._regular(info);epoch=base.stamp(info)
            need(info.st_nlink==1 and info.st_uid==os.geteuid() and info.st_mode&0o777==0o400
                 and 0<info.st_size<=maximum,'bounded immutable completion publication required')
            digest=base.hashlib.sha256();size=0
            while block:=stream.read(min(1024**2,maximum+1-size)):
                need(time.monotonic_ns()<session.scope['window_end_monotonic_ns'],'original window exhausted during completion sealing')
                size+=len(block);need(size<=maximum,'completion publication grew');digest.update(block)
            need(size==info.st_size and base.stamp(os.fstat(stream.fileno()))==epoch
                 ==base.stamp(path.stat(follow_symlinks=False)),'completion publication changed while sealing')
        snapshots.append((str(path),epoch,size,digest.hexdigest()))
    need(_directory(execution_root)[1]==p._output,'completion native root replaced')
    return capsule,tuple(snapshots)


class Session:
    """Internal once-only driver, deliberately not a JSON-to-execution factory."""
    def __init__(self,token,*,waiting,source_parent,checkpoint_parent,q15,root,
                 completion_deadline_ns,plot_control_ns,native_exit_ns,analysis_by_capture,workspace_limits,
                 maximum_metadata_bytes,maximum_metadata_nodes,metadata_quota_bytes,reserve_bytes,raw_backend=None):
        need(token is _TOKEN,'qualified outer admission required; no public issuer')
        need(type(waiting) is native.WaitingWorker and type(waiting._preparation) is native.Preparation,
             'actual owned native waiting child required')
        need(type(source_parent) is channels.SourceParent and type(checkpoint_parent) is channels.CheckpointParent,
             'actual fixed demo channels required')
        need(type(q15) is qualification.CompletedQ15,'actual successful physical subset owner required')
        self.waiting=waiting;self.source=source_parent;self.checkpoint=checkpoint_parent;self.q15=q15
        self._clock_evidence=qualification.clocks.policy.disclosure(q15.proof()['clock_proof'])
        self.platform=q15.prepared.owner;self.store=checkpoint_parent._store;self.owner=source_parent._owner
        self._pid=os.getpid();self._thread=threading.get_ident();self.used=False;self.failed=False;self.result=None
        self._last=0;self._completed=0;self._full=False;self._summary=None
        self._completion=None;self._finalization_used=False
        self._raw_backend=raw_backend;self._raw_backend_binding=_raw_binding(raw_backend)
        self.root,self._root_identity=_directory(root)
        need(not list(self.root.iterdir()),'fresh controller namespace required; no resume or retry')
        p=waiting._preparation;self.scope=dict(p._scope);self._deadline=completion_deadline_ns
        need(type(completion_deadline_ns) is int and time.monotonic_ns()<completion_deadline_ns
             <=self.scope['window_end_monotonic_ns']-EXIT_RESERVE_NS,'original completion/exit reserve unavailable')
        self._budgets=dict(waiting._request['session']['budgets'])
        need(type(plot_control_ns) is int and plot_control_ns>0 and type(native_exit_ns) is int
             and native_exit_ns>=self._budgets['finalization_ns'],
             'separately admitted plot-control and complete native exit allowances required')
        self._plot_control_ns=plot_control_ns;self._native_exit_ns=native_exit_ns
        self._runtime_ns=self._budgets['setup_ns']+4*(RECOVERY_NS+plot_control_ns)+native_exit_ns+360*sum(
            self._budgets[k] for k in ('source_loading_ns','worker_ns','checkpoint_ns','feedback_ns'))
        need(self._runtime_ns<=waiting._request['session']['window']['prospective_runtime_ns'],
             'prospective runtime must include cold plot controls and complete native exit')
        need(type(workspace_limits) is cycle.joined.Limits,'actual bounded workspace template required')
        workspace_limits.check();self._workspace_limits=workspace_limits
        need(type(analysis_by_capture) is tuple and len(analysis_by_capture)==360,
             'one prospectively supplied analysis configuration per fixed capture required')
        # Snapshot ordinary metadata; retain actual population/replay/reader owners.
        self._analysis=[];seal=[]
        for ordinal,args in enumerate(analysis_by_capture):
            need(type(args) is dict and not (cycle.CONTROLLED|{'candidates'}).intersection(args)
                 and {'population','replay','reader_limits'}<=set(args),'fixed uncontrolled analysis inputs required')
            held={k:args[k] for k in ('population','replay','reader_limits')}
            plain=native._copy({k:str(v) if k=='scratch_parent' and isinstance(v,Path) else v
                for k,v in args.items() if k not in held},p._until)
            row=source_parent._declaration['captures'][ordinal]
            need(type(held['replay']) is cycle.joined.encoded.live.arena._Replay
                 and held['replay']._meta['shared_context_ordinal']==row['shared_context_ordinal'],
                 'analysis must select the original matching shared context')
            need(type(held['reader_limits']) is cycle.joined.encoded.live.reader.Limits,
                 'actual bounded original reader required')
            self._analysis.append(dict(plain,**held))
            seal.append(_analysis_binding(self._analysis[-1]))
        self._analysis_bindings=tuple(native.sha(row) for row in seal)
        self._retention=dict(maximum_metadata_bytes=maximum_metadata_bytes,maximum_metadata_nodes=maximum_metadata_nodes,
            metadata_quota_bytes=metadata_quota_bytes,reserve_bytes=reserve_bytes)
        for k,v in self._retention.items():base.archive.uint(v,k)
        self._seal=native.sha(self._state())
        self._validate(start=True)

    def _state(self):
        return dict(scope=self.scope,deadline=self._deadline,budgets=self._budgets,analysis=list(self._analysis_bindings),
            clock_evidence=self._clock_evidence,
            plot_control_ns=self._plot_control_ns,native_exit_ns=self._native_exit_ns,runtime_ns=self._runtime_ns,
            workspace=vars(self._workspace_limits),retention=self._retention,root=str(self.root),root_identity=list(self._root_identity),
            waiting=id(self.waiting),source=id(self.source),checkpoint=id(self.checkpoint),q15=id(self.q15),
            platform=id(self.platform),store=id(self.store),owner=id(self.owner),raw_backend=_raw_binding(self._raw_backend))

    def _validate(self,*,start=False):
        need(self._pid==os.getpid() and self._thread==threading.get_ident() and not self.failed,
             'original live controller PID/thread required')
        now=time.monotonic_ns();need(self._last<=now<self._deadline,'original execution clock/deadline unavailable');self._last=now
        need(_directory(self.root)[1]==self._root_identity and native.sha(self._state())==self._seal,
             'original controller metadata/namespace changed')
        w=self.waiting;p=w._preparation;s=self.source;c=self.checkpoint
        need(type(self.platform) is guards.platform.Platform and self.q15.prepared.owner is self.platform
             and self.platform.environment._native is w and self.platform.environment._roles==['near','far','q15'],
             'original qualified platform/placed native owner required')
        need(w._worker is s._worker is c._worker and self.store is c._store and self.owner is s._owner
             and p._scope==self.scope==s._scope==c._scope==self.platform.owner['binding_scope'],
             'same actual native/programme/source/Store scope required')
        need(c._original_root==p._root and c._root_identity==p._output
             and c._execution_admission_sha256==w._context['execution_admission_sha256']
             and w._request['custody']['store_scope_sha256']==self.store.scope_sha256,
             'actual originals or sealed execution/Store binding differs')
        need(base.archive.canonical(p._program)==p._program_raw
             and base.archive.canonical(w._context)==w._context_raw
             and self._budgets==w._request['session']['budgets'], 'sealed native programme changed')
        self.store._guard();self.owner._check();w._lifetime._identity()
        for parent in (s,c):
            bound=channels._PLATFORM_BINDINGS.get(parent)
            need(type(bound) is guards.Binding and bound.owner is self.platform and bound.worker is w._worker
                 and channels._LIFETIMES.get(parent) is w,'both channels require original armed platform and child lifetime')
            parent.check_platform(boundary='ADMISSION')
        need(s.ordinal==c.ordinal==self._completed and not s.failed and not c.failed,'source/checkpoint order or failure differs')
        if start:
            need(self._completed==0 and not s.stopped and not c.stopped and not w._grant_attempted,
                 'fresh once-only native grant required')
            w.observe_waiting();proof=self.q15.proof()
            need(time.monotonic_ns()+self._runtime_ns<=self._deadline,'complete prospective work no longer fits original execution deadline')
            need(tuple(native.sha(_analysis_binding(args)) for args in self._analysis)==self._analysis_bindings,
                 'prospective analysis inputs changed before grant')
            need(proof['q15_verified'] is True and proof['binding_scope']==self.scope
                 and proof['platform_owner_sha256']==base.digest(self.platform.raw),'same programme physical subset required')
            need(qualification.clocks.policy.disclosure(proof['clock_proof'])==self._clock_evidence,
                 'original qualified clock policy or outcomes changed before native grant')

    def _save(self,name,value):
        need(_directory(self.root)[1]==self._root_identity,'original controller directory replaced')
        guards.platform._save(self.root/name,value)

    def _grant(self):
        self._validate(start=True);w=self.waiting;p=w._preparation
        channel=w._channels[2][0];deadline=w._context['startup_deadline_monotonic_ns']
        need(deadline==p._until,'exact original native startup deadline required')
        self._save('attempt.json',dict(schema_version=SCHEMA,scope=self.scope,
            execution_admission_sha256=w._context['execution_admission_sha256'],native_pid=w.process.pid,
            completion_deadline_monotonic_ns=self._deadline,native_start_grant_attempted=True,**FLAGS))
        # Persist intent before the only send. An uncertain/short send is consumed.
        w._grant_attempted=True
        need(time.monotonic_ns()<deadline,'original startup deadline expired before grant')
        poll=select.poll();poll.register(channel,select.POLLOUT)
        remaining=deadline-time.monotonic_ns();need(remaining>0,'original startup deadline expired before wait')
        events=poll.poll(min(100,(remaining+999999)//1000000))
        need(len(events)==1 and events[0][1]&select.POLLOUT
             and not events[0][1]&(select.POLLERR|select.POLLHUP|select.POLLNVAL),'start channel unavailable')
        # This final guard may consume time; recheck the original deadline AFTER it.
        self._validate();need(time.monotonic_ns()<deadline,'original startup deadline exhausted at final guard')
        need(not w._lifetime.exited(),'native exited during final start guard')
        now=time.monotonic_ns()
        need(now<deadline,'original startup deadline exhausted at wait-ownership guard')
        need(now+self._runtime_ns<=self._deadline,'complete prospective work no longer fits at final start guard')
        raw=base.archive.canonical(dict(schema_version='cpu-prefetch-stage18-native-start-grant/1',
            program_scope_sha256=self.scope['program_scope_sha256'],native_pid=w.process.pid,
            deadline_monotonic_ns=deadline,execution_admitted=True))
        need(channel.send(raw,socket.MSG_DONTWAIT|socket.MSG_NOSIGNAL)==len(raw),'start grant not sent atomically')
        # Native rejects POLLIN|POLLHUP. Keep the parent endpoint alive through
        # child exit so scheduling cannot turn a valid grant into peer hangup.
        w._grant_sent=True
        self._save('grant-sent.json',dict(schema_version=SCHEMA,native_pid=w.process.pid,
            sent_monotonic_ns=time.monotonic_ns(),native_start_grant_sent=True,**FLAGS))

    def _retain(self,pending):
        need(pending.ordinal==self._completed and pending.deadline_ns<=self._deadline,'pending order/deadline differs')
        need(_raw_binding(self._raw_backend)==self._raw_backend_binding,'original native raw backend changed')
        c=self.checkpoint;c._guard(pending.deadline_ns)
        need(c._seal_pending()==c._pending_seal,'authenticated original pending checkpoint changed')
        admission=cycle.release.ExactReleaseAdmission(cycle.release._TOKEN,store=self.store,worker=c._worker,
            binding=pending.binding,original_root=c._original_root,original_root_identity=c._root_identity,
            execution_admission_sha256=c._execution_admission_sha256,deadline_ns=pending.deadline_ns)
        args=self._analysis[pending.ordinal].copy()
        need(native.sha(_analysis_binding(args))==self._analysis_bindings[pending.ordinal],
             'prospective analysis inputs changed')
        args['reader_limits']=replace(args['reader_limits'],deadline_ns=pending.deadline_ns)
        if self._raw_backend is not None:args['raw_backend']=self._raw_backend
        root=self.root/f'e{pending.ordinal}';root.mkdir(mode=0o700)
        return cycle.finish_pending(c,owner=self.owner,admission=admission,workspace_root=root,
            workspace_limits=replace(self._workspace_limits,deadline_ns=pending.deadline_ns),
            feedback_root=self.root/'feedback',analysis_arguments=args,**self._retention)

    def _collect(self):
        self._grant();(self.root/'feedback').mkdir(mode=0o700)
        previous_end=self.waiting._context['startup_deadline_monotonic_ns']
        for ordinal in range(360):
            self._validate()
            # Native prepares contexts once and recovers at each plot BEFORE
            # requesting sources. Loading alone must not time out that wait.
            wait=self._budgets['source_loading_ns']
            if ordinal==0:wait+=self._budgets['setup_ns']
            if ordinal%90==0:wait+=RECOVERY_NS+self._plot_control_ns
            # Native finishes the preceding record inside its original feedback
            # budget, then marks the next attempt. Controller-now is NOT that
            # marker and would reject valid later native loading deadlines.
            until=min(self._deadline,previous_end+wait)
            transfer=self.source.serve(deadline_ns=until)
            source_end=transfer['deadline_monotonic_ns']
            feedback_end=min(self.scope['window_end_monotonic_ns'],source_end+sum(self._budgets[k]
                for k in ('worker_ns','checkpoint_ns','feedback_ns')))
            need(feedback_end<=self._deadline,'native feedback would consume the admitted exit reserve')
            pending=self.checkpoint.receive(deadline_ns=feedback_end)
            need(pending.deadline_ns==feedback_end,'original native feedback deadline differs')
            previous_end=feedback_end
            self.platform.check(boundary='AFTER_CAPTURE',ordinal=ordinal)
            retained=self._retain(pending);self._completed+=1
            self._full=retained['ack']['analyzed_capture']['measurement_full']!=0
            self._save(f'capture-{ordinal}.json',dict(schema_version=SCHEMA,source_transfer=transfer,checkpoint=retained,**FLAGS))
            if self._full:break
        # Native may still publish its last capture record before beginning
        # final context cleanup/ledger publication. Keep the preceding ORIGINAL
        # feedback allowance, then the already admitted finalization allowance.
        self._wait_native_exit(min(self._deadline,previous_end+self._native_exit_ns))
        self.platform.check(boundary='FINAL')

    def _wait_native_exit(self,end):
        while not self.waiting._lifetime.exited():
            self.waiting._lifetime.drain()
            need(time.monotonic_ns()<end,'native finalization deadline expired');time.sleep(.01)
        need(time.monotonic_ns()<end,'native exit observed after original finalization deadline')
        self.waiting._lifetime.drain()

    def run(self):
        # A foreign caller cannot consume or close the real owner's resources.
        need(self._pid==os.getpid() and self._thread==threading.get_ident(),'original controller PID/thread required')
        need(not self.used,'controller attempt consumed; no automatic retry');self.used=True
        primary=None;restoration=None;handlers={};cleaning=False
        def interrupted(number,frame):
            nonlocal primary,cleaning
            error=Error('Stage18 demo execution interrupted by signal '+str(number))
            if not cleaning:cleaning=True;raise error
            # Repeated signals cannot jump over reap/restoration or replace the
            # first failure. systemd stop-post remains the independent fallback.
            if primary is None:primary=error
            else:primary.add_note('signal during mandatory cleanup/publication: '+str(number))
        def secondary(error,label):
            nonlocal primary
            if primary is None:primary=error
            else:primary.add_note(label+str(error))
        try:
            try:
                for number in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):handlers[number]=signal.signal(number,interrupted)
                self._collect()
            except BaseException as error:cleaning=True;primary=error;self.failed=True;self.waiting._failed=True
            finally:
                cleaning=True
                for operation in (self.source.close,self.checkpoint.close,self.waiting.close):
                    try:operation()
                    except BaseException as error:secondary(error,'mandatory native/channel cleanup also failed: ')
                try:restoration=self.platform.restore()
                except BaseException as error:secondary(error,'mandatory platform restoration also failed: ')
            output=self.waiting.output
            try:
                if primary is None:
                    need(output is not None and output['supervisor_released'] is True and output['console_complete'] is True
                         and output['cleanup']['leader_reaped'] is True and output['cleanup']['process_group_gone'] is True,
                         'actual complete native reap/console evidence required')
                    self._summary=_native_return(output,acknowledged=self._completed,full=self._full)
                    need(time.monotonic_ns()<self.scope['window_end_monotonic_ns'],'original four-day window exhausted during exit')
            except BaseException as error:secondary(error,'native final verification also failed: ')
            self.failed=primary is not None
            if primary is not None and output is not None:
                primary.add_note('native returncode='+str(output['returncode'])+' stderr='+output['stderr'][-2048:])
            self.result=dict(schema_version=SCHEMA,scope=self.scope,
                clock_evidence=self._clock_evidence,
                status='FAILED_STOPPED' if primary else ('STOPPED_MEASUREMENT_FULL' if self._full else 'RETAINED_PENDING_FINAL_CUSTODY'),
                captures_acknowledged=self._completed,measurement_full_observed=self._full,
                native_summary=self._summary,native_process=output,platform_restoration=restoration,
                failure=None if primary is None else str(primary)[:4096],**FLAGS)
            try:self._save('terminal.json',self.result)
            except BaseException as error:secondary(error,'terminal publication also failed: ')
            if primary is None:
                try:
                    path=self.root/'terminal.json';raw=base.archive.canonical(self.result)
                    with path.open('rb') as stream:
                        epoch=base.stamp(os.fstat(stream.fileno()))
                        need(stream.read(len(raw)+1)==raw and base.stamp(os.fstat(stream.fileno()))==epoch
                             ==base.stamp(path.stat(follow_symlinks=False)),'completed terminal readback differs')
                    capsule,inventory=_completion_inventory(self)
                    self._completion=(raw,epoch,id(self.waiting),id(self.waiting._lifetime),id(self.platform),bytes(self.platform._restoration),capsule,inventory)
                    _COMPLETIONS[self]=self._completion
                except BaseException as error:secondary(error,'terminal completion readback also failed: ')
            # Include a late publication error or signal without rewriting a
            # possibly durable terminal prefix. No completion may escape it.
            if primary is not None:
                self._completion=None
                _COMPLETIONS.pop(self,None)
                self.failed=True;self.result.update(status='FAILED_STOPPED',failure=str(primary)[:4096])
                try:self._save('completion-failure.json',dict(schema_version=SCHEMA,status='FAILED_STOPPED',
                    failure=str(primary)[:4096],terminal_prefix_must_be_retained=True,**FLAGS))
                except BaseException as error:primary.add_note('failure publication also failed: '+str(error))
                raise primary
            return self.result
        finally:
            for number,handler in handlers.items():signal.signal(number,handler)
