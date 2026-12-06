"""Read-only validation of fixed-service SOFTWARE evidence, not launch admission."""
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
for mode in ('normal','debug'):
    for part,count in (('plan',13),('admission',12),('service',13)):
        text=(home/f'{part}-{mode}.log').read_text()
        assert f'Ran {count} tests' in text and text.endswith('OK\n')
cases=xml.parse(home/'registered-tests.xml').getroot().findall('.//testcase')
assert len(cases)==3 and all(case.find('failure') is None and case.find('error') is None for case in cases)
dependencies=json.loads((home/'python-dependencies.json').read_bytes())
assert len(dependencies['files'])==134
stand=json.loads((home/'stand-python-dependencies.json').read_bytes())
assert stand['scientific_measurements']==0 and stand['hardware_qualification'] is False
assert stand['system_packages_modified'] is False and len(stand['records'])==2
assert all(row['returncode']==0 for row in stand['records'])
versions=json.loads(stand['records'][0]['stdout'])
assert versions['versions']=={'jsonschema':'4.26.0','attrs':'26.1.0','rpds-py':'2026.5.1',
    'referencing':'0.37.0','jsonschema-specifications':'2025.9.1'}
assert '513 implementation' in stand['records'][1]['stdout']
budget=json.loads((root/'config/stage18/candidates/demo360-20261202-01/measured-budget.json').read_bytes())
assert budget['total_service_allocation_ns']==323120*10**9<345600*10**9
assert budget['measured_whole_lifecycle'] is budget['completion_time_guaranteed'] is False
print('D503 fixed-service SOFTWARE evidence verified; no actual launch admission asserted')
