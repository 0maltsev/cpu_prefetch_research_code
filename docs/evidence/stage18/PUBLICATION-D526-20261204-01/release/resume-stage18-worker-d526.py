import importlib.util,json,shutil,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('release_d526','/tmp/build-stage18-worker-d526.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
revision='e203ea50b2b475f831911168fbb108dedf3e3bc5'
m.COMMANDS=json.loads((m.EVIDENCE/'commands.json').read_bytes())
assert m.COMMANDS[-1]['name']=='actual-worker-s180_codegen' and m.COMMANDS[-1]['exit_code']==124
shutil.copy2(__file__,m.EVIDENCE/'resume-stage18-worker-d526.py')
m.check_clean('resume-before',revision)
image=m.BUILD/'cpu_prefetch_stage18_worker'
m.run('actual-worker-s180-extended',['/usr/bin/python3.14','-B',m.SOURCE/'tools/check_s180_codegen.py','--binary',image,
    '--source-root',m.SOURCE,'--output',m.BUILD/'stage18_worker_s180_codegen_report.json','--gnu-objdump','/usr/bin/objdump',
    '--llvm-objdump',m.PREFIX/'bin/llvm-objdump'],timeout_seconds=360)
m.run('actual-worker-binding-regressions',['/usr/bin/python3.14','-B',m.SOURCE/'tests/test_stage17_s180_codegen.py',
    '--report',m.BUILD/'stage18_worker_s180_codegen_report.json','--binary',image,'--source-root',m.SOURCE],timeout_seconds=120)
metadata=json.loads((m.BUILD/'generated/version_metadata.json').read_bytes())
assert metadata['source_revision']==revision and metadata['source_dirty'] is False
assert metadata['compiler']==dict(id='GNU',version='16.1.1') and metadata['build_type']=='Release'
reports={}
for path in sorted(m.BUILD.glob('*codegen_report.json')):
    value=json.loads(path.read_bytes());assert value['status']=='PASS',path.name
    reports[path.name]=dict(sha256=m.sha256(path),status=value['status']);shutil.copy2(path,m.EVIDENCE/path.name)
assert len(reports)>=15,len(reports)
for name in ('CMakeCache.txt','compile_commands.json','generated/version_metadata.json'):
    shutil.copy2(m.BUILD/name,m.EVIDENCE/Path(name).name)
worker_record=dict(size_bytes=image.stat().st_size,sha256=m.sha256(image),qualification_source_revision=revision,source_clean=True,
    build_type='Release',compiler=metadata['compiler'])
fixture=m.BUILD/'cpu_prefetch_stage18_native_session_tests'
fixture_record=dict(size_bytes=fixture.stat().st_size,sha256=m.sha256(fixture),qualification_source_revision=revision,source_clean=True,
    build_type='Release',compiler=metadata['compiler'])
m.write_json(m.EVIDENCE/'worker-image.json',{'cpu_prefetch_stage18_worker':worker_record})
m.write_json(m.EVIDENCE/'software-fixtures.json',{'cpu_prefetch_stage18_native_session_tests':fixture_record})
m.check_clean('after',revision)
import xml.etree.ElementTree as ET
worker_tests=ET.parse(m.EVIDENCE/'worker-publication-tests.xml').getroot()
m.write_json(m.EVIDENCE/'results.json',dict(status='CLEAN_RELEASE_WORKER_AND_PUBLICATION_VERIFIED',source_revision=revision,
    source_clean=True,worker_image=worker_record,publication_fixture=fixture_record,sink_tests=29,publication_thread_cases=3,
    worker_publication_tests=int(worker_tests.attrib['tests']),strict_codegen_reports=reports,measurements=0,
    hardware_qualification=False,operational_window_started=False,prior_tool_timeout_preserved=True))
print(json.dumps(dict(status='CLEAN_RELEASE_WORKER_AND_PUBLICATION_VERIFIED',worker=worker_record,fixture=fixture_record)),flush=True)
