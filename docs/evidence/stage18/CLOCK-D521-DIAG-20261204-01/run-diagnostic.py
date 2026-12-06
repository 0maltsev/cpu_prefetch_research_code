"""One bounded isolation-context diagnostic; no campaign-cause or qualification claim."""
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

condition=int(sys.argv[1]);assert condition in (1,0)
stage=Path('/home/omaltsev/stage18-software-preparation/clock-diagnostic-d521-20261204-01')
source=Path('/opt/cpu-prefetch-stage18-demo-06/source/tools/stage18_demo_isolation_core_v1.py')
executable=stage/'diagnostic'
root=Path('/var/lib/cpu-prefetch-stage18/diagnostics-d521')/('condition-'+str(condition))
PREPARE_SECONDS=60
CHILD_SECONDS=30
REAP_SECONDS=5
RESTORE_SECONDS=60
NS=10**9
TERMINATION_SIGNALS=(signal.SIGTERM,signal.SIGINT,signal.SIGHUP)


def need(condition,message):
    if not condition:raise RuntimeError(message)


def remaining(deadline):
    return max(0.0,(deadline-time.monotonic_ns())/NS)


def kill_reap(process,deadline):
    previous={number:signal.signal(number,signal.SIG_IGN) for number in TERMINATION_SIGNALS}
    try:
        if process.poll() is None:process.kill()
        process.wait(timeout=remaining(deadline))
        need(process.returncode is not None,'child leader not reaped; restoration blocked')
    finally:
        for number,handler in previous.items():signal.signal(number,handler)


def interrupted(number,frame):
    raise RuntimeError('Diagnostic interrupted by signal '+str(number))


def expired(number,frame):
    raise TimeoutError('Absolute preparation/restoration deadline expired')


def arm_deadline(deadline):
    need(remaining(deadline)>0,'absolute operation deadline expired')
    signal.setitimer(signal.ITIMER_REAL,remaining(deadline))


need(os.getresuid()==(0,0,0) and not sys.flags.optimize,'unoptimized root harness required')
sys.dont_write_bytecode=True
need(signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0),'existing caller timer forbidden')
raw=executable.read_bytes()
need(hashlib.sha256(raw).hexdigest()=='ce629646fb2b403b9d1f96ae4a458d83fb2647d60e579c4f6a15811804472b51',
     'exact diagnostic image required')
core_raw=source.read_bytes()
need(hashlib.sha256(core_raw).hexdigest()=='5671e794488aa2d82ee1f3c63e7542d82a5e7ddb747a810eb5ccb2e9e0ac0ce0',
     'exact unchanged isolation core required')
for path in (root,stage/('attempt-isolation-'+str(condition)+'.json'),stage/('result-isolation-'+str(condition)+'.json')):
    need(not os.path.lexists(path),'fresh diagnostic evidence required: '+str(path))
