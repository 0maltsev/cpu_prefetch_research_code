"""Read-only process and source-cost evidence; no stand or source generation."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 b=p.read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
r=json.loads((HERE/'stand-reports.json').read_bytes());files={}
for row in r['files']:
 b=row['text'].encode();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'];files[row['name']]=b
for name in ['normal.log','debug.log']:
 s=files[name].decode();assert 'Ran 11 tests' in s and '\nOK\n' in s and 'skipped' not in s
s=json.loads(files['scale-report.json']);assert s['actual_generated_events']==958952 and s['physical_core_count']==16 and s['scientific_measurements']==0
for report in [s['author'],s['verification'],*[value for name in ['evidence-normal/actual-pool-results.json','evidence-debug/actual-pool-results.json'] for value in (lambda d:[d['author'],d['verification']])(json.loads(files[name]))]]:
 a=report['observed_cleanup'];assert a['returncode']==0 and a['leader_reaped'] and a['process_group_gone'] and not a['descendants_detected_after_leader_exit']
 assert report['actual_workers_reaped'] and report['scientific_execution_authority'] is False
assert '495 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['scientific_measurements']==v['scientific_source_artifacts_generated']==0 and v['readiness_state']=='BLOCKED'
print(json.dumps(dict(status='PASSED',stand_cases_per_mode=11,physical_cores=16,execution_authority=False),sort_keys=True))
