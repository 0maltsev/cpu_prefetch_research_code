#!/usr/bin/env python3
"""D529/runtime12 prospective SOFTWARE builder; invoke only with the sealed SHA.

Main prepares the clean detached SOURCE worktree. This script creates no checkout
and performs no stand/hardware qualification or operational launch. Worker e203ea50
and clock 5f7b1e85 remain separately qualified; only the runner/fixtures are packaged.
A successful build does not establish a physical fault diagnosis or its repair.
"""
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
SOURCE = REPOSITORY / 'build/stage18-native-release-d529'
BUILD = REPOSITORY / 'build/stage18-native-release-build-d529'
EVIDENCE = REPOSITORY / 'build/stage18-q15-d529/release'
PREFIX = REPOSITORY / 'build/ext007-toolchain-20261101/root/usr'
RUNTIME = REPOSITORY / 'build/ext007-runtime-20261101/root/usr'
EXTENT_AUDIT = Path('/tmp/actual-q15-extent-audit-d529.py')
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
    shutil.copy2(__file__,EVIDENCE/'build-stage18-runner-d529.py')
    shutil.copy2(EXTENT_AUDIT,EVIDENCE/EXTENT_AUDIT.name)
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
    run('build-runner-and-q15-tests',[cmake,'--build',BUILD,'--parallel','2','--target',
        'cpu_prefetch_runner','cpu_prefetch_q15_probe_tests'],timeout_seconds=1500)
    run('q15-probe-tests',[BUILD/'cpu_prefetch_q15_probe_tests',f'--gtest_output=xml:{EVIDENCE}/q15-tests.xml'])
    q15_tests=ElementTree.parse(EVIDENCE/'q15-tests.xml').getroot()
    assert int(q15_tests.attrib['tests'])>=27 and all(int(q15_tests.attrib.get(k,0))==0 for k in ('failures','errors','disabled'))
    gates=['queue-provenance-check','release-policy-check','timing-codegen-check','queue-codegen-check',
        'workload-codegen-check','storage-codegen-check','runner-relax-codegen-check','runner-combined-codegen-check',
        'software-prefetch-mapping-codegen-check','software-prefetch-t0-mapping-codegen-check','discovery-codegen-check',
        's180-codegen-check','q15-probe-codegen-check','q15-runtime-codegen-check','q15-controller-codegen-check']
    run('strict-generated-code-and-policy-gates',[cmake,'--build',BUILD,'--parallel','2','--target',*gates,'--','-k','0'],timeout_seconds=1800)
    image=BUILD/'cpu_prefetch_runner'
    for name,tool in (('runner_actual_discovery_codegen_report.json','check_discovery_codegen.py'),
                      ('runner_actual_s180_codegen_report.json','check_s180_codegen.py')):
        run('actual-runner-'+tool.removeprefix('check_').removesuffix('.py'),['/usr/bin/python3.14','-B',SOURCE/'tools'/tool,
            '--binary',image,'--source-root',SOURCE,'--output',BUILD/name,'--gnu-objdump','/usr/bin/objdump',
            '--llvm-objdump',PREFIX/'bin/llvm-objdump'],timeout_seconds=420)
    run('actual-runner-binding-regressions',['/usr/bin/python3.14','-B',SOURCE/'tests/test_stage17_s180_codegen.py',
        '--report',BUILD/'runner_actual_s180_codegen_report.json','--binary',image,'--source-root',SOURCE],timeout_seconds=120)
    run('actual-runner-q15-exact-symbol-extents',
        ['/usr/bin/python3.14','-B',EVIDENCE/EXTENT_AUDIT.name],timeout_seconds=420)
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
    runner_record=dict(size_bytes=image.stat().st_size,sha256=sha256(image),qualification_source_revision=revision,source_clean=True,
        build_type='Release',compiler=metadata['compiler'])
    fixture=BUILD/'cpu_prefetch_q15_probe_tests'
    fixture_record=dict(size_bytes=fixture.stat().st_size,sha256=sha256(fixture),qualification_source_revision=revision,source_clean=True,
        build_type='Release',compiler=metadata['compiler'])
    write_json(EVIDENCE/'runner-image.json',{'cpu_prefetch_runner':runner_record})
    write_json(EVIDENCE/'software-fixtures.json',{'cpu_prefetch_q15_probe_tests':fixture_record})
    check_clean('after',revision)
    write_json(EVIDENCE/'results.json',dict(status='CLEAN_RELEASE_RUNNER_AND_Q15_BOUNDARY_VERIFIED',source_revision=revision,
        source_clean=True,runner_image=runner_record,q15_fixture=fixture_record,q15_tests=int(q15_tests.attrib['tests']),strict_codegen_reports=reports,
        actual_q15_audit=reports['runner_actual_q15_runtime_codegen_report.json'],
        measurements=0,hardware_qualification=False,operational_window_started=False))
    print(json.dumps(dict(status='CLEAN_RELEASE_RUNNER_AND_Q15_BOUNDARY_VERIFIED',runner=runner_record,fixture=fixture_record)),flush=True)

if __name__=='__main__':main()
