"""Prepare the runtime10 script contract under /tmp. Never deploy or run native/git."""
import ast
import hashlib
import json
from pathlib import Path
import py_compile

OUT=Path('/tmp')
REPO=Path('/home/omaltsev/research/cpu_prefetch_research_code')
NAMES=('qualify_stage18_operator','install_stage18_operator','check_stage18_service',
       'arm_stage18_restart','start_stage18_service','capture_stage18_restart')
PIN_PATH=OUT/'runtime10-stopped09-pins.json'
PINS=json.loads(PIN_PATH.read_bytes());assert len(PINS['files'])==9
RUNTIME_SOURCE=REPO/'docs/evidence/stage18/RESTART-LAUNCH-20261204-09/software-dependency-continuation.json'
LIBRARIES=json.loads(RUNTIME_SOURCE.read_bytes())['libraries'];assert len(LIBRARIES)==2
RUNNER_MANIFEST='docs/evidence/stage18/Q15-D527-20261204-01/runner-image.json'
Q15_FIXTURE_MANIFEST='docs/evidence/stage18/Q15-D527-20261204-01/software-fixtures.json'
Q15_CASES=tuple('Q15DynamicFaultWindow.'+name for name in (
    'OpenAndResetFaultsAreOutsideTheCountedBracket',
    'EnableAndDisableFaultsRemainPositiveAndDenyQualification',
    'FaultReadFailureAfterSetupClosesExactlyOnce',
    'BeginTimeFailureAfterSetupClosesExactlyOnce',
    'EntryCpuFailureAfterSetupClosesExactlyOnce',
    'TracePreservesOneLifecycleAndAllResidencySnapshots'))
HEADER="""# FROZEN RUNTIME10 SCRIPT CONTRACT. Actual qualified runner/fixture images,
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime10 deployment contract is not enabled')

"""
BASE_ROWS=[]


def replace(text,old,new):
    assert text.count(old)==1,(old,text.count(old))
    return text.replace(old,new,1)


def base(name):
    path=OUT/(name+'_d526.py');raw=path.read_bytes()
    BASE_ROWS.append(dict(path=str(path),sha256=hashlib.sha256(raw).hexdigest()))
    text=raw.decode()
    start=text.index('# FROZEN SCRIPT CONTRACT.');end=text.index('import ',start)
    text=text[:start]+HEADER+text[end:]
    for old,new in (('runtime09','runtime10'),('Runtime09','Runtime10'),
        ('operator-d526-20261204-09','operator-d527-20261204-10'),
        ('demo360-restart09-20261204','demo360-restart10-20261204'),
        ('/opt/cpu-prefetch-stage18-demo-09','/opt/cpu-prefetch-stage18-demo-10'),
        ('/run/cpu-prefetch-stage18-demo-operator-09','/run/cpu-prefetch-stage18-demo-operator-10'),
        ('cpu-prefetch-stage18-demo-operator-09.service','cpu-prefetch-stage18-demo-operator-10.service'),
        ('cpu-prefetch-stage18-demo-exit-09.service','cpu-prefetch-stage18-demo-exit-10.service'),
        ('cpu-prefetch-recovery-stage18-demo-09.service','cpu-prefetch-recovery-stage18-demo-10.service'),
        ('stage18-demo-09','stage18-demo-10'),('source-admission-09.json','source-admission-10.json'),
        ('approved D526 retained-source','approved D527 retained-source'),
        ('start_stage18_service_d526.py','start_stage18_service_d527.py'),
        ('cpu-prefetch-stage18-demo-service-profile/4','cpu-prefetch-stage18-demo-service-profile/5')):
        text=text.replace(old,new)
    return text


def save(name,text):
    p=OUT/(name+'_d527.py');p.write_text(text);p.chmod(0o644)
    py_compile.compile(str(p),cfile=str(OUT/(p.name+'c')),doraise=True)


def runner_cli(text,image=False):
    text=replace(text,"parser.add_argument('--worker-revision',required=True)",
        "parser.add_argument('--worker-revision',required=True)\nparser.add_argument('--runner-revision',required=True)"+
        ("\nparser.add_argument('--runner-image',type=Path)" if image else ''))
    return replace(text,'arguments=parser.parse_args()',
        "arguments=parser.parse_args()\nassert re.fullmatch('[0-9a-f]{40}',arguments.runner_revision)\n"
        "assert arguments.worker_revision=='e203ea50b2b475f831911168fbb108dedf3e3bc5'")


