# FROZEN RUNTIME13 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime13 deployment contract is not enabled')

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import time
from types import SimpleNamespace

EXPECTED_LABELS=[part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')]
EXPECTED_LABELS.extend(('legacy_clock_policy-normal','legacy_clock_policy-debug',
    'native_prestart-normal','native_prestart-debug',
    'publication_thread-normal','publication_thread-debug',
    'q15_boundary-normal','q15_boundary-debug',
    'checkpoint_retention-normal','checkpoint_retention-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution'))

NATIVE_PRESTART_REGRESSIONS=('ProcessTests.test_actual_native_sink_headroom_rejects_32k_and_one_byte_short', 'ProcessTests.test_actual_native_sink_exact_64k_reaches_waiting_without_grant', 'ProcessTests.test_actual_native_sink_file_and_deadline_guards_remain_enforced')
if not NATIVE_PRESTART_REGRESSIONS:raise RuntimeError('Runtime13 handoff not frozen: mandatory native prestart regressions pending Main confirmation')


PUBLICATION_CASES=('NativeBackendSoftware.EncodedPrefixUsesDurableClosedNativeOutputs', 'NativeDirectoryEncodedSoftware.ControllerThreadPublishesSixOriginalsThenCheckpointAndLedger', 'NativeDirectoryEncodedSoftware.StrictFactoryRetainsForeignThreadFailureAndUnderlyingDiagnostic')


def verify_publication_thread(record,fixture_record):
    proof=json.loads(record['stdout'])
    assert type(proof) is dict
    assert proof['data_kind']=='SOFTWARE_COLD_PUBLICATION_THREAD_COMPOSITION_ONLY'
    assert proof['verification_profile']=='publication-thread'
    assert proof['native_image_sha256']==fixture_record['sha256']
    assert re.fullmatch('[0-9a-f]{64}',proof['fixture_sha256'])
    assert proof['exact_cases']==list(PUBLICATION_CASES)
    assert type(proof['native_cases']) is int and proof['native_cases']==len(PUBLICATION_CASES)
    for key in ('actual_encoded_journal','actual_directory_sink','strict_default_foreign_thread_rejected',
                'serialized_controller_publication_checked','six_constructed_original_payloads',
                'checkpoint_and_ledger_on_owner','durable_closed_original_bytes_checked','worker_returns_scripted'):
        assert proof[key] is True
    for key in ('native_capture_executed','hardware_access_performed','operational_window_started',
                'execution_authority','phase18_authority'):
        assert proof[key] is False
    assert type(proof['scientific_measurements']) is int and proof['scientific_measurements']==0
    for case in PUBLICATION_CASES:
        pattern=r'^\[       OK \] '+re.escape(case)+r'(?: \([^\r\n]*\))?$'
        assert len(re.findall(pattern,record['stderr'],re.MULTILINE))==1
    return proof



Q15_BOUNDARY_CASES=('Q15DynamicFaultWindow.OpenAndResetFaultsAreOutsideTheCountedBracket', 'Q15DynamicFaultWindow.EnableAndDisableFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.FaultReadFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.BeginTimeFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.EntryCpuFailureAfterSetupClosesExactlyOnce', 'Q15DynamicFaultWindow.TracePreservesOneLifecycleAndAllResidencySnapshots', 'Q15DynamicFaultWindow.PreparationClockFaultsAreOutsideTheCountedBracket', 'Q15DynamicFaultWindow.CountedBeginClockFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.CountedEndClockFaultsRemainPositiveAndDenyQualification', 'Q15DynamicFaultWindow.PreparationClockFailureClosesExactlyOnceBeforeFaultSnapshots', 'Q15DynamicFaultWindow.EndTimeFailureAfterCountClosesExactlyOnce')
SOFTWARE_LIBRARIES={'libgtest.so.1.17.0': {'sha256': '9c7810a49c91f259b87432fcddb791723cca25dbd6ca432e4a5fbad59524f9be', 'size_bytes': 489544}, 'libgtest_main.so.1.17.0': {'sha256': '64c48e810e47b4763e5d99eea00f09ff6f0ce605b4e72751407073094204b4e1', 'size_bytes': 14208}}


def verify_software_runtime(stage):
    directory=(stage/'software-runtime').resolve(strict=True)
    assert directory==stage/'software-runtime'
    info=directory.stat();assert info.st_uid==0 and not info.st_mode&0o022
    assert set(os.listdir(directory)) in (set(SOFTWARE_LIBRARIES),set(SOFTWARE_LIBRARIES)|{'LICENSE'})
    for name,row in SOFTWARE_LIBRARIES.items():
        path=directory/name;info=path.lstat();raw=path.read_bytes()
        assert path.resolve(strict=True)==path and path.is_file() and not path.is_symlink()
        assert info.st_uid==0 and not info.st_mode&0o022 and info.st_nlink==1
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    return dict(directory=str(directory),libraries=SOFTWARE_LIBRARIES,production_runtime_modified=False)


def verify_q15_boundary(record,fixture_record):
    output=record['stdout']+'\n'+record['stderr']
    assert re.search(r'^\[\s*SKIPPED\s*\]',output,re.MULTILINE) is None
    counts=re.findall(r'^\[  PASSED  \] ([0-9]+) tests?\.',output,re.MULTILINE)
    runs=re.findall(r'^\[==========\] ([0-9]+) tests? from .+ ran\.',output,re.MULTILINE)
    assert len(counts)==len(runs)==1
    observed=int(counts[0]);assert observed==int(runs[0]) and observed>=27
    expected=fixture_record.get('test_count')
    if expected is not None:assert type(expected) is int and expected>0 and observed==expected
    for case in Q15_BOUNDARY_CASES:
        pattern=r'^\[       OK \] '+re.escape(case)+r'(?: \([^\r\n]*\))?$'
        assert len(re.findall(pattern,output,re.MULTILINE))==1
    return dict(cases=list(Q15_BOUNDARY_CASES),passed_cases=list(Q15_BOUNDARY_CASES),test_count=observed,
        software_only=True,operational_window_started=False,hardware_qualification=False,scientific_measurements=0)


CHECKPOINT_RETENTION_CASES=('RetentionBudgetTests.test_early_checkpoint_archives_releases_and_acks_same_original_deadline', 'RetentionBudgetTests.test_expired_scope_rejects_without_ack_or_original_release', 'RetentionBudgetTests.test_request_beyond_caller_deadline_rejects_without_ack', 'RetentionBudgetTests.test_request_beyond_finite_composed_bound_rejects_without_ack')

parser=argparse.ArgumentParser(description='Install fresh runtime13 in check mode; never start a service.')
parser.add_argument('--operator-revision',required=True)
parser.add_argument('--clock-revision',required=True)
parser.add_argument('--worker-revision',required=True)
parser.add_argument('--runner-revision',required=True)
parser.add_argument('--runner-image',type=Path)
parser.add_argument('--worker-image',type=Path)
parser.add_argument('--expected-record-count',type=int,default=43)
parser.add_argument('--expected-label',action='append')
parser.add_argument('--stage',required=True,type=Path)
parser.add_argument('--archive-sha256',required=True)
parser.add_argument('--clock-image',required=True,type=Path)
parser.add_argument('--qualification-sha256',required=True)
parser.add_argument('--source-archive',type=Path)
parser.add_argument('--qualified-report',type=Path)
parser.add_argument('--native-stage',type=Path)
parser.add_argument('--native-archive',type=Path)
parser.add_argument('--dependency-stage',type=Path)
parser.add_argument('--reconciler-image',type=Path)
arguments=parser.parse_args()
assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)
assert arguments.worker_revision=='e203ea50b2b475f831911168fbb108dedf3e3bc5'
assert re.fullmatch('[0-9a-f]{40}',arguments.operator_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.clock_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.worker_revision)
assert arguments.expected_record_count==43
if arguments.expected_label is None:arguments.expected_label=list(EXPECTED_LABELS)
assert arguments.expected_label==EXPECTED_LABELS and len(set(arguments.expected_label))==43
for digest in (arguments.archive_sha256,arguments.qualification_sha256):
    assert re.fullmatch('[0-9a-f]{64}',digest)
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
assert stage.name=='operator-d531-20261205-13'
assert arguments.clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
archive=(arguments.source_archive or stage/'source.tar.gz').resolve(strict=True)
clock_image=arguments.clock_image.resolve(strict=True)
worker_image=(arguments.worker_image or stage/'cpu_prefetch_stage18_worker').resolve(strict=True)
runner_image=(arguments.runner_image or stage/'cpu_prefetch_runner').resolve(strict=True)
qualification_path=(arguments.qualified_report or stage/'results-qualified.json').resolve(strict=True)
package=Path('/opt/cpu-prefetch-stage18-demo-13')
recovery=Path('/run/cpu-prefetch-stage18-demo-operator-13')
native_stage=(arguments.native_stage or stage.parent/'native-aaac33b-20261202-02/package').resolve(strict=True)
dependency_stage=(arguments.dependency_stage or stage.parent/'dependencies-d503-20261202-01').resolve(strict=True)
native_archive=(arguments.native_archive or stage.parent/'native-software-aaac33b.tar.gz').resolve(strict=True)
reconciler_image=(arguments.reconciler_image or stage.parent/'reconcile-d502-20261202-01/libcpu_prefetch_stage18_reconcile_native.so').resolve(strict=True)
unit_root=Path('/run/systemd/system')
operator='cpu-prefetch-stage18-demo-operator-13.service'
observer='cpu-prefetch-stage18-demo-exit-13.service'
native_revision='aaac33b769c525698e450766a400c70fc6b21815'
clock_revision=arguments.clock_revision
clock_name='cpu_prefetch_q15_clock_qualification_tool'
data=Path('/var/lib/cpu-prefetch-stage18')
expected_data={'admission.lock','diagnostics-d513','stage18-demo-01','source-admission-01.json','source-admission-01.json.sig','stage18-demo-02','source-admission-02.json','source-admission-02.json.sig','stage18-demo-03','source-admission-03.json','source-admission-03.json.sig','stage18-demo-04','source-admission-04.json','source-admission-04.json.sig','stage18-demo-05','source-admission-05.json','source-admission-05.json.sig',
    'stage18-demo-06','source-admission-06.json','source-admission-06.json.sig','diagnostics-d521',
    'stage18-demo-07','source-admission-07.json','source-admission-07.json.sig',
    'stage18-demo-08','source-admission-08.json','source-admission-08.json.sig',
    'stage18-demo-09','source-admission-09.json','source-admission-09.json.sig',
    'stage18-demo-10','source-admission-10.json','source-admission-10.json.sig',
    'stage18-demo-11','source-admission-11.json','source-admission-11.json.sig',
    'stage18-demo-12','source-admission-12.json','source-admission-12.json.sig'}
