"""Read-only queue receipt renewal verification, optional historical revision."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

p=argparse.ArgumentParser();p.add_argument('--revision');a=p.parse_args()
home=Path(__file__).resolve().parent;root=home.parents[3];v=json.loads((home/'verification.json').read_bytes())


def read(name):
    return subprocess.check_output(['git','show',a.revision+':'+name],cwd=root) if a.revision else (root/name).read_bytes()


for row in v['files']:
    raw=read(row['path']);assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
old=json.loads((home/'prior-queue-report.json').read_bytes());new=json.loads((home/'queue_codegen_report.json').read_bytes())
assert old['status']==new['status']=='PASS' and not new['missing_tools'] and old['rule_set']['sha256']==new['rule_set']['sha256']
for name in ('GNU_OBJDUMP','LLVM_OBJDUMP'):
    previous=old['tools'][name];current=new['tools'][name]
    assert previous['operations']==current['operations'] and len(current['operations'])==4
    assert previous['full_disassembly_sha256']==current['full_disassembly_sha256']
    assert previous['negative_mutant']==current['negative_mutant'] and current['negative_mutant']['status']=='EXPECTED_REJECTION'
for name in ('ring-spsc.json','linked-spsc.json'):
    prior=json.loads((home/'prior'/name).read_bytes());proposed=json.loads((home/'proposed'/name).read_bytes())
    expected=json.loads(json.dumps(prior));evidence=expected['generated_code_review']['evidence']
    evidence['release_probe_sha256']=new['binary']['sha256'];evidence['negative_mutant_sha256']=new['negative_mutant']['sha256']
    evidence['gnu_objdump_version']=new['tools']['GNU_OBJDUMP']['version']
    assert expected==proposed
    expected['generated_code_review']['build_report']='docs/evidence/stage18/NATIVE-QUEUE-RENEWAL-D498-20261202-01/queue_codegen_report.json'
    assert json.loads(read('config/queue-provenance/'+name))==expected
assert json.loads((home/'review-basis.json').read_bytes())['fresh_human_review_claimed'] is False
assert 'queue-codegen-check: PASS' in (home/'strict-check.log').read_text()
assert 'queue-provenance-check: PASS' in (home/'repository.log').read_text()
assert not v['execution_authority'] and v['scientific_measurements']==0
print(json.dumps(dict(status=v['status'],identical_operation_bodies=8,strict_checker='PASS',execution_authority=False)))