def labels(text):
    return replace(text,"    'protocol','corrected-clock-self-test','private-runtime-resolution'))",
        "    'q15_boundary-normal','q15_boundary-debug',\n"
        "    'protocol','corrected-clock-self-test','private-runtime-resolution'))")


def constants(text):
    return replace(text,"assert constants.WORKER_REVISION==arguments.worker_revision",
        "assert constants.WORKER_REVISION==arguments.worker_revision\n"
        "assert constants.RUNNER_REVISION==arguments.runner_revision\n"
        "assert constants.RUNNER_IMAGE=='cpu_prefetch_runner'\n"
        "assert constants.RUNNER_QUALIFIED=="+repr(RUNNER_MANIFEST)+"\n"
        "assert constants.Q15_STOPPED_ATTEMPT==Path('/var/lib/cpu-prefetch-stage18/stage18-demo-09')\n"
        "assert constants.Q15_STOPPED_FILES=="+repr(PINS['files'])+"\n"
        "assert constants.Q15_STOPPED_SOURCE_ADMISSION_SHA=="+repr(PINS['reservation_sha256']))


def history(text):
    text=replace(text,"'stage18-demo-08','source-admission-08.json','source-admission-08.json.sig'}",
        "'stage18-demo-08','source-admission-08.json','source-admission-08.json.sig',\n"
        "    'stage18-demo-09','source-admission-09.json','source-admission-09.json.sig'}")
    anchor="    InvocationID='138e3e09454a455ca91498803a82ade1',ExecMainStatus='1')"
    return replace(text,anchor,anchor+"""

state09=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-09.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state09.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='dfa043625ff440cfa1c514e9583aa275',ExecMainStatus='1')
""")


Q15_VALIDATION="""
Q15_BOUNDARY_CASES="""+repr(Q15_CASES)+"""
SOFTWARE_LIBRARIES="""+repr(LIBRARIES)+"""


def verify_software_runtime(stage):
    directory=(stage/'software-runtime').resolve(strict=True)
    assert directory==stage/'software-runtime'
    info=directory.stat();assert info.st_uid==0 and not info.st_mode&0o022
    assert set(os.listdir(directory)) in (set(SOFTWARE_LIBRARIES),set(SOFTWARE_LIBRARIES)|{'LICENSE'})
    for name,row in SOFTWARE_LIBRARIES.items():
        path=directory/name;info=path.lstat();raw=path.read_bytes()
        assert path.resolve(strict=True)==path and path.is_file() and not path.is_symlink()
        assert info.st_uid==0 and not info.st_mode&0o022 and info.st_nlink==1
        assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    return dict(directory=str(directory),libraries=SOFTWARE_LIBRARIES,production_runtime_modified=False)


def verify_q15_boundary(record,fixture_record):
    output=record['stdout']+'\\n'+record['stderr']
    assert re.search(r'^\\[\\s*SKIPPED\\s*\\]',output,re.MULTILINE) is None
    counts=re.findall(r'^\\[  PASSED  \\] ([0-9]+) tests?\\.',output,re.MULTILINE)
    runs=re.findall(r'^\\[==========\\] ([0-9]+) tests? from .+ ran\\.',output,re.MULTILINE)
    assert len(counts)==len(runs)==1
    observed=int(counts[0]);assert observed==int(runs[0])==22
    expected=fixture_record.get('test_count')
    if expected is not None:assert type(expected) is int and expected>0 and observed==expected
    for case in Q15_BOUNDARY_CASES:
        pattern=r'^\\[       OK \\] '+re.escape(case)+r'(?: \\([^\\r\\n]*\\))?$'
        assert len(re.findall(pattern,output,re.MULTILINE))==1
    return dict(cases=list(Q15_BOUNDARY_CASES),passed_cases=list(Q15_BOUNDARY_CASES),test_count=observed,
        software_only=True,operational_window_started=False,hardware_qualification=False,scientific_measurements=0)


"""

