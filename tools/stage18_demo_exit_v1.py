"""External, once-only observation of the fixed demo controller's actual exit.

The qualified outer prepares this before collection and calls execute() instead
of calling the finalizer directly. Only the same live finalizer can publish the
handoff. The separate systemd OnSuccess observer checks the original
invocation, successful stop-post, quiescence and sealed custody epochs. Neither a
saved finalization report nor a caller's exit-status JSON establishes completion.
No source, measurement, admission, retry or hardware-write authority exists here.
"""
import fcntl
import hashlib
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import threading
import time
from weakref import WeakKeyDictionary

import stage18_demo_finalization_v1 as final
import stage18_pilot_owned_sources_v1 as sources
import stage18_pilot_store_v1 as stores

platform=final.platform
records=platform.records
ROOT=platform.isolation.EVIDENCE.parent/'exit'
OBSERVER='cpu-prefetch-stage18-demo-exit-09.service'
PACKAGE=Path('/opt/cpu-prefetch-stage18-demo-09')
ENTRY=PACKAGE/'stage18_demo_service_v1.py'
SCHEMA='cpu-prefetch-stage18-demo-controller-handoff/1'
RESULT='cpu-prefetch-stage18-demo-operational-exit/1'
MAX_BYTES=64*1024**2
MAX_ENTRIES=100000
_OWNERS=WeakKeyDictionary()
_STABLE=('Id','FragmentPath','DropInPaths','Restart','NRestarts','RemainAfterExit','KillMode',
         'SendSIGKILL','TimeoutStopUSec','Environment','EnvironmentFiles','OnSuccess','OnFailure')
_PROPERTIES=','.join((*_STABLE,'MainPID','ControlPID','ControlGroup','ActiveState','SubState','Result',
    'InvocationID','ExecMainPID','ExecMainCode','ExecMainStatus','ExecMainStartTimestampMonotonic',
    'ExecMainExitTimestampMonotonic','ExecStart','ExecStopPost','NeedDaemonReload'))
FLAGS=dict(execution_authority=False,formal_d402_credit=False,automatic_retry_allowed=False,
           raw_inverse_repeated=False,measurements_repeated=False)


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo external exit: '+message)


def _before(deadline):need(time.monotonic_ns()<deadline,'original external-exit deadline expired')


def _unit(name,deadline):
    need(name in (platform.UNIT,OBSERVER),'fixed controller/observer unit required')
    raw=platform._systemctl('show',name,'--all','--property='+_PROPERTIES,deadline=deadline)
    pairs=[line.split('=',1) for line in raw.splitlines()]
    need(all(len(row)==2 for row in pairs) and len({row[0] for row in pairs})==len(pairs),'ambiguous manager properties')
    props=dict(pairs)
    # systemctl omits an empty a(sb) EnvironmentFiles even with --all. Verify
    # the actual typed manager value before normalizing it to an empty field;
    # absence in show output alone cannot establish that fact.
    need(props.get('EnvironmentFiles') in (None,''),'configured environment files forbidden')
    _empty_environment_files(name,deadline);props['EnvironmentFiles']=''
    return props


