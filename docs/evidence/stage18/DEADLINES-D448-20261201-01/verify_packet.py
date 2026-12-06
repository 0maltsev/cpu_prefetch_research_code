"""Read-only D448 evidence check; no data deletion or stand access."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for name in ('normal-tests.log','debug-tests.log','release-compatibility.log'):
 log=(HERE/name).read_text();assert '100% tests passed, 0 tests failed out of 1' in log
 assert '***Failed' not in log and 'Skipped' not in log
assert '490 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['deadline_cases_per_mode']==5 and v['release_compatibility_cases']==13
assert v['stand_commands']==v['research_captures']==v['stand_data_deletions']==0
assert v['readiness_state']=='BLOCKED' and v['execution_authority'] is False
assert v['changed_document_link_failures']==[]
print(json.dumps(dict(status='PASSED',deadline_cases_per_mode=5,release_compatibility_cases=13,execution_authority=False),sort_keys=True))
