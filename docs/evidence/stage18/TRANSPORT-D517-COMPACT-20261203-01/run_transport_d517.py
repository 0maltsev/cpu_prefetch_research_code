"""One fixed software-only ABBA contrast; never qualify or start research."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import time

stage=Path('/home/omaltsev/stage18-software-preparation/transport-d517-compact-20261203-01')
assert os.getresuid()==(0,0,0) and not (stage/'attempt.json').exists()
manifest=json.loads((stage/'manifest.json').read_bytes())
for name,binding in manifest['files'].items():
    p=stage/name;s=p.stat()
    assert s.st_uid==0 and not s.st_mode&0o022 and not p.is_symlink()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==binding['sha256']
assert Path('/sys/fs/cgroup/cpuset.cpus.isolated').read_text().strip()==''
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
shown=subprocess.run(['systemctl','show','cpu-prefetch-stage18-demo-operator-04.service',
    '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus'],
    capture_output=True,text=True,check=True,timeout=15).stdout
state=dict(line.split('=',1) for line in shown.splitlines())
assert state==dict(ActiveState='failed',MainPID='0',ControlPID='0',
    InvocationID='24e8c0dc63a14b4695ddfef4d9edf325',ExecMainStatus='1')


def save(name,value):
    fd=os.open(stage/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w') as stream:
        json.dump(value,stream,sort_keys=True,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def limits():
    os.sched_setaffinity(0,{2})
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    resource.setrlimit(resource.RLIMIT_CPU,(15,15))
    resource.setrlimit(resource.RLIMIT_NOFILE,(64,64))


save('attempt.json',dict(manifest_sha256=hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest(),
    started_realtime_ns=time.time_ns(),sequence=['baseline','candidate','candidate','baseline'],
    diagnostic_only=True,qualification_authority=False,scientific_execution_authority=False,
    automatic_retry=False,process_wall_seconds=15,process_cpu_seconds=15))
rows=[]
for ordinal,variant in enumerate(('baseline','candidate','candidate','baseline')):
    raw=stage/f'observations-{ordinal}.bin'
    started=time.monotonic_ns()
    process=subprocess.Popen([str(stage/variant),str(raw)],preexec_fn=limits,start_new_session=True,
        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        env=dict(PATH='/usr/bin:/bin',LC_ALL='C',LANG='C',TZ='UTC',
                 LD_LIBRARY_PATH='/opt/cpu-prefetch-stage18-demo-04/native/runtime'))
    try:
        stdout,stderr=process.communicate(timeout=15)
    except BaseException:
        os.killpg(process.pid,signal.SIGKILL);process.wait(timeout=5)
        save(f'failure-{ordinal}.json',dict(ordinal=ordinal,variant=variant,returncode=process.returncode,
            elapsed_ns=time.monotonic_ns()-started,automatic_retry=False))
        raise
    try:os.killpg(process.pid,0)
    except ProcessLookupError:pass
    else:raise RuntimeError('Diagnostic group remains; stop without continuation')
    row=dict(ordinal=ordinal,variant=variant,returncode=process.returncode,
        elapsed_ns=time.monotonic_ns()-started,stdout=stdout.decode(),stderr=stderr.decode(),
        group_gone=True,leader_reaped=True)
    if raw.exists():
        row['raw']=dict(path=str(raw),size_bytes=raw.stat().st_size,
            sha256=hashlib.sha256(raw.read_bytes()).hexdigest())
    save(f'result-{ordinal}.json',row)
    assert process.returncode==0 and len(stdout)<8192 and len(stderr)<8192
    result=json.loads(stdout)
    assert result['diagnostic_only'] is True and result['qualification_authority'] is False
    assert result['forward']['count']==result['reverse']['count']==100000
    assert row['raw']['size_bytes']==6400000
    rows.append(row)
save('result.json',dict(diagnostic_only=True,qualification_authority=False,
    scientific_execution_authority=False,stand_settings_modified=False,records=rows))
print(json.dumps(dict(status='FIXED_ABBA_DIAGNOSTIC_COMPLETE',
    results=[dict(variant=r['variant'],**json.loads(r['stdout'])) for r in rows])),flush=True)
