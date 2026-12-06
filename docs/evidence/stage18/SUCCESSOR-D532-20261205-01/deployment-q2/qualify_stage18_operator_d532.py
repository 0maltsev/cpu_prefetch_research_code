"""Verify the archived runtime14 software; create no research Window."""
# FROZEN RUNTIME14 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime14 deployment contract is not enabled')

import argparse
import hashlib
import importlib.util
import re
import json
import os
from pathlib import Path, PurePosixPath
import resource
import subprocess
import sys
import tarfile
import time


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

parser=argparse.ArgumentParser(description='Qualify runtime14 software only; never start a Window or a service.')
parser.add_argument('revision');parser.add_argument('stage',type=Path)
parser.add_argument('archive_sha');parser.add_argument('clock_revision')
parser.add_argument('--worker-revision',required=True)
parser.add_argument('--runner-revision',required=True)
parser.add_argument('--runner-image',type=Path)
parser.add_argument('--worker-image',type=Path)
arguments=parser.parse_args()
assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)
assert arguments.worker_revision=='e203ea50b2b475f831911168fbb108dedf3e3bc5'
revision=arguments.revision;archive_sha=arguments.archive_sha;clock_revision=arguments.clock_revision
assert not sys.flags.optimize
assert re.fullmatch('[0-9a-f]{40}',revision)
assert re.fullmatch('[0-9a-f]{64}',archive_sha)
assert re.fullmatch('[0-9a-f]{40}',clock_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.worker_revision)
assert clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
NATIVE_PRESTART_REGRESSIONS=('ProcessTests.test_actual_native_sink_headroom_rejects_32k_and_one_byte_short', 'ProcessTests.test_actual_native_sink_exact_64k_reaches_waiting_without_grant', 'ProcessTests.test_actual_native_sink_file_and_deadline_guards_remain_enforced')
if not NATIVE_PRESTART_REGRESSIONS:raise RuntimeError('Runtime14 handoff not frozen: mandatory native prestart regressions pending Main confirmation')
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
assert stage.name=='operator-d532-20261205-14-q2'
archive=stage/'source.tar.gz'
assert not os.path.lexists(stage/'results-qualified.json')
STORE_REGRESSIONS=('ServiceTests.test_real_store_opens_before_actual_execution_admission_and_closes_after_completion', 'ServiceTests.test_actual_admission_rejects_closed_store_without_publication_or_spawn', 'ServiceTests.test_store_open_failure_closes_before_any_platform_qualification_or_spawn', 'ServiceTests.test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds', 'ServiceTests.test_successor14_authors_and_verifies_fresh_sources_once_before_native_preparation', 'ServiceTests.test_fresh_source_author_failure_closes_without_verify_native_or_retry', 'ServiceTests.test_fresh_source_verification_failure_closes_without_native_or_retry', 'ServiceTests.test_fresh_source_profile_or_retained_bank_mismatch_rejects_before_window', 'ServiceTests.test_failed_frozen_context_stops_before_hardware_or_collection')
assert len(revision)==40 and hashlib.sha256(archive.read_bytes()).hexdigest()==archive_sha
assert os.getresuid()==(0,0,0)
native_stage=stage.parent/'native-aaac33b-20261202-02/package'
native_archive=stage.parent/'native-software-aaac33b.tar.gz'
assert hashlib.sha256(native_archive.read_bytes()).hexdigest()=='84aa2f8559961bc8e01883119fe4d34406a37eb712bc56583cf8665a8836de77'
with tarfile.open(native_archive) as transport:
    for name in ('cpu_prefetch_s180_clock_fixture','cpu_prefetch_s180_q15_fixture'):
        rows=[member for member in transport.getmembers() if member.name.endswith('bin/'+name)]
        assert len(rows)==1 and rows[0].isreg()
        assert transport.extractfile(rows[0]).read()==(native_stage/'bin'/name).read_bytes()
source=stage/'source';source.mkdir(mode=0o755)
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


