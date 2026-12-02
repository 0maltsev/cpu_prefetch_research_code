"""D482 fixed demo platform ownership and supervised recovery, not admission.

No CLI, measurement entry, retry, arbitrary control/backend or recovery path.
Only the qualified outer may prepare this after its full ETA/window/resource gates.
"""
from functools import lru_cache
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import select
import shlex
import stat
import subprocess
import sys
import threading
import time

from jsonschema import Draft202012Validator

import stage18_demo_isolation_v1 as isolation
import stage17_locked_compaction_guard_v1 as original
import stage17_s180_environment_v1 as devices
import stage17_process_group_supervisor_v3 as processes

records=isolation.records
runtime=isolation.native.layouts.runtime
POLICY='config/stage18/approved-demo-platform-d482-v1.json'
POLICY_SHA='76084ef6830fefb3725b6de55ae26824d18056d7bd65beffe2f0defd6f48692f'
ROOT=isolation.EVIDENCE.parent/'platform'
UNIT='cpu-prefetch-stage18-demo-operator-01.service'
RECOVERY_SCRIPT=Path('/run/cpu-prefetch-stage18-demo-operator-01/stop_post.py')
MASK_ROOT=Path('/run/systemd/system')
PYTHON=Path('/usr/bin/python3.14')
LIMIT=1024**2
CPUS=(0,1,8)
ROLES=('near','far','q15','native')
MONITOR=dict(path=str(original.CONTROL),byte_capacity=32,chunk_bytes=32,max_data_reads=2,requested=[True]*6)
FLAGS=dict(execution_authority=False,measurement_authority=False,physical_qualification_verified=False,
           source_generation_authority=False,operational_exit_verified=False)
_TOKEN=object()


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo platform: '+message)


def _root():need(os.geteuid()==0,'root platform operator required')


def _read(path,maximum=LIMIT):
    with records.open_regular(path) as stream:
        s=os.fstat(stream.fileno());epoch=records.file_stamp(s);raw=stream.read(maximum+1)
        need(s.st_uid==os.geteuid() and s.st_nlink==1 and not s.st_mode&0o022 and len(raw)<=maximum
             and records.file_stamp(os.fstat(stream.fileno()))==epoch
             ==records.file_stamp(Path(path).stat(follow_symlinks=False)),'protected bounded stable record required')
    return raw


