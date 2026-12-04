#!/usr/bin/env python3
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ElementTree


REPOSITORY = Path('/home/omaltsev/research/cpu_prefetch_research_code')
SOURCE = REPOSITORY / 'build/stage18-native-release-d526'
BUILD = REPOSITORY / 'build/stage18-native-release-build-d526'
EVIDENCE = REPOSITORY / 'build/stage18-publication-d526/release'
PREFIX = REPOSITORY / 'build/ext007-toolchain-20261101/root/usr'
RUNTIME = REPOSITORY / 'build/ext007-runtime-20261101/root/usr'
CANDIDATE = Path('/tmp/worker-image-d526.json')
COMMANDS = []
ENVIRONMENT = os.environ.copy()
for variable in ('CFLAGS', 'CXXFLAGS', 'CPPFLAGS', 'LDFLAGS', 'CC', 'CXX',
                 'CMAKE_TOOLCHAIN_FILE', 'CMAKE_PREFIX_PATH'):
    ENVIRONMENT.pop(variable, None)
ENVIRONMENT.update({
    'PATH': f'{PREFIX}/bin:/usr/bin:/bin',
    'LD_LIBRARY_PATH': str(PREFIX / 'lib'),
    'PYTHONDONTWRITEBYTECODE': '1',
    'PYTHONPATH': str(RUNTIME / 'lib/python3.14/site-packages'),
    'CMAKE_BUILD_PARALLEL_LEVEL': '2',
})
RECORDED_ENVIRONMENT = {name: ENVIRONMENT[name] for name in (
    'PATH', 'LD_LIBRARY_PATH', 'PYTHONDONTWRITEBYTECODE', 'PYTHONPATH',
    'CMAKE_BUILD_PARALLEL_LEVEL')}