RUNNER_READ="""
runner_image=(arguments.runner_image or stage/'cpu_prefetch_runner').resolve(strict=True)
runner_records=json.loads((source/constants.RUNNER_QUALIFIED).read_bytes())
assert set(runner_records)=={'cpu_prefetch_runner'}
runner_record=runner_records['cpu_prefetch_runner']
assert runner_record['qualification_source_revision']==arguments.runner_revision and runner_record['source_clean'] is True
assert runner_record['build_type']=='Release'
runner_raw=runner_image.read_bytes()
assert len(runner_raw)==runner_record['size_bytes'] and hashlib.sha256(runner_raw).hexdigest()==runner_record['sha256']
q15_fixture=(stage/'cpu_prefetch_q15_probe_tests').resolve(strict=True)
q15_records=json.loads((source/"""+repr(Q15_FIXTURE_MANIFEST)+""").read_bytes())
assert set(q15_records)=={'cpu_prefetch_q15_probe_tests'}
q15_record=q15_records['cpu_prefetch_q15_probe_tests']
assert q15_record['qualification_source_revision']==arguments.runner_revision and q15_record['source_clean'] is True
q15_raw=q15_fixture.read_bytes()
assert len(q15_raw)==q15_record['size_bytes'] and hashlib.sha256(q15_raw).hexdigest()==q15_record['sha256']
software_runtime_binding=verify_software_runtime(stage)
"""

text=constants(labels(runner_cli(base('qualify_stage18_operator'),True)))
text=replace(text,"parser=argparse.ArgumentParser(",Q15_VALIDATION+'parser=argparse.ArgumentParser(')
text=replace(text,'clock_records=json.loads(',RUNNER_READ+'\nclock_records=json.loads(')
text=replace(text,"for name in ('cpu_prefetch_runner',\n             'libcpu_prefetch_stage18_predictor_native.so'",
    "for name in ('libcpu_prefetch_stage18_predictor_native.so'")
text=replace(text,'codec_arguments=[]',
    "software_environment=dict(environment,LD_LIBRARY_PATH=software_runtime_binding['directory']+':'+environment['LD_LIBRARY_PATH'])\ncodec_arguments=[]")
text=replace(text,'assert len(commands)==36',"""assert len(commands)==36
for mode in ('normal','debug'):
    commands.append(('q15_boundary-'+mode,[str(q15_fixture),'--gtest_color=no'],mode))
assert len(commands)==38""")
start=text.index('inspection=');end=text.index('expected_labels=',start)
inspection="""import subprocess,json,sys,os
from pathlib import Path
runtime=Path(sys.argv[1]);software=Path(sys.argv[2]);paths=[Path(value) for value in sys.argv[3:]];rows=[]
for index,path in enumerate(paths):
 environment=dict(os.environ,LD_LIBRARY_PATH=str(software)+':'+str(runtime) if index>=3 else str(runtime))
 result=subprocess.run(['/usr/bin/ldd',str(path)],capture_output=True,text=True,check=True,timeout=10,env=environment)
 assert 'not found' not in result.stdout
 for name in ('libstdc++.so.6','libgcc_s.so.1'):assert name+' => '+str(runtime/name) in result.stdout
 if index>=3:
  for name in ('libgtest.so.1.17.0','libgtest_main.so.1.17.0'):assert name+' => '+str(software/name) in result.stdout
 rows.append(dict(image=str(path),loader=result.stdout,environment=environment['LD_LIBRARY_PATH'],software_fixture=index>=3))
print(json.dumps(dict(status='PRIVATE_RUNTIME_RESOLVED',rows=rows,qualification_authority=False)))"""
text=text[:start]+'inspection='+repr(inspection)+"\ncommands.append(('private-runtime-resolution',[sys.executable,'-S','-B','-c',inspection,\n"+\
    "    private+'/runtime',software_runtime_binding['directory'],str(stage/'cpu_prefetch_q15_clock_qualification_tool'),\n"+\
    "    str(runner_image),str(worker_image),str(publication_fixture),str(q15_fixture)],'normal'))\n"+text[end:]
text=replace(text,'assert len(commands)==39','assert len(commands)==41')
text=replace(text,'    settings=dict(environment)',
    "    settings=dict(software_environment if label in ('publication_thread-normal','publication_thread-debug','q15_boundary-normal','q15_boundary-debug') else environment)")
text=replace(text,'    records.append(record)',"""    if label in ('q15_boundary-normal','q15_boundary-debug'):
        try:record['q15_boundary_proof']=verify_q15_boundary(record,q15_record)
        except (ValueError,TypeError,KeyError,AssertionError) as error:
            record['returncode']=record['returncode'] or 1
            record['qualification_failure']='Required Q15 SOFTWARE boundary cases/counts absent, skipped or unsuccessful: '+str(error)
    records.append(record)""")