def _save(path,value):
    raw=records.canonical(value);need(len(raw)<=LIMIT,'bounded recovery metadata required')
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o400)
    try:
        view=memoryview(raw)
        while view:
            count=os.write(fd,view);need(count>0,'short recovery record write');view=view[count:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(Path(path).parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(fd)
    finally:os.close(fd)


def _identity(path):
    need(not Path(path).is_symlink(),'identity path is a symlink')
    s=Path(path).stat();return [s.st_dev,s.st_ino]


@lru_cache(maxsize=1)
def _schema():
    value=json.loads((isolation.contract.ROOT/'config/schemas/stage18-demo-platform-v1.schema.json').read_bytes())
    Draft202012Validator.check_schema(value);return value


def _validate(kind,value):
    schema=_schema();selected={'$schema':schema['$schema'],'$defs':schema['$defs'],'$ref':'#/$defs/'+kind}
    need(next(Draft202012Validator(selected).iter_errors(value),None) is None,'strict '+kind+' grammar differs')


@lru_cache(maxsize=1)
def _policy():
    raw=(isolation.contract.ROOT/POLICY).read_bytes()
    need(len(raw)==2188 and hashlib.sha256(raw).hexdigest()==POLICY_SHA,'accepted D482 selector differs')
    value=json.loads(raw);policy_raw=raw
    for key in ('accepted_demo','proposal','machine_proposal','owner_acceptance','accepted_amendment'):
        b=value[key];raw=(isolation.contract.ROOT/b['path']).read_bytes()
        need(len(raw)==b['size_bytes'] and hashlib.sha256(raw).hexdigest()==b['sha256'],'accepted D482 predecessor differs')
    need(value['requested_control_value']==0 and value['requested_control_path']==MONITOR['path']
         and value['scope']=='SINGLE_D463_D464_V2_EXPLORATORY_DEMO360_FAMILY','closed accepted platform regime required')
    need(all(value[k] is False for k in ('execution_authority','measurement_authority','source_generation_authority',
         'empirical_qualification_authority','operational_window_start_authority','storage_release_authority',
         'automatic_retry','extension_or_topup','full_qhcb8_authority','stage17_rerun_authority')),'method supplies no execution authority')
    need(value['implementation_authority'] is value['software_qualification_authority'] is True,'accepted implementation required')
    return policy_raw


def monitored_family(family):
    """Prospective copy only: recompute exact layouts/hash/budgets after this."""
    _policy();value=records.parse_json(records.canonical(family))
    need(value['schema_version']=='cpu-prefetch-stage18-exact-demo-family-input/1'
         and len(value['ceiling_request']['captures'])==360,'complete exact demo shape required')
    for row in value['ceiling_request']['captures']:
        entries=row['monitoring']['environment_sources'];found=[e for e in entries if e['path']==MONITOR['path']]
        need(not found or found==[MONITOR],'changed or duplicate phase control source')
        if not found:entries.append(json.loads(records.canonical(MONITOR)))
    return value


def _membership(pid):
    rows=Path(f'/proc/{pid}/cgroup').read_text().splitlines()
    need(len(rows)==1 and rows[0].startswith('0::'),'actual unified cgroup membership required')
    return rows[0][3:]


def _live_start(pid):
    try:raw=Path(f'/proc/{pid}/stat').read_text().rsplit(')',1)[1].split()
    except (FileNotFoundError,ProcessLookupError):return None
    need(len(raw)>=20,'complete process identity required')
    return None if raw[0] in ('Z','X','x') else int(raw[19])


def _ticks(pid):
    value=_live_start(pid);need(value is not None,'owner is not live');return value


def _systemctl(*args,deadline):
    isolation._before(deadline)
    p=subprocess.run(['/usr/bin/systemctl',*args],stdin=subprocess.DEVNULL,capture_output=True,
        timeout=max(.001,min(120,(deadline-time.monotonic_ns())/10**9)),check=False,
        env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
    isolation._before(deadline)
    need(p.returncode==0 and len(p.stdout)<=65536 and len(p.stderr)<=65536,'fixed bounded systemd operation failed')
    return p.stdout.decode().strip()


def _unit(deadline):
    raw=_systemctl('show',UNIT,'--property=MainPID,ControlPID,ControlGroup,KillMode,SendSIGKILL,ExecStopPost,NeedDaemonReload,TimeoutStopUSec,Environment,EnvironmentFiles',deadline=deadline)
    return dict(line.split('=',1) for line in raw.splitlines())


def stop_post_script():
    return (b'from pathlib import Path\nimport sys\n'
            b'sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))\n'
            b'from stage18_demo_platform_v1 import recover\n'
            b'if __name__ == "__main__":\n    recover()\n')


def _script(image):
    need(type(image) is runtime.ImageBinding and image.path==RECOVERY_SCRIPT,'fixed bound recovery script required')
    raw=_read(image.path)
    need(raw==stop_post_script() and len(raw)==image.size_bytes and hashlib.sha256(raw).hexdigest()==image.sha256,
         'exact recovery script bytes required')


def _dependency_sources():
    """The active qualified package supplies the expected relocation bytes."""
    root=isolation.contract.ROOT;tools=root/'tools';paths={tools/'stage17_recovery_isolation_core_v1.py'}
    for module in list(sys.modules.values()):
        name=getattr(module,'__file__',None)
        if name:
            path=Path(name).resolve()
            if path.is_relative_to(tools) and path.suffix=='.py':paths.add(path)
    policy=json.loads(_policy())
    paths.add(root/POLICY)
    for key in ('accepted_demo','proposal','machine_proposal','owner_acceptance','accepted_amendment'):
        paths.add(root/policy[key]['path'])
    paths.update(root/'config/schemas'/name for name in ('stage18-demo-platform-v1.schema.json','stage18-demo-isolation-restoration-v1.schema.json'))
    need(len(paths)<=512,'bounded recovery dependency closure required')
    return sorted(paths)


def _recovery_dependencies():
    root=isolation.contract.ROOT;target=RECOVERY_SCRIPT.parent;bindings=[]
    for source in _dependency_sources():
        expected=_read(source);path=target/source.relative_to(root);raw=_read(path)
        need(raw==expected,'staged recovery dependency missing or differs: '+str(path))
        bindings.append(dict(path=str(path),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                             file_epoch=list(records.file_stamp(path.stat(follow_symlinks=False)))))
    return bindings,_import_namespace(target,[Path(b['path']) for b in bindings]+[RECOVERY_SCRIPT])


def _import_namespace(root,files):
    # Do not let an unverified package, source/bytecode module, or __pycache__
    # take precedence over a verified .py file during ordinary Python import.
    expected={root:set()}
    for path in files:
        parts=path.relative_to(root).parts;parent=root
        for index,name in enumerate(parts):
            expected.setdefault(parent,set()).add(name)
            if index<len(parts)-1:parent=parent/name
    _namespace_ancestors(root)
    directories=[]
    for path,names in sorted(expected.items()):
        s=path.stat(follow_symlinks=False)
        need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o022
             and set(os.listdir(path))==names,'unprotected or shadowed recovery import namespace')
        directories.append(dict(path=str(path),file_epoch=list(records.file_stamp(s)),entries=sorted(names)))
    return directories


def _namespace_ancestors(root):
    for ancestor in root.parents:
        s=ancestor.stat(follow_symlinks=False)
        need(stat.S_ISDIR(s.st_mode) and s.st_uid in (0,os.geteuid())
             and (not s.st_mode&0o022 or s.st_uid==0 and s.st_mode&stat.S_ISVTX),
             'unprotected recovery namespace ancestor')


def _dependencies_unchanged(bindings,directories,*,rehash=False):
    for row in directories:
        path=Path(row['path']);s=path.stat(follow_symlinks=False)
        need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o022
             and list(records.file_stamp(s))==row['file_epoch'] and sorted(os.listdir(path))==row['entries'],
             'protected recovery import namespace changed')
    for row in bindings:
        path=Path(row['path']);s=path.stat(follow_symlinks=False)
        need(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o022 and s.st_nlink==1
             and list(records.file_stamp(s))==row['file_epoch'],'protected recovery dependency epoch changed')
        if rehash:
            raw=_read(path);need(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],
                                'recovery dependency bytes changed')


