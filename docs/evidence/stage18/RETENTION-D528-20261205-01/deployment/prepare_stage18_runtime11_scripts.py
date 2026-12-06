"""Prepare runtime11 source artifacts under /tmp only. Never deploy or run native/git."""
import ast
import hashlib
import json
from pathlib import Path
import py_compile

ROOT=Path('/home/omaltsev/research/cpu_prefetch_research_code')
TMP=Path('/tmp')
NAMES=('qualify_stage18_operator','install_stage18_operator','check_stage18_service',
       'arm_stage18_restart','start_stage18_service','capture_stage18_restart')
PIN_PATH=ROOT/'build/stage18-retention-d528/predecessor-pins.json'
pin_raw=PIN_PATH.read_bytes();PINS=json.loads(pin_raw)
assert len(PINS['files'])==19 and len(PINS['raw'])==6
assert 'exit/preparation.json' in PINS['files']
assert PINS['exit_exists'] is PINS['final_exists'] is True
assert sum(row['size_bytes'] for row in PINS['raw'].values())==758324765
assert len(PINS['native_inventory'])==10 and 's18-native-session-ledger.json' not in PINS['native_inventory']
# Main/Turing supplies this file after the actual-wire test interface is settled.
# No command, case name or native fixture is invented when it is absent.
TEST_CONTRACT_PATH=TMP/'runtime11-checkpoint-retention-contract.json'
RETENTION=json.loads(TEST_CONTRACT_PATH.read_bytes()) if TEST_CONTRACT_PATH.is_file() else None
PEER_MANIFEST='docs/evidence/stage18/RETENTION-D528-20261205-01/software-peers.json'
PEER_RECORDS=json.loads((ROOT/PEER_MANIFEST).read_bytes())
assert set(PEER_RECORDS)=={'cpu_prefetch_stage18_demo_checkpoint_peer'}
PEER_RECORD=PEER_RECORDS['cpu_prefetch_stage18_demo_checkpoint_peer']
SERVICE_BUDGET_CASE='ServiceTests.test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds'
FREEZE=RETENTION is not None and RETENTION.get('final_case_names_confirmed') is True
HEADER="""# FROZEN RUNTIME11 SCRIPT CONTRACT. Qualified images, SOFTWARE peer,
# final clean operator archive and external digests are runtime inputs.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime11 deployment contract is not enabled')

"""
assert FREEZE,'Final Main/Turing checkpoint-retention case confirmation is required'
BASE_ROWS=[]


def replace(text,old,new):
    assert text.count(old)==1,(old,text.count(old))
    return text.replace(old,new,1)


def base(name):
    p=TMP/(name+'_d527.py');raw=p.read_bytes();BASE_ROWS.append(dict(path=str(p),sha256=hashlib.sha256(raw).hexdigest()))
    text=raw.decode();start=text.index('# FROZEN RUNTIME10 SCRIPT CONTRACT.');end=text.index('import ',start)
    text=text[:start]+HEADER+text[end:]
    for old,new in (('runtime10','runtime11'),('Runtime10','Runtime11'),
        ('operator-d527-20261204-10','operator-d528-20261205-11'),
        ('demo360-restart10-20261204','demo360-restart11-20261205'),
        ('/opt/cpu-prefetch-stage18-demo-10','/opt/cpu-prefetch-stage18-demo-11'),
        ('/run/cpu-prefetch-stage18-demo-operator-10','/run/cpu-prefetch-stage18-demo-operator-11'),
        ('cpu-prefetch-stage18-demo-operator-10.service','cpu-prefetch-stage18-demo-operator-11.service'),
        ('cpu-prefetch-stage18-demo-exit-10.service','cpu-prefetch-stage18-demo-exit-11.service'),
        ('cpu-prefetch-recovery-stage18-demo-10.service','cpu-prefetch-recovery-stage18-demo-11.service'),
        ('stage18-demo-10','stage18-demo-11'),('source-admission-10.json','source-admission-11.json'),
        ('approved D527 retained-source','approved D528 retained-source'),
        ('start_stage18_service_d527.py','start_stage18_service_d528.py')):
        text=text.replace(old,new)
    return text