text=replace(text,'        worker_revision=arguments.worker_revision,worker_image=worker_record,worker_image_path=str(worker_image),',
    '        worker_revision=arguments.worker_revision,worker_image=worker_record,worker_image_path=str(worker_image),\n'
    '        runner_revision=arguments.runner_revision,runner_image=runner_record,runner_image_path=str(runner_image),\n'
    '        q15_fixture=q15_record,q15_fixture_path=str(q15_fixture),software_runtime=software_runtime_binding,')
save('qualify_stage18_operator',text)

text=constants(history(labels(runner_cli(base('install_stage18_operator'),True))))
text=replace(text,"parser=argparse.ArgumentParser(",Q15_VALIDATION+'parser=argparse.ArgumentParser(')
for old,new in (('default=39','default=41'),('expected_record_count==39','expected_record_count==41'),('len(set(arguments.expected_label))==39','len(set(arguments.expected_label))==41')):
    text=replace(text,old,new)
text=replace(text,'qualification_path=(arguments.qualified_report',
    "runner_image=(arguments.runner_image or stage/'cpu_prefetch_runner').resolve(strict=True)\nqualification_path=(arguments.qualified_report")
text=replace(text,"assert qualification['worker_revision']==arguments.worker_revision",
    "assert qualification['worker_revision']==arguments.worker_revision\n"
    "assert qualification['runner_revision']==arguments.runner_revision\n"
    "assert Path(qualification['runner_image_path']).resolve(strict=True)==runner_image\n"
    "software_runtime_binding=verify_software_runtime(stage)\nassert qualification['software_runtime']==software_runtime_binding")
text=replace(text,"assert 'corrected-clock-self-test' in arguments.expected_label", """q15_fixture=(stage/'cpu_prefetch_q15_probe_tests').resolve(strict=True)
q15_record=qualification['q15_fixture']
assert Path(qualification['q15_fixture_path']).resolve(strict=True)==q15_fixture
assert q15_record['qualification_source_revision']==arguments.runner_revision and q15_record['source_clean'] is True
raw=q15_fixture.read_bytes();assert len(raw)==q15_record['size_bytes'] and hashlib.sha256(raw).hexdigest()==q15_record['sha256']
q15_counts={}
for label in ('q15_boundary-normal','q15_boundary-debug'):
    record=next(row for row in qualification['records'] if row['label']==label)
    assert record['argv']==[str(q15_fixture),'--gtest_color=no']
    proof=verify_q15_boundary(record,q15_record);assert record['q15_boundary_proof']==proof
    q15_counts[label]=proof['test_count']
assert 'corrected-clock-self-test' in arguments.expected_label""")
text=replace(text,'assert len(images)==14',"""runner_name='cpu_prefetch_runner'
runner_records=json.loads((source/constants.RUNNER_QUALIFIED).read_bytes())
assert set(runner_records)=={runner_name} and runner_name in images
images[runner_name]=runner_records[runner_name]
assert images[runner_name]['build_type']=='Release' and qualification['runner_image']==images[runner_name]
q15_records=json.loads((source/"""+repr(Q15_FIXTURE_MANIFEST)+""").read_bytes())
assert set(q15_records)=={'cpu_prefetch_q15_probe_tests'} and q15_records['cpu_prefetch_q15_probe_tests']==q15_record
assert len(images)==14""")
text=replace(text,'origin=worker_image if name==worker_name else clock_image if name==clock_name',
    'origin=runner_image if name==runner_name else worker_image if name==worker_name else clock_image if name==clock_name')
text=replace(text,'(arguments.worker_revision if name==worker_name else clock_revision if name==clock_name else native_revision)',
    '(arguments.runner_revision if name==runner_name else arguments.worker_revision if name==worker_name else clock_revision if name==clock_name else native_revision)')
text=replace(text,'operator_revision=arguments.operator_revision,worker_revision=arguments.worker_revision,',
    'operator_revision=arguments.operator_revision,worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,')
text=replace(text,'helper._collection_stopped_attempt(predecessor,probe_deadline)',
    'helper._collection_stopped_attempt(predecessor,probe_deadline)\nhelper._q15_stopped_attempt(predecessor,probe_deadline)')
text=replace(text,'    +len(helper.COLLECTION_STOPPED_FILES)+5)==60',
    '    +len(helper.COLLECTION_STOPPED_FILES)+len(helper.Q15_STOPPED_FILES)+6)==70')
text=replace(text,'assert len(expected_bindings)==39+len(helper.COLLECTION_STOPPED_FILES)+1==60',
    "expected_bindings|={'q15stopped09-reservation'}|{'q15stopped09/'+name for name in helper.Q15_STOPPED_FILES}\nassert len(expected_bindings)==70")
