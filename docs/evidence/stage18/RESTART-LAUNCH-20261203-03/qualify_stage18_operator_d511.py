"""Root software verification of the exact archived runtime03 source."""
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tarfile
import time

revision,stage_text,archive_sha=sys.argv[1:]
stage=Path(stage_text)
archive=stage/'source.tar.gz'
assert len(revision)==40 and hashlib.sha256(archive.read_bytes()).hexdigest()==archive_sha
assert os.getresuid()==(0,0,0)
source=stage/'source'
source.mkdir(mode=0o755)
with tarfile.open(archive) as transport:
    assert transport.pax_headers.get('comment')==revision
    members=transport.getmembers()
    assert 0<len(members)<20000 and sum(member.size for member in members)<1024**3
    assert all(member.isdir() or member.isreg() for member in members)
    assert all(not Path(member.name).is_absolute() and '..' not in Path(member.name).parts for member in members)
    transport.extractall(source,filter='data')
for path in source.rglob('*'):
    assert not path.is_symlink()
    path.chmod(0o755 if path.is_dir() else 0o555 if path.stat().st_mode&0o111 else 0o444)
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(240,240))
resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
environment=dict(PATH='/usr/bin:/bin',LC_ALL='C',PYTHONDONTWRITEBYTECODE='1',
    LD_LIBRARY_PATH='/opt/cpu-prefetch-stage18-demo-02/native/runtime',
    PYTHONPATH=str(source/'tools')+':/home/omaltsev/stage18-software-preparation/dependencies-d503-20261202-01/python')
commands=[]
codec_arguments=[]
for option,name in (('library','predictor'),('zigzag-library','zigzag'),('reference-library','reference'),
                    ('join-library','join'),('reference-join-library','reference_join')):
    codec_arguments.extend(['--'+option,'/opt/cpu-prefetch-stage18-demo-02/native/bin/libcpu_prefetch_stage18_'+name+'_native.so'])
codec_arguments.extend(['--zstd','/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'])
for mode in ('normal','debug'):
    for part in ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources'):
        command=[sys.executable,'-S','-B',str(source/('tests/test_stage18_demo_'+part+'_v1.py'))]
        if part in ('isolation','exit'):command.extend(codec_arguments)
        if part=='isolation':command.extend(['--native','/opt/cpu-prefetch-stage18-demo-02/native/bin/cpu_prefetch_stage18_worker',
            '--revision','aaac33b769c525698e450766a400c70fc6b21815'])
        commands.append((part+'-'+mode,command,mode))
commands.append(('protocol',[sys.executable,'-S','-B',str(source/'tools/check_protocol.py')],'normal'))
commands.append(('corrected-clock-self-test',[str(stage/'cpu_prefetch_q15_clock_qualification_tool'),'--self-test'],'normal'))
records=[]
for label,command,mode in commands:
    settings=dict(environment)
    if mode=='debug':settings.update(PYTHONDEVMODE='1',PYTHONMALLOC='debug')
    started=time.monotonic_ns()
    result=subprocess.run(command,cwd=source,env=settings,capture_output=True,timeout=240)
    assert len(result.stdout)<=131072 and len(result.stderr)<=131072
    record=dict(label=label,argv=command,returncode=result.returncode,elapsed_ns=time.monotonic_ns()-started,
        stdout=result.stdout.decode(),stderr=result.stderr.decode())
    records.append(record)
    report=dict(operator_revision=revision,source_archive_sha256=archive_sha,records=records,
        scientific_measurements=0,source_bank_generated=False,hardware_qualification=False,
        operational_window_started=False,production_start_grant=False,system_packages_modified=False)
    with (stage/'results-qualified.json').open('w') as stream:
        json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps({key:record[key] for key in ('label','returncode','elapsed_ns','stdout','stderr')}),flush=True)
    if result.returncode:raise SystemExit(result.returncode)
