"""Read-only verification of the preserved-root-capsule SOFTWARE repair."""
import hashlib
import json
from pathlib import Path

home=Path(__file__).resolve().parent
root=home.parents[3]
for row in json.loads((home/'verification.json').read_bytes())['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
failed=json.loads((home/'failed-check.json').read_bytes())
assert failed['source_permission_absent'] and failed['replacement_window_absent']
assert failed['compaction_control']=='1' and failed['lease_bytes']==0 and failed['scientific_measurements']==0
assert 'unprotected file owner/mode' in failed['journal']
for mode in ('normal','debug'):
    log=(home/('admission-'+mode+'.log')).read_text()
    assert 'Ran 18 tests' in log and log.endswith('OK\n')
baseline=json.loads((home/'stand-baseline-4a410a49.json').read_bytes())
assert baseline['operator_revision']=='4a410a497a78b2a1ad6cb49a9adc4228174f5395'
assert len(baseline['records'])==18 and all(row['returncode']==0 for row in baseline['records'])
print('D510 root-published authority repair verified; unchanged component/root receipts retained; fresh admission still required')
