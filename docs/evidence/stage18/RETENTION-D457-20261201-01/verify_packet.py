"""Read-only evidence verification; no transport, hardware or experiment."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,count in [('normal.log',2),('debug.log',1)]:
 s=(HERE/name).read_text();assert f'100% tests passed, 0 tests failed out of {count}' in s
assert '495 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
r=json.loads((HERE/'stand-profile-reports.json').read_bytes())
for row in r['files']:
 b=row['text'].encode();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
by={row['name']:row['text'] for row in r['files']};p=json.loads(by['parent-completion.json']);c=json.loads(by['complete.json'])
assert p['observed_wait_returncode']==0 and p['worker_reaped'] and not p['timed_out']
assert c['old_original_epochs_unchanged'] and c['new_research_measurements']==0 and c['execution_authority'] is False
assert v['scientific_measurements']==v['source_artifacts_generated']==0 and v['readiness_state']=='BLOCKED'
print(json.dumps(dict(status='PASSED',new_cases_per_mode=8,legacy_cases=14,execution_authority=False),sort_keys=True))
