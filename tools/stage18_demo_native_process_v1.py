"""Sealed production demo worker preparation and owned pre-start observation.

No start-grant method or execution/readiness issuer exists here. The separate
fixed driver consumes the internal qualified-outer boundary; the outer must admit
the complete programme first. The worker cannot measure or touch hardware before a grant.
The qualified outer must authenticate image provenance; a hash binding alone does
not qualify an arbitrary executable.
"""
from functools import lru_cache
import fcntl
import json
import os
from pathlib import Path
import socket
import subprocess
import threading
import time

from jsonschema import Draft202012Validator
import stage18_demo_contract_v1 as contract
import stage18_demo_store_v1 as custody
import stage18_pilot_layout_v1 as layouts
import stage18_checkpoint_channel_v1 as wire
import stage18_demo_child_supervision_v1 as supervision

base=custody.prior.base
FLAGS=dict(execution_authority=False,measurement_authority=False,source_generation_authority=False,
           physical_qualification_verified=False,operational_window_started=False)
SCHEMA='cpu-prefetch-stage18-demo-native-process-prestart/1'
_SEALS=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo prestart: '+message)


def sha(value):return base.digest(base.archive.canonical(value))


def _copy(value,deadline):return wire.live.checkpoint._snapshot(value,64*1024**2,2000000,deadline)


@lru_cache(maxsize=1)
def _schema():
    raw=(contract.ROOT/'config/schemas/stage18-demo-native-worker-entry-v1.schema.json').read_bytes()
    need(len(raw)<=1024**2,'bounded fixed entry schema required')
    value=json.loads(raw);Draft202012Validator.check_schema(value);return value


def _validate(kind,value):
    schema=_schema();selected=dict(schema,**{'$ref':'#/$defs/'+kind});selected.pop('oneOf')
    error=next(Draft202012Validator(selected).iter_errors(value),None)
    need(error is None,'strict '+kind+' grammar differs'+(' at '+error.json_path if error else ''))


