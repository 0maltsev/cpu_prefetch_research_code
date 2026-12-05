# FROZEN RUNTIME14 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime14 deployment contract is not enabled')

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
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
if not NATIVE_PRESTART_REGRESSIONS:raise RuntimeError('Runtime14 handoff not frozen: mandatory native prestart regressions pending Main confirmation')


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

_d532_DECLARATION = 'config/stage18/candidates/demo360-d532-20261205/declaration.json'
_d532_PLAN = 'config/stage18/candidates/demo360-d532-20261205/service-plan.json'
_d532_BUDGET = 'config/stage18/candidates/demo360-d532-20261205/measured-budget.json'
_d532_IDENTITIES = dict(declaration_id='DEMO360-D532-20261205-01', build_id='DEMO-D532-01', platform_id='CPU-PREFETCH-V5', namespace='2.0.0-pre.3/STAGE18/DEMO/CPU-PREFETCH-V5/DEMO-D532-01/DEMO360-D532-20261205-01', session_id='STAGE18-DEMO360-D532-20261205-01', family_id='STAGE18-DEMO360-D532-20261205-01/FAMILY')
_d532_APPROVED = {'docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md': 'a69901dd6ac6280ac8cf6f3169a079fc40324137f2fcacbdbb26a3bcddb09756', 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/owner-instruction.json': 'a39a35bba4eeca6a78aaf55ca4b1bd93f08c59c73d098b53335a3ad1e8720b02'}

def _d532_sha(raw):
    return hashlib.sha256(raw).hexdigest()

def _d532_leaf(name):
    p = PurePosixPath(name)
    assert name and str(p) == name and (not p.is_absolute()) and ('..' not in p.parts), name
    return name

def _d532_audit(manifest, read):
    assert manifest['schema_version'] == 'cpu-prefetch-stage18-d532-release-bindings/1'
    assert manifest['identities'] == _d532_IDENTITIES and manifest['source_mode'] == 'FRESH_BANK_D532'
    assert manifest['profile_schema'] == 'cpu-prefetch-stage18-demo-service-profile/6'
    files = manifest['files']
    assert 6 <= len(files) <= 256
    assert {_d532_DECLARATION, _d532_PLAN, _d532_BUDGET, *_d532_APPROVED} <= set(files)
    for path, expected in _d532_APPROVED.items():
        assert files[path]['sha256'] == expected
    assert _d532_leaf(manifest['source_envelope']) in files
    assert manifest['provenance'] and all((_d532_leaf(p) in files for p in manifest['provenance']))
    checked = {}
    for path, row in files.items():
        _d532_leaf(path)
        assert set(row) == {'sha256', 'size_bytes'} and re.fullmatch('[0-9a-f]{64}', row['sha256'])
        assert type(row['size_bytes']) is int and 0 < row['size_bytes'] <= 64 * 1024 ** 2
        data = read(path)
        assert len(data) == row['size_bytes'] and _d532_sha(data) == row['sha256'], path
        checked[path] = data
    declaration = json.loads(checked[_d532_DECLARATION])
    plan = json.loads(checked[_d532_PLAN])
    for key in ('declaration_id', 'build_id', 'platform_id'):
        assert declaration[key] == _d532_IDENTITIES[key]
    for path in declaration['randomization']['namespaces']:
        assert path.startswith(_d532_IDENTITIES['namespace'] + '/')
    assert plan['identity']['session_id'] == _d532_IDENTITIES['session_id']
    assert plan['identity']['family_id'] == _d532_IDENTITIES['family_id']
    assert len(declaration['captures']) == 360 and len(declaration['schedules']) == 72 and (len(declaration['shared_contexts']) == 12)
    aliases = [r[k] for r in declaration['captures'] for k in ('warmup_run_id', 'run_id')]
    assert len(aliases) == len(set(aliases)) == 720
    old = json.loads(checked['config/stage18/candidates/demo360-20261202-01/declaration.json'])
    old_aliases = {r[k] for r in old['captures'] for k in ('warmup_run_id', 'run_id')}
    assert set(aliases).isdisjoint(old_aliases)
    assert set(declaration['randomization']['namespaces']).isdisjoint(old['randomization']['namespaces'])
    freeze = json.loads(checked['docs/evidence/stage18/SUCCESSOR-D532-20261205-01/freeze.json'])
    assert freeze['status'] == 'FROZEN_NEW_EXPLORATORY_DECLARATION' and freeze['previous_captures_in_new_dataset'] == 0
    assert freeze['all_contexts'] == 12 and freeze['all_captures'] == 360 and (freeze['selected_candidate'] == 0)
    for row in freeze['files']:
        assert row['path'] in files and files[row['path']] == {key: row[key] for key in ('sha256', 'size_bytes')}
    envelope = json.loads(checked[manifest['source_envelope']])
    assert envelope['source_generation_performed'] is False and envelope['operational_window_started'] is False and (envelope['execution_authority'] is False)
    parameters = {key: item for key, item in plan.items() if key != 'measured_budget_sha256'}
    parameter_sha = _d532_sha(json.dumps(parameters, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())
    assert parameter_sha == manifest['plan_parameters_sha256'] == json.loads(checked[_d532_BUDGET])['plan_parameters_sha256']
    assert plan['allowances_ns']['source_author'] == plan['allowances_ns']['source_verify'] == 5400 * 10 ** 9
    assert plan['native_budgets']['checkpoint_bytes'] == plan['analysis']['maximum_checkpoint_bytes'] == 8 * 1024 ** 2
    assert plan['analysis']['maximum_checkpoint_bytes'] <= min(plan['analysis']['maximum_metadata_bytes'], plan['analysis']['maximum_original_bytes'])
    return dict(status='D532_RELEASE_BINDINGS_MATCH', files=len(files), declaration_sha256=files[_d532_DECLARATION]['sha256'], source_mode='FRESH_BANK_D532', candidate_generated=False, scientific_sources_generated=False, historical_sources_reused=False, operational_window_started=False)
D532_BINDINGS={'files': {'config/schemas/stage18-demo-q15-authorization-v15.schema.json': {'sha256': 'b6682983bb24b5183250992e688a82eeb772c71d581558a8f12799045ceb4ba4', 'size_bytes': 13177}, 'config/stage18/candidates/demo360-20261202-01/declaration.json': {'sha256': '60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97', 'size_bytes': 905880}, 'config/stage18/candidates/demo360-d532-20261205/declaration.json': {'sha256': '8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b', 'size_bytes': 925510}, 'config/stage18/candidates/demo360-d532-20261205/entropy.json': {'sha256': '8da104fb3f790d34716123b27d467c1b06ec8c541a007cbfdb9583ff86110d59', 'size_bytes': 153}, 'config/stage18/candidates/demo360-d532-20261205/measured-budget.json': {'sha256': '1b229739ea97b81b47bb447b41e7393bf48ef90f02810387c3cdb9f999cfbb34', 'size_bytes': 9220}, 'config/stage18/candidates/demo360-d532-20261205/service-plan.json': {'sha256': 'a5c4accdd5a80ba3e861cb2abc1b377ef6f289ec416697c513d5834b2f2ad655', 'size_bytes': 6311}, 'config/stage18/candidates/demo360-d532-20261205/source-envelope.json': {'sha256': '95a7a0cb7d4506447e2d59898d8ed0d28dfce0fa45ad3eb3d3f2bd61ecc344bb', 'size_bytes': 1376}, 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/candidate-0.json': {'sha256': 'b93daa3069db190a8cf8e7c677e26da44a517317385619c4b41231ac6b0d990b', 'size_bytes': 13334}, 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/freeze.json': {'sha256': '95cd8fa9422e619b482f2b0bd74eeac4ef66b32323a2b96f08fc0e65680769db', 'size_bytes': 1834}, 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/owner-instruction.json': {'sha256': 'a39a35bba4eeca6a78aaf55ca4b1bd93f08c59c73d098b53335a3ad1e8720b02', 'size_bytes': 243}, 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/screen.py': {'sha256': 'fb553c37250eb1480816a57efdf04d6cb904238126283d7f7de8e8a10433ce58', 'size_bytes': 6828}, 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/selection-start.json': {'sha256': '222233f5d2f35dae205e46f005e1894fbf1729708f2de0b0b9afc351d14d9a63', 'size_bytes': 59}, 'docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md': {'sha256': 'a69901dd6ac6280ac8cf6f3169a079fc40324137f2fcacbdbb26a3bcddb09756', 'size_bytes': 3975}, 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/history-catalog.json': {'size_bytes': 232006, 'sha256': 'a9eab1a2661aee2f817cf213c7bc7e7abe237989f9728716617bed0b68d23484'}}, 'identities': {'build_id': 'DEMO-D532-01', 'declaration_id': 'DEMO360-D532-20261205-01', 'family_id': 'STAGE18-DEMO360-D532-20261205-01/FAMILY', 'namespace': '2.0.0-pre.3/STAGE18/DEMO/CPU-PREFETCH-V5/DEMO-D532-01/DEMO360-D532-20261205-01', 'platform_id': 'CPU-PREFETCH-V5', 'session_id': 'STAGE18-DEMO360-D532-20261205-01'}, 'plan_parameters_sha256': 'ff958ba16e965589bc67271f9e9c0859ace469f673807363b7da44b122ede81e', 'profile_schema': 'cpu-prefetch-stage18-demo-service-profile/6', 'provenance': ['docs/evidence/stage18/SUCCESSOR-D532-20261205-01/freeze.json', 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/candidate-0.json', 'config/stage18/candidates/demo360-d532-20261205/entropy.json'], 'schema_version': 'cpu-prefetch-stage18-d532-release-bindings/1', 'source_envelope': 'config/stage18/candidates/demo360-d532-20261205/source-envelope.json', 'source_mode': 'FRESH_BANK_D532'}
def _d532_verify(source):
    return _d532_audit(D532_BINDINGS,lambda name:(source/name).read_bytes())

parser=argparse.ArgumentParser(description='Install fresh runtime14 in check mode; never start a service.')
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
assert stage.name=='operator-d532-20261205-14-q2'
assert arguments.clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
archive=(arguments.source_archive or stage/'source.tar.gz').resolve(strict=True)
clock_image=arguments.clock_image.resolve(strict=True)
worker_image=(arguments.worker_image or stage/'cpu_prefetch_stage18_worker').resolve(strict=True)
runner_image=(arguments.runner_image or stage/'cpu_prefetch_runner').resolve(strict=True)
qualification_path=(arguments.qualified_report or stage/'results-qualified.json').resolve(strict=True)
package=Path('/opt/cpu-prefetch-stage18-demo-14')
recovery=Path('/run/cpu-prefetch-stage18-demo-operator-14')
native_stage=(arguments.native_stage or stage.parent/'native-aaac33b-20261202-02/package').resolve(strict=True)
dependency_stage=(arguments.dependency_stage or stage.parent/'dependencies-d503-20261202-01').resolve(strict=True)
native_archive=(arguments.native_archive or stage.parent/'native-software-aaac33b.tar.gz').resolve(strict=True)
reconciler_image=(arguments.reconciler_image or stage.parent/'reconcile-d502-20261202-01/libcpu_prefetch_stage18_reconcile_native.so').resolve(strict=True)
unit_root=Path('/run/systemd/system')
operator='cpu-prefetch-stage18-demo-operator-14.service'
observer='cpu-prefetch-stage18-demo-exit-14.service'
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
    'stage18-demo-12','source-admission-12.json','source-admission-12.json.sig',
    'stage18-demo-13','source-admission-13.json','source-admission-13.json.sig'}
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

state13=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-13.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state13.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',InvocationID='efde84cab7c64f18bfd9da9aea93319b',ExecMainStatus='1')









for target in (package,recovery,unit_root/operator,unit_root/observer,data/'stage18-demo-14',
               data/'source-admission-14.json',data/'source-admission-14.json.sig',stage/'installation.json'):
    assert not os.path.lexists(target),str(target)
qualification_raw=qualification_path.read_bytes()
assert hashlib.sha256(qualification_raw).hexdigest()==arguments.qualification_sha256
assert qualification_path.stat().st_uid==0 and not qualification_path.stat().st_mode&0o022
qualification=json.loads(qualification_raw)
assert qualification['operator_revision']==arguments.operator_revision
assert qualification['source_mode']=='FRESH_BANK_D532'
assert qualification['declaration_sha256']=='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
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
STORE_REGRESSIONS=('ServiceTests.test_real_store_opens_before_actual_execution_admission_and_closes_after_completion', 'ServiceTests.test_actual_admission_rejects_closed_store_without_publication_or_spawn', 'ServiceTests.test_store_open_failure_closes_before_any_platform_qualification_or_spawn', 'ServiceTests.test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds', 'ServiceTests.test_successor14_authors_and_verifies_fresh_sources_once_before_native_preparation', 'ServiceTests.test_fresh_source_author_failure_closes_without_verify_native_or_retry', 'ServiceTests.test_fresh_source_verification_failure_closes_without_native_or_retry', 'ServiceTests.test_fresh_source_profile_or_retained_bank_mismatch_rejects_before_window', 'ServiceTests.test_failed_frozen_context_stops_before_hardware_or_collection')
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
    '--prospective-plan',str(stage/'source'/'config/stage18/candidates/demo360-d532-20261205/service-plan.json'),'-v'])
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

d532_proof=_d532_verify(source)
constants_spec=importlib.util.spec_from_file_location('_runtime14_constants',source/'tools/stage18_demo_service_admission_v1.py')
constants=importlib.util.module_from_spec(constants_spec);constants_spec.loader.exec_module(constants)
assert constants.PACKAGE==Path('/opt/cpu-prefetch-stage18-demo-14')
assert constants.SOURCE==constants.PACKAGE/'source'
assert constants.DECLARATION=='config/stage18/candidates/demo360-d532-20261205/declaration.json'
assert constants.PLAN=='config/stage18/candidates/demo360-d532-20261205/service-plan.json'
assert constants.NATIVE_REVISION=='aaac33b769c525698e450766a400c70fc6b21815'
assert constants.WORKER_REVISION==arguments.worker_revision
assert constants.RUNNER_REVISION==arguments.runner_revision
assert constants.RUNNER_IMAGE=='cpu_prefetch_runner'
assert constants.RUNNER_QUALIFIED=='docs/evidence/stage18/Q15-D529-20261205-01/runner-image.json'
assert constants.WORKER_IMAGE=='cpu_prefetch_stage18_worker'
assert constants.WORKER_QUALIFIED=='docs/evidence/stage18/PUBLICATION-D526-20261204-01/worker-image.json'
assert constants.CLOCK_REVISION==clock_revision
assert constants.PROFILE_SCHEMA=='cpu-prefetch-stage18-demo-service-profile/6'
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
policy_spec=importlib.util.spec_from_file_location('_runtime14_policy',source/'tools/stage18_demo_clock_policy_v3.py')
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

profile=dict(schema_version='cpu-prefetch-stage18-demo-service-profile/6',
    source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b',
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
assert components.platform.isolation.UNIT=='cpu-prefetch-recovery-stage18-demo-14.service'
assert components.platform.isolation.EVIDENCE==data/'stage18-demo-14/isolation'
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
assert helper.WORKER_REVISION==arguments.worker_revision and helper.WORKER_QUALIFIED==constants.WORKER_QUALIFIED
assert helper.RUNNER_REVISION==arguments.runner_revision and helper.RUNNER_QUALIFIED==constants.RUNNER_QUALIFIED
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
helper._fresh_predecessors(predecessor,probe_deadline)
assert predecessor.retained_bank is None
expected_bindings=set(['clock-qualification/attempt.json', 'clock-qualification/failure.json', 'clock-qualification/far/clock-raw.json', 'clock-qualification/far/result.json', 'clock-qualification/near/clock-raw.json', 'clock-qualification/near/result.json', 'collection08-reservation', 'collection08/clock-qualification/completion.json', 'collection08/clock-qualification/far/result.json', 'collection08/clock-qualification/near/result.json', 'collection08/controller/attempt.json', 'collection08/controller/completion-failure.json', 'collection08/controller/grant-sent.json', 'collection08/controller/terminal.json', 'collection08/execution-admission.json', 'collection08/exit/preparation.json', 'collection08/native/s18-e0-attempt.json', 'collection08/native/s18-e0-checkpoint.json', 'collection08/native/s18-e0-native-record.json', 'collection08/native/s18-native-session-ledger.json', 'collection08/native/s18-native-worker-entry.json', 'collection08/platform/normal-restoration.json', 'collection08/q15-qualification/terminal.json', 'collection08/sources/author-complete.json', 'collection08/sources/failure.json', 'collection08/sources/verified-bank.json', 'collection08/start.json', 'd521/condition-0/compaction/restoration.json', 'd521/condition-0/isolation-01/restoration.json', 'd521/condition-1/isolation-01/restoration.json', 'handoff10-raw/s18-e0-control.json', 'handoff10-raw/s18-e0-measurement-consumer.bin', 'handoff10-raw/s18-e0-measurement-producer.bin', 'handoff10-raw/s18-e0-node-order.bin', 'handoff10-raw/s18-e0-warmup-consumer.bin', 'handoff10-raw/s18-e0-warmup-producer.bin', 'handoff10-reservation', 'handoff10/clock-qualification/completion.json', 'handoff10/clock-qualification/far/result.json', 'handoff10/clock-qualification/near/result.json', 'handoff10/controller/attempt.json', 'handoff10/controller/completion-failure.json', 'handoff10/controller/grant-sent.json', 'handoff10/controller/terminal.json', 'handoff10/execution-admission.json', 'handoff10/exit/preparation.json', 'handoff10/native/s18-e0-attempt.json', 'handoff10/native/s18-e0-checkpoint.json', 'handoff10/native/s18-e0-native-record.json', 'handoff10/native/s18-native-worker-entry.json', 'handoff10/platform/normal-restoration.json', 'handoff10/q15-qualification/terminal.json', 'handoff10/sources/author-complete.json', 'handoff10/sources/failure.json', 'handoff10/sources/verified-bank.json', 'handoff10/start.json', 'history/source-admission-13.json', 'history/stage18-demo-04/sources/author-attempt.json', 'history/stage18-demo-04/sources/author-jobs.json', 'history/stage18-demo-04/sources/bank/source-000-derivation.json', 'history/stage18-demo-04/sources/bank/source-000-schedule.json', 'history/stage18-demo-04/sources/bank/source-000.u64be', 'history/stage18-demo-04/sources/bank/source-001-derivation.json', 'history/stage18-demo-04/sources/bank/source-001-schedule.json', 'history/stage18-demo-04/sources/bank/source-001.u64be', 'history/stage18-demo-04/sources/bank/source-002-derivation.json', 'history/stage18-demo-04/sources/bank/source-002-schedule.json', 'history/stage18-demo-04/sources/bank/source-002.u64be', 'history/stage18-demo-04/sources/bank/source-003-derivation.json', 'history/stage18-demo-04/sources/bank/source-003-schedule.json', 'history/stage18-demo-04/sources/bank/source-003.u64be', 'history/stage18-demo-04/sources/bank/source-004-derivation.json', 'history/stage18-demo-04/sources/bank/source-004-schedule.json', 'history/stage18-demo-04/sources/bank/source-004.u64be', 'history/stage18-demo-04/sources/bank/source-005-derivation.json', 'history/stage18-demo-04/sources/bank/source-005-schedule.json', 'history/stage18-demo-04/sources/bank/source-005.u64be', 'history/stage18-demo-04/sources/bank/source-006-derivation.json', 'history/stage18-demo-04/sources/bank/source-006-schedule.json', 'history/stage18-demo-04/sources/bank/source-006.u64be', 'history/stage18-demo-04/sources/bank/source-007-derivation.json', 'history/stage18-demo-04/sources/bank/source-007-schedule.json', 'history/stage18-demo-04/sources/bank/source-007.u64be', 'history/stage18-demo-04/sources/bank/source-008-derivation.json', 'history/stage18-demo-04/sources/bank/source-008-schedule.json', 'history/stage18-demo-04/sources/bank/source-008.u64be', 'history/stage18-demo-04/sources/bank/source-009-derivation.json', 'history/stage18-demo-04/sources/bank/source-009-schedule.json', 'history/stage18-demo-04/sources/bank/source-009.u64be', 'history/stage18-demo-04/sources/bank/source-010-derivation.json', 'history/stage18-demo-04/sources/bank/source-010-schedule.json', 'history/stage18-demo-04/sources/bank/source-010.u64be', 'history/stage18-demo-04/sources/bank/source-011-derivation.json', 'history/stage18-demo-04/sources/bank/source-011-schedule.json', 'history/stage18-demo-04/sources/bank/source-011.u64be', 'history/stage18-demo-04/sources/bank/source-012-derivation.json', 'history/stage18-demo-04/sources/bank/source-012-schedule.json', 'history/stage18-demo-04/sources/bank/source-012.u64be', 'history/stage18-demo-04/sources/bank/source-013-derivation.json', 'history/stage18-demo-04/sources/bank/source-013-schedule.json', 'history/stage18-demo-04/sources/bank/source-013.u64be', 'history/stage18-demo-04/sources/bank/source-014-derivation.json', 'history/stage18-demo-04/sources/bank/source-014-schedule.json', 'history/stage18-demo-04/sources/bank/source-014.u64be', 'history/stage18-demo-04/sources/bank/source-015-derivation.json', 'history/stage18-demo-04/sources/bank/source-015-schedule.json', 'history/stage18-demo-04/sources/bank/source-015.u64be', 'history/stage18-demo-04/sources/bank/source-016-derivation.json', 'history/stage18-demo-04/sources/bank/source-016-schedule.json', 'history/stage18-demo-04/sources/bank/source-016.u64be', 'history/stage18-demo-04/sources/bank/source-017-derivation.json', 'history/stage18-demo-04/sources/bank/source-017-schedule.json', 'history/stage18-demo-04/sources/bank/source-017.u64be', 'history/stage18-demo-04/sources/bank/source-018-derivation.json', 'history/stage18-demo-04/sources/bank/source-018-schedule.json', 'history/stage18-demo-04/sources/bank/source-018.u64be', 'history/stage18-demo-04/sources/bank/source-019-derivation.json', 'history/stage18-demo-04/sources/bank/source-019-schedule.json', 'history/stage18-demo-04/sources/bank/source-019.u64be', 'history/stage18-demo-04/sources/bank/source-020-derivation.json', 'history/stage18-demo-04/sources/bank/source-020-schedule.json', 'history/stage18-demo-04/sources/bank/source-020.u64be', 'history/stage18-demo-04/sources/bank/source-021-derivation.json', 'history/stage18-demo-04/sources/bank/source-021-schedule.json', 'history/stage18-demo-04/sources/bank/source-021.u64be', 'history/stage18-demo-04/sources/bank/source-022-derivation.json', 'history/stage18-demo-04/sources/bank/source-022-schedule.json', 'history/stage18-demo-04/sources/bank/source-022.u64be', 'history/stage18-demo-04/sources/bank/source-023-derivation.json', 'history/stage18-demo-04/sources/bank/source-023-schedule.json', 'history/stage18-demo-04/sources/bank/source-023.u64be', 'history/stage18-demo-04/sources/bank/source-024-derivation.json', 'history/stage18-demo-04/sources/bank/source-024-schedule.json', 'history/stage18-demo-04/sources/bank/source-024.u64be', 'history/stage18-demo-04/sources/bank/source-025-derivation.json', 'history/stage18-demo-04/sources/bank/source-025-schedule.json', 'history/stage18-demo-04/sources/bank/source-025.u64be', 'history/stage18-demo-04/sources/bank/source-026-derivation.json', 'history/stage18-demo-04/sources/bank/source-026-schedule.json', 'history/stage18-demo-04/sources/bank/source-026.u64be', 'history/stage18-demo-04/sources/bank/source-027-derivation.json', 'history/stage18-demo-04/sources/bank/source-027-schedule.json', 'history/stage18-demo-04/sources/bank/source-027.u64be', 'history/stage18-demo-04/sources/bank/source-028-derivation.json', 'history/stage18-demo-04/sources/bank/source-028-schedule.json', 'history/stage18-demo-04/sources/bank/source-028.u64be', 'history/stage18-demo-04/sources/bank/source-029-derivation.json', 'history/stage18-demo-04/sources/bank/source-029-schedule.json', 'history/stage18-demo-04/sources/bank/source-029.u64be', 'history/stage18-demo-04/sources/bank/source-030-derivation.json', 'history/stage18-demo-04/sources/bank/source-030-schedule.json', 'history/stage18-demo-04/sources/bank/source-030.u64be', 'history/stage18-demo-04/sources/bank/source-031-derivation.json', 'history/stage18-demo-04/sources/bank/source-031-schedule.json', 'history/stage18-demo-04/sources/bank/source-031.u64be', 'history/stage18-demo-04/sources/bank/source-032-derivation.json', 'history/stage18-demo-04/sources/bank/source-032-schedule.json', 'history/stage18-demo-04/sources/bank/source-032.u64be', 'history/stage18-demo-04/sources/bank/source-033-derivation.json', 'history/stage18-demo-04/sources/bank/source-033-schedule.json', 'history/stage18-demo-04/sources/bank/source-033.u64be', 'history/stage18-demo-04/sources/bank/source-034-derivation.json', 'history/stage18-demo-04/sources/bank/source-034-schedule.json', 'history/stage18-demo-04/sources/bank/source-034.u64be', 'history/stage18-demo-04/sources/bank/source-035-derivation.json', 'history/stage18-demo-04/sources/bank/source-035-schedule.json', 'history/stage18-demo-04/sources/bank/source-035.u64be', 'history/stage18-demo-04/sources/bank/source-036-derivation.json', 'history/stage18-demo-04/sources/bank/source-036-schedule.json', 'history/stage18-demo-04/sources/bank/source-036.u64be', 'history/stage18-demo-04/sources/bank/source-037-derivation.json', 'history/stage18-demo-04/sources/bank/source-037-schedule.json', 'history/stage18-demo-04/sources/bank/source-037.u64be', 'history/stage18-demo-04/sources/bank/source-038-derivation.json', 'history/stage18-demo-04/sources/bank/source-038-schedule.json', 'history/stage18-demo-04/sources/bank/source-038.u64be', 'history/stage18-demo-04/sources/bank/source-039-derivation.json', 'history/stage18-demo-04/sources/bank/source-039-schedule.json', 'history/stage18-demo-04/sources/bank/source-039.u64be', 'history/stage18-demo-04/sources/bank/source-040-derivation.json', 'history/stage18-demo-04/sources/bank/source-040-schedule.json', 'history/stage18-demo-04/sources/bank/source-040.u64be', 'history/stage18-demo-04/sources/bank/source-041-derivation.json', 'history/stage18-demo-04/sources/bank/source-041-schedule.json', 'history/stage18-demo-04/sources/bank/source-041.u64be', 'history/stage18-demo-04/sources/bank/source-042-derivation.json', 'history/stage18-demo-04/sources/bank/source-042-schedule.json', 'history/stage18-demo-04/sources/bank/source-042.u64be', 'history/stage18-demo-04/sources/bank/source-043-derivation.json', 'history/stage18-demo-04/sources/bank/source-043-schedule.json', 'history/stage18-demo-04/sources/bank/source-043.u64be', 'history/stage18-demo-04/sources/bank/source-044-derivation.json', 'history/stage18-demo-04/sources/bank/source-044-schedule.json', 'history/stage18-demo-04/sources/bank/source-044.u64be', 'history/stage18-demo-04/sources/bank/source-045-derivation.json', 'history/stage18-demo-04/sources/bank/source-045-schedule.json', 'history/stage18-demo-04/sources/bank/source-045.u64be', 'history/stage18-demo-04/sources/bank/source-046-derivation.json', 'history/stage18-demo-04/sources/bank/source-046-schedule.json', 'history/stage18-demo-04/sources/bank/source-046.u64be', 'history/stage18-demo-04/sources/bank/source-047-derivation.json', 'history/stage18-demo-04/sources/bank/source-047-schedule.json', 'history/stage18-demo-04/sources/bank/source-047.u64be', 'history/stage18-demo-04/sources/bank/source-048-derivation.json', 'history/stage18-demo-04/sources/bank/source-048-schedule.json', 'history/stage18-demo-04/sources/bank/source-048.u64be', 'history/stage18-demo-04/sources/bank/source-049-derivation.json', 'history/stage18-demo-04/sources/bank/source-049-schedule.json', 'history/stage18-demo-04/sources/bank/source-049.u64be', 'history/stage18-demo-04/sources/bank/source-050-derivation.json', 'history/stage18-demo-04/sources/bank/source-050-schedule.json', 'history/stage18-demo-04/sources/bank/source-050.u64be', 'history/stage18-demo-04/sources/bank/source-051-derivation.json', 'history/stage18-demo-04/sources/bank/source-051-schedule.json', 'history/stage18-demo-04/sources/bank/source-051.u64be', 'history/stage18-demo-04/sources/bank/source-052-derivation.json', 'history/stage18-demo-04/sources/bank/source-052-schedule.json', 'history/stage18-demo-04/sources/bank/source-052.u64be', 'history/stage18-demo-04/sources/bank/source-053-derivation.json', 'history/stage18-demo-04/sources/bank/source-053-schedule.json', 'history/stage18-demo-04/sources/bank/source-053.u64be', 'history/stage18-demo-04/sources/bank/source-054-derivation.json', 'history/stage18-demo-04/sources/bank/source-054-schedule.json', 'history/stage18-demo-04/sources/bank/source-054.u64be', 'history/stage18-demo-04/sources/bank/source-055-derivation.json', 'history/stage18-demo-04/sources/bank/source-055-schedule.json', 'history/stage18-demo-04/sources/bank/source-055.u64be', 'history/stage18-demo-04/sources/bank/source-056-derivation.json', 'history/stage18-demo-04/sources/bank/source-056-schedule.json', 'history/stage18-demo-04/sources/bank/source-056.u64be', 'history/stage18-demo-04/sources/bank/source-057-derivation.json', 'history/stage18-demo-04/sources/bank/source-057-schedule.json', 'history/stage18-demo-04/sources/bank/source-057.u64be', 'history/stage18-demo-04/sources/bank/source-058-derivation.json', 'history/stage18-demo-04/sources/bank/source-058-schedule.json', 'history/stage18-demo-04/sources/bank/source-058.u64be', 'history/stage18-demo-04/sources/bank/source-059-derivation.json', 'history/stage18-demo-04/sources/bank/source-059-schedule.json', 'history/stage18-demo-04/sources/bank/source-059.u64be', 'history/stage18-demo-04/sources/bank/source-060-derivation.json', 'history/stage18-demo-04/sources/bank/source-060-schedule.json', 'history/stage18-demo-04/sources/bank/source-060.u64be', 'history/stage18-demo-04/sources/bank/source-061-derivation.json', 'history/stage18-demo-04/sources/bank/source-061-schedule.json', 'history/stage18-demo-04/sources/bank/source-061.u64be', 'history/stage18-demo-04/sources/bank/source-062-derivation.json', 'history/stage18-demo-04/sources/bank/source-062-schedule.json', 'history/stage18-demo-04/sources/bank/source-062.u64be', 'history/stage18-demo-04/sources/bank/source-063-derivation.json', 'history/stage18-demo-04/sources/bank/source-063-schedule.json', 'history/stage18-demo-04/sources/bank/source-063.u64be', 'history/stage18-demo-04/sources/bank/source-064-derivation.json', 'history/stage18-demo-04/sources/bank/source-064-schedule.json', 'history/stage18-demo-04/sources/bank/source-064.u64be', 'history/stage18-demo-04/sources/bank/source-065-derivation.json', 'history/stage18-demo-04/sources/bank/source-065-schedule.json', 'history/stage18-demo-04/sources/bank/source-065.u64be', 'history/stage18-demo-04/sources/bank/source-066-derivation.json', 'history/stage18-demo-04/sources/bank/source-066-schedule.json', 'history/stage18-demo-04/sources/bank/source-066.u64be', 'history/stage18-demo-04/sources/bank/source-067-derivation.json', 'history/stage18-demo-04/sources/bank/source-067-schedule.json', 'history/stage18-demo-04/sources/bank/source-067.u64be', 'history/stage18-demo-04/sources/bank/source-068-derivation.json', 'history/stage18-demo-04/sources/bank/source-068-schedule.json', 'history/stage18-demo-04/sources/bank/source-068.u64be', 'history/stage18-demo-04/sources/bank/source-069-derivation.json', 'history/stage18-demo-04/sources/bank/source-069-schedule.json', 'history/stage18-demo-04/sources/bank/source-069.u64be', 'history/stage18-demo-04/sources/bank/source-070-derivation.json', 'history/stage18-demo-04/sources/bank/source-070-schedule.json', 'history/stage18-demo-04/sources/bank/source-070.u64be', 'history/stage18-demo-04/sources/bank/source-071-derivation.json', 'history/stage18-demo-04/sources/bank/source-071-schedule.json', 'history/stage18-demo-04/sources/bank/source-071.u64be', 'history/stage18-demo-04/sources/declaration.json', 'history/stage18-demo-04/sources/preparation.json', 'history/stage18-demo-04/sources/verified-bank.json', 'history/stage18-demo-13/clock-qualification/attempt.json', 'history/stage18-demo-13/clock-qualification/completion.json', 'history/stage18-demo-13/clock-qualification/far/clock-raw.json', 'history/stage18-demo-13/clock-qualification/far/intent.json', 'history/stage18-demo-13/clock-qualification/far/result.json', 'history/stage18-demo-13/clock-qualification/near/clock-raw.json', 'history/stage18-demo-13/clock-qualification/near/intent.json', 'history/stage18-demo-13/clock-qualification/near/result.json', 'history/stage18-demo-13/controller/attempt.json', 'history/stage18-demo-13/controller/capture-0.json', 'history/stage18-demo-13/controller/capture-1.json', 'history/stage18-demo-13/controller/capture-2.json', 'history/stage18-demo-13/controller/capture-3.json', 'history/stage18-demo-13/controller/completion-failure.json', 'history/stage18-demo-13/controller/e0/retirement-intent.json', 'history/stage18-demo-13/controller/e0/retirement-receipt.json', 'history/stage18-demo-13/controller/e1/retirement-intent.json', 'history/stage18-demo-13/controller/e1/retirement-receipt.json', 'history/stage18-demo-13/controller/e2/retirement-intent.json', 'history/stage18-demo-13/controller/e2/retirement-receipt.json', 'history/stage18-demo-13/controller/e3/retirement-intent.json', 'history/stage18-demo-13/controller/e3/retirement-receipt.json', 'history/stage18-demo-13/controller/feedback/s18-e0-encoded-analysis.json', 'history/stage18-demo-13/controller/feedback/s18-e1-encoded-analysis.json', 'history/stage18-demo-13/controller/feedback/s18-e2-encoded-analysis.json', 'history/stage18-demo-13/controller/feedback/s18-e3-encoded-analysis.json', 'history/stage18-demo-13/controller/grant-sent.json', 'history/stage18-demo-13/controller/terminal.json', 'history/stage18-demo-13/execution-admission.json', 'history/stage18-demo-13/execution-admission.json.sig', 'history/stage18-demo-13/exit/preparation.json', 'history/stage18-demo-13/native/s18-e0-attempt.json', 'history/stage18-demo-13/native/s18-e0-native-record.json', 'history/stage18-demo-13/native/s18-e1-attempt.json', 'history/stage18-demo-13/native/s18-e1-native-record.json', 'history/stage18-demo-13/native/s18-e2-attempt.json', 'history/stage18-demo-13/native/s18-e2-native-record.json', 'history/stage18-demo-13/native/s18-e3-attempt.json', 'history/stage18-demo-13/native/s18-e3-native-record.json', 'history/stage18-demo-13/native/s18-e4-attempt.json', 'history/stage18-demo-13/native/s18-e4-native-record.json', 'history/stage18-demo-13/native/s18-native-session-ledger.json', 'history/stage18-demo-13/native/s18-native-worker-entry.json', 'history/stage18-demo-13/platform/guard/intent.json', 'history/stage18-demo-13/platform/guard/prepared.json', 'history/stage18-demo-13/platform/guard/restoration.json', 'history/stage18-demo-13/platform/normal-platform.json', 'history/stage18-demo-13/platform/normal-restoration.json', 'history/stage18-demo-13/platform/owner.json', 'history/stage18-demo-13/platform/worker-far.json', 'history/stage18-demo-13/platform/worker-native.json', 'history/stage18-demo-13/platform/worker-near.json', 'history/stage18-demo-13/platform/worker-q15.json', 'history/stage18-demo-13/q15-qualification/preparation.json', 'history/stage18-demo-13/q15-qualification/q15-r-address-residency-raw-v1.json', 'history/stage18-demo-13/q15-qualification/q15-r-atomic-layout-raw-v1.json', 'history/stage18-demo-13/q15-qualification/q15-r-attempt.json', 'history/stage18-demo-13/q15-qualification/q15-r-authorization.json', 'history/stage18-demo-13/q15-qualification/q15-r-authorization.json.sig', 'history/stage18-demo-13/q15-qualification/q15-r-context.json', 'history/stage18-demo-13/q15-qualification/q15-r-cpu-migration-raw-v1.json', 'history/stage18-demo-13/q15-qualification/q15-r-output-v3.json', 'history/stage18-demo-13/q15-qualification/q15-r-request.json', 'history/stage18-demo-13/q15-qualification/q15-r-software-prefetch-raw-v1.json', 'history/stage18-demo-13/q15-qualification/q15-w-attempt.json', 'history/stage18-demo-13/q15-qualification/q15-w-authorization.json', 'history/stage18-demo-13/q15-qualification/q15-w-authorization.json.sig', 'history/stage18-demo-13/q15-qualification/q15-w-context.json', 'history/stage18-demo-13/q15-qualification/q15-w-output-v3.json', 'history/stage18-demo-13/q15-qualification/q15-w-request.json', 'history/stage18-demo-13/q15-qualification/stage17-q15-r-result-v4.json', 'history/stage18-demo-13/q15-qualification/stage17-q15-session-waiting-v1.json', 'history/stage18-demo-13/q15-qualification/stage17-q15-w-result-v4.json', 'history/stage18-demo-13/q15-qualification/terminal.json', 'history/stage18-demo-13/sources/author-attempt.json', 'history/stage18-demo-13/sources/author-complete.json', 'history/stage18-demo-13/sources/author-jobs.json', 'history/stage18-demo-13/sources/bank/source-000-derivation.json', 'history/stage18-demo-13/sources/bank/source-000-schedule.json', 'history/stage18-demo-13/sources/bank/source-000.u64be', 'history/stage18-demo-13/sources/bank/source-001-derivation.json', 'history/stage18-demo-13/sources/bank/source-001-schedule.json', 'history/stage18-demo-13/sources/bank/source-001.u64be', 'history/stage18-demo-13/sources/bank/source-002-derivation.json', 'history/stage18-demo-13/sources/bank/source-002-schedule.json', 'history/stage18-demo-13/sources/bank/source-002.u64be', 'history/stage18-demo-13/sources/bank/source-003-derivation.json', 'history/stage18-demo-13/sources/bank/source-003-schedule.json', 'history/stage18-demo-13/sources/bank/source-003.u64be', 'history/stage18-demo-13/sources/bank/source-004-derivation.json', 'history/stage18-demo-13/sources/bank/source-004-schedule.json', 'history/stage18-demo-13/sources/bank/source-004.u64be', 'history/stage18-demo-13/sources/bank/source-005-derivation.json', 'history/stage18-demo-13/sources/bank/source-005-schedule.json', 'history/stage18-demo-13/sources/bank/source-005.u64be', 'history/stage18-demo-13/sources/bank/source-006-derivation.json', 'history/stage18-demo-13/sources/bank/source-006-schedule.json', 'history/stage18-demo-13/sources/bank/source-006.u64be', 'history/stage18-demo-13/sources/bank/source-007-derivation.json', 'history/stage18-demo-13/sources/bank/source-007-schedule.json', 'history/stage18-demo-13/sources/bank/source-007.u64be', 'history/stage18-demo-13/sources/bank/source-008-derivation.json', 'history/stage18-demo-13/sources/bank/source-008-schedule.json', 'history/stage18-demo-13/sources/bank/source-008.u64be', 'history/stage18-demo-13/sources/bank/source-009-derivation.json', 'history/stage18-demo-13/sources/bank/source-009-schedule.json', 'history/stage18-demo-13/sources/bank/source-009.u64be', 'history/stage18-demo-13/sources/bank/source-010-derivation.json', 'history/stage18-demo-13/sources/bank/source-010-schedule.json', 'history/stage18-demo-13/sources/bank/source-010.u64be', 'history/stage18-demo-13/sources/bank/source-011-derivation.json', 'history/stage18-demo-13/sources/bank/source-011-schedule.json', 'history/stage18-demo-13/sources/bank/source-011.u64be', 'history/stage18-demo-13/sources/bank/source-012-derivation.json', 'history/stage18-demo-13/sources/bank/source-012-schedule.json', 'history/stage18-demo-13/sources/bank/source-012.u64be', 'history/stage18-demo-13/sources/bank/source-013-derivation.json', 'history/stage18-demo-13/sources/bank/source-013-schedule.json', 'history/stage18-demo-13/sources/bank/source-013.u64be', 'history/stage18-demo-13/sources/bank/source-014-derivation.json', 'history/stage18-demo-13/sources/bank/source-014-schedule.json', 'history/stage18-demo-13/sources/bank/source-014.u64be', 'history/stage18-demo-13/sources/bank/source-015-derivation.json', 'history/stage18-demo-13/sources/bank/source-015-schedule.json', 'history/stage18-demo-13/sources/bank/source-015.u64be', 'history/stage18-demo-13/sources/bank/source-016-derivation.json', 'history/stage18-demo-13/sources/bank/source-016-schedule.json', 'history/stage18-demo-13/sources/bank/source-016.u64be', 'history/stage18-demo-13/sources/bank/source-017-derivation.json', 'history/stage18-demo-13/sources/bank/source-017-schedule.json', 'history/stage18-demo-13/sources/bank/source-017.u64be', 'history/stage18-demo-13/sources/bank/source-018-derivation.json', 'history/stage18-demo-13/sources/bank/source-018-schedule.json', 'history/stage18-demo-13/sources/bank/source-018.u64be', 'history/stage18-demo-13/sources/bank/source-019-derivation.json', 'history/stage18-demo-13/sources/bank/source-019-schedule.json', 'history/stage18-demo-13/sources/bank/source-019.u64be', 'history/stage18-demo-13/sources/bank/source-020-derivation.json', 'history/stage18-demo-13/sources/bank/source-020-schedule.json', 'history/stage18-demo-13/sources/bank/source-020.u64be', 'history/stage18-demo-13/sources/bank/source-021-derivation.json', 'history/stage18-demo-13/sources/bank/source-021-schedule.json', 'history/stage18-demo-13/sources/bank/source-021.u64be', 'history/stage18-demo-13/sources/bank/source-022-derivation.json', 'history/stage18-demo-13/sources/bank/source-022-schedule.json', 'history/stage18-demo-13/sources/bank/source-022.u64be', 'history/stage18-demo-13/sources/bank/source-023-derivation.json', 'history/stage18-demo-13/sources/bank/source-023-schedule.json', 'history/stage18-demo-13/sources/bank/source-023.u64be', 'history/stage18-demo-13/sources/bank/source-024-derivation.json', 'history/stage18-demo-13/sources/bank/source-024-schedule.json', 'history/stage18-demo-13/sources/bank/source-024.u64be', 'history/stage18-demo-13/sources/bank/source-025-derivation.json', 'history/stage18-demo-13/sources/bank/source-025-schedule.json', 'history/stage18-demo-13/sources/bank/source-025.u64be', 'history/stage18-demo-13/sources/bank/source-026-derivation.json', 'history/stage18-demo-13/sources/bank/source-026-schedule.json', 'history/stage18-demo-13/sources/bank/source-026.u64be', 'history/stage18-demo-13/sources/bank/source-027-derivation.json', 'history/stage18-demo-13/sources/bank/source-027-schedule.json', 'history/stage18-demo-13/sources/bank/source-027.u64be', 'history/stage18-demo-13/sources/bank/source-028-derivation.json', 'history/stage18-demo-13/sources/bank/source-028-schedule.json', 'history/stage18-demo-13/sources/bank/source-028.u64be', 'history/stage18-demo-13/sources/bank/source-029-derivation.json', 'history/stage18-demo-13/sources/bank/source-029-schedule.json', 'history/stage18-demo-13/sources/bank/source-029.u64be', 'history/stage18-demo-13/sources/bank/source-030-derivation.json', 'history/stage18-demo-13/sources/bank/source-030-schedule.json', 'history/stage18-demo-13/sources/bank/source-030.u64be', 'history/stage18-demo-13/sources/bank/source-031-derivation.json', 'history/stage18-demo-13/sources/bank/source-031-schedule.json', 'history/stage18-demo-13/sources/bank/source-031.u64be', 'history/stage18-demo-13/sources/bank/source-032-derivation.json', 'history/stage18-demo-13/sources/bank/source-032-schedule.json', 'history/stage18-demo-13/sources/bank/source-032.u64be', 'history/stage18-demo-13/sources/bank/source-033-derivation.json', 'history/stage18-demo-13/sources/bank/source-033-schedule.json', 'history/stage18-demo-13/sources/bank/source-033.u64be', 'history/stage18-demo-13/sources/bank/source-034-derivation.json', 'history/stage18-demo-13/sources/bank/source-034-schedule.json', 'history/stage18-demo-13/sources/bank/source-034.u64be', 'history/stage18-demo-13/sources/bank/source-035-derivation.json', 'history/stage18-demo-13/sources/bank/source-035-schedule.json', 'history/stage18-demo-13/sources/bank/source-035.u64be', 'history/stage18-demo-13/sources/bank/source-036-derivation.json', 'history/stage18-demo-13/sources/bank/source-036-schedule.json', 'history/stage18-demo-13/sources/bank/source-036.u64be', 'history/stage18-demo-13/sources/bank/source-037-derivation.json', 'history/stage18-demo-13/sources/bank/source-037-schedule.json', 'history/stage18-demo-13/sources/bank/source-037.u64be', 'history/stage18-demo-13/sources/bank/source-038-derivation.json', 'history/stage18-demo-13/sources/bank/source-038-schedule.json', 'history/stage18-demo-13/sources/bank/source-038.u64be', 'history/stage18-demo-13/sources/bank/source-039-derivation.json', 'history/stage18-demo-13/sources/bank/source-039-schedule.json', 'history/stage18-demo-13/sources/bank/source-039.u64be', 'history/stage18-demo-13/sources/bank/source-040-derivation.json', 'history/stage18-demo-13/sources/bank/source-040-schedule.json', 'history/stage18-demo-13/sources/bank/source-040.u64be', 'history/stage18-demo-13/sources/bank/source-041-derivation.json', 'history/stage18-demo-13/sources/bank/source-041-schedule.json', 'history/stage18-demo-13/sources/bank/source-041.u64be', 'history/stage18-demo-13/sources/bank/source-042-derivation.json', 'history/stage18-demo-13/sources/bank/source-042-schedule.json', 'history/stage18-demo-13/sources/bank/source-042.u64be', 'history/stage18-demo-13/sources/bank/source-043-derivation.json', 'history/stage18-demo-13/sources/bank/source-043-schedule.json', 'history/stage18-demo-13/sources/bank/source-043.u64be', 'history/stage18-demo-13/sources/bank/source-044-derivation.json', 'history/stage18-demo-13/sources/bank/source-044-schedule.json', 'history/stage18-demo-13/sources/bank/source-044.u64be', 'history/stage18-demo-13/sources/bank/source-045-derivation.json', 'history/stage18-demo-13/sources/bank/source-045-schedule.json', 'history/stage18-demo-13/sources/bank/source-045.u64be', 'history/stage18-demo-13/sources/bank/source-046-derivation.json', 'history/stage18-demo-13/sources/bank/source-046-schedule.json', 'history/stage18-demo-13/sources/bank/source-046.u64be', 'history/stage18-demo-13/sources/bank/source-047-derivation.json', 'history/stage18-demo-13/sources/bank/source-047-schedule.json', 'history/stage18-demo-13/sources/bank/source-047.u64be', 'history/stage18-demo-13/sources/bank/source-048-derivation.json', 'history/stage18-demo-13/sources/bank/source-048-schedule.json', 'history/stage18-demo-13/sources/bank/source-048.u64be', 'history/stage18-demo-13/sources/bank/source-049-derivation.json', 'history/stage18-demo-13/sources/bank/source-049-schedule.json', 'history/stage18-demo-13/sources/bank/source-049.u64be', 'history/stage18-demo-13/sources/bank/source-050-derivation.json', 'history/stage18-demo-13/sources/bank/source-050-schedule.json', 'history/stage18-demo-13/sources/bank/source-050.u64be', 'history/stage18-demo-13/sources/bank/source-051-derivation.json', 'history/stage18-demo-13/sources/bank/source-051-schedule.json', 'history/stage18-demo-13/sources/bank/source-051.u64be', 'history/stage18-demo-13/sources/bank/source-052-derivation.json', 'history/stage18-demo-13/sources/bank/source-052-schedule.json', 'history/stage18-demo-13/sources/bank/source-052.u64be', 'history/stage18-demo-13/sources/bank/source-053-derivation.json', 'history/stage18-demo-13/sources/bank/source-053-schedule.json', 'history/stage18-demo-13/sources/bank/source-053.u64be', 'history/stage18-demo-13/sources/bank/source-054-derivation.json', 'history/stage18-demo-13/sources/bank/source-054-schedule.json', 'history/stage18-demo-13/sources/bank/source-054.u64be', 'history/stage18-demo-13/sources/bank/source-055-derivation.json', 'history/stage18-demo-13/sources/bank/source-055-schedule.json', 'history/stage18-demo-13/sources/bank/source-055.u64be', 'history/stage18-demo-13/sources/bank/source-056-derivation.json', 'history/stage18-demo-13/sources/bank/source-056-schedule.json', 'history/stage18-demo-13/sources/bank/source-056.u64be', 'history/stage18-demo-13/sources/bank/source-057-derivation.json', 'history/stage18-demo-13/sources/bank/source-057-schedule.json', 'history/stage18-demo-13/sources/bank/source-057.u64be', 'history/stage18-demo-13/sources/bank/source-058-derivation.json', 'history/stage18-demo-13/sources/bank/source-058-schedule.json', 'history/stage18-demo-13/sources/bank/source-058.u64be', 'history/stage18-demo-13/sources/bank/source-059-derivation.json', 'history/stage18-demo-13/sources/bank/source-059-schedule.json', 'history/stage18-demo-13/sources/bank/source-059.u64be', 'history/stage18-demo-13/sources/bank/source-060-derivation.json', 'history/stage18-demo-13/sources/bank/source-060-schedule.json', 'history/stage18-demo-13/sources/bank/source-060.u64be', 'history/stage18-demo-13/sources/bank/source-061-derivation.json', 'history/stage18-demo-13/sources/bank/source-061-schedule.json', 'history/stage18-demo-13/sources/bank/source-061.u64be', 'history/stage18-demo-13/sources/bank/source-062-derivation.json', 'history/stage18-demo-13/sources/bank/source-062-schedule.json', 'history/stage18-demo-13/sources/bank/source-062.u64be', 'history/stage18-demo-13/sources/bank/source-063-derivation.json', 'history/stage18-demo-13/sources/bank/source-063-schedule.json', 'history/stage18-demo-13/sources/bank/source-063.u64be', 'history/stage18-demo-13/sources/bank/source-064-derivation.json', 'history/stage18-demo-13/sources/bank/source-064-schedule.json', 'history/stage18-demo-13/sources/bank/source-064.u64be', 'history/stage18-demo-13/sources/bank/source-065-derivation.json', 'history/stage18-demo-13/sources/bank/source-065-schedule.json', 'history/stage18-demo-13/sources/bank/source-065.u64be', 'history/stage18-demo-13/sources/bank/source-066-derivation.json', 'history/stage18-demo-13/sources/bank/source-066-schedule.json', 'history/stage18-demo-13/sources/bank/source-066.u64be', 'history/stage18-demo-13/sources/bank/source-067-derivation.json', 'history/stage18-demo-13/sources/bank/source-067-schedule.json', 'history/stage18-demo-13/sources/bank/source-067.u64be', 'history/stage18-demo-13/sources/bank/source-068-derivation.json', 'history/stage18-demo-13/sources/bank/source-068-schedule.json', 'history/stage18-demo-13/sources/bank/source-068.u64be', 'history/stage18-demo-13/sources/bank/source-069-derivation.json', 'history/stage18-demo-13/sources/bank/source-069-schedule.json', 'history/stage18-demo-13/sources/bank/source-069.u64be', 'history/stage18-demo-13/sources/bank/source-070-derivation.json', 'history/stage18-demo-13/sources/bank/source-070-schedule.json', 'history/stage18-demo-13/sources/bank/source-070.u64be', 'history/stage18-demo-13/sources/bank/source-071-derivation.json', 'history/stage18-demo-13/sources/bank/source-071-schedule.json', 'history/stage18-demo-13/sources/bank/source-071.u64be', 'history/stage18-demo-13/sources/declaration.json', 'history/stage18-demo-13/sources/failure.json', 'history/stage18-demo-13/sources/preparation.json', 'history/stage18-demo-13/sources/verified-bank.json', 'history/stage18-demo-13/start.json', 'history/stage18-demo-13/store/intents/3ef96990db3513639aec8eddd297eda4.json', 'history/stage18-demo-13/store/intents/7876d772b916e72982672511b6fa66ce.json', 'history/stage18-demo-13/store/intents/ab23fbbf69233d3b6fdc0e35c8b12691.json', 'history/stage18-demo-13/store/intents/cda2d8939160773bd7d7bd73ea9fbd23.json', 'history/stage18-demo-13/store/manifests/3ef96990db3513639aec8eddd297eda4.json', 'history/stage18-demo-13/store/manifests/7876d772b916e72982672511b6fa66ce.json', 'history/stage18-demo-13/store/manifests/ab23fbbf69233d3b6fdc0e35c8b12691.json', 'history/stage18-demo-13/store/manifests/cda2d8939160773bd7d7bd73ea9fbd23.json', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-0.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-1.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-2.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-3.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-4.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-5.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-6.cp18', 'history/stage18-demo-13/store/objects/3ef96990db3513639aec8eddd297eda4-7.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-0.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-1.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-2.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-3.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-4.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-5.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-6.cp18', 'history/stage18-demo-13/store/objects/7876d772b916e72982672511b6fa66ce-7.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-0.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-1.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-2.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-3.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-4.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-5.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-6.cp18', 'history/stage18-demo-13/store/objects/ab23fbbf69233d3b6fdc0e35c8b12691-7.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-0.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-1.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-2.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-3.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-4.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-5.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-6.cp18', 'history/stage18-demo-13/store/objects/cda2d8939160773bd7d7bd73ea9fbd23-7.cp18', 'history/stage18-demo-13/store/owner.lock', 'history/stage18-demo-13/store/receipts/3ef96990db3513639aec8eddd297eda4.json', 'history/stage18-demo-13/store/receipts/7876d772b916e72982672511b6fa66ce.json', 'history/stage18-demo-13/store/receipts/ab23fbbf69233d3b6fdc0e35c8b12691.json', 'history/stage18-demo-13/store/receipts/cda2d8939160773bd7d7bd73ea9fbd23.json', 'history/stage18-demo-13/store/release-intents/3ef96990db3513639aec8eddd297eda4.json', 'history/stage18-demo-13/store/release-intents/7876d772b916e72982672511b6fa66ce.json', 'history/stage18-demo-13/store/release-intents/ab23fbbf69233d3b6fdc0e35c8b12691.json', 'history/stage18-demo-13/store/release-intents/cda2d8939160773bd7d7bd73ea9fbd23.json', 'history/stage18-demo-13/store/release-receipts/3ef96990db3513639aec8eddd297eda4.json', 'history/stage18-demo-13/store/release-receipts/7876d772b916e72982672511b6fa66ce.json', 'history/stage18-demo-13/store/release-receipts/ab23fbbf69233d3b6fdc0e35c8b12691.json', 'history/stage18-demo-13/store/release-receipts/cda2d8939160773bd7d7bd73ea9fbd23.json', 'history/stage18-demo-13/store/scope.json', 'original-source-admission', 'platform/normal-restoration.json', 'prestart07-reservation', 'prestart07/clock-qualification/completion.json', 'prestart07/clock-qualification/far/result.json', 'prestart07/clock-qualification/near/result.json', 'prestart07/execution-admission.json', 'prestart07/platform/normal-platform.json', 'prestart07/platform/normal-restoration.json', 'prestart07/q15-qualification/terminal.json', 'prestart07/sources/failure.json', 'prestart07/sources/verified-bank.json', 'prestart07/start.json', 'q15stopped09-reservation', 'q15stopped09/clock-qualification/completion.json', 'q15stopped09/clock-qualification/far/result.json', 'q15stopped09/clock-qualification/near/result.json', 'q15stopped09/platform/normal-restoration.json', 'q15stopped09/q15-qualification/terminal.json', 'q15stopped09/sources/author-complete.json', 'q15stopped09/sources/failure.json', 'q15stopped09/sources/verified-bank.json', 'q15stopped09/start.json', 'q15stopped11-reservation', 'q15stopped11/clock-qualification/completion.json', 'q15stopped11/clock-qualification/far/result.json', 'q15stopped11/clock-qualification/near/result.json', 'q15stopped11/platform/normal-restoration.json', 'q15stopped11/q15-qualification/terminal.json', 'q15stopped11/sources/author-complete.json', 'q15stopped11/sources/failure.json', 'q15stopped11/sources/verified-bank.json', 'q15stopped11/start.json', 'retention12-raw/s18-e0-control.json', 'retention12-raw/s18-e0-measurement-consumer.bin', 'retention12-raw/s18-e0-measurement-producer.bin', 'retention12-raw/s18-e0-node-order.bin', 'retention12-raw/s18-e0-warmup-consumer.bin', 'retention12-raw/s18-e0-warmup-producer.bin', 'retention12-reservation', 'retention12/clock-qualification/completion.json', 'retention12/clock-qualification/far/result.json', 'retention12/clock-qualification/near/result.json', 'retention12/controller/attempt.json', 'retention12/controller/completion-failure.json', 'retention12/controller/grant-sent.json', 'retention12/controller/terminal.json', 'retention12/execution-admission.json', 'retention12/exit/preparation.json', 'retention12/native/s18-e0-attempt.json', 'retention12/native/s18-e0-checkpoint.json', 'retention12/native/s18-e0-native-record.json', 'retention12/native/s18-native-worker-entry.json', 'retention12/platform/normal-restoration.json', 'retention12/q15-qualification/terminal.json', 'retention12/sources/author-complete.json', 'retention12/sources/failure.json', 'retention12/sources/verified-bank.json', 'retention12/start.json', 'sources/author-complete.json', 'sources/failure.json', 'start.json', 'stopped05-reservation', 'stopped05/clock-qualification/completion.json', 'stopped05/clock-qualification/far/result.json', 'stopped05/clock-qualification/near/result.json', 'stopped05/platform/normal-restoration.json', 'stopped05/q15-qualification/terminal.json', 'stopped05/sources/failure.json', 'stopped06-reservation', 'stopped06/clock-qualification/failure.json', 'stopped06/clock-qualification/near/clock-raw.json', 'stopped06/clock-qualification/near/result.json', 'stopped06/platform/normal-restoration.json', 'stopped06/sources/failure.json', 'stopped06/sources/verified-bank.json'])
assert len(predecessor.prior_epochs)==len(expected_bindings)==706
assert set(predecessor.prior_epochs)==expected_bindings
assert len(predecessor.prior_directories)==30 and set(predecessor.prior_directories)==set(['stage18-demo-04/sources', 'stage18-demo-04/sources/bank', 'stage18-demo-13', 'stage18-demo-13/clock-qualification', 'stage18-demo-13/clock-qualification/far', 'stage18-demo-13/clock-qualification/near', 'stage18-demo-13/controller', 'stage18-demo-13/controller/e0', 'stage18-demo-13/controller/e1', 'stage18-demo-13/controller/e2', 'stage18-demo-13/controller/e3', 'stage18-demo-13/controller/feedback', 'stage18-demo-13/exit', 'stage18-demo-13/final', 'stage18-demo-13/isolation', 'stage18-demo-13/native', 'stage18-demo-13/platform', 'stage18-demo-13/platform/guard', 'stage18-demo-13/q15-qualification', 'stage18-demo-13/scratch', 'stage18-demo-13/sources', 'stage18-demo-13/sources/bank', 'stage18-demo-13/store', 'stage18-demo-13/store/intents', 'stage18-demo-13/store/manifests', 'stage18-demo-13/store/objects', 'stage18-demo-13/store/receipts', 'stage18-demo-13/store/release-hold', 'stage18-demo-13/store/release-intents', 'stage18-demo-13/store/release-receipts'])
assert len(predecessor.prior_diagnostics)==7 and set(predecessor.prior_diagnostics)==set(['stage18-demo-13/isolation/after-reload.json', 'stage18-demo-13/isolation/before-reload.json', 'stage18-demo-13/isolation/demo-isolation-restoration.json', 'stage18-demo-13/isolation/isolation-ready.json', 'stage18-demo-13/isolation/preparation-intent.json', 'stage18-demo-13/isolation/prospective-prestate.json', 'stage18-demo-13/isolation/restoration.json'])
assert set(os.listdir(data))==expected_data
probe=dict(status='ACTUAL_HISTORICAL_CUSTODY_VERIFIED',
    elapsed_ns=time.monotonic_ns()-probe_started,bindings=len(predecessor.prior_epochs),
    directory_bindings=len(predecessor.prior_directories),diagnostic_bindings=len(predecessor.prior_diagnostics),
    source_generation=False,window_started=False,execution_authority=False)
write(stage/'historical-custody-readonly.json',(json.dumps(probe,sort_keys=True,indent=2)+'\n').encode(),0o600)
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
report=dict(preserved_predecessors=[str(data/('stage18-demo-'+str(number).zfill(2))) for number in range(1,14)],
    preserved_diagnostics=[str(data/'diagnostics-d513'),str(data/'diagnostics-d521')],
    retained_source_predecessor_invocation='24e8c0dc63a14b4695ddfef4d9edf325',
    stopped05_invocation='d8465fe54c6a4849be305ce384a5e048',
    stopped06_invocation='509a7293fa2946f28037928b2ef1ae2d',
    stopped07_invocation='e8a4814b2cf8492cb02ec1e11511d34a',
    stopped08_invocation='138e3e09454a455ca91498803a82ade1',
    stopped09_invocation='dfa043625ff440cfa1c514e9583aa275',
    stopped10_invocation='38b55c5737ea42e989a9a5caee40daec',
    stopped11_invocation='61ef33ece33f48899d8cc17b22374b17',
    stopped12_invocation='1bf088adddde4a46b369cc3661d576fe',
    predecessor_invocation='efde84cab7c64f18bfd9da9aea93319b',status='INSTALLED_NOT_STARTED',
    source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b',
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
