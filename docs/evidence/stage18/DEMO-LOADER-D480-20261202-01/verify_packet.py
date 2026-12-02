import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[3];v=json.loads((H/'verification.json').read_bytes())
for row in v['files']:
 b=(R/row['path']).read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
x=json.loads((H/'stand-loader-report.json').read_bytes());assert x['status']=='PASSED_EXPECTED_ARGUMENT_REJECTION' and x['returncode']==1
assert x['native_start_grants_sent']==x['scientific_measurements']==0 and x['execution_authority'] is x['whole_release_qualified'] is False
print(json.dumps(dict(status='PASSED_LOADER_ONLY',scientific_measurements=0,native_start_grants_sent=0,execution_authority=False),sort_keys=True))