policy_spec=importlib.util.spec_from_file_location('_runtime14_policy',source/'tools/stage18_demo_clock_policy_v3.py')
policy=importlib.util.module_from_spec(policy_spec);policy_spec.loader.exec_module(policy)
clock_policy=json.loads((source/'config/stage18/clock-policy-demo-v3.json').read_bytes())
clock_policy_sha256=hashlib.sha256(json.dumps(clock_policy,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
policy.verify_binding(clock_policy,clock_policy_sha256)
assert clock_policy_sha256=='ecaa42dc09e1c311693d6cd7255fc1aba8f57e3b95d5781b8738c16a307a35dc'
assert clock_policy['policy_id']=='CLOCK-QUAL-LMRV3-DEMO-ONLY'
assert clock_policy['policy_limits']==dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)

assert clock_policy['schema_version']=='cpu-prefetch-stage18-demo-clock-policy/3'
assert clock_policy['per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=20000000)
assert clock_policy['strict_per_core_policy_limits']==dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=10000000)
assert clock_policy['strict_policy_limits']==dict(interval_width_picoseconds=200000,offset_lower_picoseconds=-100000,
    offset_upper_picoseconds=100000,midpoint_range_twice_picoseconds=100000)
assert clock_policy['exploratory_only'] is True and clock_policy['latency_correction_applied'] is False
assert clock_policy['continuous_latency_error_guarantee'] is False


worker_image=(arguments.worker_image or stage/'cpu_prefetch_stage18_worker').resolve(strict=True)
worker_records=json.loads((source/constants.WORKER_QUALIFIED).read_bytes())
assert set(worker_records)=={'cpu_prefetch_stage18_worker'}
worker_record=worker_records['cpu_prefetch_stage18_worker']
assert worker_record['qualification_source_revision']==arguments.worker_revision and worker_record['source_clean'] is True
assert worker_record['build_type']=='Release'
worker_raw=worker_image.read_bytes()
assert len(worker_raw)==worker_record['size_bytes'] and hashlib.sha256(worker_raw).hexdigest()==worker_record['sha256']

publication_fixture=(stage/'cpu_prefetch_stage18_native_session_tests').resolve(strict=True)
publication_records=json.loads((source/'docs/evidence/stage18/PUBLICATION-D526-20261204-01/software-fixtures.json').read_bytes())
assert set(publication_records)=={'cpu_prefetch_stage18_native_session_tests'}
publication_record=publication_records['cpu_prefetch_stage18_native_session_tests']
assert publication_record['qualification_source_revision']==arguments.worker_revision and publication_record['source_clean'] is True
publication_raw=publication_fixture.read_bytes()
assert len(publication_raw)==publication_record['size_bytes'] and hashlib.sha256(publication_raw).hexdigest()==publication_record['sha256']


runner_image=(arguments.runner_image or stage/'cpu_prefetch_runner').resolve(strict=True)
runner_records=json.loads((source/constants.RUNNER_QUALIFIED).read_bytes())
assert set(runner_records)=={'cpu_prefetch_runner'}
runner_record=runner_records['cpu_prefetch_runner']
assert runner_record['qualification_source_revision']==arguments.runner_revision and runner_record['source_clean'] is True
assert runner_record['build_type']=='Release'
runner_raw=runner_image.read_bytes()
assert len(runner_raw)==runner_record['size_bytes'] and hashlib.sha256(runner_raw).hexdigest()==runner_record['sha256']
q15_fixture=(stage/'cpu_prefetch_q15_probe_tests').resolve(strict=True)
q15_records=json.loads((source/'docs/evidence/stage18/Q15-D529-20261205-01/software-fixtures.json').read_bytes())
assert set(q15_records)=={'cpu_prefetch_q15_probe_tests'}
q15_record=q15_records['cpu_prefetch_q15_probe_tests']
assert q15_record['qualification_source_revision']==arguments.runner_revision and q15_record['source_clean'] is True
q15_raw=q15_fixture.read_bytes()
assert len(q15_raw)==q15_record['size_bytes'] and hashlib.sha256(q15_raw).hexdigest()==q15_record['sha256']
software_runtime_binding=verify_software_runtime(stage)

retention_peer=(stage/'cpu_prefetch_stage18_demo_checkpoint_peer').resolve(strict=True)
peer_records=json.loads((source/'docs/evidence/stage18/RETENTION-D528-20261205-01/software-peers.json').read_bytes())
assert set(peer_records)=={'cpu_prefetch_stage18_demo_checkpoint_peer'}
peer_record=peer_records['cpu_prefetch_stage18_demo_checkpoint_peer']
assert peer_record['qualification_source_revision']=='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84' and peer_record['source_clean'] is True
assert peer_record['build_type']=='Release' and peer_record['compiler']==dict(id='GNU',version='16.1.1')
assert peer_record['scope']=='SOFTWARE_IPC_PEER_ONLY_NO_CAPTURE_OR_HARDWARE_AUTHORITY'
peer_raw=retention_peer.read_bytes()
assert len(peer_raw)==peer_record['size_bytes'] and hashlib.sha256(peer_raw).hexdigest()==peer_record['sha256']

clock_records=json.loads((source/'docs/evidence/stage18/CLOCK-D522-20261204-01/clock-image.json').read_bytes())
assert set(clock_records)=={'cpu_prefetch_q15_clock_qualification_tool'}
clock_record=clock_records['cpu_prefetch_q15_clock_qualification_tool']
assert clock_record['qualification_source_revision']==clock_revision and clock_record['source_clean'] is True
clock_raw=(stage/'cpu_prefetch_q15_clock_qualification_tool').read_bytes()
assert len(clock_raw)==clock_record['size_bytes'] and hashlib.sha256(clock_raw).hexdigest()==clock_record['sha256']
fixture_rows=json.loads((source/'docs/evidence/stage18/CLOCK-D522-20261204-01/software-fixtures.json').read_bytes())
fixture_record=fixture_rows['cpu_prefetch_s180_clock_fixture']
assert fixture_record['qualification_source_revision']==clock_revision and fixture_record['source_clean'] is True
clock_fixture=stage/'cpu_prefetch_s180_clock_fixture'
fixture_raw=clock_fixture.read_bytes()
assert len(fixture_raw)==fixture_record['size_bytes'] and hashlib.sha256(fixture_raw).hexdigest()==fixture_record['sha256']
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(300,300))
resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
private='/opt/cpu-prefetch-stage18-demo-05/native'
qualified_native=json.loads((source/'docs/evidence/stage18/NATIVE-SOFTWARE-D500-20261202-01/package-images.json').read_bytes())
for name in ('libcpu_prefetch_stage18_predictor_native.so','libcpu_prefetch_stage18_zigzag_native.so',
             'libcpu_prefetch_stage18_reference_native.so','libcpu_prefetch_stage18_join_native.so',
             'libcpu_prefetch_stage18_reference_join_native.so'):
    row=qualified_native[name];raw=(Path(private)/'bin'/name).read_bytes()
    assert row['qualification_source_revision']=='aaac33b769c525698e450766a400c70fc6b21815' and row['source_clean'] is True
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
with tarfile.open(native_archive) as transport:
    for name in ('libstdc++.so.6','libgcc_s.so.1'):
        rows=[member for member in transport.getmembers() if member.name.endswith('runtime/'+name)]
        assert len(rows)==1 and rows[0].isreg()
        assert transport.extractfile(rows[0]).read()==(Path(private)/'runtime'/name).read_bytes()
