"""One recorded root custody transfer; no experimental invocation."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time

assert os.getresuid() == (0, 0, 0) and __debug__
stage = Path('/home/omaltsev/stage18-software-preparation/operator-d523-20261204-07')
data = Path('/var/lib/cpu-prefetch-stage18')
package = Path('/opt/cpu-prefetch-stage18-demo-07')
quarantine = Path('/opt/cpu-prefetch-stage18-demo-07-incomplete-custody-20261204')
expected = {
    'condition-1/isolation-01/restoration.json': '4fa64c6d5d05e92d0acf75e9923e61e36848304b42cafae34012cfd1cc50ee56',
    'condition-0/isolation-01/restoration.json': '857a7dd01568a80ce25e88057ae0b74fe19c5e417389dbc792928d8e9f60e115',
    'condition-0/compaction/restoration.json': '527f2a007f2b71ef5951f8f958d8f63c5f1b8feb8f629e9f52146f2b8eaf9179',
}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def publish(name, value):
    fd = os.open(stage / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o400)
    with os.fdopen(fd, 'w') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    parent = os.open(stage, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(parent)
    finally: os.close(parent)

def snapshot(fd):
    info = os.fstat(fd)
    return dict(uid=info.st_uid, gid=info.st_gid, mode=stat.S_IMODE(info.st_mode),
                dev=info.st_dev, ino=info.st_ino, links=info.st_nlink,
                size=info.st_size, mtime_ns=info.st_mtime_ns, ctime_ns=info.st_ctime_ns,
                sha256=sha(os.pread(fd, info.st_size + 1, 0)))

assert not quarantine.exists() and not (stage/'installation.json').exists()
assert not (stage/'custody-repair-intent.json').exists()
assert not (data/'stage18-demo-07').exists() and not (data/'source-admission-07.json').exists()
assert not Path('/run/cpu-prefetch-stage18-demo-operator-07').exists()
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip() == '1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size == 0
unit = subprocess.run(['/usr/bin/systemctl', 'show', 'cpu-prefetch-stage18-demo-operator-07.service',
    '--property=LoadState,ActiveState,MainPID,ControlPID,InvocationID'], check=True,
    capture_output=True, text=True, timeout=30).stdout
assert dict(line.split('=',1) for line in unit.splitlines()) == dict(
    LoadState='not-found', ActiveState='inactive', MainPID='0', ControlPID='0', InvocationID='')
profile_raw = (package/'profile.json').read_bytes()
profile = json.loads(profile_raw)
assert profile['operator_revision'] == 'cc80c8c8afe0b22b32e1239feb4e17c8b08a5646'
for row in profile['files']:
    path = package/row['path']; raw = path.read_bytes()
    assert not path.is_symlink() and len(raw)==row['size_bytes'] and sha(raw)==row['sha256']
assert {str(p.relative_to(package)) for p in package.rglob('*') if p.is_file()} == {
    row['path'] for row in profile['files']} | {'profile.json'}
held = {}; before = {}
try:
    for name, digest in expected.items():
        path = data/'diagnostics-d521'/name
        for parent in path.parents:
            info = parent.lstat()
            assert stat.S_ISDIR(info.st_mode) and info.st_uid==0 and not info.st_mode & 0o022
        assert stat.S_ISREG(path.lstat().st_mode)
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        held[name] = fd
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        value = snapshot(fd); before[name] = value
        assert value['sha256']==digest and value['links']==1
        assert (value['uid'],value['gid'],value['mode']) == (
            (0,0,0o644) if '/compaction/' in name else (1000,1000,0o400))
    identities = {(v['dev'],v['ino']) for v in before.values()}
    for proc in Path('/proc').glob('[0-9]*'):
        if proc.name == str(os.getpid()): continue
        try:
            for entry in (proc/'fd').iterdir():
                try: info=entry.stat()
                except FileNotFoundError: continue
                assert (info.st_dev,info.st_ino) not in identities, str(entry)
        except (FileNotFoundError, ProcessLookupError): continue
    publish('custody-repair-intent.json',dict(before=before,unit=unit,
        profile_sha256=sha(profile_raw),profile_file_count=len(profile['files']),
        package=str(package),quarantine=str(quarantine),realtime_ns=time.time_ns()))
    for name, fd in held.items():
        if '/isolation-' in name: os.fchown(fd,0,0); os.fsync(fd)
    after={name:snapshot(fd) for name,fd in held.items()}
    for name,value in after.items():
        assert value['uid']==value['gid']==0
        for key in ('mode','dev','ino','links','size','mtime_ns','sha256'):
            assert value[key]==before[name][key], (name,key)
    package.rename(quarantine)
    parent=os.open(quarantine.parent,os.O_RDONLY|os.O_DIRECTORY)
    try: os.fsync(parent)
    finally: os.close(parent)
    publish('custody-repair.json',dict(status='EXACT_BYTES_ROOT_CUSTODY_TRANSFERRED',
        before=before,after=after,profile_sha256=sha(profile_raw),
        profile_file_count=len(profile['files']),preserved_incomplete_package=str(quarantine),
        original_research_code_changed=False,scientific_policy_changed=False,
        historical_contents_changed=False,window_started=False,
        scientific_measurements=0,realtime_ns=time.time_ns()))
    print(json.dumps(dict(status='EXACT_BYTES_ROOT_CUSTODY_TRANSFERRED',
        profile_sha256=sha(profile_raw),profile_file_count=len(profile['files']),
        changed_owners=2,window_started=False)))
finally:
    for fd in held.values(): os.close(fd)