def _sealed(raw):
    writer=os.memfd_create('stage18-demo-fixed-input',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
    try:
        view=memoryview(raw)
        while view:
            count=os.write(writer,view);need(count>0,'sealed input made no progress');view=view[count:]
        fcntl.fcntl(writer,fcntl.F_ADD_SEALS,_SEALS)
        reader=os.open('/proc/self/fd/'+str(writer),os.O_RDONLY|os.O_CLOEXEC)
        return reader
    finally:os.close(writer)


class Preparation:
    """Fixed actual image/output/boot and prospective programme, no authority."""
    def __init__(self,*,image,source_revision,declaration,family_input,window,budgets,sink_limits,
                 family_id,namespace_id,output_root,library_path,deadline_ns):
        need(type(image) is layouts.runtime.ImageBinding,'actual executable image binding required')
        self._pid=os.getpid();self._thread=threading.get_ident();self._until=deadline_ns
        need(type(library_path) is str,'explicit loader path required')
        if library_path:
            for name in library_path.split(':'):
                path=base._path(name);mode=path.stat(follow_symlinks=False)
                need(path.is_dir() and not mode.st_mode&0o022,'protected explicit loader directories required')
        self._environment={'PATH':'/usr/bin:/bin','LC_ALL':'C'}
        if library_path:self._environment['LD_LIBRARY_PATH']=library_path
        self._environment_raw=base.archive.canonical(self._environment)
        self._image=image;self._closed=False;self._used=False;self._output_fd=None;self._last=0
        self._root=base._path(output_root);s=self._root.stat(follow_symlinks=False)
        import stat
        need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and s.st_mode&0o777==0o700
             and not list(self._root.iterdir()),'fresh private output namespace required')
        self._output=(s.st_dev,s.st_ino);self._boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
        self._image_epoch=None
        try:
            self._image_guard()
            self._output_fd=os.open(self._root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            declaration=layouts.inputs.verify(declaration,deadline_ns=deadline_ns)
            need(layouts._demo(declaration),'accepted demo declaration required')
            family_input=_copy(family_input,deadline_ns);window=_copy(window,deadline_ns)
            budgets=_copy(budgets,deadline_ns);sink_limits=_copy(sink_limits,deadline_ns)
            digest=sha(declaration);exact=sha(family_input)
            need(family_input['schema_version']=='cpu-prefetch-stage18-exact-demo-family-input/1'
                 and family_input['ceiling_request']['declaration_sha256']==digest,
                 'exact family/declaration differs')
            now=time.monotonic_ns()
            need(window['declaration_sha256']==digest and window['exact_request_sha256']==exact
                 and window['end_monotonic_ns']-window['start_monotonic_ns']==contract.CAP_NS
                 and window['start_monotonic_ns']<=now<deadline_ns<=window['end_monotonic_ns']
                 and 0<window['prospective_runtime_ns']<=window['end_monotonic_ns']-now,
                 'original prospective four-day window unavailable')
            output=dict(device=self._output[0],inode=self._output[1])
            scope=dict(session_id=window['session_id'],declaration_sha256=digest,exact_request_sha256=exact,
                source_bank_report_sha256=family_input['source_bank_report_sha256'],
                window_start_monotonic_ns=window['start_monotonic_ns'],window_end_monotonic_ns=window['end_monotonic_ns'])
            self._program=dict(schema_version='cpu-prefetch-stage18-native-program-scope/1',
                **{k:scope[k] for k in ('session_id','declaration_sha256','exact_request_sha256','source_bank_report_sha256')},
                source_revision=source_revision,worker_sha256=image.sha256,storage_policy_sha256=custody.Store.POLICY[1],
                governance_sha256=custody.Store.GOVERNANCE[1],namespace_id=namespace_id,family_id=family_id,
                requested_boot_id=self._boot,window_start_monotonic_ns=scope['window_start_monotonic_ns'],
                window_end_monotonic_ns=scope['window_end_monotonic_ns'],output_directory=output,
                budgets_sha256=sha(budgets),sink_limits_sha256=sha(sink_limits))
            _validate('program',self._program);scope['program_scope_sha256']=sha(self._program)
            self._scope=scope
            self._request=dict(schema_version='cpu-prefetch-stage18-native-worker-request/1',
                profile='STAGE18-DEMO360-ENCODED-NATIVE-WORKER-v1',source_revision=source_revision,
                worker_sha256=image.sha256,worker_size_bytes=image.size_bytes,synthetic_test_only=False,
                session=dict(family_input=family_input,declaration=declaration,scope=scope,window=window,
                    family_id=family_id,requested_boot_id=self._boot,budgets=budgets),
                custody=dict(store_scope_sha256='0'*64,storage_policy_sha256=custody.Store.POLICY[1],governance_sha256=custody.Store.GOVERNANCE[1]),
                sink_limits=sink_limits)
            _validate('request',self._request)
            self._raw=base.archive.canonical(self._request);self._program_raw=base.archive.canonical(self._program)
            self._guard()
        except BaseException:
            self.close();raise

    def _image_guard(self):
        image=self._image;path=base._path(image.path)
        need(path==image.path and 0<image.size_bytes<=256*1024**2,'canonical bounded image required')
        with path.open('rb') as f:
            info=os.fstat(f.fileno());base._regular(info);epoch=base.stamp(info)
            need(info.st_size==image.size_bytes and os.access(path,os.X_OK),'executable image extent/mode differs')
            digest=base.hashlib.sha256()
            while block:=f.read(1024**2):digest.update(block)
            need(digest.hexdigest()==image.sha256 and base.stamp(os.fstat(f.fileno()))==epoch
                 ==base.stamp(path.stat(follow_symlinks=False)),'actual image bytes/epoch changed')
        need(self._image_epoch is None or self._image_epoch==epoch,'owned image inode/epoch changed')
        self._image_epoch=epoch

    def _guard(self):
        need(not self._closed and os.getpid()==self._pid and threading.get_ident()==self._thread,
             'preparation is closed or belongs to another owner')
        now=time.monotonic_ns();need(self._last<=now<self._until,'original startup clock/deadline unavailable');self._last=now
        need(Path('/proc/sys/kernel/random/boot_id').read_text().strip()==self._boot,'actual boot changed')
        s=base._path(self._root).stat(follow_symlinks=False);held=os.fstat(self._output_fd)
        need((s.st_dev,s.st_ino)==self._output==(held.st_dev,held.st_ino) and s.st_mode&0o777==0o700,
             'actual output inode/mode changed')
        need(base.archive.canonical(self._environment)==self._environment_raw,'owned native environment changed')
        need(base.archive.canonical(self._request)==self._raw and base.archive.canonical(self._program)==self._program_raw,
             'owned programme metadata changed')

    @property
    def scope(self):self._guard();return _copy(self._scope,self._until)

    def spawn_waiting(self,*,store,execution_admission_sha256,issued_at_epoch_seconds,expires_at_epoch_seconds):
        """Spawn only to the authenticated waiting boundary; never send a grant."""
        self._guard();need(not self._used,'native preparation consumed; no retry');self._used=True
        need(type(store) is custody.Store,'actual demo Store required');store._guard()
        need(store.scope['binding_scope']==self._scope,'actual Store/programme scope differs')
        base.archive.sha(execution_admission_sha256)
        self._image_guard();need(not list(self._root.iterdir()),'output namespace ceased being empty')
        channels=[];fds=[];process=None;worker=None;lifetime=None
        try:
            for _ in range(3):channels.append(wire.create_channel())
            request=_copy(self._request,self._until);request['custody']['store_scope_sha256']=store.scope_sha256
            raw=base.archive.canonical(request);request_fd=_sealed(raw);fds.append(request_fd)
            context=dict(schema_version='cpu-prefetch-stage18-native-worker-context/1',request_sha256=base.digest(raw),
                execution_admission_sha256=execution_admission_sha256,readiness_scope='D463-DEMO360-SCOPED-READY-v1',
                issued_at_epoch_seconds=issued_at_epoch_seconds,expires_at_epoch_seconds=expires_at_epoch_seconds,
                boot_id=self._boot,output_directory=dict(device=self._output[0],inode=self._output[1]),
                channels=dict(source_descriptor=channels[0][1].fileno(),checkpoint_descriptor=channels[1][1].fileno(),
                    start_descriptor=channels[2][1].fileno(),controller_pid=self._pid),program_scope=self._program,
                startup_deadline_monotonic_ns=self._until,synthetic_test_only=False)
            _validate('request',request);_validate('context',context)
            context_raw=base.archive.canonical(context);context_fd=_sealed(context_raw);fds.append(context_fd)
            self._guard();self._image_guard()
            lifetime=supervision.Lifetime()
            process=lifetime.spawn([str(self._image.path),'--execute-stage18-demo360-v1','--request-fd',str(request_fd),
                '--context-fd',str(context_fd),'--output-dir-fd',str(self._output_fd),'--fixed-dispatch-end'],
                pass_fds=(request_fd,context_fd,self._output_fd,*[child.fileno() for _,child in channels]),
                environment=self._environment)
            for _,child in channels:child.close()
            while fds:os.close(fds.pop())
            worker=WaitingWorker(self,process,channels,request,context,context_raw,lifetime)
            worker.observe_waiting();return worker
        except BaseException as error:
            while fds:
                try:os.close(fds.pop())
                except BaseException as cleanup:error.add_note('prestart input close also failed: '+str(cleanup))
            for a,b in channels:
                for channel in (a,b):
                    try:channel.close()
                    except BaseException as cleanup:error.add_note('prestart channel close also failed: '+str(cleanup))
            if worker is not None:
                try:worker.close()
                except BaseException as cleanup:error.add_note('waiting worker cleanup also failed: '+str(cleanup))
                if worker.output is not None:error.add_note('prestart child rc='+str(worker.output['returncode'])+' stderr='+worker.output['stderr'][-2048:])
            elif lifetime is not None:
                try:lifetime.close(force_stop=True)
                except BaseException as cleanup:error.add_note('prestart child cleanup also failed: '+str(cleanup))
                if lifetime._result is not None:error.add_note('prestart child rc='+str(lifetime._result['returncode'])+' stderr='+lifetime._result['stderr'][-2048:])
            raise

    def close(self):
        if self._closed:return
        self._closed=True
        if self._output_fd is not None:
            fd=self._output_fd;self._output_fd=None;os.close(fd)

    def __enter__(self):self._guard();return self
    def __exit__(self,*exception):self.close();return False


class WaitingWorker:
    """Owned actual child before a grant; closing preserves its output evidence."""
    def __init__(self,preparation,process,channels,request,context,context_raw,lifetime):
        self._preparation=preparation;self.process=process;self._channels=channels;self._lifetime=lifetime
        self._request=request;self._context=context;self._context_raw=context_raw
        self._pid=os.getpid();self._closed=False;self._failed=False;self._entry_epoch=None;self._entry_raw=None
        self._grant_attempted=False;self._grant_sent=False
        self._worker=wire.PinnedWorker(process.pid);self.output=None

    def observe_waiting(self):
        need(not self._failed,'waiting observation failed; no retry')
        try:return self._observe_waiting()
        except BaseException:self._failed=True;raise

    def _observe_waiting(self):
        need(not self._grant_attempted,'waiting boundary consumed by start attempt')
        p=self._preparation;p._guard();need(not self._closed and os.getpid()==self._pid,'waiting owner is closed or foreign')
        path=p._root/'s18-native-worker-entry.json'
        while not path.exists():
            self._lifetime.drain();need(not self._lifetime.exited(),'native worker rejected before waiting entry')
            p._guard();time.sleep(.01)
        self._worker._alive();p._image_guard()
        need(base.stamp(os.stat('/proc/'+str(self.process.pid)+'/exe'))==p._image_epoch,
             'actual native executable inode differs')
        with path.open('rb') as stream:
            s=os.fstat(stream.fileno());base._regular(s);epoch=base.stamp(s)
            need(s.st_mode&0o777==0o400 and 0<s.st_size<=65536,'bounded immutable native entry required')
            raw=stream.read(65537)
            need(base.stamp(os.fstat(stream.fileno()))==epoch==base.stamp(path.stat(follow_symlinks=False)),
                 'native waiting entry changed')
        need(self._entry_epoch is None or self._entry_epoch==epoch and self._entry_raw==raw,'owned entry replaced')
        entry=base.archive.prior.parse_json(raw);_validate('entry',entry)
        expected=dict(profile=self._request['profile'],request_sha256=sha(self._request),context_sha256=base.digest(self._context_raw),
            program_scope_sha256=p._scope['program_scope_sha256'],execution_admission_sha256=self._context['execution_admission_sha256'],
            store_scope_sha256=self._request['custody']['store_scope_sha256'],source_revision=self._request['source_revision'],
            observed_worker_sha256=p._image.sha256,observed_worker_size_bytes=p._image.size_bytes,observed_boot_id=p._boot,
            observed_native_pid=self.process.pid,observed_controller_pid=self._pid,
            observed_output_directory=self._context['output_directory'],synthetic_test_only=False,waiting_for_parent_start_grant=True)
        need(all(type(entry[k]) is type(v) and entry[k]==v for k,v in expected.items()),'actual native waiting identity differs')
        need(set(os.listdir(p._output_fd))=={'s18-native-worker-entry.json'},'native published work before start grant')
        with open('/proc/'+str(self.process.pid)+'/environ','rb') as stream:environment=stream.read(65537)
        need(len(environment)<=65536 and environment.endswith(b'\0'),'bounded complete native environment required')
        rows=environment[:-1].split(b'\0')
        observed={key.decode():value.decode() for key,value in (row.split(b'=',1) for row in rows)}
        need(len(rows)==len(observed) and observed==p._environment,'actual native loader environment differs')
        self._lifetime.drain();need(not self._lifetime.exited(),'native exited at waiting boundary')
        self._entry_epoch=epoch;self._entry_raw=raw
        result=_copy(dict(schema_version=SCHEMA,entry=entry,observed_launch_environment_sha256=sha(observed),native_start_grant_sent=False,**FLAGS),p._until)
        schema=json.loads((contract.ROOT/'config/schemas/stage18-demo-native-process-prestart-v1.schema.json').read_bytes())
        need(next(Draft202012Validator(schema).iter_errors(result),None) is None,'strict prestart observation grammar differs')
        return result

    def close(self):
        if self._closed:return
        self._lifetime._identity() # Validate BEFORE changing sockets, pin or ownership.
        primary=None
        # Closing an unused grant socket sends EOF. This class constructs no grant.
        for a,b in self._channels:
            for channel in (a,b):
                try:channel.close()
                except BaseException as error:primary=primary or error
        try:self._lifetime.close(force_stop=self._failed or primary is not None)
        except BaseException as error:
            if primary is None:primary=error
            else:primary.add_note('mandatory native cleanup also failed: '+str(error))
        finally:
            if self._lifetime._result is not None:
                self.output=dict(self._lifetime._result,native_start_grant_sent=self._grant_sent,
                    native_start_grant_attempted=self._grant_attempted,**FLAGS)
            if self._lifetime._closed:
                self._worker.close();self._closed=True
        if primary is not None:raise primary

    def __enter__(self):self.observe_waiting();return self
    def __exit__(self,kind,error,traceback):
        if error is not None:self._failed=True
        try:self.close()
        except BaseException as cleanup:
            if error is None:raise
            error.add_note('mandatory native cleanup also failed: '+str(cleanup))
        return False