environment=dict(PATH='/usr/bin:/bin',LC_ALL='C',PYTHONDONTWRITEBYTECODE='1',
    LD_LIBRARY_PATH=private+'/runtime',
    PYTHONPATH=str(source/'tools')+':/home/omaltsev/stage18-software-preparation/dependencies-d503-20261202-01/python')
software_environment=dict(environment,LD_LIBRARY_PATH=software_runtime_binding['directory']+':'+environment['LD_LIBRARY_PATH'])
codec_arguments=[]
for option,name in (('library','predictor'),('zigzag-library','zigzag'),('reference-library','reference'),
                    ('join-library','join'),('reference-join-library','reference_join')):
    codec_arguments.extend(['--'+option,private+'/bin/libcpu_prefetch_stage18_'+name+'_native.so'])
codec_arguments.extend(['--zstd','/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'])
commands=[]
for mode in ('normal','debug'):
    for part in ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family'):
        version='v3' if part=='clock_policy' else 'v1'
        command=[sys.executable,'-S','-B',str(source/('tests/test_stage18_demo_'+part+'_'+version+'.py'))]
        if part=='service':command.append('-v')
        if part in ('isolation','exit','execution','finalization'):command.extend(codec_arguments)
        if part=='execution':command.extend(['--raw-library',private+'/bin/libcpu_prefetch_stage18_reconcile_native.so'])
        if part=='isolation':command.extend(['--native',str(worker_image),'--revision',arguments.worker_revision])
        if part=='clocks':command.extend(['--endpoint',str(clock_fixture)])
        if part=='q15_session':command.extend(['--endpoint',str(native_stage/'bin/cpu_prefetch_s180_q15_fixture'),
            '--clock-endpoint',str(clock_fixture)])
        if part=='execution':command.extend([
            'ExecutionTests.test_full_capture_is_granted_transferred_archived_released_and_stopped',
            'ExecutionTests.test_child_exit_interrupts_long_source_wait_and_restores',
            'ExecutionTests.test_low_effective_count_does_not_stop_at_first_checkpoint',
            'ExecutionTests.test_body_failure_keeps_precedence_over_cleanup_and_restore_failures'])
        if part=='finalization':command.extend([
            'FinalTests.test_real_archived_control_frame_and_stopped_family_without_second_raw_analysis'])
        commands.append((part+'-'+mode,command,mode))