class _Supervision:
    def __init__(self,token,*,script,deadline,bindings,directories):
        need(token is _TOKEN,'actual service verification required')
        self.script=script;self.identity=_identity(script.path);self.pid=os.getpid();self.deadline=deadline
        self.bindings=bindings;self.directories=directories
        self._bindings_raw=records.canonical(dict(files=bindings,directories=directories))

    def check(self,*,cleanup=False):
        need(os.getpid()==self.pid and _membership(self.pid)=='/'+UNIT,'original root service/controller required')
        need(_identity(self.script.path)==self.identity,'recovery script inode changed');_script(self.script)
        need(records.canonical(dict(files=self.bindings,directories=self.directories))==self._bindings_raw,'owned dependency bindings changed')
        _dependencies_unchanged(self.bindings,self.directories)
        if not cleanup:isolation._before(self.deadline)


def verify_supervision(*,recovery_script,deadline_ns):
    _policy();_root();_script(recovery_script)
    props=_unit(deadline_ns)
    need(props.get('MainPID')==str(os.getpid()) and props.get('ControlGroup')=='/'+UNIT
         and _membership(os.getpid())=='/'+UNIT and props.get('KillMode')=='control-group'
         and props.get('SendSIGKILL')=='yes' and props.get('NeedDaemonReload')=='no','actual supervised demo service differs')
    command=props.get('ExecStopPost','')
    need(command.count('argv[]=')==1 and command.split('argv[]=',1)[1].split(' ;',1)[0]
         ==' '.join((str(PYTHON),'-B',str(RECOVERY_SCRIPT))),'one fixed loaded stop-post command required')
    fields=[s.strip().strip('{} ').strip() for s in command.split(';')]
    need(fields.count('path='+str(PYTHON))==1 and fields.count('ignore_errors=no')==1,
         'actual recovery executable and failure semantics differ')
    need(props.get('TimeoutStopUSec') in ('4min','240s','240000000us'),'fixed finite 240-second stop-post reserve required')
    env=dict(s.split('=',1) for s in shlex.split(props.get('Environment','')))
    need(not props.get('EnvironmentFiles') and not env.get('LD_PRELOAD') and not env.get('LD_AUDIT')
         and not any(k.startswith('PYTHON') and k not in ('PYTHONPATH','PYTHONHOME','PYTHONDONTWRITEBYTECODE') for k in env)
         and all(env.get(k)==os.environ.get(k) for k in ('PYTHONPATH','LD_LIBRARY_PATH','PYTHONHOME')),
         'loaded recovery interpreter environment differs')
    need(Path(sys.executable).resolve()==PYTHON.resolve(),'actual controller/recovery interpreter differs')
    files,directories=_recovery_dependencies()
    return _Supervision(_TOKEN,script=recovery_script,deadline=deadline_ns,bindings=files,directories=directories)


