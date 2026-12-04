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



stat_fields = {'delta_count','regression_count','equal_count','p999_delta_picoseconds',
               'p99999_delta_picoseconds','maximum_delta_picoseconds','accepted_policy_sample_count',
               'prime_count_passes','read_status_passes','affinity_passes','strict_passed','selected_passed'}
rows = []
with tempfile.TemporaryDirectory(prefix='d522-native-fixture-') as name:
    root = Path(name)
    (root/'compaction').mkdir()
    for pair in ('near','far'):
        directory = root/'clock-qualification'/pair
        directory.mkdir(parents=True)
        (root/'compaction'/('worker-'+pair+'.json')).write_text('{}')
        for version in (1,2,3):
            modes = ('','strict-fail-demo-pass','fail-'+pair)
            if version == 3:
                modes += ('strict-tail-fail-demo-pass','tail-over-limit')
            for mode in modes:
                (root/'test-mode').write_text(mode)
                output = directory/'clock-raw.json'
                arguments = ['--qualify-pair',pair,'--output',str(output)]
                if version > 1:
                    arguments += ['--clock-policy',f'CLOCK-QUAL-LMRV{version}-DEMO-ONLY']
                completed = subprocess.run([str(endpoint),*arguments],env=environment,capture_output=True,timeout=10)
                rejected = mode == 'fail-'+pair or (version == 1 and mode == 'strict-fail-demo-pass') or mode == 'tail-over-limit'
                assert completed.returncode == (7 if rejected else 0), (version,mode,completed.returncode,completed.stderr)
                raw = output.read_bytes()
                value = json.loads(raw)
                assert json.dumps(value,sort_keys=True,separators=(',',':')).encode() == raw
                assert len(raw) < 8192
                assert len(value) == {1:16,2:21,3:24}[version]
                if version < 3:
                    old = subprocess.run(['/tmp/d522-native-old-fixture',*arguments],env=environment,capture_output=True,timeout=10)
                    assert old.returncode == completed.returncode
                    assert output.read_bytes() == raw, (version,mode,'old bytes changed')
                else:
                    assert value['schema_version'] == 'cpu-prefetch-stage18-demo-clock-pair-raw/3'
                    assert value['policy_id'] == 'CLOCK-QUAL-LMRV3-DEMO-ONLY'
                    assert value['per_core_policy_limits'] == dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=20000000)
                    assert value['strict_per_core_policy_limits'] == dict(p999_delta_picoseconds=1000000,p99999_delta_picoseconds=10000000)
                    assert set(value['per_core_observations']) == {'producer','consumer'}
                    for role,stat in value['per_core_observations'].items():
                        assert set(stat) == stat_fields
                        gates = (stat['delta_count'] == 10000000 and stat['accepted_policy_sample_count']
                                 and stat['prime_count_passes'] and stat['read_status_passes'] and stat['affinity_passes']
                                 and stat['regression_count'] == 0 and stat['equal_count'] <= 10
                                 and stat['p999_delta_picoseconds'] <= 1000000)
                        assert stat['strict_passed'] == (gates and stat['p99999_delta_picoseconds'] <= 10000000)
                        assert stat['selected_passed'] == (gates and stat['p99999_delta_picoseconds'] <= 20000000)
                        assert value[role+'_per_core_passed'] == stat['selected_passed']
                if version > 1:
                    assert value['policy_limits'] == demo_limits
                    observations = value['cross_core_observations']
                    selected = all(accepts(direction,demo_limits) for direction in observations.values())
                    strict = all(accepts(direction,strict_limits) for direction in observations.values())
                    assert value['cross_core_passed'] == selected
                    assert value['strict_cross_core_passed'] == strict
                    per_core_strict = all(stat['strict_passed'] for stat in value['per_core_observations'].values()) if version == 3 else True
                    assert value['strict_pair_passed'] == (strict and per_core_strict)
                rows.append(dict(pair=pair,version=version,mode=mode,bytes=len(raw),returncode=completed.returncode))
print(json.dumps(dict(status='PASS',endpoint=str(endpoint),canonical_cases=len(rows),old_byte_cases=12,cases=rows),indent=2))