for mode in ('normal','debug'):
    commands.append(('legacy_clock_policy-'+mode,[sys.executable,'-S','-B',
        str(source/'tests/test_stage18_demo_clock_policy_v2.py')],mode))
assert len(commands)==32
for mode in ('normal','debug'):
    command=[sys.executable,'-S','-B',str(source/'tests/test_stage18_demo_native_process_v1.py')]
    command.extend(codec_arguments)
    command.extend(['--native',str(worker_image),
        '--revision',arguments.worker_revision,
        '--prospective-plan',str(source/constants.PLAN),'-v'])
    commands.append(('native_prestart-'+mode,command,mode))
assert len(commands)==34
for mode in ('normal','debug'):
    commands.append(('publication_thread-'+mode,[sys.executable,'-S','-B',
        str(source/'tests/test_stage18_native_backend_v1.py'),'--native',str(publication_fixture),
        '--profile','publication-thread'],mode))
assert len(commands)==36
for mode in ('normal','debug'):
    commands.append(('q15_boundary-'+mode,[str(q15_fixture),'--gtest_color=no'],mode))
assert len(commands)==38
for mode in ('normal','debug'):
    command=[sys.executable,'-S','-B',str(source/'tests/test_stage18_demo_retention_budget_v1.py')]
    command.extend(['--native-peer',str(retention_peer)])
    command.extend(codec_arguments)
    command.append('-v')
    commands.append(('checkpoint_retention-'+mode,command,mode))
assert len(commands)==40
commands.append(('protocol',[sys.executable,'-S','-B',str(source/'tools/check_protocol.py')],'normal'))
commands.append(('corrected-clock-self-test',[str(stage/'cpu_prefetch_q15_clock_qualification_tool'),'--self-test'],'normal'))
inspection="import subprocess,json,sys,os\nfrom pathlib import Path\nruntime=Path(sys.argv[1]);software=Path(sys.argv[2]);paths=[Path(value) for value in sys.argv[3:]];rows=[]\nfor index,path in enumerate(paths):\n environment=dict(os.environ,LD_LIBRARY_PATH=str(software)+':'+str(runtime) if index in (3,4) else str(runtime))\n result=subprocess.run(['/usr/bin/ldd',str(path)],capture_output=True,text=True,check=True,timeout=10,env=environment)\n assert 'not found' not in result.stdout\n for name in ('libstdc++.so.6','libgcc_s.so.1'):assert name+' => '+str(runtime/name) in result.stdout\n if index in (3,4):\n  for name in ('libgtest.so.1.17.0','libgtest_main.so.1.17.0'):assert name+' => '+str(software/name) in result.stdout\n rows.append(dict(image=str(path),loader=result.stdout,environment=environment['LD_LIBRARY_PATH'],software_fixture=index>=3,gtest_required=index in (3,4)))\nprint(json.dumps(dict(status='PRIVATE_RUNTIME_RESOLVED',rows=rows,qualification_authority=False)))"
commands.append(('private-runtime-resolution',[sys.executable,'-S','-B','-c',inspection,
    private+'/runtime',software_runtime_binding['directory'],str(stage/'cpu_prefetch_q15_clock_qualification_tool'),
    str(runner_image),str(worker_image),str(publication_fixture),str(q15_fixture),str(retention_peer)],'normal'))
