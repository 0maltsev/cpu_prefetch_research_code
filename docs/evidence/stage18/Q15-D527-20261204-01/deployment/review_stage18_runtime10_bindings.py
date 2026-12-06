"""Focused final bindings only. No old suite, native, git or deployment runs."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path('/home/omaltsev/research/cpu_prefetch_research_code')
TMP=Path('/tmp')
report_path=TMP/'stage18_runtime10_review.json'
report=json.loads(report_path.read_bytes());checks=[]


def need(condition,message):
    assert condition,message
    checks.append(message)


def value(tree,name):
    values=[n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
    assert len(values)==1,name
    return ast.literal_eval(values[0])


texts={};trees={}
for row in report['scripts']:
    p=Path(row['path']);raw=p.read_bytes();text=raw.decode();tree=ast.parse(raw)
    texts[p.stem]=text;trees[p.stem]=tree
    need(hashlib.sha256(raw).hexdigest()==row['sha256'],p.name+': exact recorded script hash')
    need(value(tree,'CONTRACT_FROZEN') is True and value(tree,'DEPLOYMENT_READY') is True,p.name+': enabled frozen contract')
    need(report['runner_revision'] not in text,p.name+': runner revision stays CLI/source/manifest bound')
    need('operator-d526-20261204-09' not in text,p.name+': no stale current09 stage')
    if 'check_stage18_service' not in p.name:
        need("parser.add_argument('--runner-revision',required=True)" in text,p.name+': required runner CLI')
q=texts['qualify_stage18_operator_d527'];i=texts['install_stage18_operator_d527'];a=texts['arm_stage18_restart_d527'];s=texts['start_stage18_service_d527']
for text,label in ((q,'qualifier'),(i,'installer')):
    need('observed==int(runs[0])==22' in text,label+': full22 matches PASSED22')
    need(len(value(ast.parse(text),'Q15_BOUNDARY_CASES'))==6,label+': all6 mandatory named cases')
    need("record['argv']==[str(q15_fixture),'--gtest_color=no']" in text if label=='installer' else "[str(q15_fixture),'--gtest_color=no']" in text,label+': exact direct fixture argv')
    need("constants.RUNNER_REVISION==arguments.runner_revision" in text,label+': source runner revision bound')
    need("private+'/bin/cpu_prefetch_runner'" not in text,label+': no old05 runner selection')
need('str(runner_image),str(worker_image),str(publication_fixture),str(q15_fixture)' in q,'qualifier loader uses staged runner and two software fixtures')
need("if index>=3 else str(runtime)" in q,'loader scopes software libraries to fixture rows')
need("settings=dict(software_environment if label in ('publication_thread-normal','publication_thread-debug','q15_boundary-normal','q15_boundary-debug') else environment)" in q,'only4 fixture labels use software library path')
need("'--gtest_color=no'" in q and 'assert len(commands)==41' in q,'qualifier41 commands with direct no-color GTest')
need('default=41' in i and 'expected_record_count==41' in i and "qualification_record_count']==41" in a,'installer/armer41 report contract')
need('helper._collection_stopped_attempt(predecessor,probe_deadline)\nhelper._q15_stopped_attempt(predecessor,probe_deadline)' in i,'Q15 history follows collection08')
need('+len(helper.Q15_STOPPED_FILES)+6)==70' in i and 'assert len(expected_bindings)==70' in i,'exact70 historical bindings')
need("'q15stopped09-reservation'}|{'q15stopped09/'+name" in i,'exact09 history epoch prefixes')
need("origin=runner_image if name==runner_name" in i,'new production runner copied from staged image')
need('arguments.runner_revision if name==runner_name' in i and 'assert len(images)==14' in i,'four image lineages, total14')
need("LD_LIBRARY_PATH=str(native/'runtime')" in i and 'LD_LIBRARY_PATH={native}/runtime' in i,'installed production environment excludes software libraries')
for text,label in ((a,'armer'),(s,'starter')):
    need("installation['runner_revision']==arguments.runner_revision" in text,label+': installation runner binding')
    need('runner_revision=arguments.runner_revision' in text,label+': emitted runner receipt')
need("receipt['runner_revision']==arguments.runner_revision" in a and "InvocationID=''),state" in a,'armer exact completed check runner receipt and empty inactive invocation')
need(hashlib.sha256((TMP/'start_stage18_service_d527.py').read_bytes()).hexdigest() in texts['check_stage18_service_d527'],'check wrapper pins frozen starter')

source=ROOT/'tools/stage18_demo_service_admission_v1.py';raw=source.read_bytes();main=ast.parse(raw)
need(value(main,'RUNNER_REVISION')==report['runner_revision'],'Main sealed runner revision matches provided actual commit')
need(value(main,'WORKER_REVISION')==report['worker_revision'],'Main worker remains qualified N9')
need(value(main,'PROFILE_SCHEMA')=='cpu-prefetch-stage18-demo-service-profile/5' and value(main,'PLAN_SCHEMA')=='cpu-prefetch-stage18-demo-service-plan/3','Main profile5/plan3 matches')
need(value(main,'Q15_STOPPED_FILES')==report['q15_stopped_files'] and value(main,'Q15_STOPPED_SOURCE_ADMISSION_SHA')==report['q15_stopped_reservation_sha256'],'Main exact9 capsule pins plus reservation')
need(any(isinstance(n,ast.FunctionDef) and n.name=='_q15_stopped_attempt' for n in main.body),'Main Q15 stopped helper exists')
service=(ROOT/'tools/stage18_demo_service_v1.py').read_text()
need('source_revision=admitted.runner_revision' in service and 'source_revision=admitted.worker_revision' in service,'Main Q15 runner and worker lineage remain separate')
for path,key,wanted in (('tools/stage18_demo_exit_v1.py','OBSERVER','cpu-prefetch-stage18-demo-exit-10.service'),
                        ('tools/stage18_demo_platform_v1.py','UNIT','cpu-prefetch-stage18-demo-operator-10.service'),
                        ('tools/stage18_demo_isolation_v1.py','UNIT','cpu-prefetch-recovery-stage18-demo-10.service'),
                        ('tools/stage18_demo_q15_authority_v1.py','SCHEMA','cpu-prefetch-stage18-demo-q15-authorization/11')):
    need(value(ast.parse((ROOT/path).read_bytes()),key)==wanted,'Main '+key+' matches '+wanted)
report.update(status='FROZEN_SCRIPT_CONTRACT_SYNTAX_AND_FOCUSED_BINDINGS_PASSED',focused_binding_checks=checks,
              main_source_sha256_at_review=hashlib.sha256(raw).hexdigest(),native_release_inputs_verified=False,
              verification_scope='Six syntax compiles and focused source/AST bindings. No old static suite, git, native, deployment, stand or SSH execution.')
report_path.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],scripts=6,focused_checks=len(checks),labels=41,epochs=70,q15_cases=6,q15_total=22)))
