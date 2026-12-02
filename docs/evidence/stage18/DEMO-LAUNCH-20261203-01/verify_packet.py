"""Verify retained launch receipts without executing research code."""
import hashlib
import json
from pathlib import Path

home = Path(__file__).resolve().parent
manifest = json.loads((home / 'verification.json').read_bytes())
for row in manifest['files']:
    raw = (home / row['path']).read_bytes()
    assert len(raw) == row['size_bytes']
    assert hashlib.sha256(raw).hexdigest() == row['sha256'], row['path']

profile = '6c4f54286fa281dba5c72b7a318e1af53944c7ad890e6ba858c0dc4825856b59'
revision = '425db6fc8c2ab01828b37b652fd42833cf6180d0'
installation = json.loads((home / 'installation.json').read_bytes())
assert installation['operator_revision'] == revision
assert installation['profile_sha256'] == profile
assert installation['profile_file_count'] == 10143
software = json.loads((home / 'stand-operator-tests.json').read_bytes())
assert software['operator_revision'] == revision
assert len(software['records']) == 8
assert all(row['returncode'] == 0 for row in software['records'])
for label, count in (('plan', 13), ('admission', 13), ('service', 14)):
    for mode in ('normal', 'debug'):
        case = next(row for row in software['records'] if row['label'] == label + '-' + mode)
        assert f'Ran {count} tests' in case['stderr'] and case['stderr'].endswith('OK\n')
checked = json.loads((home / 'successful-check.json').read_bytes())['check']
assert checked['status'] == 'CHECKED_NO_WINDOW' and checked['profile_sha256'] == profile
assert checked['operational_window_started'] is checked['execution_authority'] is False
configured = json.loads((home / 'run-unit.json').read_bytes())
assert configured['status'] == 'RUN_UNIT_CONFIGURED_NOT_STARTED'
assert configured['profile_sha256'] == profile and configured['scientific_measurements'] == 0
observation = json.loads((home / 'launch-observation.json').read_bytes())
assert observation['profile_sha256'] == profile and observation['operator_revision'] == revision
fields = dict(line.split('=', 1) for line in observation['unit']['stdout'].splitlines())
assert fields['InvocationID'] == observation['invocation'] == '38f3c8fb04ab4bc2a53d59b28d849748'
assert fields['ActiveState'] == 'active' and fields['SubState'] == 'running'
assert fields['MainPID'] == '559720' and fields['ExecMainStatus'] == '0'
publications = observation['publications']
assert set(publications) == {'source-admission-01.json', 'stage18-demo-01/start.json',
                             'stage18-demo-01/sources/preparation.json',
                             'stage18-demo-01/sources/author-attempt.json'}
permission = publications['source-admission-01.json']['record']
assert permission['profile_sha256'] == profile and permission['source_permission'] == 'DEMO360_ONLY_ONCE'
assert permission['automatic_retry_allowed'] is False
assert len(set(permission['prospective_namespace_ids'])) == 101
start = publications['stage18-demo-01/start.json']['record']
assert start['owner_pid'] == 559720
assert start['budget']['bindings']['profile_sha256'] == profile
assert start['budget']['bindings']['declaration_sha256'] == permission['declaration_sha256']
assert start['budget']['total_ns'] == 321920000000000
assert start['budget']['operational_cap_ns'] == 345600000000000
assert start['end_monotonic_ns'] - start['started_monotonic_ns'] == 345600000000000
assert observation['collection_namespace_exists'] is False
assert observation['bank_file_count'] == 16
assert 'author-attempt.json' in observation['source_entries']
assert 'failure.json' not in observation['source_entries']
assert observation['compaction_control'] == '1' and observation['compaction_lease_bytes'] == 0
cleanup = json.loads((home / 'pc-cleanup.json').read_bytes())
assert cleanup['sha256'] == cleanup['stand_sha256_readback']
assert cleanup['size_bytes'] == cleanup['stand_size_bytes_readback'] == 67127287
assert cleanup['raw_research_deleted'] is False
print('Stage18 source-preparation launch verified at retained observation; no collection/completion claim')
