"""Verify the archived runtime09 software; create no research Window."""
# FROZEN SCRIPT CONTRACT. Actual clean worker/fixture manifests and the
# final clean operator archive are required and verified when invoked.
# This preparation grants no qualification or execution authority.
HANDOFF_FROZEN=True
if not HANDOFF_FROZEN:
    raise RuntimeError('Runtime09 deployment handoff is not frozen')

import argparse
import hashlib
import importlib.util
import re
import json
import os
from pathlib import Path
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


parser=argparse.ArgumentParser(description='Qualify runtime09 software only; never start a Window or a service.')
parser.add_argument('revision');parser.add_argument('stage',type=Path)
parser.add_argument('archive_sha');parser.add_argument('clock_revision')
parser.add_argument('--worker-revision',required=True)
parser.add_argument('--worker-image',type=Path)
arguments=parser.parse_args()
revision=arguments.revision;archive_sha=arguments.archive_sha;clock_revision=arguments.clock_revision
assert not sys.flags.optimize
assert re.fullmatch('[0-9a-f]{40}',revision)
assert re.fullmatch('[0-9a-f]{64}',archive_sha)
assert re.fullmatch('[0-9a-f]{40}',clock_revision)
assert re.fullmatch('[0-9a-f]{40}',arguments.worker_revision)
assert clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
NATIVE_PRESTART_REGRESSIONS=('ProcessTests.test_actual_native_sink_headroom_rejects_32k_and_one_byte_short', 'ProcessTests.test_actual_native_sink_exact_64k_reaches_waiting_without_grant', 'ProcessTests.test_actual_native_sink_file_and_deadline_guards_remain_enforced')
if not NATIVE_PRESTART_REGRESSIONS:raise RuntimeError('Runtime09 handoff not frozen: mandatory native prestart regressions pending Main confirmation')
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
assert stage.name=='operator-d526-20261204-09'
archive=stage/'source.tar.gz'
initial_raw=(stage/'results-qualified.json').read_bytes()
initial=json.loads(initial_raw)
assert len(initial['records'])==35 and all(r['returncode']==0 for r in initial['records'][:34])
failed=initial['records'][-1]
assert failed['label']=='publication_thread-normal' and failed['returncode']==1
assert 'libgtest_main.so.1.17.0: cannot open shared object file' in failed['stderr']
backup=stage/'results-initial-missing-gtest.json'
with backup.open('xb') as f:f.write(initial_raw);f.flush();os.fsync(f.fileno())
STORE_REGRESSIONS=('ServiceTests.test_real_store_opens_before_actual_execution_admission_and_closes_after_completion', 'ServiceTests.test_actual_admission_rejects_closed_store_without_publication_or_spawn', 'ServiceTests.test_store_open_failure_closes_before_any_platform_qualification_or_spawn')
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
source=stage/'source'
with tarfile.open(archive) as transport:
    assert transport.pax_headers.get('comment')==revision
    members=transport.getmembers()
    assert 0<len(members)<20000 and sum(m.size for m in members)<1024**3
    for member in members:
        assert member.isdir() or member.isreg()
        assert not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
        path=source/member.name
        assert not path.is_symlink() and path.stat().st_uid==0 and not path.stat().st_mode&0o022
        if member.isreg():assert path.read_bytes()==transport.extractfile(member).read()
        else:assert path.is_dir()