text=replace(text,'assert helper.WORKER_REVISION==arguments.worker_revision and helper.WORKER_QUALIFIED==constants.WORKER_QUALIFIED',
    'assert helper.WORKER_REVISION==arguments.worker_revision and helper.WORKER_QUALIFIED==constants.WORKER_QUALIFIED\n'
    'assert helper.RUNNER_REVISION==arguments.runner_revision and helper.RUNNER_QUALIFIED==constants.RUNNER_QUALIFIED\n'
    'assert helper.Q15_STOPPED_ATTEMPT==constants.Q15_STOPPED_ATTEMPT')
text=replace(text,"str(data/'stage18-demo-08')],", "str(data/'stage18-demo-08'),str(data/'stage18-demo-09')],")
text=replace(text,"    predecessor_invocation='138e3e09454a455ca91498803a82ade1',status='INSTALLED_NOT_STARTED',",
    "    stopped08_invocation='138e3e09454a455ca91498803a82ade1',\n"
    "    predecessor_invocation='dfa043625ff440cfa1c514e9583aa275',status='INSTALLED_NOT_STARTED',")
text=replace(text,'    worker_revision=arguments.worker_revision,worker_image=images[worker_name],',
    '    worker_revision=arguments.worker_revision,worker_image=images[worker_name],\n'
    '    runner_revision=arguments.runner_revision,runner_image=images[runner_name],\n'
    '    q15_fixture=q15_record,q15_boundary_cases=list(Q15_BOUNDARY_CASES),q15_boundary_test_counts=q15_counts,software_runtime=software_runtime_binding,')
save('install_stage18_operator',text)

for name in ('arm_stage18_restart','start_stage18_service'):
    text=history(runner_cli(base(name)))
    text=replace(text,"assert installation['predecessor_invocation']=='138e3e09454a455ca91498803a82ade1'",
        "assert installation['predecessor_invocation']=='dfa043625ff440cfa1c514e9583aa275'\n"
        "assert installation['stopped08_invocation']=='138e3e09454a455ca91498803a82ade1'")
    text=replace(text,"assert installation['worker_revision']==arguments.worker_revision",
        "assert installation['worker_revision']==arguments.worker_revision\n"
        "assert installation['runner_revision']==arguments.runner_revision\n"
        "assert installation['runner_image']['qualification_source_revision']==arguments.runner_revision and installation['runner_image']['source_clean'] is True")
    if name=='arm_stage18_restart':
        text=labels(text)
        text=replace(text,"parser=argparse.ArgumentParser(",'Q15_BOUNDARY_CASES='+repr(Q15_CASES)+'\n\nparser=argparse.ArgumentParser(')
        text=replace(text,"assert installation['qualification_record_count']==39",
            "assert installation['qualification_record_count']==41\n"
            "assert installation['q15_boundary_cases']==list(Q15_BOUNDARY_CASES)\n"
            "assert set(installation['q15_boundary_test_counts'])=={'q15_boundary-normal','q15_boundary-debug'}\n"
            "assert all(type(count) is int and count>=len(Q15_BOUNDARY_CASES) for count in installation['q15_boundary_test_counts'].values())\n"
            "assert installation['q15_fixture']['qualification_source_revision']==arguments.runner_revision and installation['q15_fixture']['source_clean'] is True")
        text=replace(text,"assert protected_profile['worker_revision']==arguments.worker_revision",
            "assert protected_profile['worker_revision']==arguments.worker_revision\nassert protected_profile['runner_revision']==arguments.runner_revision")
        text=replace(text,"    assert receipt['worker_revision']==arguments.worker_revision",
            "    assert receipt['worker_revision']==arguments.worker_revision\n    assert receipt['runner_revision']==arguments.runner_revision")
        text=replace(text,'clock_revision=installation[\'clock_revision\'],worker_revision=arguments.worker_revision,',
            'clock_revision=installation[\'clock_revision\'],worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,')
    else:
        text=replace(text,"assert profile['worker_revision']==arguments.worker_revision",
            "assert profile['worker_revision']==arguments.worker_revision\nassert profile['runner_revision']==arguments.runner_revision")
        text=replace(text,"    assert armed['worker_revision']==arguments.worker_revision",
            "    assert armed['worker_revision']==arguments.worker_revision\n    assert armed['runner_revision']==arguments.runner_revision")
        text=text.replace('worker_revision=arguments.worker_revision,','worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision,')
        text=replace(text,'worker_revision=arguments.worker_revision)','worker_revision=arguments.worker_revision,runner_revision=arguments.runner_revision)')
    save(name,text)

