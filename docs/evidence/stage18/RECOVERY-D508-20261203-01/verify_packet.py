"""Read-only D508 SOFTWARE and exact acceptance integrity checks."""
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
approval=json.loads((root/'docs/evidence/stage18/RESTART-D507-ACCEPTED-20261203-01/owner-acceptance.json').read_bytes())
assert approval['accepted'] is True and approval['owner_reply_verbatim']=='approve'
assert approval['source_bytes_must_be_identical'] and approval['replacement_attempts']==1
assert not approval['source_redraw_permitted'] and not approval['automatic_retry_allowed']
assert hashlib.sha256((root/approval['proposal_path']).read_bytes()).hexdigest()==approval['proposal_sha256']
cases=xml.parse(home/'registered-tests.xml').getroot().findall('.//testcase')
assert len(cases)==13
failed=[case.attrib['name'] for case in cases if case.find('failure') is not None or case.find('error') is not None]
assert failed==['analysis.stage18_demo_isolation_process_v1']
assert 'SO_PASSCRED' in (home/'registered-tests.log').read_text()
assert '/proc/1/ns/pid' in (home/'isolation-process-unsandboxed.log').read_text()
for part,count in (('retained_sources',20),('service_plan',13),('service_admission',17),('service',16),('namespace',6)):
    log=(home/(part+'-debug.log')).read_text()
    assert f'Ran {count} tests' in log and log.endswith('OK\n'),part
assert '514 implementation' in (home/'protocol.log').read_text()
print('D508 local SOFTWARE evidence verified; root/native-placement and actual stand admission remain separate gates')
