"""D532 release bindings: hash/read-only audit only; never generate candidate/source data."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile

DECLARATION='config/stage18/candidates/demo360-d532-20261205/declaration.json'
PLAN='config/stage18/candidates/demo360-d532-20261205/service-plan.json'
BUDGET='config/stage18/candidates/demo360-d532-20261205/measured-budget.json'
IDENTITIES=dict(declaration_id='DEMO360-D532-20261205-01',build_id='DEMO-D532-01',platform_id='CPU-PREFETCH-V5',
 namespace='2.0.0-pre.3/STAGE18/DEMO/CPU-PREFETCH-V5/DEMO-D532-01/DEMO360-D532-20261205-01',
 session_id='STAGE18-DEMO360-D532-20261205-01',family_id='STAGE18-DEMO360-D532-20261205-01/FAMILY')
APPROVED={
 'docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md':'a69901dd6ac6280ac8cf6f3169a079fc40324137f2fcacbdbb26a3bcddb09756',
 'docs/evidence/stage18/SUCCESSOR-D532-20261205-01/owner-instruction.json':'a39a35bba4eeca6a78aaf55ca4b1bd93f08c59c73d098b53335a3ad1e8720b02'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def leaf(name):
    p=PurePosixPath(name)
    assert name and str(p)==name and not p.is_absolute() and '..' not in p.parts,name
    return name
def digest_file(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def audit(manifest,read):
    assert manifest['schema_version']=='cpu-prefetch-stage18-d532-release-bindings/1'
    assert manifest['identities']==IDENTITIES and manifest['source_mode']=='FRESH_BANK_D532'
    assert manifest['profile_schema']=='cpu-prefetch-stage18-demo-service-profile/6'
    files=manifest['files'];assert 6<=len(files)<=256
    assert {DECLARATION,PLAN,BUDGET,*APPROVED}<=set(files)
    for path,expected in APPROVED.items():assert files[path]['sha256']==expected
    assert leaf(manifest['source_envelope']) in files
    assert manifest['provenance'] and all(leaf(p) in files for p in manifest['provenance'])
    checked={}
    for path,row in files.items():
        leaf(path);assert set(row)=={'sha256','size_bytes'} and re.fullmatch('[0-9a-f]{64}',row['sha256'])
        assert type(row['size_bytes']) is int and 0<row['size_bytes']<=64*1024**2
        data=read(path);assert len(data)==row['size_bytes'] and sha(data)==row['sha256'],path
        checked[path]=data
    declaration=json.loads(checked[DECLARATION]);plan=json.loads(checked[PLAN])
    for key in ('declaration_id','build_id','platform_id'):assert declaration[key]==IDENTITIES[key]
    for path in declaration['randomization']['namespaces']:assert path.startswith(IDENTITIES['namespace']+'/')
    assert plan['identity']['session_id']==IDENTITIES['session_id']
    assert plan['identity']['family_id']==IDENTITIES['family_id']
    assert len(declaration['captures'])==360 and len(declaration['schedules'])==72 and len(declaration['shared_contexts'])==12
    aliases=[r[k] for r in declaration['captures'] for k in ('warmup_run_id','run_id')]
    assert len(aliases)==len(set(aliases))==720
    old=json.loads(checked['config/stage18/candidates/demo360-20261202-01/declaration.json'])
    old_aliases={r[k] for r in old['captures'] for k in ('warmup_run_id','run_id')}
    assert set(aliases).isdisjoint(old_aliases)
    assert set(declaration['randomization']['namespaces']).isdisjoint(old['randomization']['namespaces'])
    freeze=json.loads(checked['docs/evidence/stage18/SUCCESSOR-D532-20261205-01/freeze.json'])
    assert freeze['status']=='FROZEN_NEW_EXPLORATORY_DECLARATION' and freeze['previous_captures_in_new_dataset']==0
    assert freeze['all_contexts']==12 and freeze['all_captures']==360 and freeze['selected_candidate']==0
    for row in freeze['files']:
        assert row['path'] in files and files[row['path']]=={key:row[key] for key in ('sha256','size_bytes')}
    envelope=json.loads(checked[manifest['source_envelope']])
    assert envelope['source_generation_performed'] is False and envelope['operational_window_started'] is False and envelope['execution_authority'] is False
    parameters={key:item for key,item in plan.items() if key!='measured_budget_sha256'}
    parameter_sha=sha(json.dumps(parameters,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
    assert parameter_sha==manifest['plan_parameters_sha256']==json.loads(checked[BUDGET])['plan_parameters_sha256']
    assert plan['allowances_ns']['source_author']==plan['allowances_ns']['source_verify']==5400*10**9
    assert plan['native_budgets']['checkpoint_bytes']==plan['analysis']['maximum_checkpoint_bytes']==8*1024**2
    assert plan['analysis']['maximum_checkpoint_bytes']<=min(plan['analysis']['maximum_metadata_bytes'],plan['analysis']['maximum_original_bytes'])
    return dict(status='D532_RELEASE_BINDINGS_MATCH',files=len(files),declaration_sha256=files[DECLARATION]['sha256'],
        source_mode='FRESH_BANK_D532',candidate_generated=False,scientific_sources_generated=False,
        historical_sources_reused=False,operational_window_started=False)
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path)
    parser.add_argument('--archive',type=Path);parser.add_argument('--archive-sha256')
    parser.add_argument('--bindings',type=Path,required=True);parser.add_argument('--bindings-sha256',required=True)
    args=parser.parse_args(argv);assert (args.root is None)!=(args.archive is None)
    raw=args.bindings.read_bytes();assert sha(raw)==args.bindings_sha256
    manifest=json.loads(raw)
    if args.archive is not None:
        assert re.fullmatch('[0-9a-f]{64}',args.archive_sha256 or '') and digest_file(args.archive)==args.archive_sha256
        with tarfile.open(args.archive) as transport:
            members={}
            for entry in transport.getmembers():
                if entry.name in manifest['files']:
                    assert entry.name not in members and entry.isreg() and entry.size<=64*1024**2
                    members[entry.name]=entry
            def read(name):return transport.extractfile(members[name]).read()
            result=audit(manifest,read)
    else:
        def read(name):
            path=args.root/leaf(name)
            assert path.resolve(strict=True).is_relative_to(args.root.resolve(strict=True)) and path.is_file() and not path.is_symlink()
            return path.read_bytes()
        result=audit(manifest,read)
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