text=base('check_stage18_service')
digests=[n.value for n in ast.walk(ast.parse(text)) if isinstance(n,ast.Constant) and isinstance(n.value,str)
         and len(n.value)==64 and all(c in '0123456789abcdef' for c in n.value)]
assert len(digests)==1
text=replace(text,digests[0],hashlib.sha256((OUT/'start_stage18_service_d527.py').read_bytes()).hexdigest())
save('check_stage18_service',text)
text=runner_cli(base('capture_stage18_restart'))
text=replace(text,"assert started['worker_revision']==installation['worker_revision']==arguments.worker_revision",
    "assert started['worker_revision']==installation['worker_revision']==arguments.worker_revision\n"
    "assert started['runner_revision']==installation['runner_revision']==arguments.runner_revision")
text=replace(text,"    worker_revision=installation['worker_revision'],worker_image=installation['worker_image'],",
    "    worker_revision=installation['worker_revision'],worker_image=installation['worker_image'],\n"
    "    runner_revision=installation['runner_revision'],runner_image=installation['runner_image'],")
save('capture_stage18_restart',text)

parts=('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources','clocks','q15_session','clock_policy','execution','finalization','family')
label_list=[part+'-'+mode for mode in ('normal','debug') for part in parts]+[
    'legacy_clock_policy-normal','legacy_clock_policy-debug','native_prestart-normal','native_prestart-debug',
    'publication_thread-normal','publication_thread-debug','q15_boundary-normal','q15_boundary-debug',
    'protocol','corrected-clock-self-test','private-runtime-resolution']
rows=[]
for name in NAMES:
    p=OUT/(name+'_d527.py');rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),syntax='COMPILED_ONLY'))
report=dict(status='FROZEN_SCRIPT_CONTRACT_SYNTAX_PASSED_FINAL_BINDING_REVIEW_REQUIRED',contract_frozen=True,deployment_script_enabled=True,
    scripts=rows,bases=BASE_ROWS,qualification_labels=label_list,qualification_record_count=41,
    q15_boundary_cases=Q15_CASES,q15_expected_total=22,q15_total_rule='observed PASSED and full run counts both22, confirmed by Main; manifest test_count agrees if supplied; all6 named cases OK; no SKIPPED',
    runner_revision='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84',runner_manifest=RUNNER_MANIFEST,q15_fixture_manifest=Q15_FIXTURE_MANIFEST,
    q15_fixture='cpu_prefetch_q15_probe_tests',worker_revision='e203ea50b2b475f831911168fbb108dedf3e3bc5',
    clock_revision='5f7b1e85ad48479f8b148b472c5920dda9db7e52',native_revision='aaac33b769c525698e450766a400c70fc6b21815',
    production_images=dict(total=14,legacy_aaac=11,worker_N9=1,clock_5f=1,runner_new=1),
    stopped09_invocation='dfa043625ff440cfa1c514e9583aa275',q15_stopped_files=PINS['files'],q15_stopped_reservation_sha256=PINS['reservation_sha256'],
    q15_pins_source=str(PIN_PATH),q15_pins_source_sha256=hashlib.sha256(PIN_PATH.read_bytes()).hexdigest(),historical_epochs=70,
    software_runtime_libraries=LIBRARIES,software_runtime_provenance=str(RUNTIME_SOURCE),
    software_ld_scope=['publication_thread-normal','publication_thread-debug','q15_boundary-normal','q15_boundary-debug','software fixture ldd rows only'],
    required_runtime_inputs=['Actual runner Release image/qualified manifest for supplied sealed revision','Actual Q15 probe fixture and its separate qualified software-fixtures manifest',
        'Staged software-runtime with the two recorded GTest libraries','Final clean operator archive and external digests','Stand41 SOFTWARE checks, root70-epoch capsule verification, actual no-Window admission and complete ETA through Main'],
    old_static_suite_run=False,git_used=False,native_execution=False,stand_actions=False,ssh_used=False,tracked_source_edited=False)
(OUT/'stage18_runtime10_review.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
(OUT/'stage18_runtime10_qualification_labels.json').write_text(json.dumps(label_list,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],compiled_scripts=6,labels=len(label_list),historical_epochs=70,q15_required_cases=len(Q15_CASES),q15_expected_total=22,old_checks_run=False)))
