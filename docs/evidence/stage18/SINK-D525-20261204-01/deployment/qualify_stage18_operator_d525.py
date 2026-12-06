"""Verify the archived runtime08 software; create no research Window."""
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

parser=argparse.ArgumentParser(description='Qualify runtime08 software only; never start a Window or a service.')
parser.add_argument('revision');parser.add_argument('stage',type=Path)
parser.add_argument('archive_sha');parser.add_argument('clock_revision')
arguments=parser.parse_args()
revision=arguments.revision;archive_sha=arguments.archive_sha;clock_revision=arguments.clock_revision
assert not sys.flags.optimize
assert re.fullmatch('[0-9a-f]{40}',revision)
assert re.fullmatch('[0-9a-f]{64}',archive_sha)
assert re.fullmatch('[0-9a-f]{40}',clock_revision)
assert clock_revision=='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
NATIVE_PRESTART_REGRESSIONS=('ProcessTests.test_actual_native_sink_headroom_rejects_32k_and_one_byte_short', 'ProcessTests.test_actual_native_sink_exact_64k_reaches_waiting_without_grant', 'ProcessTests.test_actual_native_sink_file_and_deadline_guards_remain_enforced')
if not NATIVE_PRESTART_REGRESSIONS:raise RuntimeError('Runtime08 handoff not frozen: mandatory native prestart regressions pending Main confirmation')
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
assert stage.name=='operator-d525-20261204-08'
archive=stage/'source.tar.gz'
assert not os.path.lexists(stage/'results-qualified.json')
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

constants_spec=importlib.util.spec_from_file_location('_runtime08_constants',source/'tools/stage18_demo_service_admission_v1.py')
constants=importlib.util.module_from_spec(constants_spec);constants_spec.loader.exec_module(constants)
assert constants.PACKAGE==Path('/opt/cpu-prefetch-stage18-demo-08')
assert constants.SOURCE==constants.PACKAGE/'source'
assert constants.CAMPAIGN==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-08')
assert constants.PREDECESSOR==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-04')
assert constants.STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-05')
assert constants.LAST_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-06')
assert constants.PRESTART_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-07')
assert set(constants.PRESTART_STOPPED_FILES)==set(('start.json', 'sources/failure.json', 'sources/verified-bank.json', 'clock-qualification/completion.json', 'clock-qualification/near/result.json', 'clock-qualification/far/result.json', 'q15-qualification/terminal.json', 'execution-admission.json', 'platform/normal-restoration.json', 'platform/normal-platform.json'))
assert re.fullmatch('[0-9a-f]{64}',constants.PRESTART_STOPPED_SOURCE_ADMISSION_SHA)
assert constants.PLAN=='config/stage18/candidates/demo360-restart08-20261204/service-plan.json'
assert constants.NATIVE_REVISION=='aaac33b769c525698e450766a400c70fc6b21815'
assert constants.CLOCK_REVISION==clock_revision
assert constants.CLOCK_QUALIFIED=='docs/evidence/stage18/CLOCK-D522-20261204-01/clock-image.json'
assert constants.PROFILE_SCHEMA=='cpu-prefetch-stage18-demo-service-profile/3'
assert constants.PLAN_SCHEMA=='cpu-prefetch-stage18-demo-service-plan/3'


policy_spec=importlib.util.spec_from_file_location('_runtime08_policy',source/'tools/stage18_demo_clock_policy_v3.py')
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
for name in ('cpu_prefetch_stage18_worker','cpu_prefetch_runner',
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
        if part=='isolation':command.extend(['--native',private+'/bin/cpu_prefetch_stage18_worker',
            '--revision','aaac33b769c525698e450766a400c70fc6b21815'])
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
    command.extend(['--native',private+'/bin/cpu_prefetch_stage18_worker',
        '--revision','aaac33b769c525698e450766a400c70fc6b21815',
        '--prospective-plan',str(source/constants.PLAN),'-v'])
    commands.append(('native_prestart-'+mode,command,mode))
assert len(commands)==34
commands.append(('protocol',[sys.executable,'-S','-B',str(source/'tools/check_protocol.py')],'normal'))
commands.append(('corrected-clock-self-test',[str(stage/'cpu_prefetch_q15_clock_qualification_tool'),'--self-test'],'normal'))
inspection="import subprocess,json;from pathlib import Path;runtime=Path('/opt/cpu-prefetch-stage18-demo-05/native/runtime');paths=[Path('"+str(stage/'cpu_prefetch_q15_clock_qualification_tool')+"'),Path('/opt/cpu-prefetch-stage18-demo-05/native/bin/cpu_prefetch_runner'),Path('/opt/cpu-prefetch-stage18-demo-05/native/bin/cpu_prefetch_stage18_worker')];rows=[]\nfor path in paths:\n result=subprocess.run(['/usr/bin/ldd',str(path)],capture_output=True,text=True,check=True,timeout=10)\n for name in ('libstdc++.so.6','libgcc_s.so.1'):assert name+' => '+str(runtime/name) in result.stdout\n rows.append(dict(image=str(path),loader=result.stdout))\nprint(json.dumps(dict(status='PRIVATE_RUNTIME_RESOLVED',rows=rows,qualification_authority=False)))"
commands.append(('private-runtime-resolution',[sys.executable,'-S','-B','-c',inspection],'normal'))
expected_labels=[part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')]
expected_labels.extend(('legacy_clock_policy-normal','legacy_clock_policy-debug',
    'native_prestart-normal','native_prestart-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution'))
assert len(commands)==37 and [row[0] for row in commands]==expected_labels
records=[]
for label,command,mode in commands:
    settings=dict(environment)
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
    records.append(record)
    report=dict(operator_revision=revision,source_archive_sha256=archive_sha,clock_revision=clock_revision,records=records,
        clock_policy=clock_policy,clock_policy_sha256=clock_policy_sha256,expected_labels=expected_labels,
        scientific_measurements=0,source_bank_generated=False,hardware_qualification=False,
        operational_window_started=False,production_start_grant=False,system_packages_modified=False)
    with (stage/'results-qualified.json').open('w') as stream:
        json.dump(report,stream,sort_keys=True,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps({key:record[key] for key in ('label','returncode','elapsed_ns','stdout','stderr')}),flush=True)
    if record['returncode']:raise SystemExit(record['returncode'])
