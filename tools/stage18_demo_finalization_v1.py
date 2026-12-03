"""Frozen post-collection demo custody/family/native-exit composition.

Prepare before collection and consume the same actual Session after its owned
child has been reaped and platform restored. No command, measurement, admission
issuer, retry or new window. The qualified outer authenticates the prospective
controls/layouts and supplies the measured final-analysis budget before launch.
Controller process exit is necessarily a later external supervisor observation.
"""
from dataclasses import replace
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
from weakref import WeakKeyDictionary
from jsonschema import Draft202012Validator
import threading
import time

import stage18_demo_execution_v1 as execution
import stage18_archive_final_capture_v1 as capture
import stage18_demo_family_v1 as family

base=execution.base
platform=execution.guards.platform
SCHEMA='cpu-prefetch-stage18-demo-finalization/2'
FIELDS=frozenset(('requested_geometry','resources','monitoring','hardware_control','expected_layout','expected_hardware_cpus'))
FLAGS=dict(execution_authority=False,formal_d402_credit=False,controller_process_exit_verified=False,
           operational_exit_verified=False,automatic_retry_allowed=False)
_PREPARATIONS=WeakKeyDictionary()


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo finalization: '+message)


class Preparation:
    """One prospective final pass, bound to live collection and original window."""
    def __init__(self,*,session,root,controls_by_capture,limits,per_capture_ns,
                 setup_ns,finish_ns,maximum_frame_bytes,maximum_total_frame_bytes):
        need(type(session) is execution.Session,'actual fixed demo Session required')
        session._validate(start=True)
        need(not session.used and not session._finalization_used and session not in _PREPARATIONS,
             'prepare once before the original collection attempt')
        need(type(limits) is capture.Limits,'actual bounded final limits required');limits.check()
        for value in (per_capture_ns,setup_ns,finish_ns,maximum_frame_bytes,maximum_total_frame_bytes):base.archive.uint(value,'finite final bound')
        need(0<per_capture_ns<=session.owner._loading and 0<maximum_frame_bytes<=limits.maximum_metadata_bytes
             and maximum_total_frame_bytes>=maximum_frame_bytes and setup_ns>0 and finish_ns>0,'positive admitted final pair/frame bounds required')
        self._runtime_ns=setup_ns+360*per_capture_ns+finish_ns
        need(session._deadline+execution.EXIT_RESERVE_NS+self._runtime_ns<=limits.deadline_ns<=session.scope['window_end_monotonic_ns'],
             'final analysis must have its prospective budget inside the original four-day window')
        need(type(controls_by_capture) is tuple and len(controls_by_capture)==360,'all360 prospective controls required')
        self.session=session;self.limits=limits;self._pair_ns=per_capture_ns
        self._frame_bytes=maximum_frame_bytes;self._total_frame_bytes=maximum_total_frame_bytes
        self._setup_ns=setup_ns;self._finish_ns=finish_ns;self._operation_end=None
        controls=[]
        for row in controls_by_capture:
            need(type(row) is dict and set(row)==FIELDS,'exact prospective control/layout fields required')
            controls.append(base.archive.canonical(capture.checkpoint._snapshot(row,limits.maximum_metadata_bytes,limits.maximum_metadata_nodes,session.waiting._preparation._until)))
        self._controls=tuple(controls)
        self._controls_sha=hashlib.sha256(b''.join(hashlib.sha256(row).digest() for row in self._controls)).hexdigest()
        self.root,self._root_identity=execution._directory(root)
        need(not list(self.root.iterdir()),'fresh final namespace required; no adoption')
        for other in (session.root,session.store.root,session.waiting._preparation._root,
                      *{Path(p).parent for p in session.owner._originals}):
            need(capture.encoded._separate(self.root,other),'final namespace overlaps collection, archive or source bank')
        need(self.root.stat().st_dev==session.store._root_identity[0],'same-device final workspace required')
        self._pid=os.getpid();self._thread=threading.get_ident();self.used=False;self.failed=False;self.result=None
        self._last=0;self._epochs={};self._references={};self._transactions=[];self._directories={};self._artifacts=[]
        self._session_seal=session._seal
        self._seal=execution.native.sha(self._state())
        _PREPARATIONS[session]=self

    def _state(self):
        return dict(session=id(self.session),session_seal=self._session_seal,root=str(self.root),identity=list(self._root_identity),
            controls=self._controls_sha,controls_identity=id(self._controls),limits=vars(self.limits),per_capture_ns=self._pair_ns,
            setup_ns=self._setup_ns,finish_ns=self._finish_ns,runtime_ns=self._runtime_ns,
            maximum_frame_bytes=self._frame_bytes,maximum_total_frame_bytes=self._total_frame_bytes)

    def _guard(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'original final owner PID/thread required')
        now=time.monotonic_ns();end=self._deadline()
        need(self._last<=now<end,'original final clock/deadline unavailable');self._last=now
        need(not self.failed and _PREPARATIONS.get(self.session) is self
             and execution.native.sha(self._state())==self._seal,'frozen final preparation changed')
        self._namespace_guard()
        s=self.session
        need(s._seal==self._session_seal and execution.native.sha(s._state())==s._seal,
             'original collection programme changed')
        s.store._guard();s.owner._check()
        finished=time.monotonic_ns()
        need(self._last<=finished<end,'original final deadline exhausted during guard')
        self._last=finished

    def _deadline(self):return min(self.limits.deadline_ns,self._operation_end or self.limits.deadline_ns)

    def _namespace_guard(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread
             and execution._directory(self.root)[1]==self._root_identity,'original final namespace required')
        for name,identity in self._directories.items():
            need(execution._directory(self.root/name)[1]==identity,'owned final subdirectory replaced')

    def _read(self,path,maximum,*,reference=None):
        self._guard();path=base._path(path)
        with path.open('rb') as stream:
            info=os.fstat(stream.fileno());base._regular(info);epoch=base.stamp(info)
            need(info.st_nlink==1 and info.st_uid==os.geteuid() and info.st_mode&0o777==0o400
                 and 0<info.st_size<=maximum,'bounded immutable singly-linked native/parent record required')
            raw=stream.read(maximum+1)
            need(len(raw)==info.st_size and base.stamp(os.fstat(stream.fileno()))==epoch
                 ==base.stamp(path.stat(follow_symlinks=False)),'record changed during readback')
        key=str(path);need(key not in self._epochs or self._epochs[key]==epoch,'owned record epoch changed')
        self._epochs[key]=epoch
        binding=dict(file_name=path.name,size_bytes=len(raw),sha256=base.digest(raw))
        completion=self.session._completion
        need(completion is not None and execution._COMPLETIONS.get(self.session) is completion,'original sealed completion required')
        original={row[0]:row[1:] for row in completion[7]}.get(key)
        if original is not None:
            need((epoch,len(raw),binding['sha256'])==original,'original completed publication changed')
        else:
            need(reference is not None and path.parent==self.root/'captures','publication was not sealed by the completed Session')
        if reference is not None:need(binding=={k:reference[k] for k in binding},'native original byte reference differs')
        self._references[key]=binding
        return base.archive.prior.parse_json(raw)

    def _completion(self):
        self._guard();s=self.session;w=s.waiting
        need(s.used and not s.failed and s._completion is not None and type(s.result) is dict,
             'actual successful live collection completion required')
        need(execution._COMPLETIONS.get(s) is s._completion,'original completed owner binding required')
        raw,epoch,wid,lid,pid,restoration,capsule,inventory=s._completion
        need((id(w),id(w._lifetime),id(s.platform))==(wid,lid,pid)
             and execution._directory(w._preparation._root)[1]==w._preparation._output,
             'original child/platform/output owners changed')
        terminal=self._read(s.root/'terminal.json',self.limits.maximum_metadata_bytes)
        need(base.archive.canonical(terminal)==raw==base.archive.canonical(s.result)
             and self._epochs[str(s.root/'terminal.json')]==epoch and s.result['failure'] is None
             and not (s.root/'completion-failure.json').exists(),'original collection terminal completion changed or failed')
        need(terminal['clock_evidence']==s._clock_evidence,'original qualified policy and outcomes changed')
        need(w._closed and w._lifetime._closed and not w._lifetime._lease._active
             and w.process.returncode==w.output['returncode'] and w.output==s.result['native_process']
             and all(w.output[k]==w._lifetime._result[k] for k in w._lifetime._result),
             'same actual native lifetime must be fully released')
        cleanup=w.output['cleanup']
        need(cleanup['leader_reaped'] is cleanup['process_group_gone'] is w.output['supervisor_released'] is True
             and w.output['failure'] is None and w.output['console_complete'] is True,
             'native exit/cleanup/console incomplete')
        summary=execution._native_return(w.output,acknowledged=s._completed,full=s._full)
        need(summary==s.result['native_summary']==s._summary and s._completed==s.result['captures_acknowledged']
             and s.result['measurement_full_observed'] is s._full,'original native return/counts differ')
        p=s.platform
        need(p.raw==capsule==base.archive.canonical(p.owner),'original closed platform capsule changed')
        need(p.closed and p.environment._closed and p.environment._native is w
             and p._restoration==restoration==base.archive.canonical(s.result['platform_restoration']),
             'same actual platform restoration owner required')
        restored=self._read(platform.ROOT/'normal-restoration.json',self.limits.maximum_metadata_bytes)
        need(base.archive.canonical(restored)==p._restoration and not restored['errors']
             and restored['compaction_restoration_verified'] is True
             and restored['isolation']['errors']==[],'durable normal restoration failed or changed')
        # Fresh readbacks after analysis as well as before it; no hardware write.
        platform._restored_readbacks(p.owner,self._deadline())
        need(platform._identity(platform.original.CONTROL)==p.owner['control_identity']
             and platform._Control().read()==p.owner['control_prestate']
             and platform._lease_identity()==p.owner['lease_identity']
             and platform._read(platform.original.LEASE,4096)==b''
             and sorted(os.sched_getaffinity(0))==p.owner['affinity'], 'original control/lease/affinity not restored')
        return summary

    def _publish(self,name,value):
        self._guard()
        fd=os.open(self.root/'reports',os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC|os.O_NOFOLLOW)
        try:return capture._publish(self.root/'reports',fd,name,value,replace(self.limits,deadline_ns=self._deadline()),self._guard)
        finally:os.close(fd)

    def _ledger(self):
        s=self.session;root=s.waiting._preparation._root
        entry=self._read(root/'s18-native-worker-entry.json',65536)
        need(base.archive.canonical(entry)==s.waiting._entry_raw
             and self._epochs[str(root/'s18-native-worker-entry.json')]==s.waiting._entry_epoch,
             'original waiting entry was replaced')
        ledger=self._read(root/'s18-native-session-ledger.json',s._budgets['ledger_bytes'])
        observed={k:ledger['session_result_before_final_publication'][k] for k in ('stop','attempted','completed','retained','analyzed','restoration_verified','cleanup_verified')}
        need(all(observed[k]==s._summary[k] for k in observed) and ledger['pending_capture_record'] is None
             and ledger['original_window_expired'] is False
             and s.scope['window_start_monotonic_ns']<=ledger['final_monotonic_ns']<ledger['finalization_deadline_monotonic_ns']
             <=s.scope['window_end_monotonic_ns'],'original ledger census/window differs from observed native return')
        need(len(ledger['capture_records'])==s._completed,'all and only acknowledged capture records required')
        declaration=s.source._declaration
        observation=dict(family_id=s.waiting._request['session']['family_id'],boot_id=s.waiting._preparation._boot)
        hardware=base.archive.prior.parse_json(self._controls[0])['hardware_control']
        need(hardware['prestate']==[{k:r[k] for k in ('cpu','value')} for r in s.platform.owner['hardware']],
             'prospective hardware differs from actual original full prestate')
        projected=family.project(declaration=declaration,ledger=ledger,expected_scope=s.scope,observation_binding=observation,
            hardware_control=hardware,store_scope_sha256=s.store.scope_sha256,
            execution_admission_sha256=s.checkpoint._execution_admission_sha256,retained_ordinals=tuple(range(s._completed)),
            maximum_metadata_bytes=self.limits.maximum_metadata_bytes,maximum_metadata_nodes=self.limits.maximum_metadata_nodes,
            deadline_ns=self._deadline())
        return ledger,projected,observation,hardware

    def _lineage(self,ordinal,ledger):
        s=self.session;root=s.waiting._preparation._root
        parent=self._read(s.root/f'capture-{ordinal}.json',self.limits.maximum_metadata_bytes)
        ack=parent['checkpoint']['ack'];tx=parent['checkpoint']['transaction_id']
        need(tx==ack['transaction_id'] and tx not in self._transactions,'one unique actual transaction per acknowledged ordinal required')
        row=s.source._declaration['captures'][ordinal]
        binding=dict(s.scope,execution_ordinal=ordinal,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],prospective_capture_sha256=execution.native.sha(row))
        native=ledger['capture_records'][ordinal]
        need(native['artifact']['file_name']==f's18-e{ordinal}-native-record.json','exact native record name/order required')
        record=self._read(root/native['artifact']['file_name'],s._budgets['capture_record_bytes'],reference=native['artifact'])
        schema=family.projection._validator(True).schema
        # The demo ledger carries the unchanged strict native capture grammar.
        selected=dict(schema,**{'$ref':'#/$defs/capture'});selected.pop('oneOf',None)
        need(next(Draft202012Validator(selected).iter_errors(record),None) is None,'strict native capture record differs')
        need(record['binding']==binding and {k:ack['binding'][k] for k in binding}==binding
             and record['outcome']==ack['analyzed_capture'] and record['feedback']['analyzed_capture']==record['outcome']
             and record['feedback']['retained'] is True and record['feedback']['primary_gate']==ack['primary_gate']
             and {k:record['feedback']['receipt'][k] for k in ('file_name','size_bytes','sha256')}==ack['receipt'],
             'native record/original acknowledged outcome or receipt differs')
        need(record['checkpoint']['sha256']==ack['binding']['checkpoint_sha256']
             and record['retention_deadline_met_before_write'] is True
             and native['deadline_monotonic_ns']==ack['deadline_monotonic_ns']==record['deadlines']['feedback_deadline_monotonic_ns'],
             'native record/checkpoint/deadline differs from original ACK')
        need(record['archive_attempted'] is True and not record['errors']
             and native['write_end_monotonic_ns']<native['deadline_monotonic_ns'],
             'native record publication failed or exceeded its original deadline')
        transfer=parent['source_transfer'];remote=record['source_transfer']
        need(transfer['binding']==remote['binding']==binding
             and remote['transfer_sha256']==transfer['transfer_sha256'] and remote['sources']==transfer['sources']
             and all(remote[k] is True for k in ('owned_capture_prepared','original_descriptors_closed','parent_release_observed'))
             and transfer['source_pair_released'] is transfer['remote_descriptor_release_verified'] is True
             and transfer['deadline_monotonic_ns']==record['deadlines']['source_deadline_monotonic_ns'],
             'original native/parent source release differs')
        attempt=self._read(root/f's18-e{ordinal}-attempt.json',s._budgets['attempt_bytes'],reference=record['attempt'])
        need(attempt['binding']==binding and attempt['deadlines']==record['deadlines'] and attempt['retry_allowed'] is False,
             'original native attempt differs')
        manifest=s.store._record('manifests',tx+'.json');receipt=s.store._record('release-receipts',tx+'.json')
        need(manifest['binding']==ack['binding'] and ack['receipt']==capture.release.storage.reference(receipt)
             and receipt['execution_admission_sha256']==s.checkpoint._execution_admission_sha256
             and ack['store_scope_sha256']==s.store.scope_sha256,'original Store/ACK/release lineage differs')
        rows={Path(r['original']['path']).name:r for r in manifest['objects']}
        raw=capture._read(s.store,rows[f's18-e{ordinal}-checkpoint.json'],self.limits.maximum_metadata_bytes,
                          replace(self.limits,deadline_ns=self._deadline()),self._guard)
        original=json.loads(raw,object_pairs_hook=base.archive.prior._pairs)
        worker=record['worker_result']
        need(worker['native_final']==original['native_result_after_private_cleanup']
             and worker['verified_capture_artifacts']==original['verified_capture_artifacts']
             and all(worker[k] is True for k in ('native_complete','callback_succeeded','checkpoint_deadline_met'))
             and not any(worker[k] for k in ('native_exception','unconfirmed_capture_write_may_exist','unconfirmed_checkpoint_write_may_exist'))
             and worker['callback_invocations']==1 and worker['publication_write_attempts']==6,
             'native worker/checkpoint final result or certainty differs')
        refs=[*record['worker_result']['verified_capture_artifacts'],record['checkpoint']]
        originals={Path(r['original']['path']).name:r for r in manifest['objects'] if r['identity']['canonical_format']!='cpu-prefetch-stage18-encoded-analysis/1'}
        need(len(refs)==7 and len({r['file_name'] for r in refs})==7
             and {r['file_name'] for r in refs}==set(originals), 'complete original native publication census differs')
        for ref in refs:
            original=originals[ref['file_name']]
            need(original['original']['path']==str(root/ref['file_name'])
                 and all(ref[k]==original['identity'][{'schema_identity':'canonical_format'}.get(k,k)]
                         for k in ('size_bytes','sha256','schema_identity')),
                 'native original publication differs from actual archive identity')
        need(record['worker_result']['checkpoint']==record['checkpoint'],'native checkpoint publication differs')
        self._artifacts.extend([record['attempt'],*refs,record['feedback']['receipt'],native['artifact']])
        self._transactions.append(tx)
        return tx,record['worker_interval']

    def _final_capture(self,ordinal,tx,projected,observation,*,deadline_ns):
        s=self.session;until=deadline_ns
        template=s._analysis[ordinal]
        need(execution.native.sha(execution._analysis_binding(template))==s._analysis_bindings[ordinal],
             'original analysis/replay controls changed')
        args=dict(base.archive.prior.parse_json(self._controls[ordinal]),declaration=s.source._declaration,population=template['population'],replay=template['replay'],
            owner=s.owner,execution_ordinal=ordinal,phase_bounds=template['phase_bounds'],capacity_policy=template['capacity_policy'],
            reader_limits=replace(template['reader_limits'],deadline_ns=until),scratch_parent=template['scratch_parent'],
            maximum_metadata_bytes=template['maximum_metadata_bytes'],maximum_metadata_nodes=template['maximum_metadata_nodes'],
            maximum_record_count=template['maximum_record_count'],deadline_ns=until,
            family_context_cleanup=projected['context_cleanups'][s.source._declaration['captures'][ordinal]['shared_context_ordinal']])
        with s.store.bounded_operation(until),s.owner.pair_for_capture(ordinal,deadline_ns=until) as pair:
            args['pair']=pair
            result=capture.finalize_capture(store=s.store,transaction_id=tx,workspace_root=self.root/'work',feedback_root=self.root/'captures',
                limits=replace(self.limits,deadline_ns=until),analysis_arguments=args,observation_binding=observation)
        need(s.owner._active is None and s.store._operation_limits is None,'final replay/Store work still active')
        validation=self._read(self.root/'captures'/result['validation']['file_name'],self.limits.maximum_metadata_bytes,reference=result['validation'])
        completion=self._read(self.root/'captures'/result['completion']['file_name'],self.limits.maximum_metadata_bytes,reference=result['completion'])
        intent=self._read(self.root/'captures'/completion['intent']['file_name'],self.limits.maximum_metadata_bytes,reference=completion['intent'])
        need(validation['transaction_id']==tx and validation['family_capture_frame']==result['family_capture_frame']
             and completion['validation']==intent['validation']==result['validation']
             and completion['status']=='COMPLETED' and intent['status']=='INTENT'
             and completion['reconstructed_control']==intent['reconstructed_control']==validation['reconstructed_control']
             and completion['reconstructed_workspace_unlinked'] is completion['workspace_directory_fsync_completed'] is True,
             'durable final validation/frame/reconstruction completion differs')
        return result

    def _frames(self,ledger,projected,observation):
        self._guard() # Charge the family prelude to setup before switching stages.
        for ordinal in range(self.session._completed):
            self._operation_end=min(self.limits.deadline_ns,time.monotonic_ns()+self._pair_ns)
            try:
                self._guard();tx,interval=self._lineage(ordinal,ledger)
                frame=self._final_capture(ordinal,tx,projected,observation,deadline_ns=self._operation_end)['family_capture_frame']
                need(interval is not None and interval['execution_ordinal']==ordinal and interval['worker_entered'] is interval['timing_verified'] is True
                     and interval['begin']['status']==interval['end']['status']==0
                     and interval['begin']['absolute_nanoseconds']<=frame['observed_begin_absolute_nanoseconds']
                     <=frame['observed_end_absolute_nanoseconds']<=interval['end']['absolute_nanoseconds'],
                     'observed capture lies outside its verified native worker interval')
                yield frame
                self._guard()
            finally:self._operation_end=None
        self._operation_end=min(self.limits.deadline_ns,time.monotonic_ns()+self._finish_ns)

    def execute(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'original final owner PID/thread required')
        need(not self.used and not self.session._finalization_used,'finalization consumed; no automatic retry')
        self.used=self.session._finalization_used=True
        try:
            now=time.monotonic_ns()
            need(now+self._runtime_ns<=self.limits.deadline_ns,'complete reserved final pass no longer fits original window')
            self._operation_end=min(self.limits.deadline_ns,now+self._setup_ns)
            self._completion()
            need(not list(self.root.iterdir()),'final namespace changed before the first attempt')
            for name in ('reports','work','captures'):
                (self.root/name).mkdir(mode=0o700);self._directories[name]=execution._directory(self.root/name)[1]
            self._publish('attempt.json',dict(schema_version=SCHEMA,scope=self.session.scope,deadline_monotonic_ns=self.limits.deadline_ns,**FLAGS))
            ledger,projected,observation,hardware=self._ledger()
            saved=dict(projected,context_cleanups=[dict(shared_context_ordinal=i,cleanup=row)
                for i,row in sorted(projected['context_cleanups'].items())])
            self._publish('native-family.json',saved)
            self._guard();stream=self._frames(ledger,projected,observation)
            try:
                report=family.validate_family(declaration=self.session.source._declaration,frames=stream,
                    native_result=projected['native_result'],hardware_control=hardware,maximum_frame_bytes=self._frame_bytes,
                    maximum_metadata_bytes=self.limits.maximum_metadata_bytes,maximum_metadata_nodes=self.limits.maximum_metadata_nodes,
                    maximum_total_frame_bytes=self._total_frame_bytes,deadline_ns=self.limits.deadline_ns)
            finally:stream.close()
            self._guard()
            need(report['captures_checked']==self.session._completed and (report['status']=='STOPPED') is self.session._full,
                 'family completeness/stop differs from actual collection')
            expected={tx+'.json' for tx in self._transactions}
            for kind in ('manifests','receipts','release-intents','release-receipts'):
                need(set(self.session.store._names(self.session.store._fds[kind]))==expected,
                     'all and only acknowledged Store transactions required')
            need(Counter(base.archive.canonical(r) for r in ledger['artifacts'])==Counter(base.archive.canonical(r) for r in self._artifacts),
                 'complete native artifact catalog differs from actual resolved custody')
            names={'s18-native-worker-entry.json','s18-native-session-ledger.json'}
            names.update(f's18-e{i}-{kind}.json' for i in range(self.session._completed) for kind in ('attempt','native-record'))
            need(set(os.listdir(self.session.waiting._preparation._root))==names,'native output namespace contains missing or unexpected artifacts')
            self._completion()
            # Recheck the small original native/parent records; never another raw pass.
            for name,reference in tuple(self._references.items()):self._read(Path(name),reference['size_bytes'],reference=reference)
            self.result=dict(schema_version=SCHEMA,scope=self.session.scope,status=report['status'],family=report,
                clock_evidence=self.session._clock_evidence,
                native_ledger_sha256=projected['native_ledger_sha256'],transactions=self._transactions,
                all_acknowledged_controls_revalidated=True,raw_analyses_performed=0,native_process_exit_verified=True,
                final_capture_custody_verified=True,final_family_complete=report['status']=='COMPLETE',**FLAGS)
            self._publish('terminal.json',self.result);return self.result
        except BaseException as error:
            self.failed=True
            self.result=dict(schema_version=SCHEMA,status='FAILED_PREFIX_RETAINED',failure=str(error)[:4096],
                final_capture_custody_verified=False,final_family_complete=False,**FLAGS)
            try:
                if (self.root/'reports').is_dir():
                    # The normal publisher requires a live preparation; preserve
                    # failure under the same frozen bounds without reopening work.
                    fd=os.open(self.root/'reports',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
                    try:capture._publish(self.root/'reports',fd,'failure.json',self.result,self.limits,self._namespace_guard)
                    finally:os.close(fd)
            except BaseException as publication:error.add_note('final failure publication also failed: '+str(publication))
            raise