def save(name,text):
    p=TMP/(name+'_d528.py');p.write_text(text);p.chmod(0o644)
    py_compile.compile(str(p),cfile=str(TMP/(p.name+'c')),doraise=True)


def fixed_runner(text):
    return replace(text,"assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)",
        "assert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)\n"
        "assert arguments.runner_revision=='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84'")


def history(text):
    text=replace(text,"'stage18-demo-09','source-admission-09.json','source-admission-09.json.sig'}",
        "'stage18-demo-09','source-admission-09.json','source-admission-09.json.sig',\n"
        "    'stage18-demo-10','source-admission-10.json','source-admission-10.json.sig'}")
    anchor="    InvocationID='dfa043625ff440cfa1c514e9583aa275',ExecMainStatus='1')"
    return replace(text,anchor,anchor+"""

state10=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-10.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state10.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='38b55c5737ea42e989a9a5caee40daec',ExecMainStatus='1')
""")


def constants(text):
    return replace(text,"assert constants.Q15_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-09')",
        "assert constants.Q15_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-09')\n"
        "assert constants.HANDOFF_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-10')\n"
        "assert constants.HANDOFF_STOPPED_FILES=="+repr(PINS['files'])+"\n"
        "assert constants.HANDOFF_STOPPED_RAW=="+repr(PINS['raw'])+"\n"
        "assert constants.HANDOFF_STOPPED_SOURCE_ADMISSION_SHA=="+repr(PINS['reservation_sha256']))


def service_budget_case(text):
    tree=ast.parse(text)
    tuples=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='STORE_REGRESSIONS' for t in n.targets)]
    if tuples:
        assert len(tuples)==1
        old=ast.literal_eval(tuples[0].value);assert len(old)==3
        return replace(text,'STORE_REGRESSIONS='+repr(old),'STORE_REGRESSIONS='+repr((*old,SERVICE_BUDGET_CASE)))
    assertions=[n for n in tree.body if isinstance(n,ast.Assert) and isinstance(n.test,ast.Compare)
                and isinstance(n.test.left,ast.Subscript) and isinstance(n.test.left.slice,ast.Constant)
                and n.test.left.slice.value=='store_regression_tests']
    assert len(assertions)==1
    old=ast.literal_eval(assertions[0].test.comparators[0]);assert len(old)==3
    return replace(text,"assert installation['store_regression_tests']=="+repr(old),
        "assert installation['store_regression_tests']=="+repr([*old,SERVICE_BUDGET_CASE]))


