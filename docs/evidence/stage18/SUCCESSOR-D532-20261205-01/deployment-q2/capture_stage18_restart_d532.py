"""Capture one launch observation without admitting or changing research work."""
# FROZEN RUNTIME14 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime14 deployment contract is not enabled')

import argparse
import re
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

parser=argparse.ArgumentParser()
parser.add_argument('stage',type=Path);parser.add_argument('invocation')
parser.add_argument('--worker-revision',required=True)
parser.add_argument('--runner-revision',required=True)
arguments=parser.parse_args()
assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)
assert arguments.worker_revision=='e203ea50b2b475f831911168fbb108dedf3e3bc5'
assert re.fullmatch('[0-9a-f]{40}',arguments.worker_revision)
stage=arguments.stage;invocation=arguments.invocation
root=Path('/var/lib/cpu-prefetch-stage18');campaign=root/'stage18-demo-14'
operator='cpu-prefetch-stage18-demo-operator-14.service'
installation=json.loads((stage/'installation.json').read_bytes())
assert len(invocation)==32 and all(character in '0123456789abcdef' for character in invocation)
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
assert stage.resolve(strict=True).name=='operator-d532-20261205-14-q2'
started=json.loads((stage/'run-started.json').read_bytes())
assert started['action']=='run' and started['unit']['InvocationID']==invocation
assert started['profile_sha256']==installation['profile_sha256']
assert started['worker_revision']==installation['worker_revision']==arguments.worker_revision
assert started['runner_revision']==installation['runner_revision']==arguments.runner_revision
assert started['source_mode']==installation['source_mode']=='FRESH_BANK_D532'
assert started['declaration_sha256']==installation['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
assert hashlib.sha256((stage/'installation.json').read_bytes()).hexdigest()==started['installation_sha256']
assert hashlib.sha256(Path('/opt/cpu-prefetch-stage18-demo-14/profile.json').read_bytes()).hexdigest()==installation['profile_sha256']


def command(arguments):
    result=subprocess.run(arguments,capture_output=True,text=True,timeout=30)
    assert len(result.stdout)<=1024**2 and len(result.stderr)<=65536
    return dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)


report=dict(observed_realtime_ns=time.time_ns(),invocation=invocation,source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b',
    operator_revision=installation['operator_revision'],clock_revision=installation['clock_revision'],
    worker_revision=installation['worker_revision'],worker_image=installation['worker_image'],
    runner_revision=installation['runner_revision'],runner_image=installation['runner_image'],
    clock_policy=installation['clock_policy'],clock_policy_sha256=installation['clock_policy_sha256'],
    profile_sha256=installation['profile_sha256'],
    unit=command(['/usr/bin/systemctl','show',operator,
        '--property=ActiveState,SubState,MainPID,InvocationID,Result,ExecMainStatus,ExecMainStartTimestamp,RuntimeMaxUSec,OnSuccess,OnFailure']),
    journal=command(['/usr/bin/journalctl','_SYSTEMD_INVOCATION_ID='+invocation,'-n','60','--no-pager','-o','short-iso']),
    data_entries=sorted(os.listdir(root)),publications={})
observed_unit=dict(line.split('=',1) for line in report['unit']['stdout'].splitlines())
assert observed_unit['InvocationID']==invocation,'observer selected another invocation; publish no mixed receipt'
for name in ('source-admission-14.json','stage18-demo-14/start.json',
             'stage18-demo-14/sources/preparation.json','stage18-demo-14/sources/author-attempt.json',
             'stage18-demo-14/sources/failure.json','stage18-demo-14/sources/author-complete.json',
             'stage18-demo-14/sources/verified-bank.json','stage18-demo-14/clock-qualification/failure.json',
             'stage18-demo-14/clock-qualification/near/result.json'):
    path=root/name
    if path.exists():
        raw=path.read_bytes();assert len(raw)<=2*1024**2
        report['publications'][name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),record=json.loads(raw))
sources=campaign/'sources';bank=sources/'bank'
report['source_entries']=sorted(os.listdir(sources)) if sources.is_dir() else []
report['bank_file_count']=len(os.listdir(bank)) if bank.is_dir() else 0
report['collection_namespace_exists']=(campaign/'native').exists()
report['native_entries']=sorted(os.listdir(campaign/'native')) if (campaign/'native').is_dir() else []
report['q15_namespace_exists']=(campaign/'q15-qualification').exists()
report['execution_admission_exists']=(campaign/'execution-admission.json').exists()
report['compaction_control']=Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()
report['compaction_lease_bytes']=Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size
reservation=report['publications'].get('source-admission-14.json')
if reservation is not None:assert reservation['record']['profile_sha256']==installation['profile_sha256']
descriptor=os.open(stage/'launch-observation-v2.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(descriptor,'w') as stream:
    json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
print(json.dumps(dict(unit=report['unit']['stdout'],publications=list(report['publications']),
    source_entries=report['source_entries'],bank_file_count=report['bank_file_count'],
    collection_namespace_exists=report['collection_namespace_exists'],journal=report['journal']['stdout'])),flush=True)
