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
SOURCE = REPOSITORY / 'build/stage18-native-release-d522'
BUILD = REPOSITORY / 'build/stage18-native-release-build-d522'
EVIDENCE = REPOSITORY / 'build/stage18-clock-d522/release'
PREFIX = REPOSITORY / 'build/ext007-toolchain-20261101/root/usr'
RUNTIME = REPOSITORY / 'build/ext007-runtime-20261101/root/usr'
CANDIDATE = Path('/tmp/clock-image-d522.json')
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
    if len(sys.argv) != 4 or not re.fullmatch(r'[0-9a-f]{40}', sys.argv[1]):
        raise RuntimeError('usage: python3 /tmp/build-stage18-clock-d522.py SEALED_COMMIT PAIR_TESTS TIMING_TESTS')
    revision = sys.argv[1]
    expected_pair_tests, expected_timing_tests = map(int, sys.argv[2:])
    assert expected_pair_tests > 21 and expected_timing_tests > 13
    if not SOURCE.is_dir():
        raise RuntimeError('main must create the detached source worktree first')
    if BUILD.exists() or EVIDENCE.exists():
        raise RuntimeError('refusing to reuse an existing build or evidence directory')
    if CANDIDATE.exists():
        raise RuntimeError('refusing to overwrite existing /tmp/clock-image-d522.json')
    EVIDENCE.mkdir(parents=True)
    shutil.copy2(__file__, EVIDENCE / 'build-stage18-clock-d522.py')
    check_clean('before', revision)
    run('sealed-commit', [PREFIX / 'bin/git', 'show', '--no-patch', '--format=fuller',
                          revision])
    versions = {}
    for name, tool in (
        ('cmake', PREFIX / 'bin/cmake'), ('gcc', PREFIX / 'bin/gcc'),
        ('gxx', PREFIX / 'bin/g++'), ('git', PREFIX / 'bin/git'),
        ('llvm-objdump', PREFIX / 'bin/llvm-objdump'),
        ('gnu-objdump', Path('/usr/bin/objdump')),
        ('clang-format', PREFIX / 'bin/clang-format'),
        ('clang-tidy', PREFIX / 'bin/clang-tidy'),
        ('ninja', Path('/usr/bin/ninja')), ('python', Path('/usr/bin/python3.14'))):
        versions[name] = {'path': str(tool), 'sha256': sha256(tool),
                          'version_output': run(f'version-{name}', [tool, '--version'])}
    if not re.search(r'LLVM version 22\.1\.\d+', versions['llvm-objdump']['version_output']):
        raise RuntimeError('accepted LLVM 22.1.x disassembler is required')
    write_json(EVIDENCE / 'tool-versions.json', versions)
    cmake = PREFIX / 'bin/cmake'
    configure = [cmake, '-S', SOURCE, '-B', BUILD, '-G', 'Ninja',
        '-DCMAKE_BUILD_TYPE=Release', '-DBUILD_TESTING=ON',
        f'-DCMAKE_C_COMPILER={PREFIX}/bin/gcc',
        f'-DCMAKE_CXX_COMPILER={PREFIX}/bin/g++',
        f'-DCMAKE_PREFIX_PATH={PREFIX}', '-DCMAKE_MAKE_PROGRAM=/usr/bin/ninja',
        f'-DGIT_EXECUTABLE={PREFIX}/bin/git', '-DPython3_EXECUTABLE=/usr/bin/python3.14',
        f'-DGTest_DIR={PREFIX}/lib/cmake/GTest', '-Dzstd_DIR=/usr/lib/cmake/zstd',
        '-DOPENSSL_CRYPTO_LIBRARY=/usr/lib/libcrypto.so', '-DOPENSSL_INCLUDE_DIR=/usr/include',
        '-DCPU_PREFETCH_ENABLE_PROPERTY_TESTS=ON',
        '-DCPU_PREFETCH_RAPIDCHECK_REVISION=ff6af6f', '-DCPU_PREFETCH_WARNINGS_AS_ERRORS=ON',
        '-DCPU_PREFETCH_SANITIZER=NONE', '-DCPU_PREFETCH_USE_LIBCXX=OFF',
        f'-DCPU_PREFETCH_CLANG_FORMAT={PREFIX}/bin/clang-format',
        f'-DCPU_PREFETCH_CLANG_TIDY={PREFIX}/bin/clang-tidy',
        '-DCMAKE_EXPORT_COMPILE_COMMANDS=ON', '-DCPU_PREFETCH_GNU_OBJDUMP=/usr/bin/objdump',
        '-DFETCHCONTENT_FULLY_DISCONNECTED=ON', '-DFETCHCONTENT_UPDATES_DISCONNECTED=ON']
    run('configure', configure)
    run('build-clock-tests-strict-timing', [cmake, '--build', BUILD, '--parallel', '2',
        '--target', 'cpu_prefetch_q15_clock_qualification_tool',
        'cpu_prefetch_s180_clock_fixture',
        'cpu_prefetch_q15_clock_pair_qualification_tests', 'cpu_prefetch_timing_tests',
        'timing-codegen-check'],
        timeout_seconds=1200)
    image = BUILD / 'cpu_prefetch_q15_clock_qualification_tool'
    self_test = run('clock-self-test', [image, '--self-test'], timeout_seconds=30)
    if 'PASS' not in self_test or 'clock=NOT_READ' not in self_test:
        raise RuntimeError('self-test did not retain the expected non-clock software evidence')
    run('clock-native-tests', [BUILD / 'cpu_prefetch_q15_clock_pair_qualification_tests',
        f'--gtest_output=xml:{EVIDENCE}/clock-native-tests.xml'], timeout_seconds=45)
    tests = ElementTree.parse(EVIDENCE / 'clock-native-tests.xml').getroot()
    if int(tests.attrib['tests']) != expected_pair_tests or any(int(tests.attrib.get(field, '0'))
                                              for field in ('failures', 'errors', 'disabled')):
        raise RuntimeError('expected passing native pair software test count differs')
    run('cross-core-native-tests', [BUILD / 'cpu_prefetch_timing_tests',
        '--gtest_filter=TimingQualification.*:TimingCrossCoreExchange.*',
        f'--gtest_output=xml:{EVIDENCE}/cross-core-native-tests.xml'], timeout_seconds=45)
    cross_tests = ElementTree.parse(EVIDENCE / 'cross-core-native-tests.xml').getroot()
    if int(cross_tests.attrib['tests']) != expected_timing_tests or any(int(cross_tests.attrib.get(field, '0'))
                                                   for field in ('failures', 'errors', 'disabled')):
        raise RuntimeError('expected passing timing software test count differs')
    report = json.loads((BUILD / 'timing_codegen_report.json').read_text())
    if report['status'] != 'PASS' or report.get('missing_tools'):
        raise RuntimeError('strict timing codegen report did not pass')
    for name in ('GNU_OBJDUMP', 'LLVM_OBJDUMP'):
        if report['tools'][name]['status'] != 'PASS':
            raise RuntimeError(f'{name} did not pass')
    if not report['tools']['LLVM_OBJDUMP']['version'].startswith('LLVM 22.1.'):
        raise RuntimeError('timing report did not use accepted LLVM 22.1.x')
    metadata = json.loads((BUILD / 'generated/version_metadata.json').read_text())
    if metadata['source_revision'] != revision or metadata['source_dirty']:
        raise RuntimeError('generated source metadata is not the sealed clean revision')
    if metadata['compiler'] != {'id': 'GNU', 'version': '16.1.1'}:
        raise RuntimeError('generated compiler metadata differs from GCC 16.1.1')
    if metadata['build_type'] != 'Release':
        raise RuntimeError('generated build is not Release')
    for relative in ('CMakeCache.txt', 'compile_commands.json', 'timing_codegen_report.json',
                     'generated/version_metadata.json'):
        shutil.copy2(BUILD / relative, EVIDENCE / Path(relative).name)
    check_clean('after', revision)
    source_files = ('src/qualification/q15_clock_pair_qualification.cpp',
                    'include/cpu_prefetch/qualification/q15_clock_pair_qualification.hpp',
                    'tests/q15_clock_pair_qualification_test.cpp',
                    'include/cpu_prefetch/timing/cross_core_exchange.hpp',
                    'include/cpu_prefetch/timing/qualification.hpp',
                    'src/timing/qualification.cpp',
                    'tests/stage17_s180_clock_fixture.cpp',
                    'tests/timing_model_test.cpp',
                    'tools/q15_clock_qualification_tool_main.cpp',
                    'docs/decisions/0512-stage18-clock-unit-completeness-and-phase-repair.md',
                    'docs/decisions/0514-clock-active-pacing-and-actual-window-anchor.md',
                    'docs/decisions/0515-qualification-private-loader-provenance.md',
                    'docs/decisions/0518-exploratory-clock-uncertainty-proposal.md',
                    'docs/decisions/0519-stage18-demo-clock-v2-acceptance-and-fifth-attempt.md',
                    'docs/decisions/0522-exploratory-per-core-clock-tail-proposal.md',
                    'docs/decisions/0523-stage18-demo-v3-acceptance-and-seventh-attempt.md')
    write_json(EVIDENCE / 'source-files.json', {
        relative: {'sha256': sha256(SOURCE / relative),
                   'size_bytes': (SOURCE / relative).stat().st_size}
        for relative in source_files})
    candidate = {
        'path': str(image), 'sha256': sha256(image), 'size_bytes': image.stat().st_size,
        'qualification_source_revision': revision, 'source_clean': True,
        'compiler': metadata['compiler'], 'build_type': 'Release',
        'revision_evidence': 'fresh clean detached Release build and generated metadata; no embedded revision claim',
        'timing_codegen_status': 'PASS', 'timing_codegen_report': str(EVIDENCE / 'timing_codegen_report.json'),
        'native_software_tests': {'passed': expected_pair_tests + expected_timing_tests,
                                  'pair_passed': expected_pair_tests, 'timing_passed': expected_timing_tests,
                                  'failed': 0, 'timeout_seconds': 45},
        'self_test': 'PASS', 'full_clock_qualification_performed': False,
        'evidence_directory': str(EVIDENCE),
        'supported_clock_policy_ids': ['CLOCK-QUAL-LMRV1', 'CLOCK-QUAL-LMRV2-DEMO-ONLY',
                                       'CLOCK-QUAL-LMRV3-DEMO-ONLY'],
    }
    write_json(EVIDENCE / 'clock-image.json', candidate)
    fixture = BUILD / 'cpu_prefetch_s180_clock_fixture'
    fixture_row = dict(path=str(fixture), sha256=sha256(fixture), size_bytes=fixture.stat().st_size,
                       qualification_source_revision=revision, source_clean=True, software_fixture_only=True,
                       scientific_execution_authority=False, qualification_authority=False,
                       compiler=metadata['compiler'], build_type='Release')
    write_json(EVIDENCE / 'software-fixtures.json', {'cpu_prefetch_s180_clock_fixture': fixture_row})
    write_json(EVIDENCE / 'results.json', {'status': 'PASS', 'software_only': True,
        'source_revision': revision, 'source_clean_before_and_after': True,
        'image': candidate, 'commands': len(COMMANDS)})
    hashes = {path.name: sha256(path) for path in sorted(EVIDENCE.iterdir()) if path.is_file()}
    write_json(EVIDENCE / 'artifact-sha256.json', hashes)
    write_json(CANDIDATE, candidate)
    print(json.dumps({'status': 'READY', 'candidate': candidate}), flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        if EVIDENCE.is_dir() and COMMANDS:
            write_json(EVIDENCE / 'failure.json', {'status': 'FAIL', 'error': str(error),
                                                   'commands': len(COMMANDS)})
        print(str(error), file=sys.stderr, flush=True)
        sys.exit(1)
