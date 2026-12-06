"""Read-only evidence check; no experiment, hardware or source generation."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
for name,count in [('normal.log',8),('debug.log',8),('legacy.log',18)]:
 s=(HERE/name).read_text();assert f'Ran {count} tests' in s and '\nOK\n' in s and 'FAILED' not in s
assert '495 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
s=json.loads((HERE/'layout-summary.json').read_bytes());assert s['captures_checked']==1440 and s['aliases_checked']==2880
assert s['declarations']['compact_v2']['row_widths_producer_consumer_joined']==[[168,128,240]]
assert v['scientific_measurements']==v['source_artifacts_generated']==0 and v['readiness_state']=='BLOCKED' and v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',new_cases_per_mode=8,legacy_cases=18,execution_authority=False),sort_keys=True))
