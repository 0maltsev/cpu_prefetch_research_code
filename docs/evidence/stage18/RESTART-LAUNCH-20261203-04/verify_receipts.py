"""Verify saved runtime04 launch receipts, without contacting or admitting work."""

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


installation = read('installation.json')
qualified = read('results-qualified.json')
check = read('successful-check.json')
armed = read('run-unit.json')
started = read('run-started.json')
launch = read('launch-observation.json')
cleanup = read('pc-cleanup.json')
profile = installation['profile_sha256']
assert sha(ROOT / 'installation.json') == '72a26b10d462dd3dc2b259e8d1cdc32185006bc25787c9f1486722a92435b979'
assert sha(ROOT / 'results-qualified.json') == installation['qualification_sha256']
assert installation['operator_revision'] == 'c1ac63c2ddfddd801d497cdf19586ff0e72f3edd'
assert installation['clock_revision'] == '33912bd856352dab6b0a9588e35cbd48ddeeba12'
assert installation['clock_image']['sha256'] == '1aec48df2cbfabfb1367a0b2c960a800203b4a6ffdb46cd30d6eadce6c9858ef'
assert installation['clock_image']['size_bytes'] == 495000
assert installation['profile_file_count'] == 10416
assert installation['private_runtime_verified'] is True
assert read('private-runtime-loader.json') == installation['private_runtime_loaders']
assert len(qualified['records']) == 25
assert all(row['returncode'] == 0 for row in qualified['records'])
cases = sum(int(n) for row in qualified['records'] for n in re.findall(
    r'Ran (\d+) tests?', row['stderr'] + row['stdout']))
skips = sum(int(n) for row in qualified['records'] for n in re.findall(
    r'skipped=(\d+)', row['stderr'] + row['stdout']))
assert (cases, skips) == (470, 2)
assert check['check']['status'] == 'CHECKED_NO_WINDOW'
assert check['check']['execution_authority'] is False
assert check['check']['operational_window_started'] is False
assert check['check_invocation'] == '7d48d92b17c24a4c9de0015b42d5ffb8'
assert armed['status'] == 'RUN_UNIT_CONFIGURED_NOT_STARTED'
assert armed['check_invocation'] == check['check_invocation']
assert launch['invocation'] == started['unit']['InvocationID'] == '24e8c0dc63a14b4695ddfef4d9edf325'
assert started['unit']['MainPID'] == '583653'
assert all(row['profile_sha256'] == profile for row in (
    check['check'], armed, started, launch))
unit = dict(line.split('=', 1) for line in launch['unit']['stdout'].splitlines())
assert unit['ActiveState'] == 'active' and unit['SubState'] == 'running'
assert unit['InvocationID'] == launch['invocation']
assert unit['OnSuccess'] == 'cpu-prefetch-stage18-demo-exit-04.service'
assert unit['OnFailure'] == '' and unit['RuntimeMaxUSec'] == '3d 23h 45min'
publications = launch['publications']
window = publications['stage18-demo-04/start.json']['record']
preparation = publications['stage18-demo-04/sources/preparation.json']['record']
author = publications['stage18-demo-04/sources/author-complete.json']['record']
assert preparation['window_start_record_sha256'] == publications['stage18-demo-04/start.json']['sha256']
assert window['budget']['bindings']['profile_sha256'] == profile
assert window['budget']['total_ns'] == 321920000000000
assert window['budget']['operational_cap_ns'] == 345600000000000
assert window['budget']['named_target_utc'] == '2026-12-09T21:00:00Z'
assert window['permissions']['automatic_retry_allowed'] is False
assert author['source_generation_performed_here'] is False
assert launch['bank_file_count'] == 216 and len(author['authored']) == 72
assert launch['collection_namespace_exists'] is False
assert 'stage18-demo-04/sources/verified-bank.json' not in publications
assert not any(name.endswith('/failure.json') for name in publications)
prior = json.loads((ROOT.parent / 'RESTART-LAUNCH-20261203-03' / 'launch-observation.json').read_bytes())
previous = prior['publications']['stage18-demo-03/sources/author-complete.json']['record']


def payloads(record):
    return {(row['source_ordinal'], kind): (row[kind]['sha256'], row[kind]['size_bytes'])
            for row in record['authored'] for kind in ('binary', 'envelope', 'derivation')}


assert payloads(author) == payloads(previous)
assert cleanup['sha256'] == installation['source_archive_sha256']
assert cleanup['verified_installation_sha256'] == sha(ROOT / 'installation.json')
assert cleanup['size_bytes'] == 67477049
assert cleanup['scientific_raw_deleted'] is cleanup['failed_evidence_deleted'] is False
result = dict(status='SAVED_LAUNCH_BINDINGS_VERIFIED', invocation=launch['invocation'],
              profile_sha256=profile, software_commands=25, cases=cases, skips=skips,
              unchanged_source_artifact_count=len(payloads(author)),
              observed_phase='INDEPENDENT_REPLAY_PENDING_CLOCK_Q15_COLLECTION',
              observed_measurements=0, live_authority=False,
              artifacts={p.name: sha(p) for p in sorted(ROOT.iterdir())
                         if p.is_file() and p.name != 'verification.json'})
print(json.dumps(result, sort_keys=True, indent=2))