class _Control(original.LinuxControl):
    def __init__(self):self.identity=_identity(original.CONTROL)

    def read(self):
        fd=os.open(original.CONTROL,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            s=os.fstat(fd);raw=os.read(fd,33)
            need(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid() and s.st_nlink==1 and not s.st_mode&0o022
                 and [s.st_dev,s.st_ino]==self.identity==_identity(original.CONTROL),'actual fixed control identity differs')
            need(len(raw)<=32 and os.read(fd,1)==b'' and raw.strip() in (b'0',b'1'),'bounded supported actual control required')
            return int(raw.strip())
        finally:os.close(fd)

    def write(self,value):
        need(type(value) is int and value in (0,1),'fixed control value required')
        fd=os.open(original.CONTROL,os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            s=os.fstat(fd);need([s.st_dev,s.st_ino]==self.identity==_identity(original.CONTROL),'control changed before write')
            need(os.write(fd,(str(value)+'\n').encode())==2,'complete fixed control write required')
        finally:os.close(fd)


class _Lease(original.Guard):
    def __init__(self,owner_sha,deadline,lease_identity,control_identity):
        super().__init__(ROOT/'guard',deadline_ns=deadline,control=_Control(),lease=original.LEASE)
        self.owner_sha=owner_sha;self.identity=tuple(lease_identity)
        need(self.control.identity==control_identity,'original control inode changed before lease entry')

    def _identity_check(self):
        s=os.fstat(self.fd)
        need(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid() and s.st_nlink==1 and not s.st_mode&0o022
             and (s.st_dev,s.st_ino)==self.identity==tuple(_identity(self.lease)),
             'original protected lease inode changed')

    def lock(self):
        # Never create a replacement after the separately observed existing
        # lease vanished. Identity is verified before any intent/control write.
        self.fd=os.open(self.lease,os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            fcntl.flock(self.fd,fcntl.LOCK_EX|fcntl.LOCK_NB);self._identity_check()
        except BaseException:self.unlock();raise

    def set_lease(self,value):
        self._identity_check();return super().set_lease(value)

    def verify(self):
        self._identity_check();return super().verify()

    def restore(self):
        self._identity_check();result=super().restore();self._identity_check();return result

    def __enter__(self):
        # The base context unwinds only its sysctl and clears its lease when
        # setup fails. Here OS/MSR restoration must precede that clearance.
        isolation._before(self.deadline_ns);self.lock()
        need(self.lease_record() is None,'unrestored prior lease; explicit recovery required')
        self.root.mkdir(mode=0o700)
        intent=dict(schema_version='cpu-prefetch-locked-compaction-intent/1',boot_id=self.control.boot(),
            control_path=str(original.CONTROL),requested_value=0,observed_prestate=self.control.read(),
            deadline_monotonic_ns=self.deadline_ns,supervisor_pid=os.getpid(),experiment_authority=False)
        original.publish(self.root/'intent.json',intent);self.intent=intent
        self.set_lease(self.expected_lease())
        if intent['observed_prestate']!=0:self.control.write(0)
        observed=self.verify();original.publish(self.root/'prepared.json',dict(**observed,boot_id=intent['boot_id']))
        return self

    def __exit__(self,*exception):
        self.unlock() # no independent control restoration outside the platform owner

    def expected_lease(self):
        return dict(super().expected_lease(),scope='D482-DEMO360-v1',owner_sha256=self.owner_sha)


def _hardware():
    rows=[]
    for cpu in CPUS:
        fd,identity=devices._open_msr(cpu)
        try:rows.append(dict(cpu=cpu,value=devices._read_msr(fd),device=list(identity)))
        finally:os.close(fd)
    return rows


def _lease_identity():
    with records.open_regular(original.LEASE) as stream:
        s=os.fstat(stream.fileno())
        need(s.st_uid==os.geteuid() and s.st_nlink==1 and not s.st_mode&0o022,'protected original lease required')
        need([s.st_dev,s.st_ino]==_identity(original.LEASE),'lease inode changed')
        return [s.st_dev,s.st_ino]


def _validate_owner(value):
    isolation.base._fields(value,('schema_version','binding_scope','policy_sha256','pid','start_ticks','boot_id',
        'preparation','affinity','hardware','images','lease_identity','control_identity','control_prestate','supervision_script','recovery_dependencies','recovery_directories',*FLAGS))
    need(value['schema_version']=='cpu-prefetch-stage18-demo-platform-owner/1' and value['policy_sha256']==POLICY_SHA,
         'closed accepted demo owner required')
    records.uint(value['pid'],'owner PID',positive=True);records.uint(value['start_ticks'],'owner start',positive=True)
    scope=value['binding_scope'];isolation.base._fields(scope,isolation.base.SCOPE_FIELDS)
    need(scope['window_end_monotonic_ns']-scope['window_start_monotonic_ns']==isolation.contract.CAP_NS,
         'original four-day owner required')
    for key in scope:
        if key.endswith('_sha256'):records.sha(scope[key],key)
    need(all(value[k] is False for k in FLAGS),'owner is not execution or physical authority')
    pre=value['preparation'];config=pre['operator_config']
    need(pre['partition_path']==str(isolation.CG) and pre['operator_script_sha256']==isolation.CORE_SHA
         and config['unit_name']==isolation.UNIT and config['evidence_root']==str(isolation.EVIDENCE)
         and pre['boot_id']==config['boot_id']==value['boot_id'],'fixed isolation/boot differs')
    need([r['cpu'] for r in value['hardware']]==list(CPUS) and set(value['images'])==set(ROLES),'complete hardware/image family required')
    for row in value['hardware']:
        isolation.base._fields(row,('cpu','value','device'));records.uint(row['value'],'full MSR')
        need(type(row['device']) is list and len(row['device'])==3,'actual device identity required')
        for n in row['device']:records.uint(n,'device identity')
    for role,row in value['images'].items():
        isolation.base._fields(row,('path','sha256','size_bytes'));records.sha(row['sha256'],'worker image')
        need(0<records.uint(row['size_bytes'],'worker extent')<=256*1024**2
             and Path(row['path']).is_absolute(),'bounded explicit worker image required')
    need(type(value['control_prestate']) is int and value['control_prestate'] in (0,1),'observed original control required')
    _validate('owner',value)


def _live_workers(owner,raw,stack):
    """Check every recorded witness, including workers that left the partition."""
    active={}
    for role in ROLES:
        path=ROOT/('worker-'+role+'.json')
        if not path.exists():continue
        w=records.parse_json(_read(path,4096));_validate('witness',w);image=owner['images'][role]
        need(w==dict(role=role,pid=w['pid'],start_ticks=w['start_ticks'],sha256=image['sha256'],size_bytes=image['size_bytes'],
                     scope_sha256=hashlib.sha256(raw).hexdigest(),boot_id=owner['boot_id']),'recorded worker witness differs')
        if _live_start(w['pid'])!=w['start_ticks']:continue # dead or reused foreign PID: never signal it
        need(_membership(w['pid'])=='/'+isolation.UNIT+'/reserved','recorded live worker escaped original partition')
        worker=isolation.native.wire.PinnedWorker(w['pid']);stack.callback(worker.close)
        need(worker.start_ticks==w['start_ticks'] and worker.pid not in active,'recorded worker identity is ambiguous')
        with open(f'/proc/{worker.pid}/exe','rb') as stream:
            need(os.fstat(stream.fileno()).st_size==image['size_bytes'] and
                 hashlib.file_digest(stream,'sha256').hexdigest()==image['sha256'],'recorded live worker image differs')
        worker._alive();active[worker.pid]=worker
    return active


def _workers_exited(active):
    for worker in active.values():
        poll=select.poll();poll.register(worker.descriptor,select.POLLIN)
        events=poll.poll(0)
        need(events and all(flags&select.POLLIN and not flags&(select.POLLERR|select.POLLNVAL) for _,flags in events),
             'recorded native worker still live after supervised stop')


def _empty(owner):
    need(_identity(isolation.CG)==owner['preparation']['prestate']['partition_identity']
         and (isolation.CG/'cgroup.procs').read_text().strip()==''
         and 'populated 0' in (isolation.CG/'cgroup.events').read_text().splitlines(),'native partition is live or replaced')
    model=processes.ProcfsIdentityModel();model.verify_stable()
    need(not model.direct_children(),'owned descendants remain before restoration')


def _restore_hardware(owner,deadline):
    rows=[];errors=[]
    for expected in reversed(owner['hardware']):
        fd=None;row=dict(cpu=expected['cpu'],expected_value=expected['value'],verified=False)
        try:
            isolation._before(deadline);need(isolation._boot()==owner['boot_id'],'recovery boot changed')
            fd,identity=devices._open_msr(expected['cpu'],True)
            need(list(identity)==expected['device'],'original MSR device changed')
            current=devices._read_msr(fd)
            need((current^expected['value'])&~15==0,'unrelated MSR bits changed; do not overwrite')
            if current!=expected['value']:
                need(os.pwrite(fd,expected['value'].to_bytes(8,'little'),0x1a4)==8,'complete original MSR write required')
            row['observed_value']=devices._read_msr(fd);row['verified']=row['observed_value']==expected['value']
            need(row['verified'],'original MSR restoration readback differs')
        except BaseException as error:errors.append(str(error))
        finally:
            if fd is not None:os.close(fd)
            rows.append(row)
    return rows,errors


def _restored_readbacks(owner,deadline):
    isolation._before(deadline)
    need(isolation._boot()==owner['boot_id'],'restored boot changed')
    need(not os.path.lexists(isolation.CG.parent),'owned isolation unit remains')
    need(_hardware()==owner['hardware'],'actual original hardware changed')
    core=isolation._load_core();core.configure(owner['preparation'])
    core.command=lambda *args:_systemctl(*args[1:],deadline=deadline) if args and args[0]=='systemctl' else need(False,'fixed readback command required')
    need(core.root_state()==owner['preparation']['prestate']['root'],'original root CPU state differs')
    for name,row in owner['preparation']['prestate']['maintenance_before'].items():
        isolation._before(deadline)
        actual=core.systemd_state(name)
        need(actual['UnitFileState']==row['UnitFileState'] and
             (name not in core.TIMER_SERVICES or actual['ActiveState']==row['ActiveState']),'original maintenance state differs')
    isolation._before(deadline)


def _remaining_os_restore(core,state):
    """Resume only steps independently observed complete; preserve the capsule."""
    remaining=records.parse_json(records.canonical(state));completed=[]
    for name,identity in state.get('owned_masks',{}).items():
        path=MASK_ROOT/name
        if os.path.lexists(path):
            need(core.mask_identity(path)==identity,'remaining owned mask was replaced')
            continue
        actual=core.systemd_state(name);expected=state['maintenance_before'][name]
        need(actual['UnitFileState']==expected['UnitFileState'],'missing owned mask has not restored original enablement')
        del remaining['owned_masks'][name];completed.append(dict(unit=name,observed_enablement=actual['UnitFileState']))
    return remaining,completed


class Platform:
    def __init__(self,token,*,owner,raw,guard,environment,supervision):
        need(token is _TOKEN,'only actual preparation constructs platform ownership')
        self.owner=owner;self.raw=raw;self.guard=guard;self.environment=environment;self.supervision=supervision
        self.pid=os.getpid();self.thread=threading.get_ident();self.failed=False;self.closed=False;self._restoration=None

    def _ownership(self,*,cleanup=False):
        need(not self.closed and self.pid==os.getpid() and self.thread==threading.get_ident(),'original live platform owner required')
        need(_read(ROOT/'owner.json')==self.raw==records.canonical(self.owner),'owned recovery capsule changed')
        need(isolation._boot()==self.owner['boot_id'] and _lease_identity()==self.owner['lease_identity']
             ==[os.fstat(self.guard.fd).st_dev,os.fstat(self.guard.fd).st_ino],'original boot/lease changed')
        need(self.guard.control.identity==self.owner['control_identity'],'original control identity changed')
        self.supervision.check(cleanup=cleanup)

    def check(self,*,boundary,ordinal=None):
        need(not self.failed,'platform failed; no automatic retry')
        try:
            need(boundary in ('ADMISSION','FAMILY_ENTRY','AFTER_CAPTURE','BEFORE_RELEASE','BEFORE_ACK','FINAL'),'fixed guard boundary required')
            need(ordinal is None or type(ordinal) is int and 0<=ordinal<360,'demo capture ordinal differs')
            self._ownership();observed=self.guard.verify()
            result=dict(policy_sha256=POLICY_SHA,owner_sha256=hashlib.sha256(self.raw).hexdigest(),
                boundary=boundary,execution_ordinal=ordinal,boot_id=self.owner['boot_id'],observed_monotonic_ns=time.monotonic_ns(),**observed,**FLAGS)
            _validate('observation',result);return result
        except BaseException as error:
            self.failed=True
            try:_save(ROOT/'failure.json',dict(error=str(error)[:4096],boundary=boundary,execution_ordinal=ordinal,**FLAGS))
            except BaseException as evidence:error.add_note('failure record: '+str(evidence))
            raise

    def register_worker(self,worker,*,role):
        try:return self._register_worker(worker,role=role)
        except BaseException:self.failed=True;raise

    def _register_worker(self,worker,*,role):
        need(type(worker) is isolation.native.wire.PinnedWorker and role in ROLES,'actual pinned qualification/native worker required')
        self.check(boundary='FAMILY_ENTRY');worker._alive()
        need(_membership(worker.pid)=='/'+isolation.UNIT+'/reserved','worker outside original partition')
        image=self.owner['images'][role]
        with open(f'/proc/{worker.pid}/exe','rb') as stream:
            need(os.fstat(stream.fileno()).st_size==image['size_bytes'] and
                 hashlib.file_digest(stream,'sha256').hexdigest()==image['sha256'],'actual worker image differs')
        worker._alive()
        witness=dict(role=role,pid=worker.pid,start_ticks=worker.start_ticks,
            sha256=image['sha256'],size_bytes=image['size_bytes'],scope_sha256=hashlib.sha256(self.raw).hexdigest(),boot_id=self.owner['boot_id'])
        _validate('witness',witness);_save(ROOT/('worker-'+role+'.json'),witness)

    def restore(self):
        self._ownership(cleanup=True);deadline=time.monotonic_ns()+isolation.STOP_NS;errors=[];hardware=[];os_proof=None;control=None
        try:
            _empty(self.owner)
            with ExitStack() as stack:need(not _live_workers(self.owner,self.raw,stack),'recorded native workers remain before restoration')
            hardware,issues=_restore_hardware(self.owner,deadline);errors.extend(issues)
            try:os_proof=self.environment.restore()
            except BaseException as error:errors.append(str(error))
            need(not errors and len(hardware)==3 and all(r['verified'] for r in hardware)
                 and os_proof is not None and os_proof['errors']==[],
                 'independent platform restoration incomplete; leave lease occupied')
            _save(ROOT/'normal-platform.json',dict(owner_sha256=hashlib.sha256(self.raw).hexdigest(),hardware=hardware,isolation=os_proof,**FLAGS))
            control=self.guard.restore()
        except BaseException as error:errors.append(str(error))
        finally:self.guard.unlock();self.closed=True
        result=dict(schema_version='cpu-prefetch-stage18-demo-platform-restoration/1',hardware=hardware,isolation=os_proof,
                    compaction=control,errors=errors,compaction_restoration_verified=control is not None and control['verified'] is True,**FLAGS)
        self._restoration=records.canonical(result);_save(ROOT/'normal-restoration.json',result);_validate('restoration',result)
        need(not errors and result['compaction_restoration_verified'],'platform restoration failed; retained lease remains quarantined')
        return result


def prepare(*,environment_owner,supervision,family_input,images):
    _policy();need(type(environment_owner) is isolation.Isolation and type(supervision) is _Supervision,
                   'actual isolation and verified supervised recovery required')
    _root();supervision.check();environment_owner.observe_idle()
    scope=json.loads(environment_owner._scope_raw)
    need(monitored_family(family_input)==family_input and isolation.native.sha(family_input)==scope['exact_request_sha256'],
         'matching exact family with independent phase control readbacks required')
    need(type(images) is dict and set(images)==set(ROLES) and all(type(v) is runtime.ImageBinding for v in images.values()),
         'exact qualified worker images required')
    need(ROOT.parent.resolve(strict=True)==ROOT.parent,'canonical existing platform parent required')
    owner=dict(schema_version='cpu-prefetch-stage18-demo-platform-owner/1',binding_scope=scope,policy_sha256=POLICY_SHA,
        pid=os.getpid(),start_ticks=_ticks(os.getpid()),boot_id=isolation._boot(),preparation=json.loads(environment_owner._pre_raw),
        affinity=sorted(environment_owner._affinity),hardware=_hardware(),lease_identity=_lease_identity(),
        control_identity=_identity(original.CONTROL),control_prestate=_Control().read(),
        images={k:dict(path=str(v.path),sha256=v.sha256,size_bytes=v.size_bytes) for k,v in images.items()},
        supervision_script=dict(path=str(supervision.script.path),sha256=supervision.script.sha256,size_bytes=supervision.script.size_bytes),
        recovery_dependencies=supervision.bindings,recovery_directories=supervision.directories,**FLAGS)
    _validate_owner(owner);ROOT.mkdir(mode=0o700);_save(ROOT/'owner.json',owner);raw=_read(ROOT/'owner.json')
    guard=_Lease(hashlib.sha256(raw).hexdigest(),scope['window_end_monotonic_ns'],owner['lease_identity'],owner['control_identity'])
    platform=Platform(_TOKEN,owner=owner,raw=raw,guard=guard,environment=environment_owner,supervision=supervision)
    try:
        guard.__enter__()
        need(guard.intent['observed_prestate']==owner['control_prestate'],'control changed during guarded preparation')
        platform.check(boundary='ADMISSION');return platform
    except BaseException as error:
        try:
            if guard.fd is not None and guard.intent is not None and guard.lease_record()==guard.expected_lease():
                platform.restore()
        except BaseException as cleanup:error.add_note('platform preparation cleanup: '+str(cleanup))
        finally:guard.unlock()
        raise


def _recover(owner,raw,deadline):
    _validate_owner(owner);need(raw==records.canonical(owner),'original recovery owner bytes required')
    need(owner['boot_id']==isolation._boot() and owner['lease_identity']==_lease_identity(),'recovery boot/lease differs')
    live=_live_start(owner['pid'])==owner['start_ticks']
    need(not live,'original platform owner remains live')
    guard=_Lease(hashlib.sha256(raw).hexdigest(),0,owner['lease_identity'],owner['control_identity'])
    need(guard.control.identity==owner['control_identity'],'original control inode changed before recovery')
    guard.intent=records.parse_json(_read(ROOT/'guard/intent.json',4096));guard.lock()
    with ExitStack() as stack:
      try:
        active=_live_workers(owner,raw,stack)
        lease=guard.lease_record()
        if lease is None:
            need(not active,'recorded native workers remain after reported restoration')
            _restored_readbacks(owner,deadline);return guard.restore()
        need(lease==guard.expected_lease(),'foreign, partial or changed lease; do not restore')
        pre=owner['preparation'];core=isolation._load_core();core.configure(pre)
        core.command=lambda *args:_systemctl(*args[1:],deadline=deadline) if args and args[0]=='systemctl' else need(False,'fixed recovery command required')
        if isolation.CG.parent.exists():
            need(core.identity(isolation.CG.parent)==pre['prestate']['unit_identity']
                 and str(_ticks(pre['prestate']['keeper_pid']))==str(pre['prestate']['keeper_start_ticks'])
                 and (isolation.CG.parent/'cgroup.procs').read_text().strip()==''
                 and (isolation.CG.parent/'supervisor/cgroup.procs').read_text().strip()==str(pre['prestate']['keeper_pid']),
                 'original isolation unit/keeper differs')
            need({p.name for p in isolation.CG.parent.iterdir() if p.is_dir()}==
                 ({'supervisor','reserved'} if isolation.CG.exists() else {'supervisor'}),'unexpected owned unit subtree')
            pids=[]
            if isolation.CG.exists():
                need(_identity(isolation.CG)==pre['prestate']['partition_identity'],'native partition replaced')
                pids=[int(s) for s in (isolation.CG/'cgroup.procs').read_text().split()]
            need(set(pids)==set(active),'unknown or reused native task; leave guard occupied')
            _systemctl('stop',isolation.UNIT,deadline=deadline)
        need(not isolation.CG.parent.exists(),'workers remain after supervised stop')
        _workers_exited(active)
        model=processes.ProcfsIdentityModel();model.verify_stable();need(not model.direct_children(),'recovery descendants remain')
        recovery=ROOT/'recovery';recovery.mkdir(mode=0o700);core.Q=recovery/'isolation';core.Q.mkdir(mode=0o700)
        hardware,errors=_restore_hardware(owner,deadline)
        remaining,completed=_remaining_os_restore(core,pre['prestate'])
        _save(recovery/'os-resume.json',dict(original_owner_sha256=hashlib.sha256(raw).hexdigest(),
            already_completed_mask_removals=completed,remaining_prestate_sha256=hashlib.sha256(records.canonical(remaining)).hexdigest(),**FLAGS))
        core.restore(remaining);_restored_readbacks(owner,deadline)
        need(not errors and all(row['verified'] for row in hardware),'independent hardware restoration incomplete')
        _save(recovery/'platform.json',dict(hardware=hardware,original_owner_dead=True,**FLAGS))
        control=guard.restore();_save(recovery/'completion.json',dict(compaction=control,original_owner_dead=True,**FLAGS))
        return control
      finally:guard.unlock()


def recover():
    """Fixed systemd stop-post only. Unknown/partial ownership is quarantined."""
    _policy();_root();need(_membership(os.getpid())=='/'+UNIT,'fixed root stop-post required')
    deadline=time.monotonic_ns()+isolation.STOP_NS;props=_unit(deadline)
    need(props.get('ControlPID')==str(os.getpid()) and props.get('MainPID')=='0'
         and props.get('KillMode')=='control-group' and props.get('SendSIGKILL')=='yes','actual stop-post service differs')
    try:
        if not os.path.lexists(ROOT):
            need(not os.path.lexists(isolation.EVIDENCE) and not os.path.lexists(isolation.CG.parent),
                 'partial isolation without complete owner; quarantine')
            # A pre-hardware abort is read-only. Missing/occupied/foreign leases
            # are not fabricated or adopted as successful recovery.
            with records.open_regular(original.LEASE) as stream:
                fcntl.flock(stream.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
                need(stream.read(4097)==b'' and _lease_identity()==[os.fstat(stream.fileno()).st_dev,os.fstat(stream.fileno()).st_ino],
                     'occupied or replaced lease in pre-hardware stop')
            return dict(status='NO_PLATFORM_PREPARATION_PRESENT',**FLAGS)
        raw=_read(ROOT/'owner.json');owner=records.parse_json(raw)
        image=owner['supervision_script'];_script(runtime.ImageBinding(Path(image['path']),image['size_bytes'],image['sha256']))
        _dependencies_unchanged(owner['recovery_dependencies'],owner['recovery_directories'],rehash=True)
        return _recover(owner,raw,deadline)
    except BaseException as error:
        try:_save(ROOT/'recovery-failure.json',dict(error=str(error)[:4096],quarantined=True,**FLAGS))
        except BaseException as evidence:error.add_note('recovery failure record: '+str(evidence))
        raise
