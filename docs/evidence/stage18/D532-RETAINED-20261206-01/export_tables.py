"""Write D532 report tables locally from the read-only stand summary."""
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
COVERAGE = ('ordinal', 'block', 'status', 'offered', 'accepted', 'full')
FACTORS = ('requested_hardware_state', 'package', 'placement', 'working_set_class', 'load_level')
QUANTILES = ('p50_ps', 'p99_ps', 'p999_ps')


def csv_file(path, rows, fields):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def ratios(rows):
    by_key = {(r['block'], *(r[k] for k in FACTORS)): r for r in rows}
    for key, row in by_key.items():
        block, hardware, package, *context = key
        baselines = []
        if hardware == 'H1':
            baselines.append(('hardware', 'H0', package))
        if package in ('R1', 'R2', 'L1'):
            baselines.append(('software', hardware, package[0] + '0'))
        for contrast, base_hw, base_pkg in baselines:
            base = by_key[(block, base_hw, base_pkg, *context)]
            result = dict(contrast=contrast, ordinal=row['ordinal'], baseline_ordinal=base['ordinal'],
                          status=row['status'], baseline_status=base['status'])
            for q in QUANTILES:
                a, b = row.get(q), base.get(q)
                result[q + '_ratio'] = str(Fraction(a, b)) if a is not None and b else None
            yield result


def publish(d, directory):
    if d['exit_receipt'] is None or d['final_failure_record_present']:
        raise ValueError('Verified exit receipt required')
    rows = d['rows']
    for row in rows:
        eff = row.get('effective_count')
        if eff:
            row['effective_count'] = eff['numerator_decimal'] + '/' + eff['denominator_decimal']
    with tempfile.TemporaryDirectory(dir=directory) as temporary:
        stage = Path(temporary) / 'article'
        stage.mkdir()
        csv_file(stage / 'observations.csv', rows, (*COVERAGE, 'run_id', *FACTORS, *QUANTILES,
                 'effective_count', 'effective_count_status', 'effective_count_reason',
                 'primary_200000_gate', 'measurement_estimability_gate'))
        csv_file(stage / 'within-block-ratios.csv', ratios(rows),
                 ('contrast', 'ordinal', 'baseline_ordinal', 'status', 'baseline_status',
                  *(q + '_ratio' for q in QUANTILES)))
        (stage / 'receipt.json').write_text(json.dumps(d['exit_receipt'], indent=2) + '\n')
        stage.rename(directory / 'article')


def monitor():
    ssh = ['ssh', '-F', '/dev/null', '-o', 'ProxyCommand=none', '-o', 'BatchMode=yes',
           '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=12', 'root@94.126.205.83',
           '/usr/bin/python3.14', '-I', '-B', '-']
    deadline = time.monotonic() + 24 * 3600
    while time.monotonic() < deadline:
        with (HERE / 'retained_report.py').open('rb') as script:
            try:
                check = subprocess.run(ssh, stdin=script, stdout=subprocess.PIPE, timeout=120)
            except subprocess.TimeoutExpired:
                check = None
        if check is not None and check.returncode != 255:
            check.check_returncode()
            report = json.loads(check.stdout)
            print(report['observed_utc'], report['archive_final_records_present'], flush=True)
            if report['final_failure_record_present']:
                raise RuntimeError('Stand recorded final custody failure')
            if report['exit_receipt']:
                publish(report, HERE)
                return
        time.sleep(1800)
    raise RuntimeError('Verification receipt still pending at monitoring deadline')


if __name__ == '__main__':
    monitor()