constants_spec=importlib.util.spec_from_file_location('_runtime09_constants',source/'tools/stage18_demo_service_admission_v1.py')
constants=importlib.util.module_from_spec(constants_spec);constants_spec.loader.exec_module(constants)
assert constants.PACKAGE==Path('/opt/cpu-prefetch-stage18-demo-09')
assert constants.SOURCE==constants.PACKAGE/'source'
assert constants.CAMPAIGN==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-09')
assert constants.PREDECESSOR==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-04')
assert constants.STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-05')
assert constants.LAST_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-06')
assert constants.PRESTART_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-07')
assert constants.COLLECTION_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-08')
assert constants.COLLECTION_STOPPED_FILES=={'clock-qualification/completion.json': 'e1a1f197c518a629583109524e516d12174c5fd63ccfbc4e206ab84ab618fb85', 'clock-qualification/far/result.json': '52a739132290ac1f7005971fb1a233e318ed77d4c7ec3e614e474c8e4310cda7', 'clock-qualification/near/result.json': '3d765f407542fd80c2d985a61ccb8a46823b5799de2a7387a3959b43ea51a476', 'controller/attempt.json': 'd636b76c7e33ed6fc3846fdb178086ca77e767a7d3f0769a3867c14b0249aad1', 'controller/completion-failure.json': '2cbce918c179c86296bd65b276c2c58752bfe383a06c91ed34aed340c698f306', 'controller/grant-sent.json': 'b109f8b78e8d5501f2d536c39937a64b3642c70351baade485bbaa2c40467c85', 'controller/terminal.json': '79c7f943a381ed71529af2931693dc404020863898255abf81a8d531b0ac08d0', 'execution-admission.json': 'cc7375193cf0d7ae5ce67bae5e7ab1dc95a9f3f6d89da365e22f670363ed5ee3', 'exit/preparation.json': '92f019029db67e934e24ff9f73469101a0153153ddde71a9b36a09811e6692c5', 'native/s18-e0-attempt.json': 'c1b52c1216fd4e37901439129f1f99172bed9c584e613e0b37f705d198a8e7db', 'native/s18-e0-checkpoint.json': '0bb79e2bcd2576602e2140b1f5e8267bac733fbc5d9678e0d1812653f2a77afa', 'native/s18-e0-native-record.json': 'd2dbfba358d74d6dc9a44981e5dff755829250faf46e3eb0239cb264516ff402', 'native/s18-native-session-ledger.json': '7791af78eb7eefcf03fb2c243ae1ebbb5496599765933ceff11a2edb6b3d727f', 'native/s18-native-worker-entry.json': 'ef1b16c6e2361c350219dcdd9ece5eff84c5efb4f7fc6b6ea6d29ffa55f9fa34', 'platform/normal-restoration.json': '371913818e43582571aeab75aaeffb70f5cc6572a240441277ab845447aa1694', 'q15-qualification/terminal.json': '647160d6fb1bea3f61a870f2abac170ca72fbfd481c5c25e1d75dfd54f8b7189', 'sources/author-complete.json': 'b67e3a54376c89fb87839249e2c1b1b3f5611f4cc5d965fc07e51d8cd811e197', 'sources/failure.json': '86b19db65a7cb23ce324976e63bfaf8dc7c2152346e4930e17b663a4e3980344', 'sources/verified-bank.json': 'd4e6fd98c0aba775be42d5032fd27350bac3627b56b946a1a0269a0c7e96e069', 'start.json': 'c451cb21d2dee5f5bf70c9c2755fd4a09e3f1abdedeb3bc20ac7e2756ff93709'}
assert constants.COLLECTION_STOPPED_SOURCE_ADMISSION_SHA=='22345e84adb797e8d6febfcc2c7333667470f4486c93dcd0da4440d527b65e7d'
assert set(constants.PRESTART_STOPPED_FILES)==set(('start.json', 'sources/failure.json', 'sources/verified-bank.json', 'clock-qualification/completion.json', 'clock-qualification/near/result.json', 'clock-qualification/far/result.json', 'q15-qualification/terminal.json', 'execution-admission.json', 'platform/normal-restoration.json', 'platform/normal-platform.json'))
assert re.fullmatch('[0-9a-f]{64}',constants.PRESTART_STOPPED_SOURCE_ADMISSION_SHA)
assert constants.PLAN=='config/stage18/candidates/demo360-restart09-20261204/service-plan.json'
assert constants.NATIVE_REVISION=='aaac33b769c525698e450766a400c70fc6b21815'
assert constants.WORKER_REVISION==arguments.worker_revision
assert constants.WORKER_IMAGE=='cpu_prefetch_stage18_worker'
assert constants.WORKER_QUALIFIED=='docs/evidence/stage18/PUBLICATION-D526-20261204-01/worker-image.json'
assert constants.CLOCK_REVISION==clock_revision
assert constants.CLOCK_QUALIFIED=='docs/evidence/stage18/CLOCK-D522-20261204-01/clock-image.json'
assert constants.PROFILE_SCHEMA=='cpu-prefetch-stage18-demo-service-profile/4'
assert constants.PLAN_SCHEMA=='cpu-prefetch-stage18-demo-service-plan/3'