assert set(os.listdir(data))==expected_data
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
state=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-04.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='24e8c0dc63a14b4695ddfef4d9edf325',ExecMainStatus='1')

state05=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-05.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state05.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='d8465fe54c6a4849be305ce384a5e048',ExecMainStatus='1')

state06=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-06.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state06.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='509a7293fa2946f28037928b2ef1ae2d',ExecMainStatus='1')

state07=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-07.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state07.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='e8a4814b2cf8492cb02ec1e11511d34a',ExecMainStatus='1')

state08=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-08.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state08.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='138e3e09454a455ca91498803a82ade1',ExecMainStatus='1')

state09=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-09.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state09.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='dfa043625ff440cfa1c514e9583aa275',ExecMainStatus='1')

state10=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-10.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state10.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='38b55c5737ea42e989a9a5caee40daec',ExecMainStatus='1')

state11=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-11.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state11.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='61ef33ece33f48899d8cc17b22374b17',ExecMainStatus='1')

state12=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-12.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state12.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='1bf088adddde4a46b369cc3661d576fe',ExecMainStatus='1')








for target in (package,recovery,unit_root/operator,unit_root/observer,data/'stage18-demo-13',
               data/'source-admission-13.json',data/'source-admission-13.json.sig',stage/'installation.json'):
    assert not os.path.lexists(target),str(target)
