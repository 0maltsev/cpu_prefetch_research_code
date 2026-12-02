"""Verify point-in-time signer SOFTWARE repair evidence, not research readiness."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as xml

home=Path(__file__).resolve().parent
root=home.parents[3]
manifest=json.loads((home/'verification.json').read_bytes())
for row in manifest['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for mode in ('normal','debug'):
    for part,count in (('plan',13),('admission',13),('service',14)):
        text=(home/f'{part}-{mode}.log').read_text()
        assert f'Ran {count} tests' in text and text.endswith('OK\n')
cases=xml.parse(home/'registered-tests.xml').getroot().findall('.//testcase')
assert len(cases)==3 and all(case.find('failure') is None and case.find('error') is None for case in cases)
failed=json.loads((home/'failed-check-01.json').read_bytes())
assert failed['data_entries']==['admission.lock'] and failed['control']=='1' and failed['lease_bytes']==0
assert failed['source_permission_absent'] and failed['fresh_campaign_leaf_absent'] and failed['scientific_measurements']==0
assert 'authorization signature is not rooted in admitted' in failed['journal']
old=json.loads((home/'stand-operator-tests.json').read_bytes())
assert old['operator_revision']=='eca6985ca72e5f4d17262011f3c46290fc72cfc7'
assert len(old['records'])==8 and all(row['returncode']==0 for row in old['records'])
print('D504 signer SOFTWARE repair evidence verified; actual repaired admission remains separate')
