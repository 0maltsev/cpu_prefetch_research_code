import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

repository = Path('/home/omaltsev/research/cpu_prefetch_research_code')
endpoint = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else repository / 'build/dev-gcc/cpu_prefetch_s180_clock_fixture'
environment = dict(os.environ, LD_LIBRARY_PATH=str(repository / 'build/ext007-toolchain-20261101/root/usr/lib'), ASAN_OPTIONS='detect_leaks=0', UBSAN_OPTIONS='halt_on_error=1')
demo_limits = dict(interval_width_picoseconds=500000, offset_lower_picoseconds=-250000,
                   offset_upper_picoseconds=250000, midpoint_range_twice_picoseconds=200000)
strict_limits = dict(interval_width_picoseconds=200000, offset_lower_picoseconds=-100000,
                     offset_upper_picoseconds=100000, midpoint_range_twice_picoseconds=100000)


def accepts(direction, limits):
    windows = direction['windows']
    assert len(windows) == 3
    midpoint_values = []
    passed = True
    for window in windows:
        lower = window['lower_picoseconds']
        upper = window['upper_picoseconds']
        assert window['interval_nonempty'] == (lower <= upper)
        assert window['width_picoseconds'] == upper - lower
        assert window['midpoint_twice_picoseconds'] == lower + upper
        midpoint_values.append(lower + upper)
        passed = passed and lower <= upper and upper - lower <= limits['interval_width_picoseconds']
        passed = passed and lower >= limits['offset_lower_picoseconds'] and upper <= limits['offset_upper_picoseconds']
    midpoint_range = max(midpoint_values) - min(midpoint_values)
    assert direction['midpoint_range_twice_picoseconds'] == midpoint_range
    return (passed and midpoint_range <= limits['midpoint_range_twice_picoseconds']
            and direction['exchange_count_per_window'] == 100000
            and direction['causal_regressions'] == 0
            and direction['window_start_span_nanoseconds'] >= 60000000000)


rows = []
with tempfile.TemporaryDirectory(prefix='clock-policy-fixture-') as name:
    root = Path(name)
    (root / 'compaction').mkdir()
    for pair in ('near', 'far'):
        directory = root / 'clock-qualification' / pair
        directory.mkdir(parents=True)
        (root / 'compaction' / ('worker-' + pair + '.json')).write_text('{}')
        for demo in (False, True):
            for mode in ('', 'strict-fail-demo-pass', 'fail-' + pair):
                (root / 'test-mode').write_text(mode)
                output = directory / 'clock-raw.json'
                command = [str(endpoint), '--qualify-pair', pair, '--output', str(output)]
                if demo:
                    command.extend(('--clock-policy', 'CLOCK-QUAL-LMRV2-DEMO-ONLY'))
                completed = subprocess.run(command, env=environment, capture_output=True, timeout=10)
                rejected = mode == 'fail-' + pair or (not demo and mode == 'strict-fail-demo-pass')
                assert completed.returncode == (7 if rejected else 0), (command, completed.returncode, completed.stderr)
                raw = output.read_bytes()
                value = json.loads(raw)
                assert json.dumps(value, sort_keys=True, separators=(',', ':')).encode() == raw
                assert len(raw) < 8192
                assert len(value) == (21 if demo else 16)
                assert value['cross_core_passed'] == (not rejected)
                if demo:
                    assert value['schema_version'] == 'cpu-prefetch-stage18-demo-clock-pair-raw/2'
                    assert value['policy_id'] == 'CLOCK-QUAL-LMRV2-DEMO-ONLY'
                    assert value['policy_limits'] == demo_limits
                    observations = value['cross_core_observations']
                    assert set(observations) == {'producer_to_consumer', 'consumer_to_producer'}
                    selected = all(accepts(direction, demo_limits) for direction in observations.values())
                    strict = all(accepts(direction, strict_limits) for direction in observations.values())
                    assert value['cross_core_passed'] == selected
                    assert value['strict_cross_core_passed'] == strict
                    assert value['strict_pair_passed'] == strict
                else:
                    assert value['schema_version'] == 'cpu-prefetch-stage17-q15-clock-pair-raw/1'
                rows.append(dict(pair=pair, demo=demo, mode=mode, returncode=completed.returncode, bytes=len(raw)))
print(json.dumps(dict(status='PASS', endpoint=str(endpoint), canonical_cases=len(rows), cases=rows), indent=2))
