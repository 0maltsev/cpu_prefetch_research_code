"""Read D532 report metadata on the stand. Outputs a JSON report to stdout."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path('/var/lib/cpu-prefetch-stage18/stage18-demo-14')
DECLARATION = '8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
SETTING = ('requested_hardware_state', 'package', 'placement', 'working_set_class', 'load_level')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads((ROOT / path).read_bytes())


def exit_receipt():
    path = ROOT / 'exit/operational-exit.json'
    if not path.exists():
        return None
    receipt = read(path)
    raw = (ROOT / 'final/reports/terminal.json').read_bytes()
    terminal = json.loads(raw)
    require(sha256(raw).hexdigest() == receipt['final_terminal_sha256']
            and receipt['scope'] == terminal['scope'] == read('controller/terminal.json')['scope']
            and receipt['status'] == 'DEMO_STOPPED_PREFIX_VERIFIED'
            and terminal['status'] == 'STOPPED'
            and terminal['family']['captures_checked'] == 354
            and terminal['all_acknowledged_controls_revalidated'] is True
            and receipt['operational_exit_verified'] is True
            and terminal['final_capture_custody_verified'] is receipt['final_capture_custody_verified'] is True
            and terminal['final_family_complete'] is receipt['final_family_complete'] is False,
            'Final family and exit records do not agree')
    return receipt


def numerical_report(ordinal, binding, counts):
    path = f'final/captures/s18-e{ordinal}-archive-final.json'
    result = read(path)
    require(result['binding'] == binding, f'Final binding mismatch at {ordinal}')
    capture = result['capture_report']
    phase = capture['arena_report']['publication_report']['lifecycle_report']['phase_reports'][1]
    audit = phase['reconciliation']
    tail = phase['numerical_run_report']['tail']
    require(audit['phase'] == 'MEASUREMENT' and audit['run_id'] == binding['run_id']
            and [audit[k] for k in ('offered_count', 'accepted_count', 'full_count')] == counts
            and audit['consumed_count'] == tail['raw_accepted_count'] == counts[1]
            and audit['time_unit'] == 'PICOSECONDS', f'Final measurement mismatch at {ordinal}')
    primary = tail['primary_tail']
    quantiles = tail['exact_quantiles_ticks']
    return dict(p50_ps=quantiles['p50'], p99_ps=quantiles['p99'], p999_ps=quantiles['p999'],
                effective_count=primary['effective_count'], effective_count_status=primary['ips_status'],
                effective_count_reason=primary['ips_reason'], primary_200000_gate=primary['primary_200000_gate'],
                measurement_estimability_gate=capture['measurement_estimability_gate'])


def report():
    raw = (ROOT / 'sources/declaration.json').read_bytes()
    require(sha256(raw).hexdigest() == DECLARATION, 'Declaration differs')
    planned = json.loads(raw)['captures']
    stop = read('controller/terminal.json')
    require(len(planned) == 360 and stop['captures_acknowledged'] == 354
            and stop['status'] == 'STOPPED_MEASUREMENT_FULL' and stop['failure'] is None,
            'Unexpected controller terminal')
    final = exit_receipt()
    settings = Counter()
    planned_settings = Counter()
    rows = []
    actual = {p.name for p in (ROOT / 'controller').glob('capture-*.json')}
    require(actual == {f'capture-{i}.json' for i in range(354)}, 'Unexpected capture inventory')
    for i, item in enumerate(planned):
        require(item['execution_ordinal'] == i, 'Declaration order differs')
        setting = tuple(item[k] for k in SETTING)
        block = item['block_id']
        planned_settings[block, setting] += 1
        row = dict(ordinal=i, block=block, status='UNCOLLECTED')
        if final:
            row.update({k: item[k] for k in ('run_id', *SETTING)})
        if i < 354:
            ack = read(f'controller/capture-{i}.json')['checkpoint']['ack']
            binding = ack['binding']
            require(all(binding[k] == item[k] for k in ('run_id', 'warmup_run_id', 'execution_ordinal'))
                    and binding['declaration_sha256'] == DECLARATION, f'Wrong capture at {i}')
            data = ack['analyzed_capture']
            counts = [data[k] for k in ('measurement_offered', 'measurement_accepted', 'measurement_full')]
            offered, accepted, full = counts
            require(data['native_complete'] is True and all(type(n) is int and n >= 0 for n in counts)
                    and accepted + full == offered and (full > 0) == (i == 353), f'Counts differ at {i}')
            row.update(status='RETAINED_FULL' if full else 'RETAINED_ZERO_LOSS',
                       offered=offered, accepted=accepted, full=full)
            if final:
                row.update(numerical_report(i, binding, counts))
            settings[setting] += 1
        rows.append(row)
    require(len(planned_settings) == 360 and len({setting for block, setting in planned_settings}) == 180
            and len({block for block, setting in planned_settings}) == 2, 'Planned settings differ')
    verified_records = len(list((ROOT / 'final/captures').glob('s18-e*-archive-final.json')))
    return dict(observed_utc=datetime.now(timezone.utc).isoformat(), declaration_sha256=DECLARATION,
                controller_status=stop['status'], archive_final_records_present=verified_records,
                final_failure_record_present=(ROOT / 'final/reports/failure.json').exists(),
                exit_receipt=final, settings_by_retained_block_count=dict(Counter(settings.values())),
                totals={k: sum(row[k] for row in rows if k in row) for k in ('offered', 'accepted', 'full')}, rows=rows)


if __name__ == '__main__':
    print(json.dumps(report(), separators=(',', ':')))