def test_contract(text,kind):
    if RETENTION is None:return text
    cases=RETENTION['cases'];assert isinstance(cases,list) and cases
    test_file=Path(RETENTION['test_file'])
    assert not test_file.is_absolute() and '..' not in test_file.parts and test_file.parts[0]=='tests'
    assert test_file.name.endswith('.py')
    case_constant='CHECKPOINT_RETENTION_CASES='+repr(tuple(cases))+'\n'
    text=replace(text,"parser=argparse.ArgumentParser(",case_constant+'\nparser=argparse.ArgumentParser(')
    text=replace(text,"    'protocol','corrected-clock-self-test','private-runtime-resolution'))",
        "    'checkpoint_retention-normal','checkpoint_retention-debug',\n"
        "    'protocol','corrected-clock-self-test','private-runtime-resolution'))")
    if kind=='qualifier':
        argv="[sys.executable,'-S','-B',str(source/"+repr(str(test_file))+")]"
        extra="    command.extend(['--native-peer',str(retention_peer)])\n" if RETENTION.get('native_peer') is True else ''
        if RETENTION.get('codec_arguments') is True:extra+="    command.extend(codec_arguments)\n"
        # Additional argv is literal reviewed test configuration, not shell text.
        if RETENTION.get('extra_arguments'):extra+='    command.extend('+repr(RETENTION['extra_arguments'])+')\n'
        text=replace(text,'assert len(commands)==38',
            "assert len(commands)==38\nfor mode in ('normal','debug'):\n    command="+argv+'\n'+extra+
            "    command.append('-v')\n    commands.append(('checkpoint_retention-'+mode,command,mode))\nassert len(commands)==40")
        text=replace(text,'assert len(commands)==41','assert len(commands)==43')
        text=replace(text,'    records.append(record)',"""    if label in ('checkpoint_retention-normal','checkpoint_retention-debug'):
        passed=[]
        for test in CHECKPOINT_RETENTION_CASES:
            case,method=test.split('.')
            pattern=r'^'+re.escape(method)+r' \\((?:__main__\\.)?'+re.escape(test)+r'\\) \\.\\.\\. ok$'
            if len(re.findall(pattern,record['stderr'],re.MULTILINE))==1:passed.append(test)
        counts=re.findall(r'^Ran ([0-9]+) tests? in ',record['stderr'],re.MULTILINE)
        record['checkpoint_retention_cases']=list(CHECKPOINT_RETENTION_CASES)
        record['checkpoint_retention_cases_passed']=passed
        record['checkpoint_retention_test_count']=int(counts[0]) if len(counts)==1 else None
        if passed!=list(CHECKPOINT_RETENTION_CASES) or len(counts)!=1 or int(counts[0])<len(CHECKPOINT_RETENTION_CASES):
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Required actual-wire checkpoint-retention SOFTWARE case absent, skipped, failed or incomplete'
    records.append(record)""")
    elif kind=='installer':
        for old,new in (('default=41','default=43'),('expected_record_count==41','expected_record_count==43'),('len(set(arguments.expected_label))==41','len(set(arguments.expected_label))==43')):
            text=replace(text,old,new)
        assertion="""checkpoint_retention_argv=['/usr/bin/python3.14','-S','-B',str(stage/'source'/"""+repr(str(test_file))+"""),'-v']
"""
        assertion=assertion.replace(",'-v']",']')
        if RETENTION.get('native_peer') is True:assertion+="checkpoint_retention_argv.extend(['--native-peer',str(retention_peer)])\n"
        if RETENTION.get('codec_arguments') is True:
            assertion+="""for option,name in (('library','predictor'),('zigzag-library','zigzag'),('reference-library','reference'),
                    ('join-library','join'),('reference-join-library','reference_join')):
    checkpoint_retention_argv.extend(['--'+option,private+'/bin/libcpu_prefetch_stage18_'+name+'_native.so'])
checkpoint_retention_argv.extend(['--zstd','/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'])
"""
        if RETENTION.get('extra_arguments'):assertion+='checkpoint_retention_argv.extend('+repr(RETENTION['extra_arguments'])+')\n'
        assertion+="checkpoint_retention_argv.append('-v')\n"
        assertion+="""checkpoint_retention_counts={}
for label in ('checkpoint_retention-normal','checkpoint_retention-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['argv']==checkpoint_retention_argv
    assert record['checkpoint_retention_cases']==record['checkpoint_retention_cases_passed']==list(CHECKPOINT_RETENTION_CASES)
    counts=re.findall(r'^Ran ([0-9]+) tests? in ',record['stderr'],re.MULTILINE)
    assert len(counts)==1 and int(counts[0])==record['checkpoint_retention_test_count']>=len(CHECKPOINT_RETENTION_CASES)
    for test in CHECKPOINT_RETENTION_CASES:
        case,method=test.split('.')
        pattern=r'^'+re.escape(method)+r' \\((?:__main__\\.)?'+re.escape(test)+r'\\) \\.\\.\\. ok$'
        assert len(re.findall(pattern,record['stderr'],re.MULTILINE))==1
    checkpoint_retention_counts[label]=record['checkpoint_retention_test_count']
"""
        text=replace(text,"assert 'corrected-clock-self-test' in arguments.expected_label",assertion+"assert 'corrected-clock-self-test' in arguments.expected_label")
        text=replace(text,'    store_regression_tests=list(STORE_REGRESSIONS),',
            '    store_regression_tests=list(STORE_REGRESSIONS),\n'
            '    checkpoint_retention_cases=list(CHECKPOINT_RETENTION_CASES),checkpoint_retention_test_counts=checkpoint_retention_counts,')
    else:
        text=replace(text,"assert installation['qualification_record_count']==41",
            "assert installation['qualification_record_count']==43\n"
            "assert installation['checkpoint_retention_cases']==list(CHECKPOINT_RETENTION_CASES)\n"
            "assert set(installation['checkpoint_retention_test_counts'])=={'checkpoint_retention-normal','checkpoint_retention-debug'}\n"
            "assert all(type(count) is int and count>=len(CHECKPOINT_RETENTION_CASES) for count in installation['checkpoint_retention_test_counts'].values())")
    return text