policy_spec=importlib.util.spec_from_file_location('_runtime09_policy',source/'tools/stage18_demo_clock_policy_v3.py')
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
for name in ('cpu_prefetch_runner',
             'libcpu_prefetch_stage18_predictor_native.so','libcpu_prefetch_stage18_zigzag_native.so',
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
commands.append(('protocol',[sys.executable,'-S','-B',str(source/'tools/check_protocol.py')],'normal'))
commands.append(('corrected-clock-self-test',[str(stage/'cpu_prefetch_q15_clock_qualification_tool'),'--self-test'],'normal'))
inspection="import subprocess,json,sys;from pathlib import Path;runtime=Path('/opt/cpu-prefetch-stage18-demo-05/native/runtime');paths=[Path(value) for value in sys.argv[1:]];rows=[]\nfor path in paths:\n result=subprocess.run(['/usr/bin/ldd',str(path)],capture_output=True,text=True,check=True,timeout=10)\n for name in ('libstdc++.so.6','libgcc_s.so.1'):assert name+' => '+str(runtime/name) in result.stdout\n rows.append(dict(image=str(path),loader=result.stdout))\nprint(json.dumps(dict(status='PRIVATE_RUNTIME_RESOLVED',rows=rows,qualification_authority=False)))"
commands.append(('private-runtime-resolution',[sys.executable,'-S','-B','-c',inspection,str(stage/'cpu_prefetch_q15_clock_qualification_tool'),
    private+'/bin/cpu_prefetch_runner',str(worker_image),str(publication_fixture)],'normal'))
expected_labels=[part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')]
expected_labels.extend(('legacy_clock_policy-normal','legacy_clock_policy-debug',
    'native_prestart-normal','native_prestart-debug',
    'publication_thread-normal','publication_thread-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution'))
assert len(commands)==39 and [row[0] for row in commands]==expected_labels
assert initial['operator_revision']==revision and initial['source_archive_sha256']==archive_sha
assert initial['clock_revision']==clock_revision and initial['worker_revision']==arguments.worker_revision
assert initial['worker_image']==worker_record and initial['publication_fixture']==publication_record
assert [r['label'] for r in initial['records'][:34]]==expected_labels[:34]
assert [r['argv'] for r in initial['records'][:34]]==[c[1] for c in commands[:34]]
software_runtime=stage/'software-runtime'
libraries={'libgtest.so.1.17.0': {'sha256': '9c7810a49c91f259b87432fcddb791723cca25dbd6ca432e4a5fbad59524f9be', 'size_bytes': 489544}, 'libgtest_main.so.1.17.0': {'sha256': '64c48e810e47b4763e5d99eea00f09ff6f0ce605b4e72751407073094204b4e1', 'size_bytes': 14208}}
assert set(os.listdir(software_runtime))==set(libraries)|{'LICENSE'}
for name,binding in libraries.items():
    p=software_runtime/name;raw=p.read_bytes()
    assert p.stat().st_uid==0 and not p.stat().st_mode&0o022 and not p.is_symlink()
    assert len(raw)==binding['size_bytes'] and hashlib.sha256(raw).hexdigest()==binding['sha256']
software_environment=dict(environment,LD_LIBRARY_PATH=str(software_runtime)+':'+environment['LD_LIBRARY_PATH'])
loader=subprocess.run(['/usr/bin/ldd',str(publication_fixture)],capture_output=True,text=True,env=software_environment,check=True,timeout=10)
assert 'not found' not in loader.stdout
for name in libraries:assert name+' => '+str(software_runtime/name) in loader.stdout
continuation=dict(status='SOFTWARE_DEPENDENCY_REPAIR_ONLY',initial_report_sha256=hashlib.sha256(initial_raw).hexdigest(),
    retained_successful_records=34,failed_label=failed['label'],libraries=libraries,library_directory=str(software_runtime),
    resume_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),loader=loader.stdout,
    production_changed=False,experiment_restarted=False,operational_window_started=False)
with (stage/'software-dependency-continuation.json').open('x') as f:json.dump(continuation,f,sort_keys=True,indent=2);f.flush();os.fsync(f.fileno())
records=initial['records'][:34]
for label,command,mode in commands[34:]:
    settings=dict(software_environment if label in ('publication_thread-normal','publication_thread-debug','private-runtime-resolution') else environment)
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
    records.append(record)
    record['software_dependency_continuation_sha256']=hashlib.sha256((stage/'software-dependency-continuation.json').read_bytes()).hexdigest()
    report=dict(software_dependency_continuation=continuation,operator_revision=revision,source_archive_sha256=archive_sha,clock_revision=clock_revision,records=records,
        worker_revision=arguments.worker_revision,worker_image=worker_record,worker_image_path=str(worker_image),
        publication_fixture=publication_record,publication_fixture_path=str(publication_fixture),
        clock_policy=clock_policy,clock_policy_sha256=clock_policy_sha256,expected_labels=expected_labels,
        scientific_measurements=0,source_bank_generated=False,hardware_qualification=False,
        operational_window_started=False,production_start_grant=False,system_packages_modified=False)
    with (stage/'results-qualified.json').open('w') as stream:
        json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps({key:record[key] for key in ('label','returncode','elapsed_ns','stdout','stderr')}),flush=True)
    if record['returncode']:raise SystemExit(record['returncode'])
