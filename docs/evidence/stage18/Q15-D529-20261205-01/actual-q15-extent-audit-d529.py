#!/usr/bin/env python3
"""D529 adaptation of the D527 exact-ELF-symbol Q15 SOFTWARE audit.

Run only from the qualified builder environment after all existing strict gates.
The sealed checkout supplies the unchanged positive/mutant inspection functions.
No native image is executed: nm and both objdump tools read its symbol extents.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import time


ROOT = Path('/home/omaltsev/research/cpu_prefetch_research_code')
SOURCE = ROOT / 'build/stage18-native-release-d529'
BUILD = ROOT / 'build/stage18-native-release-build-d529'
EVIDENCE = ROOT / 'build/stage18-q15-d529/release'
PREFIX = ROOT / 'build/ext007-toolchain-20261101/root/usr'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def extent(image, symbol):
    argv = ['/usr/bin/nm', '-S', '--defined-only', '--format=posix', str(image)]
    result = subprocess.run(argv, capture_output=True, text=True, check=True,
                            timeout=20)
    rows = [line.split() for line in result.stdout.splitlines()
            if line.split() and line.split()[0] == symbol]
    if len(rows) != 1 or len(rows[0]) != 4 or rows[0][1] not in ('T', 't'):
        raise RuntimeError(f'one defined text symbol with size required: {symbol}')
    address, size = int(rows[0][2], 16), int(rows[0][3], 16)
    if size <= 0:
        raise RuntimeError(f'nonempty exact symbol extent required: {symbol}')
    return address, size, argv


def main():
    output = BUILD / 'runner_actual_q15_runtime_codegen_report.json'
    initial_rejection = EVIDENCE / 'initial-actual-runner-q15-runtime-rejection.json'
    # Preserve a separately requested whole-ELF rejection, if one was recorded.
    # The integrated path needs no broad disassembly or tolerated failed gate.
    if output.exists():
        if json.loads(output.read_bytes())['status'] != 'FAIL' or initial_rejection.exists():
            raise RuntimeError('existing Q15 result cannot be adopted or overwritten')
        shutil.move(str(output), initial_rejection)
    binary = BUILD / 'cpu_prefetch_runner'
    mutant = BUILD / 'cpu_prefetch_q15_runtime_codegen_mutant'
    checker = SOURCE / 'tools/check_q15_runtime_codegen.py'
    report = dict(
        status='RUNNING', scope='SAME_Q15_RULES_EXACT_ELF_SYMBOL_EXTENTS',
        binary_sha256=sha(binary), mutant_sha256=sha(mutant),
        original_checker_sha256=sha(checker), extent_reader_sha256=sha(Path(__file__)),
        started_realtime_ns=time.time_ns(), tools={},
        initial_rejection_sha256=sha(initial_rejection) if initial_rejection.exists() else None)
    try:
        spec = importlib.util.spec_from_file_location('q15_audit', checker)
        audit = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(audit)
        symbols = (
            (audit.REGULAR, audit.REGULAR_TRAVERSAL, binary, False),
            (audit.POINTER, audit.POINTER_TRAVERSAL, binary, False),
            (audit.REGULAR_MUTANT, audit.REGULAR_TRAVERSAL, mutant, True),
            (audit.POINTER_MUTANT, audit.POINTER_TRAVERSAL, mutant, True))
        for kind, tool in (
                ('GNU_OBJDUMP', '/usr/bin/objdump'),
                ('LLVM_OBJDUMP', str(PREFIX / 'bin/llvm-objdump'))):
            rows = {}
            report['tools'][kind] = dict(version=audit.tool_version(tool), symbols=rows)
            for symbol, traversal, image, negative in symbols:
                address, size, nm_argv = extent(image, symbol)
                argv = [tool, '--disassemble', '--demangle', '--no-show-raw-insn',
                        '--start-address=' + hex(address),
                        '--stop-address=' + hex(address + size), str(image)]
                result = subprocess.run(argv, capture_output=True, text=True,
                                        check=True, timeout=20)
                body = audit.symbol_body(result.stdout, symbol)
                verdict = (audit.inspect_expected_rejection if negative
                           else audit.inspect_region)(body, symbol, traversal)
                rows[symbol] = dict(address=address, size_bytes=size, nm_argv=nm_argv,
                                    argv=argv, body=body, **verdict)
        if (report['binary_sha256'] != sha(binary)
                or report['mutant_sha256'] != sha(mutant)
                or report['original_checker_sha256'] != sha(checker)):
            raise RuntimeError('audited binary, mutant or checker changed')
        report['status'] = 'PASS'
    except Exception as error:
        report['status'] = 'FAIL'
        report['error'] = str(error)
        raise
    finally:
        report['finished_realtime_ns'] = time.time_ns()
        output.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status='PASS', scope=report['scope'],
                          tools=list(report['tools']), positive_symbols=2,
                          negative_symbols=2, binary_sha256=report['binary_sha256'])))


if __name__ == '__main__':
    main()