text=service_budget_case(constants(fixed_runner(base('qualify_stage18_operator'))))
text=replace(text,'clock_records=json.loads(',"""retention_peer=(stage/'cpu_prefetch_stage18_demo_checkpoint_peer').resolve(strict=True)
peer_records=json.loads((source/"""+repr(PEER_MANIFEST)+""").read_bytes())
assert set(peer_records)=={'cpu_prefetch_stage18_demo_checkpoint_peer'}
peer_record=peer_records['cpu_prefetch_stage18_demo_checkpoint_peer']
assert peer_record['qualification_source_revision']==arguments.runner_revision and peer_record['source_clean'] is True
assert peer_record['build_type']=='Release' and peer_record['compiler']==dict(id='GNU',version='16.1.1')
assert peer_record['scope']=='SOFTWARE_IPC_PEER_ONLY_NO_CAPTURE_OR_HARDWARE_AUTHORITY'
peer_raw=retention_peer.read_bytes()
assert len(peer_raw)==peer_record['size_bytes'] and hashlib.sha256(peer_raw).hexdigest()==peer_record['sha256']

clock_records=json.loads(""")
tree=ast.parse(text);inspection_node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='inspection' for t in n.targets))
old_inspection=ast.literal_eval(inspection_node.value)
inspection=old_inspection.replace('if index>=3 else','if index in (3,4) else').replace('if index>=3:', 'if index in (3,4):')
inspection=inspection.replace('software_fixture=index>=3)', 'software_fixture=index>=3,gtest_required=index in (3,4))')
start=text.index('inspection=');end=text.index("\ncommands.append(('private-runtime-resolution'",start)
text=text[:start]+'inspection='+repr(inspection)+text[end:]
text=replace(text,'str(publication_fixture),str(q15_fixture)],\'normal\'))',
    'str(publication_fixture),str(q15_fixture),str(retention_peer)],\'normal\'))')
text=replace(text,'        q15_fixture=q15_record,q15_fixture_path=str(q15_fixture),software_runtime=software_runtime_binding,',
    '        q15_fixture=q15_record,q15_fixture_path=str(q15_fixture),software_runtime=software_runtime_binding,\n'
    '        retention_peer=peer_record,retention_peer_path=str(retention_peer),')
