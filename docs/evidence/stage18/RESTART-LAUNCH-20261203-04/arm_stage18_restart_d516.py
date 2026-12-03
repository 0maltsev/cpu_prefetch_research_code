import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

CLOCK_REVISION='33912bd856352dab6b0a9588e35cbd48ddeeba12'
EXPECTED_LABELS=[part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session')]
EXPECTED_LABELS.extend(('protocol','corrected-clock-self-test','private-runtime-resolution'))

parser=argparse.ArgumentParser(description='Arm runtime04 after an actual successful no-Window check; never start it.')
parser.add_argument('--operator-revision',required=True)
parser.add_argument('--clock-revision',default=CLOCK_REVISION)
parser.add_argument('--stage',required=True,type=Path)
parser.add_argument('--check-invocation',required=True)
parser.add_argument('--installation-sha256',required=True)
arguments=parser.parse_args()
assert re.fullmatch('[0-9a-f]{40}',arguments.operator_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.clock_revision)
assert arguments.clock_revision==CLOCK_REVISION
assert re.fullmatch('[0-9a-f]{32}',arguments.check_invocation)
assert re.fullmatch('[0-9a-f]{64}',arguments.installation_sha256)
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
package=Path('/opt/cpu-prefetch-stage18-demo-04')
operator='cpu-prefetch-stage18-demo-operator-04.service'
observer='cpu-prefetch-stage18-demo-exit-04.service'
unit=Path('/run/systemd/system')/operator
data=Path('/var/lib/cpu-prefetch-stage18')
expected_data={'admission.lock','source-admission-01.json','source-admission-01.json.sig','stage18-demo-01',
               'source-admission-02.json','source-admission-02.json.sig','stage18-demo-02',
               'source-admission-03.json','source-admission-03.json.sig','stage18-demo-03','diagnostics-d513'}
installation_raw=(stage/'installation.json').read_bytes()
assert hashlib.sha256(installation_raw).hexdigest()==arguments.installation_sha256
installation=json.loads(installation_raw)
assert installation['status']=='INSTALLED_NOT_STARTED'
assert installation['operator_revision']==arguments.operator_revision
assert installation['native_revision']=='aaac33b769c525698e450766a400c70fc6b21815'
assert installation['clock_revision']==arguments.clock_revision
assert installation['private_runtime_verified'] is True
assert {row['image'] for row in installation['private_runtime_loaders']}=={'cpu_prefetch_q15_clock_qualification_tool','cpu_prefetch_runner'}
assert installation['qualification_record_count']==25
assert installation['qualification_labels']==EXPECTED_LABELS
assert installation['predecessor_readonly']['status']=='ACTUAL_ROOT_CAPSULE_AND_RETAINED_PREDECESSOR_VERIFIED'
profile=installation['profile_sha256']
assert re.fullmatch('[0-9a-f]{64}',profile)
assert hashlib.sha256((package/'profile.json').read_bytes()).hexdigest()==profile
assert set(os.listdir(data))==expected_data
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
predecessor=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-03.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in predecessor.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='6ff0c248105e47df8980bdd3b7f10a6f',ExecMainStatus='1')
shown=subprocess.run(['/usr/bin/systemctl','show',operator,
    '--property=ActiveState,SubState,MainPID,ControlPID,Result,ExecMainStatus,OnSuccess,OnFailure'],
    capture_output=True,text=True,check=True,timeout=30).stdout
state=dict(line.split('=',1) for line in shown.splitlines())
assert state==dict(ActiveState='inactive',SubState='dead',MainPID='0',ControlPID='0',Result='success',
    ExecMainStatus='0',OnSuccess='',OnFailure=''),state
journal=subprocess.run(['/usr/bin/journalctl','_SYSTEMD_INVOCATION_ID='+arguments.check_invocation,
    '-n','100','--no-pager','-o','json'],capture_output=True,text=True,check=True,timeout=30).stdout
