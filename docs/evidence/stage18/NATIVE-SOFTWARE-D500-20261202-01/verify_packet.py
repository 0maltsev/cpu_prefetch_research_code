"""Read-only retained clean-native SOFTWARE evidence verification."""
import hashlib
import json
from pathlib import Path

home=Path(__file__).resolve().parent
root=home.parents[3]
v=json.loads((home/'verification.json').read_bytes())
for row in v['files']:
    raw=(root/row['path']).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
r=json.loads((home/'results.json').read_bytes())
assert r['qualification_source_revision']==v['native_revision']
assert r['source_clean_before_and_after'] and not r['execution_authority']
assert len(r['ctests'])==33 and all(t['status']=='PASS' for t in r['ctests'])
assert len(r['software_support_self_tests'])==4 and set(r['software_support_self_tests'].values())=={0}
assert len(r['codegen_reports'])==15
for row in r['codegen_reports']:
    raw=(home/Path(row['path']).name).read_bytes()
    assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    report=json.loads(raw)
    assert report['status']=='PASS' and set(report['tools'])=={'GNU_OBJDUMP','LLVM_OBJDUMP'}
    assert all(t['status']=='PASS' for t in report['tools'].values())
    if 's180' in row['path']:
        assert report['legacy_formal_report']['status']=='PASS'
        assert all(len(t['operations'])==20 for t in report['tools'].values())
        assert all(len(t['operations'])==42 for t in report['legacy_formal_report']['tools'].values())
s=json.loads((home/'stand-results.json').read_bytes())
assert s['status']=='ROOT_SOFTWARE_NATIVE_AAAC33B_PASSED_NO_GRANT'
for name,row in s['files'].items():
    raw=(home/('stand-'+name)).read_bytes()
    assert raw==row['text'].encode() and len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
completion=json.loads(s['files']['completion.json']['text'])
assert sum(row['cases'] for row in completion['records'])==28
assert all(row['returncode']==0 and not row['production_start_grant_sent'] and not row['hardware_qualification']
           for row in completion['records'])
assert s['post_state']==dict(operator_state='inactive',control=1,lease_bytes=0,fresh_campaign_leaf_absent=True)
assert 'Ran 0 tests' in s['files']['initial-filtered-source-failure.log']['text']
assert 'AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v2.md' in s['files']['initial-filtered-source-failure.log']['text']
assert 'g++ (GCC) 16.1.1 20260430' in (home/'compiler-version.txt').read_text()
cleanup=json.loads((home/'pc-cleanup.json').read_bytes())
assert sum(row['size_bytes'] for row in cleanup['files'])==126706488
assert all(row['removed'] and row['stand_copy_verified'] for row in cleanup['files'])
assert v['scientific_measurements']==s['scientific_measurements']==0 and not v['execution_authority']
print(json.dumps(dict(status=v['status'],codegen_reports=15,local_ctests=33,stand_software_checks=28,
                      scientific_measurements=0,execution_authority=False)))
