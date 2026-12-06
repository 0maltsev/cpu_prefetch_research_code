"""Read-only verification of the D506 SOFTWARE repair evidence."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as xml

home = Path(__file__).resolve().parent
root = home.parents[3]
for row in json.loads((home / 'verification.json').read_bytes())['files']:
    raw = (root / row['path']).read_bytes()
    assert len(raw) == row['size_bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256'], row['path']
before = (home / 'regression-before.log').read_text()
assert 'Ran 15 tests' in before and 'FAILED (failures=6)' in before
assert 'assert q15 is fixture.q15_completion' in before
for mode in ('normal', 'debug'):
    log = (home / ('service-' + mode + '.log')).read_text()
    assert 'Ran 16 tests' in log and log.endswith('OK\n')
cases = xml.parse(home / 'registered-tests.xml').getroot().findall('.//testcase')
assert len(cases) == 5
assert all(case.find('failure') is None and case.find('error') is None for case in cases)
assert 'LeakSanitizer does not work under ptrace' in (home / 'asan-helper-probe.log').read_text()
assert 'FAILED (errors=38)' in (home / 'asan-q15-direct.log').read_text()
print('D506:16 normal/debug cases and five integrations pass; ASan peer limitation retained; no restart authority')