def _busctl(args,deadline):
    _before(deadline)
    p=subprocess.run(['/usr/bin/busctl',*args],stdin=subprocess.DEVNULL,capture_output=True,
        timeout=max(.001,min(10,(deadline-time.monotonic_ns())/10**9)),check=False,
        env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
    _before(deadline)
    need(p.returncode==0 and len(p.stdout)<=65536 and len(p.stderr)<=65536,'bounded manager property read failed')
    return p.stdout.decode().strip()


def _empty_environment_files(name,deadline):
    obj=shlex.split(_busctl(['call','org.freedesktop.systemd1','/org/freedesktop/systemd1',
        'org.freedesktop.systemd1.Manager','GetUnit','s',name],deadline))
    need(len(obj)==2 and obj[0]=='o' and re.fullmatch('/org/freedesktop/systemd1/unit/[A-Za-z0-9_]+',obj[1]),
         'actual manager unit object required')
    raw=_busctl(['get-property','org.freedesktop.systemd1',obj[1],
        'org.freedesktop.systemd1.Service','EnvironmentFiles'],deadline)
    need(raw=='a(sb) 0','actual environment-file array must be empty')


def _command(value):
    # systemd's timestamps/PID/status change at exit. Only command identity is
    # compared here; the observer separately requires the observed exit status.
    need(type(value) is str and value.count('argv[]=')==1,'one loaded command required')
    fields=[v.strip().strip('{} ').strip() for v in value.split(';')]
    result={}
    for key in ('path','argv[]','ignore_errors'):
        rows=[v.split('=',1)[1] for v in fields if v.startswith(key+'=')]
        need(len(rows)==1,'unique loaded command identity required');result[key]=rows[0]
    need(result['ignore_errors']=='no','command failure must propagate')
    return result


def _expected(action,profile):
    return dict(path=str(platform.PYTHON),**{'argv[]':f'{platform.PYTHON} -B {ENTRY} {action} --profile-sha256 {profile}',
                                          'ignore_errors':'no'})


def _configured(props):
    need(props.get('Id')==platform.UNIT and props.get('Restart')=='no' and props.get('NRestarts')=='0' and props.get('RemainAfterExit')=='no'
         and props.get('KillMode')=='control-group' and props.get('SendSIGKILL')=='yes'
         and props.get('NeedDaemonReload')=='no' and props.get('TimeoutStopUSec') in ('4min','240s','240000000us'),
         'fixed no-retry controller/recovery configuration differs')
    # Using this observer for BOTH OnSuccess and OnFailure makes systemd see
    # duplicate trigger candidates and omit all MONITOR_* evidence, even when
    # the source unit is identical. Failures retain their failed unit and the
    # mandatory stop-post recovery; they cannot be promoted by this observer.
    need(props.get('OnSuccess')==OBSERVER and not props.get('OnFailure'),'one unambiguous success observer required')
    need(props.get('EnvironmentFiles')=='','verified empty environment files required')
    env=dict(item.split('=',1) for item in shlex.split(props.get('Environment','')))
    need(not any(k.startswith('MONITOR_') for k in env) and not env.get('LD_PRELOAD') and not env.get('LD_AUDIT'),
         'configured monitor/preload overrides forbidden')


def _identity(path):
    path=final.base._path(path);s=path.stat(follow_symlinks=False)
    need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and s.st_mode&0o777==0o700,'original private directory required')
    return [s.st_dev,s.st_ino]


def _epoch(path):
    path=final.base._path(path);s=path.stat(follow_symlinks=False)
    need(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid() and s.st_nlink==1 and not s.st_mode&0o022,
         'original protected regular file required')
    return list(records.file_stamp(s))


def _read(path,maximum,deadline):
    _before(deadline)
    with records.open_regular(path) as stream:
        epoch=_epoch(path);s=os.fstat(stream.fileno())
        need(list(records.file_stamp(s))==epoch and 0<s.st_size<=maximum,'bounded original metadata required')
        data=stream.read(maximum+1)
        need(len(data)==s.st_size and list(records.file_stamp(os.fstat(stream.fileno())))==epoch==_epoch(path),'metadata changed during read')
    _before(deadline);return data,epoch


