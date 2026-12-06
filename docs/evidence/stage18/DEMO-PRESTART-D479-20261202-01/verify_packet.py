"""Read-only actual production worker no-grant SOFTWARE evidence."""
import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[3];v=json.loads((H/'verification.json').read_bytes())
for row in v['files']:
 b=(R/row['path']).read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
assert '100% tests passed, 0 tests failed out of 1' in (H/'normal-ctest.log').read_text()
s=(H/'debug.log').read_text();assert 'Ran 9 tests' in s and '\nOK\n' in s and 'skipped' not in s
image=json.loads((H/'image-record.json').read_bytes());assert image['actual_git_status_clean'] and image['configure_metadata']['source_dirty'] is False
assert v['scientific_measurements']==v['native_start_grants_sent']==0 and v['execution_authority'] is v['clean_release_qualified'] is False
print(json.dumps(dict(status='PASSED',actual_production_cases_per_mode=9,native_start_grants_sent=0,execution_authority=False),sort_keys=True))