def sha256(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def run(name, arguments, timeout_seconds=120, allowed_statuses=(0,)):
    arguments = [str(argument) for argument in arguments]
    log_path = EVIDENCE / f'{name}.log'
    entry = {'name': name, 'argv': arguments, 'cwd': str(SOURCE),
             'environment': RECORDED_ENVIRONMENT, 'log': str(log_path),
             'timeout_seconds': timeout_seconds, 'started_unix_ns': time.time_ns()}
    print(json.dumps({'starting': name, 'log': str(log_path)}), flush=True)
    timed_out = False
    with log_path.open('w') as stream:
        process = subprocess.Popen(arguments, cwd=SOURCE, env=ENVIRONMENT,
                                   stdout=stream, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        try:
            exit_code = process.wait(timeout=timeout_seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            exit_code = 124
    entry.update({'exit_code': exit_code, 'timed_out': timed_out,
                  'finished_unix_ns': time.time_ns(), 'log_sha256': sha256(log_path)})
    COMMANDS.append(entry)
    write_json(EVIDENCE / 'commands.json', COMMANDS)
    print(json.dumps({'finished': name, 'exit_code': exit_code}), flush=True)
    if exit_code not in allowed_statuses:
        raise RuntimeError(f'{name} failed ({exit_code}); see {log_path}')
    return log_path.read_text()


def check_clean(label, revision):
    observed = run(f'{label}-revision', [PREFIX / 'bin/git', 'rev-parse', 'HEAD']).strip()
    if observed != revision:
        raise RuntimeError(f'{label}: revision differs from {revision}: {observed}')
    status = run(f'{label}-status', [PREFIX / 'bin/git', 'status', '--porcelain=v1',
                                   '--untracked-files=all'])
    if status.strip():
        raise RuntimeError(f'{label}: worktree is dirty')
    detached = run(f'{label}-detached', [PREFIX / 'bin/git', 'symbolic-ref', '--quiet',
                                       'HEAD'], allowed_statuses=(1,))
    if detached.strip():
        raise RuntimeError(f'{label}: worktree is not detached')


def main():
    if len(sys.argv)!=2 or not re.fullmatch('[0-9a-f]{40}',sys.argv[1]):
        raise RuntimeError('usage: builder SEALED_NATIVE_REVISION')
    revision=sys.argv[1]
    if BUILD.exists() or EVIDENCE.exists():raise RuntimeError('fresh build and evidence required')
    EVIDENCE.mkdir(parents=True)
    shutil.copy2(__file__,EVIDENCE/'build-stage18-worker-d526.py')
    shutil.copy2('/tmp/build-stage18-clock-d522.py',EVIDENCE/'logging-helper-origin.py')
    check_clean('before',revision)
    cmake=PREFIX/'bin/cmake'
    for name,tool in (('gcc',PREFIX/'bin/gcc'),('llvm',PREFIX/'bin/llvm-objdump'),('gnu',Path('/usr/bin/objdump'))):
        run('version-'+name,[tool,'--version'])
    configure=[cmake,'-S',SOURCE,'-B',BUILD,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release','-DBUILD_TESTING=ON',
        f'-DCMAKE_C_COMPILER={PREFIX}/bin/gcc',f'-DCMAKE_CXX_COMPILER={PREFIX}/bin/g++',f'-DCMAKE_PREFIX_PATH={PREFIX}',
        '-DCMAKE_MAKE_PROGRAM=/usr/bin/ninja',f'-DGIT_EXECUTABLE={PREFIX}/bin/git','-DPython3_EXECUTABLE=/usr/bin/python3.14',
        f'-DGTest_DIR={PREFIX}/lib/cmake/GTest','-Dzstd_DIR=/usr/lib/cmake/zstd','-DOPENSSL_CRYPTO_LIBRARY=/usr/lib/libcrypto.so',
        '-DOPENSSL_INCLUDE_DIR=/usr/include','-DCPU_PREFETCH_ENABLE_PROPERTY_TESTS=ON','-DCPU_PREFETCH_RAPIDCHECK_REVISION=ff6af6f',
        '-DCPU_PREFETCH_WARNINGS_AS_ERRORS=ON','-DCPU_PREFETCH_SANITIZER=NONE','-DCPU_PREFETCH_USE_LIBCXX=OFF',
        f'-DCPU_PREFETCH_CLANG_FORMAT={PREFIX}/bin/clang-format',f'-DCPU_PREFETCH_CLANG_TIDY={PREFIX}/bin/clang-tidy',
        '-DCMAKE_EXPORT_COMPILE_COMMANDS=ON','-DCPU_PREFETCH_GNU_OBJDUMP=/usr/bin/objdump',
        '-DFETCHCONTENT_FULLY_DISCONNECTED=ON','-DFETCHCONTENT_UPDATES_DISCONNECTED=ON']
    run('configure',configure)
    run('build-worker-and-publication-tests',[cmake,'--build',BUILD,'--parallel','2','--target',
        'cpu_prefetch_stage18_worker','cpu_prefetch_stage18_directory_sink_tests',
        'cpu_prefetch_stage18_native_session_tests','cpu_prefetch_stage18_pilot_worker_tests'],timeout_seconds=1500)
    run('sink-tests',[BUILD/'cpu_prefetch_stage18_directory_sink_tests',f'--gtest_output=xml:{EVIDENCE}/sink-tests.xml'])
    sink=ElementTree.parse(EVIDENCE/'sink-tests.xml').getroot()
    assert int(sink.attrib['tests'])==29 and all(int(sink.attrib.get(k,0))==0 for k in ('failures','errors','disabled'))
    run('publication-thread-composition',['/usr/bin/python3.14','-B',SOURCE/'tests/test_stage18_native_backend_v1.py',
        '--native',BUILD/'cpu_prefetch_stage18_native_session_tests','--profile','publication-thread'],timeout_seconds=180)
    run('worker-publication-compatibility',[BUILD/'cpu_prefetch_stage18_pilot_worker_tests',
        f'--gtest_output=xml:{EVIDENCE}/worker-publication-tests.xml'],timeout_seconds=120)
    worker_tests=ElementTree.parse(EVIDENCE/'worker-publication-tests.xml').getroot()
    assert int(worker_tests.attrib['tests'])>0 and all(int(worker_tests.attrib.get(k,0))==0 for k in ('failures','errors','disabled'))
    gates=['queue-provenance-check','release-policy-check','timing-codegen-check','queue-codegen-check',
        'workload-codegen-check','storage-codegen-check','runner-relax-codegen-check','runner-combined-codegen-check',
        'software-prefetch-mapping-codegen-check','software-prefetch-t0-mapping-codegen-check','discovery-codegen-check',
        's180-codegen-check','q15-probe-codegen-check','q15-runtime-codegen-check','q15-controller-codegen-check']
    run('strict-generated-code-and-policy-gates',[cmake,'--build',BUILD,'--parallel','2','--target',*gates,'--','-k','0'],timeout_seconds=1800)
    image=BUILD/'cpu_prefetch_stage18_worker'
    for name,tool in (('stage18_worker_discovery_codegen_report.json','check_discovery_codegen.py'),
                      ('stage18_worker_s180_codegen_report.json','check_s180_codegen.py')):
        run('actual-worker-'+tool.removeprefix('check_').removesuffix('.py'),['/usr/bin/python3.14','-B',SOURCE/'tools'/tool,
            '--binary',image,'--source-root',SOURCE,'--output',BUILD/name,'--gnu-objdump','/usr/bin/objdump',
            '--llvm-objdump',PREFIX/'bin/llvm-objdump'],timeout_seconds=180)
    run('actual-worker-binding-regressions',['/usr/bin/python3.14','-B',SOURCE/'tests/test_stage17_s180_codegen.py',
        '--report',BUILD/'stage18_worker_s180_codegen_report.json','--binary',image,'--source-root',SOURCE],timeout_seconds=120)
    metadata=json.loads((BUILD/'generated/version_metadata.json').read_bytes())
    assert metadata['source_revision']==revision and metadata['source_dirty'] is False
    assert metadata['compiler']==dict(id='GNU',version='16.1.1') and metadata['build_type']=='Release'
    reports={}
    for path in sorted(BUILD.glob('*codegen_report.json')):
        value=json.loads(path.read_bytes());assert value['status']=='PASS',path.name
        reports[path.name]=dict(sha256=sha256(path),status=value['status']);shutil.copy2(path,EVIDENCE/path.name)
    assert len(reports)>=15,len(reports)
    for name in ('CMakeCache.txt','compile_commands.json','generated/version_metadata.json'):
        shutil.copy2(BUILD/name,EVIDENCE/Path(name).name)
    worker_record=dict(size_bytes=image.stat().st_size,sha256=sha256(image),qualification_source_revision=revision,source_clean=True,
        build_type='Release',compiler=metadata['compiler'])
    fixture=BUILD/'cpu_prefetch_stage18_native_session_tests'
    fixture_record=dict(size_bytes=fixture.stat().st_size,sha256=sha256(fixture),qualification_source_revision=revision,source_clean=True,
        build_type='Release',compiler=metadata['compiler'])
    write_json(EVIDENCE/'worker-image.json',{'cpu_prefetch_stage18_worker':worker_record})
    write_json(EVIDENCE/'software-fixtures.json',{'cpu_prefetch_stage18_native_session_tests':fixture_record})
    check_clean('after',revision)
    write_json(EVIDENCE/'results.json',dict(status='CLEAN_RELEASE_WORKER_AND_PUBLICATION_VERIFIED',source_revision=revision,
        source_clean=True,worker_image=worker_record,publication_fixture=fixture_record,sink_tests=29,
        publication_thread_cases=3,worker_publication_tests=int(worker_tests.attrib['tests']),strict_codegen_reports=reports,
        measurements=0,hardware_qualification=False,operational_window_started=False))
    print(json.dumps(dict(status='CLEAN_RELEASE_WORKER_AND_PUBLICATION_VERIFIED',worker=worker_record,fixture=fixture_record)),flush=True)

if __name__=='__main__':main()