journal_records=[json.loads(line) for line in journal.splitlines()]
checks=[]
for entry in journal_records:
    try:record=json.loads(entry.get('MESSAGE',''))
    except (ValueError,TypeError):continue
    if type(record) is dict and record.get('status')=='CHECKED_NO_WINDOW':
        assert entry['_SYSTEMD_INVOCATION_ID']==arguments.check_invocation
        assert entry['_SYSTEMD_UNIT']==operator and entry['_UID']=='0'
        checks.append(record)
assert len(checks)==1 and checks[0]['profile_sha256']==profile
assert checks[0]['operational_window_started'] is checks[0]['execution_authority'] is False
original=installation['units'][operator]
assert unit.read_text()==original and original.count(' check --profile-sha256 ')==1
assert (unit.parent/observer).read_text()==installation['units'][observer]
run=original.replace('software admission check','approved D516 retained-source runtime04 attempt')
run=run.replace('\n\n[Service]','\nOnSuccess='+observer+'\n\n[Service]',1)
run=run.replace(' check --profile-sha256 ',' run --profile-sha256 ',1)


def write(path,raw,mode=0o600):
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,mode)
    with os.fdopen(descriptor,'wb') as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())


write(stage/'successful-check.json',(json.dumps(dict(check=checks[0],unit=shown,journal=journal_records,
    check_invocation=arguments.check_invocation,scientific_measurements=0),sort_keys=True,indent=2)+'\n').encode())
write(stage/'check-mode-unit.txt',original.encode())
temporary=unit.with_name(unit.name+'.new')
write(temporary,run.encode(),0o444);os.replace(temporary,unit)
descriptor=os.open(unit.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
try:os.fsync(descriptor)
finally:os.close(descriptor)
subprocess.run(['/usr/bin/systemd-analyze','verify',str(unit),str(unit.parent/observer)],check=True,timeout=30)
subprocess.run(['/usr/bin/systemctl','daemon-reload'],check=True,timeout=30)
shown=subprocess.run(['/usr/bin/systemctl','show',operator,
    '--property=ActiveState,MainPID,ControlPID,ExecStart,ExecStopPost,OnSuccess,OnFailure,NeedDaemonReload,RuntimeMaxUSec,TimeoutStopUSec,MemoryMax,LimitAS,LimitMEMLOCK,LimitNOFILE,Slice,DropInPaths'],
    capture_output=True,text=True,check=True,timeout=30).stdout
fields=dict(line.split('=',1) for line in shown.splitlines())
assert fields['ActiveState']=='inactive' and fields['MainPID']==fields['ControlPID']=='0'
assert fields['OnSuccess']==observer and fields['OnFailure']=='' and fields['NeedDaemonReload']=='no'
assert fields['Slice']=='-.slice' and fields['DropInPaths']==''
assert fields['RuntimeMaxUSec']=='3d 23h 45min' and fields['TimeoutStopUSec']=='4min'
assert fields['MemoryMax']=='137438953472' and fields['LimitAS']==fields['LimitMEMLOCK']=='34359738368'
assert fields['LimitNOFILE']=='8192' and ' run --profile-sha256 '+profile in fields['ExecStart']
assert '/run/cpu-prefetch-stage18-demo-operator-04/stop_post.py' in fields['ExecStopPost']
assert set(os.listdir(data))==expected_data
report=dict(status='RUN_UNIT_CONFIGURED_NOT_STARTED',operator_revision=arguments.operator_revision,
    clock_revision=installation['clock_revision'],profile_sha256=profile,check_invocation=arguments.check_invocation,
    loaded_unit=shown,run_unit_sha256=hashlib.sha256(run.encode()).hexdigest(),
    configured_realtime_ns=time.time_ns(),scientific_measurements=0,operational_window_started=False)
write(stage/'run-unit.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=report['status'],profile_sha256=profile,scientific_measurements=0)),flush=True)