text=test_contract(text,'qualifier');save('qualify_stage18_operator',text)
text=service_budget_case(constants(history(fixed_runner(base('install_stage18_operator')))))
text=replace(text,"assert 'corrected-clock-self-test' in arguments.expected_label", """retention_peer=(stage/'cpu_prefetch_stage18_demo_checkpoint_peer').resolve(strict=True)
peer_record=qualification['retention_peer']
assert Path(qualification['retention_peer_path']).resolve(strict=True)==retention_peer
assert peer_record['qualification_source_revision']==arguments.runner_revision and peer_record['source_clean'] is True
assert peer_record['build_type']=='Release' and peer_record['compiler']==dict(id='GNU',version='16.1.1')
assert peer_record['scope']=='SOFTWARE_IPC_PEER_ONLY_NO_CAPTURE_OR_HARDWARE_AUTHORITY'
peer_raw=retention_peer.read_bytes()
assert len(peer_raw)==peer_record['size_bytes'] and hashlib.sha256(peer_raw).hexdigest()==peer_record['sha256']
assert 'corrected-clock-self-test' in arguments.expected_label""")
text=replace(text,'assert len(images)==14',
    "peer_records=json.loads((source/"+repr(PEER_MANIFEST)+").read_bytes())\n"
    "assert set(peer_records)=={'cpu_prefetch_stage18_demo_checkpoint_peer'}\n"
    "assert peer_records['cpu_prefetch_stage18_demo_checkpoint_peer']==peer_record\nassert len(images)==14")
text=replace(text,'    store_regression_tests=list(STORE_REGRESSIONS),',
    '    store_regression_tests=list(STORE_REGRESSIONS),retention_peer=peer_record,')
text=replace(text,'helper._q15_stopped_attempt(predecessor,probe_deadline)',
    'helper._q15_stopped_attempt(predecessor,probe_deadline)\nhelper._handoff_stopped_attempt(predecessor,probe_deadline)')
text=replace(text,'    +len(helper.COLLECTION_STOPPED_FILES)+len(helper.Q15_STOPPED_FILES)+6)==70',
    '    +len(helper.COLLECTION_STOPPED_FILES)+len(helper.Q15_STOPPED_FILES)\n'
    '    +len(helper.HANDOFF_STOPPED_FILES)+len(helper.HANDOFF_STOPPED_RAW)+7)==96')
text=replace(text,'assert len(expected_bindings)==70',
    "expected_bindings|={'handoff10-reservation'}|{'handoff10/'+name for name in helper.HANDOFF_STOPPED_FILES}\n"
    "expected_bindings|={'handoff10-raw/'+name for name in helper.HANDOFF_STOPPED_RAW}\nassert len(expected_bindings)==96")
text=replace(text,'assert helper.Q15_STOPPED_ATTEMPT==constants.Q15_STOPPED_ATTEMPT',
    'assert helper.Q15_STOPPED_ATTEMPT==constants.Q15_STOPPED_ATTEMPT\n'
    'assert helper.HANDOFF_STOPPED_ATTEMPT==constants.HANDOFF_STOPPED_ATTEMPT')
text=replace(text,"str(data/'stage18-demo-09')],", "str(data/'stage18-demo-09'),str(data/'stage18-demo-10')],")
text=replace(text,"    predecessor_invocation='dfa043625ff440cfa1c514e9583aa275',status='INSTALLED_NOT_STARTED',",
    "    stopped09_invocation='dfa043625ff440cfa1c514e9583aa275',\n"
    "    predecessor_invocation='38b55c5737ea42e989a9a5caee40daec',status='INSTALLED_NOT_STARTED',")
text=replace(text,"assert plans.NATIVE_ENTRY_BYTES==65536",
    "assert plans.NATIVE_ENTRY_BYTES==65536\n"
    "assert sum(plan['native_budgets'][key] for key in ('source_loading_ns','worker_ns','checkpoint_ns','feedback_ns'))==540*10**9")
text=test_contract(text,'installer');save('install_stage18_operator',text)
for name in ('arm_stage18_restart','start_stage18_service'):
    text=history(fixed_runner(base(name)))
    text=replace(text,"assert installation['predecessor_invocation']=='dfa043625ff440cfa1c514e9583aa275'",
        "assert installation['predecessor_invocation']=='38b55c5737ea42e989a9a5caee40daec'\n"
        "assert installation['stopped09_invocation']=='dfa043625ff440cfa1c514e9583aa275'")
    if name=='arm_stage18_restart':
        text=service_budget_case(text)
        text=replace(text,"assert installation['qualification_labels']==EXPECTED_LABELS",
            "assert installation['qualification_labels']==EXPECTED_LABELS\n"
            "assert installation['retention_peer']['qualification_source_revision']==arguments.runner_revision\n"
            "assert installation['retention_peer']['source_clean'] is True\n"
            "assert installation['retention_peer']['scope']=='SOFTWARE_IPC_PEER_ONLY_NO_CAPTURE_OR_HARDWARE_AUTHORITY'")
        text=test_contract(text,'armer')
    save(name,text)