def _save(path,value,deadline):
    raw=records.canonical(value);need(0<len(raw)<=MAX_BYTES,'bounded exit publication required')
    _before(deadline)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC|os.O_NOFOLLOW,0o400)
    try:
        data=memoryview(raw)
        while data:
            _before(deadline);n=os.write(fd,data);need(n>0,'short exit publication');data=data[n:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(Path(path).parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:os.fsync(fd)
    finally:os.close(fd)
    _before(deadline)


def _controller_gone(pid,ticks):
    # A zombie is still the original process. The live-platform helper treats
    # zombies as absent, which is too weak for post-service reaping evidence.
    try:raw=(Path('/proc')/str(pid)/'stat').read_text()
    except FileNotFoundError:return
    fields=raw[raw.rindex(')')+2:].split()
    need(len(fields)>19,'bounded original process identity unavailable')
    need(fields[19]!=str(ticks),'original controller process is still present')


def _readbacks(owner,deadline):
    platform._restored_readbacks(owner,deadline)
    need(platform._identity(platform.original.CONTROL)==owner['control_identity']
         and platform._Control().read()==owner['control_prestate']
         and platform._lease_identity()==owner['lease_identity']
         and platform._read(platform.original.LEASE,4096)==b'','original control/lease restoration differs')
    _before(deadline)


def _catalog(finalizer,deadline):
    """Seal checked metadata hashes and archive epochs; never decode raw again."""
    s=finalizer.session;store=s.store
    need(type(s.owner) is sources._Owner,'actual original source owner required')
    # Finalization is over: do not call its live finish-stage guard or extend
    # that deadline. Authenticate its same-process seals and original completed
    # inventory under the independently reserved, original handoff deadline.
    def closed():
        _before(deadline)
        need(final._PREPARATIONS.get(s) is finalizer and finalizer.used and not finalizer.failed
             and s.used and not s.failed and s._completion is not None
             and final.execution._COMPLETIONS.get(s) is s._completion
             and final.execution.native.sha(finalizer._state())==finalizer._seal
             and final.execution.native.sha(s._state())==s._seal,
             'same actual completed finalizer/session seals required')
        need(s.platform.raw==records.canonical(s.platform.owner)==s._completion[6]
             and s.platform._restoration==s._completion[5] and s.platform.closed
             and s.waiting._closed and s.waiting._lifetime._closed and not s.waiting._lifetime._lease._active,
             'original completed native/platform owner changed')
        store._guard();s.owner._check();_before(deadline)
    closed()
    need(not store._busy and store._pending is None and not store._unreleased,
         'actual custody must be quiescent before handoff')
    files={};directories={}
    def add(path,*,epoch=None,metadata=True):
        _before(deadline);path=Path(path);key=str(path);actual=_epoch(path)
        if epoch is not None:need(stores.stamp(path.stat(follow_symlinks=False))==tuple(epoch),'previously verified original epoch changed')
        digest=None
        if metadata:
            raw,observed=_read(path,MAX_BYTES,deadline);need(observed==actual,'metadata epoch changed');digest=hashlib.sha256(raw).hexdigest()
        row=dict(path=key,epoch=actual,sha256=digest)
        need(key not in files or files[key]==row,'inconsistent original catalog');files[key]=row
        need(len(files)<=MAX_ENTRIES,'exit catalog file bound exceeded')
    def directory(path):
        path=Path(path);names=sorted(os.listdir(path));need(len(names)<=MAX_ENTRIES,'directory census exceeded')
        directories[str(path)]=dict(path=str(path),identity=_identity(path),names=names)
    for name,epoch,size,digest in s._completion[7]:
        add(name,epoch=epoch);need(files[name]['sha256']==digest,'original completed publication changed')
    for name,epoch in finalizer._epochs.items():add(name,epoch=epoch)
    add(finalizer.root/'reports/terminal.json')
    for (kind,name),epoch in store._inventory.items():
        path=store.root/name if kind is None else store.root/kind/name
        need(stores.stamp(path.stat(follow_symlinks=False))==epoch,'original Store epoch changed')
        add(path,metadata=kind!='objects' and name!='owner.lock')
    for path,epoch in s.owner._originals.items():
        need(sources.sealed._stamp(path)==epoch,'original source epoch changed')
        add(path,metadata=False)
    for path in (s.root,s.waiting._preparation._root,finalizer.root,finalizer.root/'reports',finalizer.root/'captures',
                 store.root,*(store.root/k for k in store.DIRECTORIES),*{Path(p).parent for p in s.owner._originals}):directory(path)
    closed()
    return dict(files=sorted(files.values(),key=lambda r:r['path']),directories=sorted(directories.values(),key=lambda r:r['path']))


class Preparation:
    """Before-grant owner of finalization, handoff and original exit reserve."""
    def __init__(self,*,finalizer,operator_profile_sha256,external_exit_ns):
        need(type(finalizer) is final.Preparation and final._PREPARATIONS.get(finalizer.session) is finalizer,
             'same actual prospective finalizer required')
        finalizer._guard();s=finalizer.session;s._validate(start=True)
        need(not finalizer.used and not s.used and finalizer not in _OWNERS,'prepare external exit once before collection')
        records.sha(operator_profile_sha256,'operator profile');records.uint(external_exit_ns,'external exit allowance',positive=True)
        need(finalizer.limits.deadline_ns+external_exit_ns<=s.scope['window_end_monotonic_ns'],
             'complete external exit/publication must fit original four-day end')
        platform._root();deadline=s.waiting._preparation._until
        props=_unit(platform.UNIT,deadline);_configured(props)
        need(props.get('MainPID')==props.get('ExecMainPID')==str(os.getpid())
             and props.get('ActiveState')=='active' and props.get('SubState')=='running'
             and props.get('ControlGroup')==platform._membership(os.getpid())=='/'+platform.UNIT,
             'controller must be the actual running service MainPID')
        invocation=props.get('InvocationID','')
        need(re.fullmatch('[0-9a-f]{32}',invocation) and invocation==os.environ.get('INVOCATION_ID'),
             'actual manager invocation identity required')
        need(_command(props.get('ExecStart'))==_expected('run',operator_profile_sha256),'qualified controller entry/profile differs')
        recovery=_command(props.get('ExecStopPost'))
        need(recovery==dict(path=str(platform.PYTHON),**{'argv[]':f'{platform.PYTHON} -B {platform.RECOVERY_SCRIPT}','ignore_errors':'no'}),
             'fixed recovery command differs')
        start=props.get('ExecMainStartTimestampMonotonic','');need(start.isdecimal() and int(start)>0,'actual manager start timestamp required')
        self.finalizer=finalizer;self._seal=finalizer._seal;self._pid=os.getpid();self._thread=threading.get_ident()
        self._profile=operator_profile_sha256;self._exit_ns=external_exit_ns;self._boot=platform.isolation._boot()
        self._unit=dict(stable={k:props[k] for k in _STABLE},invocation_id=invocation,pid=self._pid,
            start_ticks=str(platform._ticks(self._pid)),manager_start_us=start,command=_command(props['ExecStart']),recovery=recovery)
        ROOT.mkdir(mode=0o700);self._root_identity=_identity(ROOT);self.used=False
        self._raw=records.canonical(self._state())
        _save(ROOT/'preparation.json',records.parse_json(self._raw),deadline)
        _OWNERS[finalizer]=(self,self._raw)

    def _state(self):
        return dict(unit=self._unit,profile=self._profile,boot=self._boot,root=self._root_identity,
            finalizer_seal=self._seal,external_exit_ns=self._exit_ns,scope=self.finalizer.session.scope,
            finalizer_identity=id(self.finalizer),owner_pid=self._pid,owner_thread=self._thread)

    def execute(self):
        need(not self.used and _OWNERS.get(self.finalizer)==(self,self._raw) and os.getpid()==self._pid
             and threading.get_ident()==self._thread,'original once-only exit owner required');self.used=True
        need(records.canonical(self._state())==self._raw,'original prospective exit binding changed')
        p=self.finalizer;s=p.session
        need(p._seal==self._seal and _identity(ROOT)==self._root_identity,'original final preparation/exit root changed')
        result=final.Preparation.execute(p)
        deadline=min(s.scope['window_end_monotonic_ns'],p.limits.deadline_ns+self._exit_ns)
        _before(deadline)
        need(platform.isolation._boot()==self._boot,'original boot changed before handoff')
        original,_=_read(ROOT/'preparation.json',MAX_BYTES,deadline);need(original==self._raw,'original exit preparation changed')
        current=_unit(platform.UNIT,deadline);_configured(current)
        need({k:current[k] for k in _STABLE}==self._unit['stable'] and current.get('MainPID')==str(self._pid)
             and current.get('InvocationID')==self._unit['invocation_id']
             and current.get('ExecMainStartTimestampMonotonic')==self._unit['manager_start_us']
             and _command(current.get('ExecStart'))==self._unit['command']
             and _command(current.get('ExecStopPost'))==self._unit['recovery'],'original controller invocation/configuration changed')
        catalog=_catalog(p,deadline)
        raw,_=_read(p.root/'reports/terminal.json',MAX_BYTES,deadline)
        need(raw==records.canonical(result),'actual final terminal differs from returned result')
        handoff=dict(schema_version=SCHEMA,scope=s.scope,boot_id=self._boot,operator_profile_sha256=self._profile,
            controller=self._unit,final_terminal_path=str(p.root/'reports/terminal.json'),final_terminal_sha256=hashlib.sha256(raw).hexdigest(),
            final_status=result['status'],final_family_complete=result['final_family_complete'],platform_owner=s.platform.owner,
            store_lock_path=str(s.store.root/'owner.lock'),catalog=catalog,external_exit_deadline_ns=deadline,root_identity=self._root_identity,
            controller_process_exit_verified=False,operational_exit_verified=False,**FLAGS)
        _save(ROOT/'controller-handoff.json',handoff,deadline)
        return result


def _verify_catalog(catalog,deadline):
    need(type(catalog) is dict and set(catalog)=={'files','directories'},'exact original catalog required')
    files=catalog['files'];directories=catalog['directories']
    need(type(files) is list and type(directories) is list and 0<len(files)<=MAX_ENTRIES
         and 0<len(directories)<=MAX_ENTRIES,'bounded complete catalog required')
    seen=set()
    for row in directories:
        _before(deadline);need(type(row) is dict and set(row)=={'path','identity','names'},'exact directory binding required')
        path=Path(row['path']);need(str(path) not in seen,'duplicate directory');seen.add(str(path))
        need(_identity(path)==row['identity'] and sorted(os.listdir(path))==row['names'],'original directory replaced or census changed')
    seen=set()
    for row in files:
        _before(deadline);need(type(row) is dict and set(row)=={'path','epoch','sha256'},'exact file binding required')
        path=Path(row['path']);need(str(path) not in seen,'duplicate file');seen.add(str(path))
        need(_epoch(path)==row['epoch'],'verified custody epoch changed')
        if row['sha256'] is not None:
            records.sha(row['sha256'],'original metadata');raw,epoch=_read(path,MAX_BYTES,deadline)
            need(epoch==row['epoch'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'verified metadata bytes changed')
    _before(deadline)


def _stopped(handoff,profile,deadline):
    original=handoff['controller'];props=_unit(platform.UNIT,deadline);_configured(props)
    need({k:props[k] for k in _STABLE}==original['stable'],'original loaded controller configuration changed')
    for key,value in dict(MainPID='0',ControlPID='0',ActiveState='inactive',SubState='dead',Result='success',
                          ExecMainCode='1',ExecMainStatus='0',ExecMainPID=str(original['pid']),
                          InvocationID=original['invocation_id'],ExecMainStartTimestampMonotonic=original['manager_start_us']).items():
        need(props.get(key)==value,'controller did not successfully exit under original identity: '+key)
    need(_command(props.get('ExecStart'))==original['command']==_expected('run',profile)
         and _command(props.get('ExecStopPost'))==original['recovery'],'original loaded commands changed')
    stop=props['ExecStopPost']
    need('code=exited' in stop and re.search(r'(?:^|;)\s*status=0\s*(?:;|})',stop),'fixed stop-post did not exit successfully')
    exit_us=props.get('ExecMainExitTimestampMonotonic','')
    need(exit_us.isdecimal() and int(original['manager_start_us'])<int(exit_us)<=time.monotonic_ns()//1000,
         'actual successful manager exit timestamp required')
    _controller_gone(original['pid'],original['start_ticks'])
    need(not os.path.lexists(Path('/sys/fs/cgroup')/platform.UNIT),'controller cgroup still present')
    return props


def observe(*,operator_profile_sha256):
    """Fixed external service entry only; root files/JSON alone are insufficient."""
    platform._root();records.sha(operator_profile_sha256,'operator profile')
    raw,epoch=_read(ROOT/'controller-handoff.json',MAX_BYTES,time.monotonic_ns()+10**9)
    handoff=records.parse_json(raw);need(handoff['schema_version']==SCHEMA,'exact demo handoff required')
    deadline=handoff['external_exit_deadline_ns'];_before(deadline)
    need(handoff['operator_profile_sha256']==operator_profile_sha256 and handoff['boot_id']==platform.isolation._boot(),
         'qualified original profile/boot differs')
    scope=handoff['scope'];platform.isolation._scope(scope)
    need(deadline<=scope['window_end_monotonic_ns'],'external exit extends original window')
    need(handoff['controller_process_exit_verified'] is handoff['operational_exit_verified'] is False
         and all(handoff[k]==v for k,v in FLAGS.items()),'handoff claims unexpected authority or self-observed exit')
    props=_unit(OBSERVER,deadline)
    need(props.get('MainPID')==str(os.getpid()) and props.get('Id')==OBSERVER
         and props.get('ActiveState')=='active' and props.get('SubState')=='running'
         and props.get('ControlGroup')==platform._membership(os.getpid())=='/'+OBSERVER
         and props.get('NRestarts')=='0' and props.get('Restart')=='no' and props.get('NeedDaemonReload')=='no'
         and props.get('RemainAfterExit')=='yes' and props.get('EnvironmentFiles')=='',
         'actual independent fixed observer with retained manager exit state required')
    need(_command(props.get('ExecStart'))==_expected('exit',operator_profile_sha256),'fixed observer entry/profile differs')
    env=dict(v.split('=',1) for v in shlex.split(props.get('Environment','')))
    need(not any(k.startswith('MONITOR_') for k in env) and not env.get('LD_PRELOAD') and not env.get('LD_AUDIT'),
         'observer environment overrides manager evidence')
    invocation=props.get('InvocationID','')
    need(re.fullmatch('[0-9a-f]{32}',invocation) and invocation==os.environ.get('INVOCATION_ID')
         and invocation!=handoff['controller']['invocation_id'],'actual distinct observer invocation required')
    monitor=dict(MONITOR_UNIT=platform.UNIT,MONITOR_INVOCATION_ID=handoff['controller']['invocation_id'],
        MONITOR_SERVICE_RESULT='success',MONITOR_EXIT_CODE='exited',MONITOR_EXIT_STATUS='0')
    need({k:v for k,v in os.environ.items() if k.startswith('MONITOR_')}==monitor,'manager trigger does not identify original successful controller exit')
    need(os.getpid()!=handoff['controller']['pid'],'controller cannot observe its own exit')
    need(_identity(ROOT)==handoff['root_identity'],'original exit directory replaced')
    _save(ROOT/'observer-attempt.json',dict(observer_pid=os.getpid(),invocation_id=invocation,
        handoff_sha256=hashlib.sha256(raw).hexdigest(),**FLAGS),deadline)
    # Acquire the original Store lock without creating a Store or adopting work.
    with records.open_regular(Path(handoff['store_lock_path'])) as lock:
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        before=_stopped(handoff,operator_profile_sha256,deadline)
        _verify_catalog(handoff['catalog'],deadline);_readbacks(handoff['platform_owner'],deadline)
        terminal_raw,_=_read(Path(handoff['final_terminal_path']),MAX_BYTES,deadline)
        need(hashlib.sha256(terminal_raw).hexdigest()==handoff['final_terminal_sha256'],'original final terminal changed')
        terminal=records.parse_json(terminal_raw)
        need(terminal['scope']==scope and terminal['status']==handoff['final_status'] in ('COMPLETE','STOPPED')
             and terminal['final_family_complete'] is handoff['final_family_complete']
             and terminal['final_family_complete'] is (terminal['status']=='COMPLETE')
             and terminal['native_process_exit_verified'] is terminal['final_capture_custody_verified'] is True
             and terminal['controller_process_exit_verified'] is terminal['operational_exit_verified'] is False,
             'actual final family/custody/native-exit consistency differs')
        need(_stopped(handoff,operator_profile_sha256,deadline)==before,'stopped manager state changed during verification')
        _verify_catalog(handoff['catalog'],deadline);_readbacks(handoff['platform_owner'],deadline)
        need(_read(ROOT/'controller-handoff.json',MAX_BYTES,deadline)==(raw,epoch),'original handoff changed during external observation')
        result=dict(schema_version=RESULT,scope=scope,status='DEMO_OPERATIONALLY_COMPLETE' if terminal['status']=='COMPLETE' else 'DEMO_STOPPED_PREFIX_VERIFIED',
            controller_process_exit_verified=True,operational_exit_verified=True,final_family_complete=terminal['final_family_complete'],
            final_capture_custody_verified=True,native_process_exit_verified=True,observer_still_running=True,
            observer_invocation_id=invocation,controller_invocation_id=handoff['controller']['invocation_id'],
            handoff_sha256=hashlib.sha256(raw).hexdigest(),final_terminal_sha256=handoff['final_terminal_sha256'],
            original_custody_epochs_verified=len(handoff['catalog']['files']),**FLAGS)
        _save(ROOT/'operational-exit.json',result,deadline)
        return result