qualification_raw=qualification_path.read_bytes()
assert hashlib.sha256(qualification_raw).hexdigest()==arguments.qualification_sha256
assert qualification_path.stat().st_uid==0 and not qualification_path.stat().st_mode&0o022
qualification=json.loads(qualification_raw)
assert qualification['operator_revision']==arguments.operator_revision
assert qualification['source_archive_sha256']==arguments.archive_sha256
assert qualification['clock_revision']==arguments.clock_revision
assert qualification['worker_revision']==arguments.worker_revision
assert qualification['runner_revision']==arguments.runner_revision
assert Path(qualification['runner_image_path']).resolve(strict=True)==runner_image
software_runtime_binding=verify_software_runtime(stage)
assert qualification['software_runtime']==software_runtime_binding
assert Path(qualification['worker_image_path']).resolve(strict=True)==worker_image
assert len(qualification['records'])==arguments.expected_record_count
assert all(row['returncode']==0 for row in qualification['records'])
assert [row['label'] for row in qualification['records']]==arguments.expected_label
STORE_REGRESSIONS=('ServiceTests.test_real_store_opens_before_actual_execution_admission_and_closes_after_completion', 'ServiceTests.test_actual_admission_rejects_closed_store_without_publication_or_spawn', 'ServiceTests.test_store_open_failure_closes_before_any_platform_qualification_or_spawn', 'ServiceTests.test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds')
for label in ('service-normal','service-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['store_regression_tests']==record['store_regressions_passed']==list(STORE_REGRESSIONS)
    assert record['argv']==['/usr/bin/python3.14','-S','-B',str(stage/'source/tests/test_stage18_demo_service_v1.py'),'-v']
private='/opt/cpu-prefetch-stage18-demo-05/native'
native_prestart_argv=['/usr/bin/python3.14','-S','-B',str(stage/'source/tests/test_stage18_demo_native_process_v1.py')]
for option,name in (('library','predictor'),('zigzag-library','zigzag'),('reference-library','reference'),
                    ('join-library','join'),('reference-join-library','reference_join')):
    native_prestart_argv.extend(['--'+option,private+'/bin/libcpu_prefetch_stage18_'+name+'_native.so'])
native_prestart_argv.extend(['--zstd','/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7',
    '--native',str(worker_image),
    '--revision',arguments.worker_revision,
    '--prospective-plan',str(stage/'source'/'config/stage18/candidates/demo360-restart13-20261205/service-plan.json'),'-v'])
native_prestart_counts={}
for label in ('native_prestart-normal','native_prestart-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['argv']==native_prestart_argv
    assert record['native_prestart_regression_tests']==record['native_prestart_regressions_passed']==list(NATIVE_PRESTART_REGRESSIONS)
    assert type(record['native_prestart_test_count']) is int and record['native_prestart_test_count']>=len(NATIVE_PRESTART_REGRESSIONS)
    for test in NATIVE_PRESTART_REGRESSIONS:
        case,method=test.split('.')
        pattern=r'^'+re.escape(method)+r' \((?:__main__\.)?'+re.escape(test)+r'\) \.\.\. ok$'
        assert len(re.findall(pattern,record['stderr'],re.MULTILINE))==1
    counts=re.findall(r'^Ran ([0-9]+) tests? in ',record['stderr'],re.MULTILINE)
    assert len(counts)==1 and int(counts[0])==record['native_prestart_test_count']
    native_prestart_counts[label]=record['native_prestart_test_count']
publication_fixture=(stage/'cpu_prefetch_stage18_native_session_tests').resolve(strict=True)
publication_record=qualification['publication_fixture']
assert Path(qualification['publication_fixture_path']).resolve(strict=True)==publication_fixture
assert publication_record['qualification_source_revision']==arguments.worker_revision and publication_record['source_clean'] is True
publication_raw=publication_fixture.read_bytes()
assert len(publication_raw)==publication_record['size_bytes'] and hashlib.sha256(publication_raw).hexdigest()==publication_record['sha256']
publication_argv=['/usr/bin/python3.14','-S','-B',str(stage/'source/tests/test_stage18_native_backend_v1.py'),
    '--native',str(publication_fixture),'--profile','publication-thread']
publication_counts={}
for label in ('publication_thread-normal','publication_thread-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['argv']==publication_argv
    proof=verify_publication_thread(record,publication_record)
    assert record['publication_thread_proof']==proof
    assert record['publication_thread_cases']==record['publication_thread_cases_passed']==list(PUBLICATION_CASES)
    publication_counts[label]=proof['native_cases']
q15_fixture=(stage/'cpu_prefetch_q15_probe_tests').resolve(strict=True)
q15_record=qualification['q15_fixture']
assert Path(qualification['q15_fixture_path']).resolve(strict=True)==q15_fixture
assert q15_record['qualification_source_revision']==arguments.runner_revision and q15_record['source_clean'] is True
raw=q15_fixture.read_bytes();assert len(raw)==q15_record['size_bytes'] and hashlib.sha256(raw).hexdigest()==q15_record['sha256']
q15_counts={}
for label in ('q15_boundary-normal','q15_boundary-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['argv']==[str(q15_fixture),'--gtest_color=no']
    proof=verify_q15_boundary(record,q15_record);assert record['q15_boundary_proof']==proof
    q15_counts[label]=proof['test_count']
retention_peer=(stage/'cpu_prefetch_stage18_demo_checkpoint_peer').resolve(strict=True)
peer_record=qualification['retention_peer']
assert Path(qualification['retention_peer_path']).resolve(strict=True)==retention_peer
assert peer_record['qualification_source_revision']=='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84' and peer_record['source_clean'] is True
assert peer_record['build_type']=='Release' and peer_record['compiler']==dict(id='GNU',version='16.1.1')
assert peer_record['scope']=='SOFTWARE_IPC_PEER_ONLY_NO_CAPTURE_OR_HARDWARE_AUTHORITY'
peer_raw=retention_peer.read_bytes()
assert len(peer_raw)==peer_record['size_bytes'] and hashlib.sha256(peer_raw).hexdigest()==peer_record['sha256']
checkpoint_retention_argv=['/usr/bin/python3.14','-S','-B',str(stage/'source'/'tests/test_stage18_demo_retention_budget_v1.py')]
checkpoint_retention_argv.extend(['--native-peer',str(retention_peer)])
for option,name in (('library','predictor'),('zigzag-library','zigzag'),('reference-library','reference'),
                    ('join-library','join'),('reference-join-library','reference_join')):
    checkpoint_retention_argv.extend(['--'+option,private+'/bin/libcpu_prefetch_stage18_'+name+'_native.so'])
checkpoint_retention_argv.extend(['--zstd','/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'])
checkpoint_retention_argv.append('-v')
checkpoint_retention_counts={}
for label in ('checkpoint_retention-normal','checkpoint_retention-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['argv']==checkpoint_retention_argv
    assert record['checkpoint_retention_cases']==record['checkpoint_retention_cases_passed']==list(CHECKPOINT_RETENTION_CASES)
    counts=re.findall(r'^Ran ([0-9]+) tests? in ',record['stderr'],re.MULTILINE)
    assert len(counts)==1 and int(counts[0])==record['checkpoint_retention_test_count']>=len(CHECKPOINT_RETENTION_CASES)
    for test in CHECKPOINT_RETENTION_CASES:
        case,method=test.split('.')
        pattern=r'^'+re.escape(method)+r' \((?:__main__\.)?'+re.escape(test)+r'\) \.\.\. ok$'
        assert len(re.findall(pattern,record['stderr'],re.MULTILINE))==1
    checkpoint_retention_counts[label]=record['checkpoint_retention_test_count']
assert 'corrected-clock-self-test' in arguments.expected_label
clock_test=next(row for row in qualification['records'] if row['label']=='corrected-clock-self-test')
assert len(clock_test['argv'])==2 and clock_test['argv'][1]=='--self-test'
assert Path(clock_test['argv'][0]).resolve(strict=True)==clock_image
assert qualification['scientific_measurements']==0 and qualification['operational_window_started'] is False
assert qualification['source_bank_generated'] is False and qualification['hardware_qualification'] is False
assert qualification['production_start_grant'] is False

def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        while block:=stream.read(1024**2):digest.update(block)
    return digest.hexdigest()

def write(path,raw,mode=0o444):
    path.parent.mkdir(mode=0o755,parents=True,exist_ok=True)
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,mode)
    with os.fdopen(descriptor,'wb') as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())

assert sha(archive)==arguments.archive_sha256
package.mkdir(mode=0o755)
source=package/'source';source.mkdir(mode=0o755)
with tarfile.open(archive) as transport:
    assert transport.pax_headers.get('comment')==arguments.operator_revision
    members=transport.getmembers()
    assert 0<len(members)<20000 and sum(member.size for member in members)<1024**3
    for member in members:
        relative=Path(member.name)
        assert not relative.is_absolute() and '..' not in relative.parts
        if member.isdir():(source/relative).mkdir(mode=0o755,parents=True,exist_ok=True)
        else:
            assert member.isreg()
            write(source/relative,transport.extractfile(member).read(),0o555 if member.mode&0o111 else 0o444)

constants_spec=importlib.util.spec_from_file_location('_runtime13_constants',source/'tools/stage18_demo_service_admission_v1.py')
constants=importlib.util.module_from_spec(constants_spec);constants_spec.loader.exec_module(constants)
assert constants.PACKAGE==Path('/opt/cpu-prefetch-stage18-demo-13')
assert constants.SOURCE==constants.PACKAGE/'source'
assert constants.CAMPAIGN==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-13')
assert constants.PREDECESSOR==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-04')
assert constants.STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-05')
assert constants.LAST_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-06')
assert constants.PRESTART_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-07')
assert constants.COLLECTION_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-08')
assert constants.COLLECTION_STOPPED_FILES=={'clock-qualification/completion.json': 'e1a1f197c518a629583109524e516d12174c5fd63ccfbc4e206ab84ab618fb85', 'clock-qualification/far/result.json': '52a739132290ac1f7005971fb1a233e318ed77d4c7ec3e614e474c8e4310cda7', 'clock-qualification/near/result.json': '3d765f407542fd80c2d985a61ccb8a46823b5799de2a7387a3959b43ea51a476', 'controller/attempt.json': 'd636b76c7e33ed6fc3846fdb178086ca77e767a7d3f0769a3867c14b0249aad1', 'controller/completion-failure.json': '2cbce918c179c86296bd65b276c2c58752bfe383a06c91ed34aed340c698f306', 'controller/grant-sent.json': 'b109f8b78e8d5501f2d536c39937a64b3642c70351baade485bbaa2c40467c85', 'controller/terminal.json': '79c7f943a381ed71529af2931693dc404020863898255abf81a8d531b0ac08d0', 'execution-admission.json': 'cc7375193cf0d7ae5ce67bae5e7ab1dc95a9f3f6d89da365e22f670363ed5ee3', 'exit/preparation.json': '92f019029db67e934e24ff9f73469101a0153153ddde71a9b36a09811e6692c5', 'native/s18-e0-attempt.json': 'c1b52c1216fd4e37901439129f1f99172bed9c584e613e0b37f705d198a8e7db', 'native/s18-e0-checkpoint.json': '0bb79e2bcd2576602e2140b1f5e8267bac733fbc5d9678e0d1812653f2a77afa', 'native/s18-e0-native-record.json': 'd2dbfba358d74d6dc9a44981e5dff755829250faf46e3eb0239cb264516ff402', 'native/s18-native-session-ledger.json': '7791af78eb7eefcf03fb2c243ae1ebbb5496599765933ceff11a2edb6b3d727f', 'native/s18-native-worker-entry.json': 'ef1b16c6e2361c350219dcdd9ece5eff84c5efb4f7fc6b6ea6d29ffa55f9fa34', 'platform/normal-restoration.json': '371913818e43582571aeab75aaeffb70f5cc6572a240441277ab845447aa1694', 'q15-qualification/terminal.json': '647160d6fb1bea3f61a870f2abac170ca72fbfd481c5c25e1d75dfd54f8b7189', 'sources/author-complete.json': 'b67e3a54376c89fb87839249e2c1b1b3f5611f4cc5d965fc07e51d8cd811e197', 'sources/failure.json': '86b19db65a7cb23ce324976e63bfaf8dc7c2152346e4930e17b663a4e3980344', 'sources/verified-bank.json': 'd4e6fd98c0aba775be42d5032fd27350bac3627b56b946a1a0269a0c7e96e069', 'start.json': 'c451cb21d2dee5f5bf70c9c2755fd4a09e3f1abdedeb3bc20ac7e2756ff93709'}
assert constants.COLLECTION_STOPPED_SOURCE_ADMISSION_SHA=='22345e84adb797e8d6febfcc2c7333667470f4486c93dcd0da4440d527b65e7d'
assert set(constants.PRESTART_STOPPED_FILES)==set(('start.json', 'sources/failure.json', 'sources/verified-bank.json', 'clock-qualification/completion.json', 'clock-qualification/near/result.json', 'clock-qualification/far/result.json', 'q15-qualification/terminal.json', 'execution-admission.json', 'platform/normal-restoration.json', 'platform/normal-platform.json'))
assert re.fullmatch('[0-9a-f]{64}',constants.PRESTART_STOPPED_SOURCE_ADMISSION_SHA)
assert constants.PLAN=='config/stage18/candidates/demo360-restart13-20261205/service-plan.json'
assert constants.NATIVE_REVISION=='aaac33b769c525698e450766a400c70fc6b21815'
assert constants.WORKER_REVISION==arguments.worker_revision
assert constants.RUNNER_REVISION==arguments.runner_revision
assert constants.RUNNER_IMAGE=='cpu_prefetch_runner'
assert constants.RUNNER_QUALIFIED=='docs/evidence/stage18/Q15-D529-20261205-01/runner-image.json'
assert constants.Q15_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-09')
assert constants.NEXT_Q15_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-11')
assert constants.RETENTION_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12')
assert constants.RETENTION_STOPPED_FILES=={'clock-qualification/completion.json': 'b31f6d3a5bddf0f50716925981b4cf34e81c7adb3b491454c9f79bf16be8152a', 'clock-qualification/far/result.json': '2e71f157fe48a4f4d215542b01d8a373e4d40f302a195c0b5e57dc8cf347a8cf', 'clock-qualification/near/result.json': '0b9a700790e75855e6ff68835eb08b5c7ceb0a62a72ab18e9be02f83d62acf76', 'controller/attempt.json': '7acbda1432997f4f5ef4b3301495fddb37d967a932c4d09ab95a742873ef7e61', 'controller/completion-failure.json': '27e056086a6ef728a667ee37d8bc247ecb38bae83e6d5effe7d2620931cf3623', 'controller/grant-sent.json': '2fa4404b91f7d9da53277ef48e9851c3c523351a629db3f80ab842e64eee08d2', 'controller/terminal.json': 'a04a6917e8c056ac68579089955fcab841a118f89feb64a6037399702e550897', 'execution-admission.json': '81f377c4f48b84d4fd58e3bce33eba8b6d19a09570dfa4c228d40fc42dd2083f', 'exit/preparation.json': '91405514b1872993efc626c8b69fd906f7b158127b2550171e0744d02b45c32c', 'native/s18-e0-attempt.json': '93e000700a5f192ce100f1ba596675bec4832705903bc06d7c608c3ad2f0e9ef', 'native/s18-e0-checkpoint.json': '0eee0004875809697fd7adb54f5a7e91c071f899e5336b141fb844ee41a495e5', 'native/s18-e0-native-record.json': '0c1eafbc2b5049232c5c630ba801646af71f764421dd01410fa8a301193cd1da', 'native/s18-native-worker-entry.json': '88261c489f4fbaa8ed3a3299d50c7429c3f1852eecded723f35d66ebd3c2ded1', 'platform/normal-restoration.json': '60781cfd2998fe47ba882d2de6aad2d8912c338807c3533e44482d577dfaf411', 'q15-qualification/terminal.json': '385ac5e5cd5696e8814a3849fbff94be3da540364e9839123010677cbdcd3ebe', 'sources/author-complete.json': '779466caa998bbd77f191f5729c768ff3a8adda71d4bf9556a1e6ffdebbc8f88', 'sources/failure.json': '5d4151ae5acd769e6ec269db68583c2c18823b5640d375d2ff46e0b1b08e5f32', 'sources/verified-bank.json': 'b8812c59e034af040541886b7da749c3e80acdfdc11a368f9725d35aea93e8bf', 'start.json': '52cd8b4b3d0e2fdfd57af5d847fb5fa04414093e9c16b6be5750f3bf42c84fb7'}
assert constants.RETENTION_STOPPED_RAW=={'s18-e0-control.json': {'sha256': '1e263e2fb22d90caeb69c1518c9745f0968a9563419ce1a563debbdb79e267d0', 'size_bytes': 16799329}, 's18-e0-measurement-consumer.bin': {'sha256': '8471ccaa17605264a9623336524a089d3e9deddea9da87c94b5b183306660e48', 'size_bytes': 53485568}, 's18-e0-measurement-producer.bin': {'sha256': '3a9988c4ed64d3fd4dc55f806ece61e47ce44cbb39c85359d506a743fa83709f', 'size_bytes': 70199808}, 's18-e0-node-order.bin': {'sha256': '2193e0e0b923d4aa9a0d4e051a673be9936d8c9cfb5f3740b1e601142a652fac', 'size_bytes': 4104}, 's18-e0-warmup-consumer.bin': {'sha256': '8b34867b4320dba0290b7f0b37dde726372bbff8b204f5fcfd5e76261346c5a7', 'size_bytes': 267172224}, 's18-e0-warmup-producer.bin': {'sha256': 'f969a76009f180996bb92947515f8066b7fced83143664c564d11d693d5dda7c', 'size_bytes': 350663544}}
assert constants.RETENTION_STOPPED_SOURCE_ADMISSION_SHA=='f43ebb291db2848ca62abab3f90aca6642fd33a65f0d98434870458272a58db7'
assert constants.NEXT_Q15_STOPPED_FILES=={'clock-qualification/completion.json': '86970d081d1dc0543547d9a811f7870433d520f8dd9dfb6548d306eb4624bc53', 'clock-qualification/far/result.json': 'b18a759d1bc8f1fc37b7e3cbcf1a1467bd7f464e78ac1d34e44c0782824fc0d6', 'clock-qualification/near/result.json': 'ae33f65b738a5b529a811bddb8ea22e39e936f1cf7beaac592602347426bcbc5', 'platform/normal-restoration.json': '164ef43db9dff61b078d4c2738f501817c2f828ec4aceef619b91dc9dd78a147', 'q15-qualification/terminal.json': '0dddde5edbaf9acf84a0de017f1ae76b223c8748ec40355dde48c4cf9cf4dc5c', 'sources/author-complete.json': 'ceb3d945939e758cc003d7c4309c2c36f1036219636939192c874e0b968197fe', 'sources/failure.json': '3d1630831907a192ef741749499670fc04509f44b048fc9d6974149504173294', 'sources/verified-bank.json': '47ba68967f72752f0c9e701353f0ff8b19a32763125f37f63fa1c54ba165a58c', 'start.json': '573acde72daffc5c06f8740e9b656a210fda08e6a55aae08105d2a42daf11046'}
assert constants.NEXT_Q15_STOPPED_SOURCE_ADMISSION_SHA=='05ff0135b4b33055625205bb8e225fbee60e6a48d13bd506ddebdee88c77229c'
assert constants.HANDOFF_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-10')
assert constants.HANDOFF_STOPPED_FILES=={'clock-qualification/completion.json': '91048c60040e0d2784a84b6402d3765eeeb4f1c5a45b618e611fde45f6f3c04c', 'clock-qualification/far/result.json': 'c36eabb2fa9a4a330e1ef9a0d30b259d6c2143db6d525058de2558003fc62a5f', 'clock-qualification/near/result.json': '109b86b7e66c4fc808be51e689445e44aa4dc57e951c10095db703e436772b88', 'controller/attempt.json': '15e21166ff33cc5692281f7376dd4219eb06a01dd4f9e9f760020dedf2e0e6ef', 'controller/completion-failure.json': 'ac657dc3cd4ad277fdda13acf6a7a23ca643fac6823144a00df002dcb026c694', 'controller/grant-sent.json': '3592b1738c003d207dc34c7875fd16f25b384e449ca72751cd269c71d0913ac3', 'controller/terminal.json': '38e3f258e5994b0877309d0619f6ef1d84597502a8cd50309a37904b98db1c60', 'execution-admission.json': 'f10e9a899ddfa40915ebcbc5b94a47704de489152cf2e5483b3ac7e39d69f512', 'exit/preparation.json': '76d2e487cdb29c72eb58533aaac39d244c8a965bbd2b76b4113702f147e6aadf', 'native/s18-e0-attempt.json': 'f99f68982e1b3346977e6a09df79009880f3c9c07ea59f097c24d9a91230d07b', 'native/s18-e0-checkpoint.json': '28cb0dfc74b3e66ef898ddebf47c69d50c214c601abb506113b521f25f6f548f', 'native/s18-e0-native-record.json': '73b1003a6b3a66a20d9fb6d1ab85bbd48f88971bf9dc6cbcefeb021d5494587d', 'native/s18-native-worker-entry.json': '5c278d60e665d8b81cd445bf26822e80b8bc3f499e7cb7433e5308cd89d6b8a1', 'platform/normal-restoration.json': 'aadc304edd06c29ffa6c3d82c79dbac735e40ab0644cc30c04ed010dae655c22', 'q15-qualification/terminal.json': '30d52e07896dc4be05f16c37f9cfcb62a5987c127a66241465ab691810cf254d', 'sources/author-complete.json': 'f444f39c10b481e4f308ac50837ca9f828ecec729291407a2c140c4c16470049', 'sources/failure.json': '088083c0e4eb074731177ff5c687a3754aa4cb4d26ff25757d6b381c7f9c42e6', 'sources/verified-bank.json': '054d6b4a7cd24143140eb640dc3076e876518470e46c7997ece144c8eb8c3c43', 'start.json': '527cb958d961324d688acfe8c2c2a2061037c1acb0105b13d1ef378be569b004'}
assert constants.HANDOFF_STOPPED_RAW=={'s18-e0-control.json': {'sha256': '198c6a709fb1cc17a58605823d4db00fec198f3de6d5565f01fe4b3283378ce8', 'size_bytes': 16799517}, 's18-e0-measurement-consumer.bin': {'sha256': '62e6216fff2ae27ddb020991a8a89b8bdf834616d83202d5d21159b32382310f', 'size_bytes': 53485568}, 's18-e0-measurement-producer.bin': {'sha256': '992fc23f9f3105d7dd280061a9822a2632e4590bf903d0e8f6e79e3d0bf0e935', 'size_bytes': 70199808}, 's18-e0-node-order.bin': {'sha256': '2193e0e0b923d4aa9a0d4e051a673be9936d8c9cfb5f3740b1e601142a652fac', 'size_bytes': 4104}, 's18-e0-warmup-consumer.bin': {'sha256': '7faab972499883bff397fb01bed09fefbbe80b028c58aa50569e94b726e0b71f', 'size_bytes': 267172224}, 's18-e0-warmup-producer.bin': {'sha256': '1b4da5bb09ba1a6b458898c85c3af2d38fc57c5ad77355f4c3a00b45537350f2', 'size_bytes': 350663544}}
assert constants.HANDOFF_STOPPED_SOURCE_ADMISSION_SHA=='22071f142f4c92d6a7a2d31ef5b31ac2d73ce20f5b93c2265444dbdcd4323a6f'
assert constants.Q15_STOPPED_FILES=={'start.json': 'dbcefcacd815a589702c04fab8fe71ed83744bb6af2cf4adec4b5ca26cd12eca', 'sources/author-complete.json': '91f2a96776b6284613c89b5f8188e496c9492192ac5794a40bb5dadfec0bb470', 'sources/failure.json': '3d1630831907a192ef741749499670fc04509f44b048fc9d6974149504173294', 'sources/verified-bank.json': 'ab9f045b5199db7bb78798a4ac7bacf73d0794e2a1eeddd2b0038121684a599e', 'clock-qualification/completion.json': 'b78868f7dc26ff7a1afa1f4228196b536dc4b7f7556c27872c85dee0e764f529', 'clock-qualification/near/result.json': '8e2698c6bc060b49c15862c186316d42607f10eac5039668e0c25d2449daef17', 'clock-qualification/far/result.json': '98138965497b64f6fd8ab81a789487c70c6587783e93e7ee23fd518f4dee209f', 'q15-qualification/terminal.json': '93ba6e4a0b694aabfbc1e30470c09184c59b0d5d07ff43fb35f34ebf41535cac', 'platform/normal-restoration.json': '7085603c1d2790615e7f6186ffe7581f168802891c07ff4f1102cb6a42f9f569'}
assert constants.Q15_STOPPED_SOURCE_ADMISSION_SHA=='12071333a56cb8eeea76a66a16735469ffcdf901a6e2f2c7c9c9030f09487e36'
assert constants.WORKER_IMAGE=='cpu_prefetch_stage18_worker'
assert constants.WORKER_QUALIFIED=='docs/evidence/stage18/PUBLICATION-D526-20261204-01/worker-image.json'
assert constants.CLOCK_REVISION==clock_revision
assert constants.CLOCK_QUALIFIED=='docs/evidence/stage18/CLOCK-D522-20261204-01/clock-image.json'
assert constants.PROFILE_SCHEMA=='cpu-prefetch-stage18-demo-service-profile/5'
assert constants.PLAN_SCHEMA=='cpu-prefetch-stage18-demo-service-plan/3'

manifest_raw=(dependency_stage/'python-dependencies.json').read_bytes()
assert hashlib.sha256(manifest_raw).hexdigest()=='1266ba9d3097d1e51087e845966d771eb5bc9c8aaa978c0dcbb5bc3a357f8cc5'
dependencies=json.loads(manifest_raw)
assert len(dependencies['files'])==134
for row in dependencies['files']:
    relative=Path(row['path']);assert not relative.is_absolute() and '..' not in relative.parts and relative.parts[0]=='python'
    raw=(dependency_stage/relative).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    write(package/relative,raw)
native=package/'native'
images=json.loads((source/'docs/evidence/stage18/NATIVE-SOFTWARE-D500-20261202-01/package-images.json').read_bytes())
supplement=json.loads((source/'docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/reconciler-image.json').read_bytes())
assert len(images)==13 and len(supplement)==1 and not set(images).intersection(supplement)
images.update(supplement)
corrected=json.loads((source/'docs/evidence/stage18/CLOCK-D522-20261204-01/clock-image.json').read_bytes())
assert set(corrected)=={clock_name} and clock_name in images
images[clock_name]=corrected[clock_name]
worker_records=json.loads((source/constants.WORKER_QUALIFIED).read_bytes())
worker_name='cpu_prefetch_stage18_worker'
assert set(worker_records)=={worker_name} and worker_name in images
images[worker_name]=worker_records[worker_name]
assert images[worker_name]['build_type']=='Release'
assert qualification['worker_image']==images[worker_name]
publication_records=json.loads((source/'docs/evidence/stage18/PUBLICATION-D526-20261204-01/software-fixtures.json').read_bytes())
assert set(publication_records)=={'cpu_prefetch_stage18_native_session_tests'}
assert publication_records['cpu_prefetch_stage18_native_session_tests']==publication_record
runner_name='cpu_prefetch_runner'
runner_records=json.loads((source/constants.RUNNER_QUALIFIED).read_bytes())
assert set(runner_records)=={runner_name} and runner_name in images
images[runner_name]=runner_records[runner_name]
assert images[runner_name]['build_type']=='Release' and qualification['runner_image']==images[runner_name]
q15_records=json.loads((source/'docs/evidence/stage18/Q15-D529-20261205-01/software-fixtures.json').read_bytes())
assert set(q15_records)=={'cpu_prefetch_q15_probe_tests'} and q15_records['cpu_prefetch_q15_probe_tests']==q15_record
peer_records=json.loads((source/'docs/evidence/stage18/RETENTION-D528-20261205-01/software-peers.json').read_bytes())
assert set(peer_records)=={'cpu_prefetch_stage18_demo_checkpoint_peer'}
assert peer_records['cpu_prefetch_stage18_demo_checkpoint_peer']==peer_record
assert len(images)==14
for name,row in images.items():
    origin=runner_image if name==runner_name else worker_image if name==worker_name else clock_image if name==clock_name else reconciler_image if name in supplement else native_stage/'bin'/name
    raw=origin.read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    assert row['qualification_source_revision']==(arguments.runner_revision if name==runner_name else arguments.worker_revision if name==worker_name else clock_revision if name==clock_name else native_revision)
    assert row['source_clean'] is True
    write(native/'bin'/name,raw,0o444 if name.endswith('.so') else 0o555)
assert sha(native_archive)=='84aa2f8559961bc8e01883119fe4d34406a37eb712bc56583cf8665a8836de77'
with tarfile.open(native_archive) as transport:
    for name in ('libstdc++.so.6','libgcc_s.so.1'):
        candidates=[member for member in transport.getmembers() if member.name.endswith('runtime/'+name)]
        assert len(candidates)==1 and candidates[0].isreg()
        raw=transport.extractfile(candidates[0]).read()
        assert raw==(native_stage/'runtime'/name).read_bytes()
        write(native/'runtime'/name,raw)
write(native/'manifest/package-images.json',(json.dumps(images,sort_keys=True,indent=2)+'\n').encode())
entry=package/'stage18_demo_service_v1.py';write(entry,(source/'tools/stage18_demo_service_v1.py').read_bytes())
files=[]
for path in sorted(package.rglob('*')):
    assert not path.is_symlink()
    if path.is_file():files.append(dict(path=str(path.relative_to(package)),size_bytes=path.stat().st_size,sha256=sha(path)))
interpreter=Path('/usr/bin/python3.14')
clock_policy=json.loads((source/'config/stage18/clock-policy-demo-v3.json').read_bytes())
clock_policy_raw=json.dumps(clock_policy,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
clock_policy_sha256=hashlib.sha256(clock_policy_raw).hexdigest()
assert clock_policy['policy_id']=='CLOCK-QUAL-LMRV3-DEMO-ONLY'
policy_spec=importlib.util.spec_from_file_location('_runtime13_policy',source/'tools/stage18_demo_clock_policy_v3.py')
policy=importlib.util.module_from_spec(policy_spec);policy_spec.loader.exec_module(policy)
policy.verify_binding(clock_policy,clock_policy_sha256)
assert clock_policy_sha256=='ecaa42dc09e1c311693d6cd7255fc1aba8f57e3b95d5781b8738c16a307a35dc'
assert qualification['clock_policy']==clock_policy and qualification['clock_policy_sha256']==clock_policy_sha256
assert qualification['expected_labels']==EXPECTED_LABELS
assert clock_policy['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)

assert clock_policy['schema_version']=='cpu-prefetch-stage18-demo-clock-policy/3'
assert clock_policy['per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=20000000)
assert clock_policy['strict_per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=10000000)
assert clock_policy['strict_policy_limits']==dict(interval_width_picoseconds=200000,offset_lower_picoseconds=-100000,
    offset_upper_picoseconds=100000,midpoint_range_twice_picoseconds=100000)
assert clock_policy['exploratory_only'] is True and clock_policy['latency_correction_applied'] is False
assert clock_policy['continuous_latency_error_guarantee'] is False

profile=dict(schema_version='cpu-prefetch-stage18-demo-service-profile/5',
    operator_revision=arguments.operator_revision,worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,
    native_revision='aaac33b769c525698e450766a400c70fc6b21815',files=files,
    clock_policy=clock_policy,clock_policy_sha256=clock_policy_sha256,
    interpreter=dict(size_bytes=interpreter.stat().st_size,sha256=sha(interpreter)),
    plan_sha256=sha(source/constants.PLAN))
profile_raw=(json.dumps(profile,sort_keys=True,separators=(',',':'))+'\n').encode()
assert len(profile_raw)<8*1024**2
write(package/'profile.json',profile_raw);profile_sha=hashlib.sha256(profile_raw).hexdigest()
spec=importlib.util.spec_from_file_location('_fixed_entry',entry)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
helper=module._load_admission();helper.authenticate(profile_sha,'check')
importlib.invalidate_caches()
module._activate_source();components=module._components()
assert components.platform.UNIT==operator and components.platform.RECOVERY_SCRIPT==recovery/'stop_post.py'
assert components.platform.isolation.UNIT=='cpu-prefetch-recovery-stage18-demo-13.service'
assert components.platform.isolation.EVIDENCE==data/'stage18-demo-13/isolation'
assert components.exit.OBSERVER==observer and components.exit.PACKAGE==package and components.exit.ENTRY==entry
import stage18_demo_service_plan_v1 as plans
import stage17_s180_owner_replay_v1
plan=plans.validate(json.loads((source/helper.PLAN).read_bytes()))
assert plans.NATIVE_ENTRY_BYTES==65536
assert plan['native_budgets']['checkpoint_bytes']==plan['analysis']['maximum_checkpoint_bytes']==8*1024**2
assert plan['analysis']['maximum_checkpoint_bytes']<=min(plan['analysis']['maximum_metadata_bytes'],plan['analysis']['maximum_original_bytes'])
assert sum(plan['native_budgets'][key] for key in ('source_loading_ns','worker_ns','checkpoint_ns','feedback_ns'))==540*10**9
assert plan['native_budgets']['total_output_bytes']==3500000000000
assert plan['sink_limits']['total_bytes']==3500000065536
assert plan['sink_limits']['total_bytes']-plan['native_budgets']['total_output_bytes']==plans.NATIVE_ENTRY_BYTES
components.operator.inputs.verify(json.loads((source/helper.DECLARATION).read_bytes()),deadline_ns=time.monotonic_ns()+60*10**9)
helper._python_dependencies()
assert helper.CLOCK_REVISION==clock_revision and helper.NATIVE_REVISION==native_revision
assert helper.PLAN==constants.PLAN and helper.PREDECESSOR==constants.PREDECESSOR
assert helper.STOPPED_ATTEMPT==constants.STOPPED_ATTEMPT
assert helper.LAST_STOPPED_ATTEMPT==constants.LAST_STOPPED_ATTEMPT
assert helper.PRESTART_STOPPED_ATTEMPT==constants.PRESTART_STOPPED_ATTEMPT
assert helper.COLLECTION_STOPPED_ATTEMPT==constants.COLLECTION_STOPPED_ATTEMPT
assert helper.WORKER_REVISION==arguments.worker_revision and helper.WORKER_QUALIFIED==constants.WORKER_QUALIFIED
assert helper.RUNNER_REVISION==arguments.runner_revision and helper.RUNNER_QUALIFIED==constants.RUNNER_QUALIFIED
assert helper.Q15_STOPPED_ATTEMPT==constants.Q15_STOPPED_ATTEMPT
assert helper.HANDOFF_STOPPED_ATTEMPT==constants.HANDOFF_STOPPED_ATTEMPT
assert helper.NEXT_Q15_STOPPED_ATTEMPT==constants.NEXT_Q15_STOPPED_ATTEMPT
assert helper.RETENTION_STOPPED_ATTEMPT==constants.RETENTION_STOPPED_ATTEMPT
assert helper._qualified_images(time.monotonic_ns()+60*10**9)==images
loader_environment=dict(PATH='/usr/bin:/bin',LC_ALL='C',LANG='C',TZ='UTC',LD_LIBRARY_PATH=str(native/'runtime'))
loader_records=[]
for name in (clock_name,'cpu_prefetch_runner','cpu_prefetch_stage18_worker'):
    image=components.clocks.runtime.ImageBinding(native/'bin'/name,images[name]['size_bytes'],images[name]['sha256'])
    assert components.clocks._child_environment(image)==loader_environment
    loaded=subprocess.run(['/usr/bin/ldd',str(image.path)],stdin=subprocess.DEVNULL,capture_output=True,
        timeout=30,env=loader_environment,check=False)
    assert loaded.returncode==0 and len(loaded.stdout)<=65536 and len(loaded.stderr)<=65536
    output=loaded.stdout.decode();assert 'not found' not in output
    bindings={}
    for library in ('libstdc++.so.6','libgcc_s.so.1'):
        matches=re.findall(r'^\s*'+re.escape(library)+r'\s+=>\s+(\S+)\s+\(',output,re.MULTILINE)
        assert len(matches)==1 and Path(matches[0]).resolve(strict=True)==native/'runtime'/library
        bindings[library]=dict(path=matches[0],sha256=sha(native/'runtime'/library))
    loader_records.append(dict(image=name,returncode=loaded.returncode,stdout=output,stderr=loaded.stderr.decode(),
        environment=loader_environment,private_libraries=bindings))
write(stage/'private-runtime-loader.json',(json.dumps(loader_records,sort_keys=True,indent=2)+'\n').encode(),0o600)
predecessor=SimpleNamespace(declaration=json.loads((source/helper.DECLARATION).read_bytes()),prior_epochs={},retained_bank=None)
probe_started=time.monotonic_ns()
probe_deadline=probe_started+180*10**9
helper._retained_predecessor(predecessor,probe_deadline)
helper._stopped_attempt(predecessor,probe_deadline)
helper._last_stopped_attempt(predecessor,probe_deadline)
helper._prestart_stopped_attempt(predecessor,probe_deadline)
helper._collection_stopped_attempt(predecessor,probe_deadline)
helper._q15_stopped_attempt(predecessor,probe_deadline)
helper._handoff_stopped_attempt(predecessor,probe_deadline)
helper._next_q15_stopped_attempt(predecessor,probe_deadline)
helper._retention_stopped_attempt(predecessor,probe_deadline)
assert predecessor.retained_bank is not None
assert len(predecessor.prior_epochs)==(len(helper.PRIOR_FILES)+len(helper.STOPPED_FILES)
    +len(helper.LAST_STOPPED_FILES)+len(helper.DIAGNOSTIC_FILES)+len(helper.PRESTART_STOPPED_FILES)
    +len(helper.COLLECTION_STOPPED_FILES)+len(helper.Q15_STOPPED_FILES)
    +len(helper.HANDOFF_STOPPED_FILES)+len(helper.HANDOFF_STOPPED_RAW)+len(helper.NEXT_Q15_STOPPED_FILES)+len(helper.RETENTION_STOPPED_FILES)+len(helper.RETENTION_STOPPED_RAW)+9)==132
expected_bindings=set(helper.PRIOR_FILES)|{'original-source-admission','stopped05-reservation'}|{
    'stopped05/'+name for name in helper.STOPPED_FILES}
expected_bindings|={'stopped06-reservation'}|{'stopped06/'+name for name in helper.LAST_STOPPED_FILES}
expected_bindings|={'d521/'+name for name in helper.DIAGNOSTIC_FILES}
expected_bindings|={'prestart07-reservation'}|{'prestart07/'+name for name in helper.PRESTART_STOPPED_FILES}
expected_bindings|={'collection08-reservation'}|{'collection08/'+name for name in helper.COLLECTION_STOPPED_FILES}
expected_bindings|={'q15stopped09-reservation'}|{'q15stopped09/'+name for name in helper.Q15_STOPPED_FILES}
expected_bindings|={'handoff10-reservation'}|{'handoff10/'+name for name in helper.HANDOFF_STOPPED_FILES}
expected_bindings|={'handoff10-raw/'+name for name in helper.HANDOFF_STOPPED_RAW}
expected_bindings|={'q15stopped11-reservation'}|{'q15stopped11/'+name for name in helper.NEXT_Q15_STOPPED_FILES}
expected_bindings|={'retention12-reservation'}|{'retention12/'+name for name in helper.RETENTION_STOPPED_FILES}
expected_bindings|={'retention12-raw/'+name for name in helper.RETENTION_STOPPED_RAW}
assert len(expected_bindings)==132
assert set(predecessor.prior_epochs)==expected_bindings
predecessor.retained_bank.check(time.monotonic_ns()+30*10**9)
assert set(os.listdir(data))==expected_data
probe=dict(status='ACTUAL_ROOT_CAPSULE_AND_RETAINED_PREDECESSOR_VERIFIED',
    elapsed_ns=time.monotonic_ns()-probe_started,bindings=len(predecessor.prior_epochs),
    source_generation=False,window_started=False,execution_authority=False)
write(stage/'retained-predecessor-readonly.json',(json.dumps(probe,sort_keys=True,indent=2)+'\n').encode(),0o600)
recovery.mkdir(mode=0o755)
write(recovery/'stop_post.py',components.platform.stop_post_script())
recovery_files=[]
for origin in components.platform._dependency_sources():
    relative=origin.relative_to(source);raw=origin.read_bytes();write(recovery/relative,raw)
    recovery_files.append(dict(path=str(relative),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
components.platform._recovery_dependencies()
environment=f'Environment="PYTHONPATH={package}/python" "PYTHONDONTWRITEBYTECODE=1" "LD_LIBRARY_PATH={native}/runtime" "LC_ALL=C"\n'
common='Slice=-.slice\nUser=root\nGroup=root\nType=exec\nRestart=no\nKillMode=control-group\nSendSIGKILL=yes\nUMask=0077\nLimitAS=34359738368\nLimitMEMLOCK=34359738368\nLimitNOFILE=8192\nMemoryMax=137438953472\nCPUAffinity=0-15\nWorkingDirectory=/\n'+environment
operator_text='[Unit]\nDescription=CPU Prefetch Stage18 exploratory demo (software admission check)\n\n[Service]\n'+common+f'RemainAfterExit=no\nTimeoutStopSec=240\nRuntimeMaxSec=323120\nExecStart={interpreter} -B {entry} check --profile-sha256 {profile_sha}\nExecStopPost={interpreter} -B {recovery}/stop_post.py\n'
observer_text='[Unit]\nDescription=CPU Prefetch Stage18 independent operational exit observer\n\n[Service]\n'+common+f'RemainAfterExit=yes\nTimeoutStopSec=60\nRuntimeMaxSec=600\nExecStart={interpreter} -B {entry} exit --profile-sha256 {profile_sha}\n'
write(unit_root/operator,operator_text.encode());write(unit_root/observer,observer_text.encode())
verified=subprocess.run(['/usr/bin/systemd-analyze','verify',str(unit_root/operator),str(unit_root/observer)],capture_output=True,timeout=30)
assert verified.returncode==0,(verified.stdout,verified.stderr)
subprocess.run(['/usr/bin/systemctl','daemon-reload'],check=True,timeout=30)
assert set(os.listdir(data))==expected_data
report=dict(preserved_predecessors=[str(data/'stage18-demo-01'),str(data/'stage18-demo-02'),str(data/'stage18-demo-03'),str(data/'stage18-demo-04'),str(data/'stage18-demo-05'),str(data/'stage18-demo-06'),str(data/'stage18-demo-07'),str(data/'stage18-demo-08'),str(data/'stage18-demo-09'),str(data/'stage18-demo-10'),str(data/'stage18-demo-11')],
    preserved_diagnostics=[str(data/'diagnostics-d513'),str(data/'diagnostics-d521')],
    retained_source_predecessor_invocation='24e8c0dc63a14b4695ddfef4d9edf325',
    stopped05_invocation='d8465fe54c6a4849be305ce384a5e048',
    stopped06_invocation='509a7293fa2946f28037928b2ef1ae2d',
    stopped07_invocation='e8a4814b2cf8492cb02ec1e11511d34a',
    stopped08_invocation='138e3e09454a455ca91498803a82ade1',
    stopped09_invocation='dfa043625ff440cfa1c514e9583aa275',
    stopped10_invocation='38b55c5737ea42e989a9a5caee40daec',
    stopped11_invocation='61ef33ece33f48899d8cc17b22374b17',
    predecessor_invocation='1bf088adddde4a46b369cc3661d576fe',status='INSTALLED_NOT_STARTED',
    operator_revision=profile['operator_revision'],native_revision=profile['native_revision'],
    worker_revision=arguments.worker_revision,worker_image=images[worker_name],
    runner_revision=arguments.runner_revision,runner_image=images[runner_name],
    q15_fixture=q15_record,q15_boundary_cases=list(Q15_BOUNDARY_CASES),q15_boundary_test_counts=q15_counts,software_runtime=software_runtime_binding,
    clock_revision=clock_revision,clock_image=images[clock_name],source_archive_sha256=arguments.archive_sha256,
    clock_policy=clock_policy,clock_policy_sha256=clock_policy_sha256,
    qualification_sha256=arguments.qualification_sha256,predecessor_readonly=probe,
    qualification_record_count=arguments.expected_record_count,qualification_labels=arguments.expected_label,
    store_regression_tests=list(STORE_REGRESSIONS),
    checkpoint_retention_cases=list(CHECKPOINT_RETENTION_CASES),checkpoint_retention_test_counts=checkpoint_retention_counts,retention_peer=peer_record,
    publication_fixture=publication_record,publication_thread_cases=list(PUBLICATION_CASES),publication_thread_case_counts=publication_counts,
    native_prestart_regression_tests=list(NATIVE_PRESTART_REGRESSIONS),native_prestart_test_counts=native_prestart_counts,
    private_runtime_verified=True,private_runtime_loaders=loader_records,
    profile_sha256=profile_sha,profile_file_count=len(files),profile_size_bytes=len(profile_raw),
    recovery_files=recovery_files,units={operator:operator_text,observer:observer_text},scientific_measurements=0,
    source_bank_generated=False,hardware_qualification=False,operational_window_started=False,production_start_grant=False)
write(stage/'installation.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode(),0o600)
print(json.dumps(dict(status=report['status'],profile_sha256=profile_sha,files=len(files),recovery_files=len(recovery_files),scientific_measurements=0)),flush=True)
