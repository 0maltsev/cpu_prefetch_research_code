"""Read-only verification of the retained native-backend SOFTWARE packet."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as xml

home=Path(__file__).resolve().parent
root=home.parents[3]
verification=json.loads((home/'verification.json').read_bytes())
for row in verification['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
qualification=json.loads((home/'qualification.json').read_bytes())
assert qualification['native_source_clean'] and qualification['scientific_measurements']==0
assert not qualification['hardware_qualification'] and not qualification['production_start_grant']
for name,count in (('reconcile-release.xml',6),('reconcile-asan.xml',5)):
    cases=xml.parse(home/name).getroot().findall('.//testcase')
    assert len(cases)==count and all(case.find('failure') is None and case.find('error') is None for case in cases)
stand=json.loads((home/'stand-results.json').read_bytes())
assert len(stand['records'])==2 and stand['scientific_measurements']==0
for row in stand['records']:
    assert row['returncode']==0 and 'Ran 18 tests' in row['log']['text'] and row['log']['text'].endswith('OK\n')
    raw=row['log']['text'].encode()
    assert len(raw)==row['log']['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['log']['sha256']
for row in stand['source_overlay']['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
initial=json.loads((home/'initial-rejected-stand-results.json').read_bytes())
assert initial['records'][0]['returncode']==1 and 'FAILED (errors=2)' in initial['records'][0]['log']['text']
post=json.loads((home/'post-state.json').read_bytes())
assert post==dict(control='1',lease_bytes=0,fresh_campaign_leaf_absent=True,operator_active='inactive',scientific_measurements=0)
print('D502 native-backend SOFTWARE packet verified; no experiment qualification asserted')