need(Path('/sys/fs/cgroup/cpuset.cpus.isolated').read_text().strip()=='','preexisting isolation forbidden')
need(Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1','original compaction control differs')
need(Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0,'compaction lease is occupied')
spec=importlib.util.spec_from_file_location('d521_original_isolation_core',source)
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
config=dict(unit_name='cpu-prefetch-recovery-stage18-clock-diag-d521-'+str(condition)+'.service',
    source_revision='8cf26350b295f586ce94576b288a1cf131609770',
    boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
    lifecycle_seconds=300,stop_seconds=RESTORE_SECONDS,
    protected_work_ns=(CHILD_SECONDS+RESTORE_SECONDS)*NS,evidence_root=str(root/'isolation-01'))
root.mkdir(mode=0o700)
initial_affinity=set(os.sched_getaffinity(0))
report=dict(qualification_authority=False,scientific_execution_authority=False,
    comparison_scope='ISOLATION_CONTEXT_D521_WITH_SAME_PRIVATE_RUNTIME',compaction_condition=condition,
    actual_campaign_root_cause_established=False,core_sha256=hashlib.sha256(core_raw).hexdigest(),config=config,
    prepare_seconds=PREPARE_SECONDS,child_seconds=CHILD_SECONDS,reap_seconds=REAP_SECONDS,
    restore_seconds=RESTORE_SECONDS,restoration_verified=False,errors=[])
with (stage/('attempt-isolation-'+str(condition)+'.json')).open('x') as stream:
    json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
guard=None
prepared=None
process=None
executable_fd=None
descriptor=None
command_processes=[]
restore_attempted=False
command_deadline=time.monotonic_ns()+PREPARE_SECONDS*NS
prepare_deadline=command_deadline
original_restore=core.restore
previous_handlers={number:signal.getsignal(number) for number in (*TERMINATION_SIGNALS,signal.SIGALRM)}


def command(*arguments):
    need(arguments and arguments[0]=='systemctl','only fixed systemctl operations allowed')
    need(remaining(command_deadline)>REAP_SECONDS,'operation deadline omits bounded command cleanup')
    child=subprocess.Popen(['/usr/bin/systemctl',*arguments[1:]],stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
    command_processes.append(child)
    try:
        stdout,stderr=child.communicate(timeout=max(0.0,remaining(command_deadline)-REAP_SECONDS))
        need(remaining(command_deadline)>0,'absolute command deadline expired')
        need(child.returncode==0 and len(stdout)<=65536 and len(stderr)<=65536,'fixed bounded systemctl command failed')
        return stdout.decode().strip()
    finally:
        try:
            if child.returncode is None:
                kill_reap(child,min(command_deadline,time.monotonic_ns()+REAP_SECONDS*NS))
        finally:
            for stream in (child.stdout,child.stderr):
                if stream is not None:stream.close()


def restore_once(state):
    global restore_attempted,command_deadline
    need(not restore_attempted,'restoration already attempted; no retry')
    restore_attempted=True
    signal.setitimer(signal.ITIMER_REAL,0)
    for number in TERMINATION_SIGNALS:signal.signal(number,signal.SIG_IGN)
    need(process is None or process.returncode is not None,'diagnostic leader not reaped; restoration blocked')
    need(all(child.poll() is not None for child in command_processes),'systemctl child remains live; restoration blocked')
    if core.CG is not None and core.CG.exists():
        need(core.read(core.CG/'cgroup.procs')=='' and 'populated 0' in core.read(core.CG/'cgroup.events').splitlines(),
             'owned partition populated; restoration blocked without moving or killing its tasks')
    command_deadline=time.monotonic_ns()+RESTORE_SECONDS*NS
    report['restore_deadline_monotonic_ns']=command_deadline
    arm_deadline(command_deadline)
    try:
        original_restore(state)
        need(remaining(command_deadline)>0,'absolute restoration deadline expired')
        restored=json.loads((root/'isolation-01/restoration.json').read_bytes())
        need(restored['verified'] is True,'original core did not verify restoration')
        report['restoration_verified']=True
    finally:signal.setitimer(signal.ITIMER_REAL,0)


core.command=command
core.restore=restore_once
for number in TERMINATION_SIGNALS:signal.signal(number,interrupted)
signal.signal(signal.SIGALRM,expired)
try:
    arm_deadline(prepare_deadline)
    executable_fd=os.memfd_create('d521-clock-diagnostic',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
    view=memoryview(raw)
    while view:
        count=os.write(executable_fd,view);need(count>0,'short diagnostic image write');view=view[count:]
    os.fchmod(executable_fd,0o500)
    seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
    fcntl.fcntl(executable_fd,fcntl.F_ADD_SEALS,seals)
    need(fcntl.fcntl(executable_fd,fcntl.F_GET_SEALS)&seals==seals,'diagnostic executable is not sealed')
    os.lseek(executable_fd,0,os.SEEK_SET)
    digest=hashlib.sha256()
    while block:=os.read(executable_fd,1024**2):digest.update(block)
    need(digest.hexdigest()==hashlib.sha256(raw).hexdigest(),'sealed diagnostic bytes differ')
    prepared=core.prepare(config)
    need(remaining(prepare_deadline)>0,'absolute preparation deadline expired')
    signal.setitimer(signal.ITIMER_REAL,0)
    core.verify_remaining_lifetime(prepared['prestate'],CHILD_SECONDS*NS,RESTORE_SECONDS*NS)
    report['isolation']=core.isolated_state()
    if condition==0:
        sys.path.insert(0,'/opt/cpu-prefetch-stage18-demo-06/source/tools')
        import stage17_locked_compaction_guard_v1 as compaction
        guard=compaction.Guard(root/'compaction',deadline_ns=time.monotonic_ns()+CHILD_SECONDS*NS)
        guard.__enter__();guard.verify()
    report['observed_compaction']=Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()
    need(report['observed_compaction']==str(condition),'actual diagnostic compaction condition differs')
    descriptor=os.open(core.CG/'cgroup.procs',os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    def placement():
        resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
        resource.setrlimit(resource.RLIMIT_CPU,(10,10))
        resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
        resource.setrlimit(resource.RLIMIT_MEMLOCK,(8*1024**2,8*1024**2))
        identity=str(os.getpid()).encode();need(os.write(descriptor,identity)==len(identity),'incomplete child placement')
        os.close(descriptor)
        os.sched_setaffinity(0,{2})
    started=time.monotonic_ns()
    process=subprocess.Popen([f'/proc/self/fd/{executable_fd}'],preexec_fn=placement,
        pass_fds=(descriptor,executable_fd),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        env=dict(PATH='/usr/bin:/bin',LC_ALL='C',LD_LIBRARY_PATH='/opt/cpu-prefetch-stage18-demo-06/native/runtime'))
    stdout,stderr=process.communicate(timeout=CHILD_SECONDS)
    report.update(returncode=process.returncode,elapsed_ns=time.monotonic_ns()-started,
        stdout=stdout.decode(),stderr=stderr.decode())
    need(process.returncode==0 and len(stdout)<=65536 and len(stderr)<=4096,'diagnostic failed or exceeded console bounds')
except BaseException as error:
    if isinstance(error,subprocess.TimeoutExpired):
        report['partial_stdout']=(error.output or b'')[:65536].decode(errors='replace')
        report['partial_stderr']=(error.stderr or b'')[:4096].decode(errors='replace')
    report['errors'].append(str(error))
finally:
    signal.setitimer(signal.ITIMER_REAL,0)
    for number in TERMINATION_SIGNALS:signal.signal(number,signal.SIG_IGN)
    try:
        if process is not None and process.returncode is None:
            try:kill_reap(process,time.monotonic_ns()+REAP_SECONDS*NS)
            except BaseException as error:report['errors'].append('bounded diagnostic reap: '+str(error))
        if process is not None:
            report['leader_reaped']=process.returncode is not None
            report['returncode']=process.returncode
            for stream in (process.stdout,process.stderr):
                if stream is not None:stream.close()
        if guard is not None:
            try:
                guard.restore();guard.unlock()
                report['compaction_restoration_verified']=Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1' and Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
                need(report['compaction_restoration_verified'],'compaction restoration differs')
            except BaseException as error:report['errors'].append('compaction restoration: '+str(error))
        if prepared is not None and not restore_attempted:
            try:core.restore(prepared['prestate'])
            except BaseException as error:report['errors'].append('restoration: '+str(error))
        if not report['restoration_verified']:
            report['errors'].append('isolation restoration unverified; retain evidence and require explicit recovery')
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        for held in (descriptor,executable_fd):
            if held is not None:
                try:os.close(held)
                except OSError as error:report['errors'].append('descriptor close: '+str(error))
        try:
            os.sched_setaffinity(0,initial_affinity)
            report['controller_affinity_restored']=set(os.sched_getaffinity(0))==initial_affinity
            need(report['controller_affinity_restored'],'caller affinity restoration differs')
        except BaseException as error:
            report['controller_affinity_restored']=False;report['errors'].append('caller affinity: '+str(error))
        report['unreaped_command_pids']=[child.pid for child in command_processes if child.poll() is None]
        if report['unreaped_command_pids']:report['errors'].append('systemctl children remain live; recovery unverified')
        report['status']='DIAGNOSTIC_RESTORED' if not report['errors'] else 'STOPPED_RECOVERY_UNVERIFIED_OR_DIAGNOSTIC_FAILED'
        try:
            with (stage/('result-isolation-'+str(condition)+'.json')).open('x') as stream:
                json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
            print(json.dumps(report,indent=2))
        finally:
            for number,handler in previous_handlers.items():signal.signal(number,handler)
if report['errors']:raise SystemExit(1)
