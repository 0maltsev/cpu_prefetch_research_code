"""Read-only D509 metadata-custody SOFTWARE repair verification."""
import hashlib
import json
from pathlib import Path

home=Path(__file__).resolve().parent
root=home.parents[3]
for row in json.loads((home/'verification.json').read_bytes())['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
failed=json.loads((home/'stand-results-failed.json').read_bytes())
assert failed['operator_revision']=='c467e1aea2278700add7af6759b337ca574fefe2'
assert failed['records'][-1]['label']=='operator-normal' and failed['records'][-1]['returncode']==1
assert 'JSON is not exact JCS-I64-v1 object bytes' in failed['records'][-1]['stderr']
assert not failed['operational_window_started'] and failed['scientific_measurements']==0
assert 'JSON is not exact JCS-I64-v1 object bytes' in (home/'regression-before.log').read_text()
for mode in ('normal','debug'):
    log=(home/('retained-'+mode+'.log')).read_text()
    assert 'Ran 21 tests' in log and log.endswith('OK\n')
print('D509:21 normal/debug cases pass; original hashes/bytes and independent semantic replay retained')
