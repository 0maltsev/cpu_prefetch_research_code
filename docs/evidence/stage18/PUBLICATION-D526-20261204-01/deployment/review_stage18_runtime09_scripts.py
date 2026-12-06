"""Read and compile source only. Never import or run deployment entry points."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import py_compile

REPO=Path('/home/omaltsev/research/cpu_prefetch_research_code')
TMP=Path('/tmp')
BASE=REPO/'docs/evidence/stage18/SINK-D525-20261204-01/deployment'
NAMES=('qualify_stage18_operator','install_stage18_operator','check_stage18_service',
       'arm_stage18_restart','start_stage18_service','capture_stage18_restart')
PARTS=('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit',
       'service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')
BASE_LABELS=[part+'-'+mode for mode in ('normal','debug') for part in PARTS]+[
    'legacy_clock_policy-normal','legacy_clock_policy-debug','native_prestart-normal','native_prestart-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution']
LABELS=BASE_LABELS[:-3]+['publication_thread-normal','publication_thread-debug']+BASE_LABELS[-3:]
PUBLICATION_CASES=(
    'NativeBackendSoftware.EncodedPrefixUsesDurableClosedNativeOutputs',
    'NativeDirectoryEncodedSoftware.ControllerThreadPublishesSixOriginalsThenCheckpointAndLedger',
    'NativeDirectoryEncodedSoftware.StrictFactoryRetainsForeignThreadFailureAndUnderlyingDiagnostic',
)
LEGACY='aaac33b769c525698e450766a400c70fc6b21815'
CLOCK='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
SEALED_WORKER_REVISION='e203ea50b2b475f831911168fbb108dedf3e3bc5'
INV08='138e3e09454a455ca91498803a82ade1'
POLICY='ecaa42dc09e1c311693d6cd7255fc1aba8f57e3b95d5781b8738c16a307a35dc'
MANIFEST='docs/evidence/stage18/PUBLICATION-D526-20261204-01/worker-image.json'
texts={};trees={};rows=[];patch=[];checks=[]


def need(condition,message):
    assert condition,message
    checks.append(message)


def assignment(tree,key):
    values=[n.value for n in tree.body if isinstance(n,ast.Assign)
            and any(isinstance(t,ast.Name) and t.id==key for t in n.targets)]
    assert len(values)==1,(key,len(values))
    return values[0]


for name in NAMES:
    path=TMP/(name+'_d526.py');text=path.read_text();tree=ast.parse(text);texts[name]=text;trees[name]=tree
    py_compile.compile(str(path),cfile=str(TMP/(path.name+'c')),doraise=True)
    origin=BASE/(name+'_d525.py')
    rows.append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                     base=str(origin),base_sha256=hashlib.sha256(origin.read_bytes()).hexdigest()))
    patch.extend(difflib.unified_diff(origin.read_text().splitlines(keepends=True),text.splitlines(keepends=True),fromfile=str(origin),tofile=str(path)))
    need(ast.literal_eval(assignment(tree,'HANDOFF_FROZEN')) is True,name+': frozen script-contract marker')
    guard=next(i for i,n in enumerate(tree.body) if isinstance(n,ast.If) and isinstance(n.test,ast.UnaryOp)
               and isinstance(n.test.operand,ast.Name) and n.test.operand.id=='HANDOFF_FROZEN')
    need(all(not isinstance(n,(ast.Import,ast.ImportFrom)) for n in tree.body[:guard]),name+': contract marker precedes imports and operations')
    need('operator-d525-20261204-08' not in text and 'demo360-restart08-20261204' not in text,name+': no stale current08 stage/plan')
    new_shas={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)
              and len(n.value)==40 and all(c in '0123456789abcdef' for c in n.value)}
    need(new_shas<={LEGACY,CLOCK},name+': no invented new operator/worker revision')
    need(not any(isinstance(n,ast.Constant) and n.value in ('ssh','scp','rsync','chown') for n in ast.walk(tree)),name+': no remote/custody command')

q=texts['qualify_stage18_operator'];i=texts['install_stage18_operator'];a=texts['arm_stage18_restart'];s=texts['start_stage18_service'];c=texts['capture_stage18_restart']
for name in ('qualify_stage18_operator','install_stage18_operator','arm_stage18_restart','start_stage18_service','capture_stage18_restart'):
    need("parser.add_argument('--worker-revision',required=True)" in texts[name],name+': mandatory worker revision CLI')
for name in ('qualify_stage18_operator','install_stage18_operator'):
    text=texts[name]
    need("parser.add_argument('--worker-image',type=Path)" in text and "stage/'cpu_prefetch_stage18_worker'" in text,name+': staged worker default/optional exact image input')
    need("constants.WORKER_REVISION==arguments.worker_revision" in text and MANIFEST in text,name+': exact separate worker manifest/lineage binding')
    need("'cpu-prefetch-stage18-demo-service-profile/4'" in text and "'cpu-prefetch-stage18-demo-service-plan/3'" in text,name+': profile4 and unchanged plan3')
    need("private+'/bin/cpu_prefetch_stage18_worker'" not in text,name+': no old05 worker test execution')
    need(POLICY in text,name+': unchanged canonical clock policy')
need("worker_record['qualification_source_revision']==arguments.worker_revision" in q and "worker_record['build_type']=='Release'" in q,
     'qualifier: clean Release worker provenance verified before tests')
need("len(worker_raw)==worker_record['size_bytes']" in q and "hashlib.sha256(worker_raw).hexdigest()==worker_record['sha256']" in q,
     'qualifier: staged worker bytes match qualified manifest')
need("if part=='isolation':command.extend(['--native',str(worker_image),'--revision',arguments.worker_revision])" in q,
     'isolation command uses new worker and its revision')
need("command.extend(['--native',str(worker_image),\n        '--revision',arguments.worker_revision," in q and
     "'--prospective-plan',str(source/constants.PLAN),'-v'" in q,'native prestart uses new worker, correct revision, actual plan and full verbose file')
need('str(worker_image),str(publication_fixture)],\'normal\'))' in q and 'paths=[Path(value) for value in sys.argv[1:]]' in q,
     'qualification loader inspection includes staged new worker and separate fixture')
need("images[worker_name]=worker_records[worker_name]" in i and "images[clock_name]=corrected[clock_name]" in i,
     'installer overrides only separately qualified worker/clock')
need("origin=worker_image if name==worker_name else clock_image if name==clock_name" in i,
     'installer worker comes from staged image')
need('(arguments.worker_revision if name==worker_name else clock_revision if name==clock_name else native_revision)' in i,
     'installer three independent native/worker/clock lineages')
need("worker_revision=arguments.worker_revision,worker_image=images[worker_name]" in i,
     'installation report contains worker identity and exact image record')
need('operator_revision=arguments.operator_revision,worker_revision=arguments.worker_revision' in i,
     'profile4 contains worker revision')

inventory={'admission.lock','diagnostics-d513','diagnostics-d521'}
for n in range(1,9):inventory.update((f'stage18-demo-{n:02}',f'source-admission-{n:02}.json',f'source-admission-{n:02}.json.sig'))
for name in ('install_stage18_operator','arm_stage18_restart','start_stage18_service'):
    text=texts[name]
    need(set(ast.literal_eval(assignment(trees[name],'expected_data')))==inventory,name+': exact preserved01-08 and D513/D521 inventory')
    need("InvocationID='"+INV08+"',ExecMainStatus='1')" in text and "'cpu-prefetch-stage18-demo-operator-08.service'" in text,
         name+': original08 failed/stopped state, no reset')
    for service,inv in (('04','24e8c0dc63a14b4695ddfef4d9edf325'),('05','d8465fe54c6a4849be305ce384a5e048'),
                         ('06','509a7293fa2946f28037928b2ef1ae2d'),('07','e8a4814b2cf8492cb02ec1e11511d34a')):
        need('cpu-prefetch-stage18-demo-operator-'+service+'.service' in text and inv in text,name+': retains stopped'+service+' identity')
    need('stopped07_invocation' in text and 'stopped06_invocation' in text and 'stopped05_invocation' in text and 'retained_source_predecessor_invocation' in text,
         name+': separate prior identities/source04 authority')
calls=('helper._retained_predecessor(predecessor,probe_deadline)','helper._stopped_attempt(predecessor,probe_deadline)',
       'helper._last_stopped_attempt(predecessor,probe_deadline)','helper._prestart_stopped_attempt(predecessor,probe_deadline)',
       'helper._collection_stopped_attempt(predecessor,probe_deadline)')
need([i.index(x) for x in calls]==sorted(i.index(x) for x in calls),'all5 historical helpers in order with common deadline')
need('+len(helper.COLLECTION_STOPPED_FILES)+5)==60' in i and '39+len(helper.COLLECTION_STOPPED_FILES)+1==60' in i,
     'exact60 epoch count from39 +20 collection files +1 reservation')
need("expected_bindings|={'collection08-reservation'}|{'collection08/'+name for name in helper.COLLECTION_STOPPED_FILES}" in i,
     'confirmed exact collection08 namespace epoch union')
need("InvocationID=''),state" in a and "check_started['unit']['InvocationID']==arguments.check_invocation" in a,
     'correct inactive manager ID and completed no-Window check identity')
need("receipt['worker_revision']==arguments.worker_revision" in a and 'worker_revision=arguments.worker_revision' in a,
     'armer check receipts and armed receipt carry worker revision')
need("profile['worker_revision']==arguments.worker_revision" in s and "armed['worker_revision']==arguments.worker_revision" in s,
     'starter authenticates profile/armed worker identity')
need(s.count('worker_revision=arguments.worker_revision')==2,'starter attempt and observed-start receipts carry worker revision')
need("started['worker_revision']==installation['worker_revision']==arguments.worker_revision" in c,'capture binds worker CLI/start/installation')
need(hashlib.sha256((TMP/'start_stage18_service_d526.py').read_bytes()).hexdigest() in texts['check_stage18_service'],
     'check wrapper repins exact frozen starter and delegates CLI')
need('RuntimeMaxSec=323120' in i and '3d 17h 45min 20s' in a and 'Restart=no' in i,'finite service323120 and no automatic restart retained')
need("'/usr/bin/systemctl','start'" not in i+a,'installer/armer do not start a service')
need(len(BASE_LABELS)==37 and len(LABELS)==len(set(LABELS))==39,'known37 baseline plus2 publication profiles is39 labels')
for name,var in (('qualify_stage18_operator','expected_labels'),('install_stage18_operator','EXPECTED_LABELS'),('arm_stage18_restart','EXPECTED_LABELS')):
    expression=assignment(trees[name],var)
    need(isinstance(expression,ast.ListComp) and [tuple(ast.literal_eval(g.iter)) for g in expression.generators]==[('normal','debug'),PARTS],name+': original30 label order')
    additions=[ast.literal_eval(n.args[0]) for n in ast.walk(trees[name]) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
               and n.func.attr=='extend' and isinstance(n.func.value,ast.Name) and n.func.value.id==var]
    need(additions==[tuple(LABELS[30:])],name+': exact legacy/prestart/publication/final label order')
    need(tuple(ast.literal_eval(assignment(trees[name],'PUBLICATION_CASES')))==PUBLICATION_CASES,name+': exact3 mandatory publication cases')
need('default=39' in i and 'expected_record_count==39' in i and "qualification_record_count']==39" in a and 'len(commands)==39' in q,
     'qualifier/installer/armer all require39 labels')
for text,label in ((q,'qualifier'),(i,'installer')):
    need("'--profile','publication-thread'" in text and "'--demo'" not in text,
         label+': exact publication-thread profile with no demo flag')
    need("publication_record['qualification_source_revision']==arguments.worker_revision and publication_record['source_clean'] is True" in text,
         label+': publication fixture shares exact clean worker source revision')
    need("len(publication_raw)==publication_record['size_bytes'] and hashlib.sha256(publication_raw).hexdigest()==publication_record['sha256']" in text,
         label+': fixture byte hash and size checked')
    need("verify_publication_thread(record,publication_record)" in text and 'publication_thread_cases_passed' in text,
         label+': independent named-case and SOFTWARE proof verification')
    for field in ('worker_returns_scripted','native_capture_executed','actual_encoded_journal','durable_closed_original_bytes_checked'):
        need(field in text,label+': requires proof field '+field)
need("'publication_fixture'" in a and 'publication_thread_case_counts' in a,'armer binds fixture lineage and exact cases/counts through installation')
driver_path=REPO/'tests/test_stage18_native_backend_v1.py';driver_raw=driver_path.read_bytes();driver=ast.parse(driver_raw)
driver_cases=[ast.literal_eval(n.value) for n in ast.walk(driver) if isinstance(n,ast.Assign)
              and any(isinstance(t,ast.Name) and t.id=='publication_thread_cases' for t in n.targets)]
need(driver_cases==[PUBLICATION_CASES],'current driver source confirms all3 exact publication-thread cases')
need("if args.demo and args.profile == 'publication-thread':" in driver_raw.decode(),'current publication-thread driver explicitly rejects demo')

source=REPO/'tools/stage18_demo_service_admission_v1.py';main=ast.parse(source.read_text())
exports={target.id for node in main.body if isinstance(node,ast.Assign) for target in node.targets if isinstance(target,ast.Name)}
present={name:name in exports for name in ('WORKER_REVISION','WORKER_IMAGE','WORKER_QUALIFIED','COLLECTION_STOPPED_ATTEMPT','COLLECTION_STOPPED_FILES','COLLECTION_STOPPED_SOURCE_ADMISSION_SHA')}
present['_collection_stopped_attempt']=any(isinstance(n,ast.FunctionDef) and n.name=='_collection_stopped_attempt' for n in main.body)
present[MANIFEST]=(REPO/MANIFEST).is_file()
publication_manifest='docs/evidence/stage18/PUBLICATION-D526-20261204-01/software-fixtures.json'
present[publication_manifest]=(REPO/publication_manifest).is_file()
need(ast.literal_eval(assignment(main,'WORKER_REVISION'))==SEALED_WORKER_REVISION,
     'Main worker revision matches the supplied sealed native commit; deployment CLI remains required')
need(present['_collection_stopped_attempt'],'Main collection helper is now implemented')
need(ast.literal_eval(assignment(main,'PROFILE_SCHEMA'))=='cpu-prefetch-stage18-demo-service-profile/4'
     and ast.literal_eval(assignment(main,'PLAN_SCHEMA'))=='cpu-prefetch-stage18-demo-service-plan/3',
     'Main profile4/plan3 matches installed contract')
service_raw=(REPO/'tools/stage18_demo_service_v1.py').read_text()
need("source_revision=admitted.worker_revision" in service_raw and "source_revision=admitted.native_revision" in service_raw,
     'Main native Preparation and legacy Q15 use their distinct revisions')
exit_tree=ast.parse((REPO/'tools/stage18_demo_exit_v1.py').read_bytes())
platform_tree=ast.parse((REPO/'tools/stage18_demo_platform_v1.py').read_bytes())
isolation_tree=ast.parse((REPO/'tools/stage18_demo_isolation_v1.py').read_bytes())
need(ast.literal_eval(assignment(exit_tree,'OBSERVER'))=='cpu-prefetch-stage18-demo-exit-09.service'
     and ast.literal_eval(assignment(platform_tree,'UNIT'))=='cpu-prefetch-stage18-demo-operator-09.service'
     and ast.literal_eval(assignment(isolation_tree,'UNIT'))=='cpu-prefetch-recovery-stage18-demo-09.service',
     'Main observer/operator/recovery all use09')
pins_path=REPO/'build/stage18-publication-d526/predecessor-pins.json'
pins_raw=pins_path.read_bytes();pins=json.loads(pins_raw)
need(len(pins['files'])==20,'exact20 historical collection08 file pins supplied')
need(ast.literal_eval(assignment(main,'COLLECTION_STOPPED_FILES'))==pins['files']
     and ast.literal_eval(assignment(main,'COLLECTION_STOPPED_SOURCE_ADMISSION_SHA'))==pins['reservation_sha256'],
     'Main exact collection mapping/reservation matches supplied20 pins')
epoch_maps=('PRIOR_FILES','STOPPED_FILES','LAST_STOPPED_FILES','DIAGNOSTIC_FILES','PRESTART_STOPPED_FILES','COLLECTION_STOPPED_FILES')
need(sum(len(assignment(main,name).keys) for name in epoch_maps)+5==60,'Main complete epoch cardinality is60')
for name in ('qualify_stage18_operator','install_stage18_operator'):
    assertions=[n.test for n in ast.walk(trees[name]) if isinstance(n,ast.Assert)]
    for field,wanted in (('COLLECTION_STOPPED_FILES',pins['files']),('COLLECTION_STOPPED_SOURCE_ADMISSION_SHA',pins['reservation_sha256'])):
        matched=[n for n in assertions if isinstance(n,ast.Compare) and isinstance(n.left,ast.Attribute)
                 and isinstance(n.left.value,ast.Name) and n.left.value.id=='constants' and n.left.attr==field]
        need(len(matched)==1 and ast.literal_eval(matched[0].comparators[0])==wanted,name+': exact supplied '+field)
pending=['Actual worker AND publication fixture images/manifests with completed native strict qualification evidence from Main',
         'Final clean operator revision/archive and externally supplied archive/qualification/installation/profile digests',
         'Stand39 SOFTWARE qualification, actual no-Window admission and complete prelaunch ETA through Main']
report=dict(status='FROZEN_SCRIPT_CONTRACT_SYNTAX_STATIC_REVIEW_PASSED',frozen=True,checks=checks,scripts=rows,
            baseline_labels=BASE_LABELS,final_qualification_labels=LABELS,final_qualification_count=39,
            publication_cases=PUBLICATION_CASES,publication_demo_flag=False,
            publication_fixture='cpu_prefetch_stage18_native_session_tests',
            publication_manifest=publication_manifest,
            publication_driver=str(driver_path),publication_driver_sha256=hashlib.sha256(driver_raw).hexdigest(),
            worker_revision=SEALED_WORKER_REVISION,worker_manifest=MANIFEST,worker_image_sha256=None,publication_image_sha256=None,
            native_verification_reported_by_main=dict(tests=96,modes=['normal','ASAN','UBSAN','TSAN'],independently_run_by_this_preparation=False),
            collection_invocation=INV08,
            collection_native_start_grant_sent=True,collection_attempted=1,collection_acknowledged=0,
            final_epoch_count=60,baseline_epoch_count=39,epoch_formula='39 + 20 + 1 = 60',
            collection_pins_source=str(pins_path),collection_pins_source_sha256=hashlib.sha256(pins_raw).hexdigest(),
            collection_file_keys=list(pins['files']),collection_reservation_sha256=pins['reservation_sha256'],
            source_integration_presence_at_review=present,pending_runtime_inputs=pending,
            deployment_scripts_executed=False,ssh_used=False,tracked_source_edited_by_preparation=False,
            limitations='Frozen script contract, not native release or launch qualification. Actual manifests are runtime inputs; no image hashes are guessed. Syntax/text/AST review only; no native qualification, loader execution or stand work.')
(TMP/'stage18_runtime09_review.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
(TMP/'stage18_runtime09_review.diff').write_text(''.join(patch))
(TMP/'stage18_runtime09_baseline_labels.json').write_text(json.dumps(BASE_LABELS,indent=2)+'\n')
(TMP/'stage18_runtime09_qualification_labels.json').write_text(json.dumps(LABELS,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],compiled_scripts=len(rows),static_checks=len(checks),baseline_labels=len(BASE_LABELS),epochs=60,collection_files=20,final_count=39,publication_cases=len(PUBLICATION_CASES),worker_revision=SEALED_WORKER_REVISION,pending=pending)))