expected_labels=[part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')]
expected_labels.extend(('legacy_clock_policy-normal','legacy_clock_policy-debug',
    'native_prestart-normal','native_prestart-debug',
    'publication_thread-normal','publication_thread-debug',
    'q15_boundary-normal','q15_boundary-debug',
    'checkpoint_retention-normal','checkpoint_retention-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution'))
assert len(commands)==43 and [row[0] for row in commands]==expected_labels
records=[]
for label,command,mode in commands:
    settings=dict(software_environment if label in ('publication_thread-normal','publication_thread-debug','q15_boundary-normal','q15_boundary-debug') else environment)
    if mode=='debug':settings.update(PYTHONDEVMODE='1',PYTHONMALLOC='debug')
    started=time.monotonic_ns()
    result=subprocess.run(command,cwd=source,env=settings,capture_output=True,timeout=300)
    assert len(result.stdout)<=131072 and len(result.stderr)<=131072
    record=dict(label=label,argv=command,returncode=result.returncode,elapsed_ns=time.monotonic_ns()-started,
        stdout=result.stdout.decode(),stderr=result.stderr.decode())
    if label in ('service-normal','service-debug'):
        passed=[]
        for test in STORE_REGRESSIONS:
            case,method=test.split('.')
            pattern=r'^'+re.escape(method)+r' \((?:__main__\.)?'+re.escape(test)+r'\) \.\.\. ok$'
            if len(re.findall(pattern,record['stderr'],re.MULTILINE))==1:passed.append(test)
        record['store_regression_tests']=list(STORE_REGRESSIONS)
        record['store_regressions_passed']=passed
        if passed!=list(STORE_REGRESSIONS):
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Required actual Store/admission regression absent, skipped, or unsuccessful'
    if label in ('native_prestart-normal','native_prestart-debug'):
        passed=[]
        for test in NATIVE_PRESTART_REGRESSIONS:
            case,method=test.split('.')
            pattern=r'^'+re.escape(method)+r' \((?:__main__\.)?'+re.escape(test)+r'\) \.\.\. ok$'
            if len(re.findall(pattern,record['stderr'],re.MULTILINE))==1:passed.append(test)
        counts=re.findall(r'^Ran ([0-9]+) tests? in ',record['stderr'],re.MULTILINE)
        record['native_prestart_regression_tests']=list(NATIVE_PRESTART_REGRESSIONS)
        record['native_prestart_regressions_passed']=passed
        record['native_prestart_test_count']=int(counts[0]) if len(counts)==1 else None
        if passed!=list(NATIVE_PRESTART_REGRESSIONS) or len(counts)!=1 or int(counts[0])<len(NATIVE_PRESTART_REGRESSIONS):
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Required actual native prestart regression absent, skipped, unsuccessful or missing complete test count'
    if label in ('publication_thread-normal','publication_thread-debug'):
        record['publication_thread_cases']=list(PUBLICATION_CASES)
        record['publication_thread_cases_passed']=[]
        try:
            proof=verify_publication_thread(record,publication_record)
            record['publication_thread_proof']=proof
            record['publication_thread_cases_passed']=list(PUBLICATION_CASES)
        except (ValueError,TypeError,KeyError,AssertionError) as error:
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Actual publication-thread SOFTWARE proof/case absent, skipped, wrong or unsuccessful: '+str(error)
    if label in ('q15_boundary-normal','q15_boundary-debug'):
        try:record['q15_boundary_proof']=verify_q15_boundary(record,q15_record)
        except (ValueError,TypeError,KeyError,AssertionError) as error:
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Required Q15 SOFTWARE boundary cases/counts absent, skipped or unsuccessful: '+str(error)
    if label in ('checkpoint_retention-normal','checkpoint_retention-debug'):
        passed=[]
        for test in CHECKPOINT_RETENTION_CASES:
            case,method=test.split('.')
            pattern=r'^'+re.escape(method)+r' \((?:__main__\.)?'+re.escape(test)+r'\) \.\.\. ok$'
            if len(re.findall(pattern,record['stderr'],re.MULTILINE))==1:passed.append(test)
        counts=re.findall(r'^Ran ([0-9]+) tests? in ',record['stderr'],re.MULTILINE)
        record['checkpoint_retention_cases']=list(CHECKPOINT_RETENTION_CASES)
        record['checkpoint_retention_cases_passed']=passed
        record['checkpoint_retention_test_count']=int(counts[0]) if len(counts)==1 else None
        if passed!=list(CHECKPOINT_RETENTION_CASES) or len(counts)!=1 or int(counts[0])<len(CHECKPOINT_RETENTION_CASES):
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Required actual-wire checkpoint-retention SOFTWARE case absent, skipped, failed or incomplete'
    records.append(record)
    report=dict(operator_revision=revision,source_archive_sha256=archive_sha,clock_revision=clock_revision,records=records,
        worker_revision=arguments.worker_revision,worker_image=worker_record,worker_image_path=str(worker_image),
        source_mode='FRESH_BANK_D532',declaration_sha256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b',
        runner_revision=arguments.runner_revision,runner_image=runner_record,runner_image_path=str(runner_image),
        q15_fixture=q15_record,q15_fixture_path=str(q15_fixture),software_runtime=software_runtime_binding,
        retention_peer=peer_record,retention_peer_path=str(retention_peer),
        publication_fixture=publication_record,publication_fixture_path=str(publication_fixture),
        clock_policy=clock_policy,clock_policy_sha256=clock_policy_sha256,expected_labels=expected_labels,
        scientific_measurements=0,source_bank_generated=False,hardware_qualification=False,
        operational_window_started=False,production_start_grant=False,system_packages_modified=False)
    with (stage/'results-qualified.json').open('w') as stream:
        json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps({key:record[key] for key in ('label','returncode','elapsed_ns','stdout','stderr')}),flush=True)
    if record['returncode']:raise SystemExit(record['returncode'])