text=base('check_stage18_service')
digests=[n.value for n in ast.walk(ast.parse(text)) if isinstance(n,ast.Constant) and isinstance(n.value,str)
         and len(n.value)==64 and all(c in '0123456789abcdef' for c in n.value)]
assert len(digests)==1
text=replace(text,digests[0],hashlib.sha256((TMP/'start_stage18_service_d528.py').read_bytes()).hexdigest())
save('check_stage18_service',text)
save('capture_stage18_restart',fixed_runner(base('capture_stage18_restart')))

baseline=json.loads((TMP/'stage18_runtime10_qualification_labels.json').read_bytes())
final_labels=baseline[:-3]+['checkpoint_retention-normal','checkpoint_retention-debug']+baseline[-3:] if RETENTION else None
rows=[]
for name in NAMES:
    p=TMP/(name+'_d528.py');rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),syntax='COMPILED_ONLY'))
report=dict(status='FROZEN_SCRIPT_CONTRACT_SYNTAX_PASSED_FINAL_SEAL_PENDING',contract_frozen=True,deployment_script_enabled=True,
    scripts=rows,bases=BASE_ROWS,baseline_labels=baseline,baseline_count=41,qualification_labels=final_labels,
    qualification_count=len(final_labels) if final_labels else None,checkpoint_retention_contract=RETENTION,
    pin_source=str(PIN_PATH),pin_source_sha256=hashlib.sha256(pin_raw).hexdigest(),historical_epochs=96,
    metadata_files=PINS['files'],raw_bindings=PINS['raw'],reservation_sha256=PINS['reservation_sha256'],
    new_history_epochs=dict(metadata=19,raw=6,reservation=1,total=26),native_inventory=PINS['native_inventory'],
    raw_bytes_total=758324765,raw_payloads_read_copied_or_deleted=False,
    stopped10_invocation='38b55c5737ea42e989a9a5caee40daec',final_directory='PRESENT_EMPTY',exit_directory='PRESENT_EXACT_preparation.json',native_ledger_present=False,
    worker_revision='e203ea50b2b475f831911168fbb108dedf3e3bc5',runner_revision='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84',
    clock_revision='5f7b1e85ad48479f8b148b472c5920dda9db7e52',native_revision='aaac33b769c525698e450766a400c70fc6b21815',
    production_images_unchanged=True,production_image_count=14,parent_retention_ns=540*10**9,child_absolute_deadline_changed=False,
    retention_peer_manifest=PEER_MANIFEST,retention_peer=PEER_RECORD,peer_installed_in_production=False,peer_gtest_required=False,
    mandatory_service_retention_case=SERVICE_BUDGET_CASE,
    required_runtime_inputs=['Final clean operator archive/revision and external digests','All14 unchanged qualified production images and existing fixtures','Staged qualified checkpoint peer and separate SOFTWARE manifest','Verified SOFTWARE-only GTest libraries and license','Root96-epoch capsule verification, SOFTWARE43 qualification, actual no-Window admission and calendar ETA through Main'],
    git_used=False,native_execution=False,root_or_stand_execution=False,ssh_used=False,tracked_source_edited=False)
(TMP/'stage18_runtime11_review.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if final_labels:(TMP/'stage18_runtime11_qualification_labels.json').write_text(json.dumps(final_labels,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],compiled_scripts=6,epochs=96,metadata=19,raw=6,baseline=41,final_count=report['qualification_count'],raw_bytes=758324765)))
