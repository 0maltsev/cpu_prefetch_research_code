"""Read-only validation of the artifact API SOFTWARE repair packet."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as xml

home=Path(__file__).resolve().parent
root=home.parents[3]
for row in json.loads((home/'verification.json').read_bytes())['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for mode in ('normal','debug'):
    text=(home/f'service-{mode}.log').read_text()
    assert 'Ran 14 tests' in text and text.endswith('OK\n')
cases=xml.parse(home/'registered-tests.xml').getroot().findall('.//testcase')
assert len(cases)==3 and all(case.find('failure') is None and case.find('error') is None for case in cases)
failed=json.loads((home/'failed-check-02.json').read_bytes())
assert failed['source_permission_absent'] and failed['fresh_campaign_leaf_absent'] and failed['scientific_measurements']==0
assert failed['data_entries']==['admission.lock'] and failed['control']=='1' and failed['lease_bytes']==0
assert "missing 1 required positional argument: 'label'" in failed['journal']
print('D505 artifact API SOFTWARE repair verified; actual new admission remains separate')
