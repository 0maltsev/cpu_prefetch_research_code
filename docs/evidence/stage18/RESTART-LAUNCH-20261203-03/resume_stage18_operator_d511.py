import argparse
import ast
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

parser=argparse.ArgumentParser(description='Authenticate installed runtime03 and resume only the pinned installer tail.')
parser.add_argument('--stage',type=Path,default=Path('/home/omaltsev/stage18-software-preparation/operator-d511-20261203-03'))
parser.add_argument('--installer',type=Path,default=Path('/tmp/install_stage18_operator_d511.py'))
parser.add_argument('--failed-log',type=Path)
arguments=parser.parse_args()
assert os.getresuid()==(0,0,0) and not sys.flags.optimize
sys.dont_write_bytecode=True
stage=arguments.stage.resolve(strict=True)
installer=arguments.installer.resolve(strict=True)
operator_revision='bb118e2fbf3194e9636cd716f181a4b805f3a7c2'
installer_sha='b37991e697234d592b3a2ab24e80ceb7259566f49681754ac96213372c37f08b'
archive_sha='552d4c4a56f3b5e71262fd1225b4d8a5d4e6d9ed0ffdf2fcdf8ddf1fda0151e4'
qualification_sha='13f8ed6aae035f0fad20ecd5b18e33f3a7871961a40556a9112f5b5e311055f2'
profile_sha='4d8e84881d19cb8cbf1bb333d0898d90fba23dedeabfc13ac7c89e99df85a3a4'
package=Path('/opt/cpu-prefetch-stage18-demo-03')
source=package/'source'
native=package/'native'
recovery=Path('/run/cpu-prefetch-stage18-demo-operator-03')
unit_root=Path('/run/systemd/system')
operator='cpu-prefetch-stage18-demo-operator-03.service'
observer='cpu-prefetch-stage18-demo-exit-03.service'
native_revision='aaac33b769c525698e450766a400c70fc6b21815'
clock_revision='cf72a2892db7b4cf423ada9d593c7b8004e4631c'
clock_name='cpu_prefetch_q15_clock_qualification_tool'
interpreter=Path('/usr/bin/python3.14')
entry=package/'stage18_demo_service_v1.py'
data=Path('/var/lib/cpu-prefetch-stage18')
expected_data={'admission.lock','source-admission-01.json','source-admission-01.json.sig','stage18-demo-01',
               'source-admission-02.json','source-admission-02.json.sig','stage18-demo-02'}
raw_installer=installer.read_bytes()
assert hashlib.sha256(raw_installer).hexdigest()==installer_sha
installer_tree=ast.parse(raw_installer,filename=str(installer))
helpers=[node for node in installer_tree.body if isinstance(node,ast.FunctionDef) and node.name in ('sha','write')]
assert len(helpers)==2
exec(compile(ast.Module(body=helpers,type_ignores=[]),str(installer)+':helpers','exec'),globals())
archive=stage/'source.tar.gz'
assert archive.stat().st_size==67315858 and sha(archive)==archive_sha
qualification_path=stage/'results-qualified.json'
assert sha(qualification_path)==qualification_sha
qualification_info=qualification_path.stat(follow_symlinks=False)
assert qualification_info.st_uid==0 and qualification_info.st_nlink==1 and not qualification_info.st_mode&0o022
qualification=json.loads(qualification_path.read_bytes())
assert qualification['operator_revision']==operator_revision and qualification['source_archive_sha256']==archive_sha
assert len(qualification['records'])==20 and all(row['returncode']==0 for row in qualification['records'])
expected_labels={part+'-'+mode for mode in ('normal','debug') for part in
    ('isolation','namespace','service_admission','service_plan','q15_authority','platform','exit','service','retained_sources')}
assert {row['label'] for row in qualification['records']}==expected_labels|{'protocol','corrected-clock-self-test'}
assert qualification['scientific_measurements']==0 and qualification['operational_window_started'] is False
assert qualification['source_bank_generated'] is False and qualification['hardware_qualification'] is False
assert qualification['production_start_grant'] is False
assert set(os.listdir(data))==expected_data
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
assert Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
state=subprocess.run(['/usr/bin/systemctl','show','cpu-prefetch-stage18-demo-operator-02.service',
    '--property=MainPID,ControlPID,ActiveState,InvocationID,ExecMainStatus'],capture_output=True,text=True,check=True,timeout=30).stdout
assert dict(line.split('=',1) for line in state.splitlines())==dict(MainPID='0',ControlPID='0',ActiveState='failed',
    InvocationID='7cfb937a7db14c278ae12fe5ea2e195e',ExecMainStatus='1')
for target in (recovery,unit_root/operator,unit_root/observer,data/'stage18-demo-03',
               data/'source-admission-03.json',data/'source-admission-03.json.sig',
               stage/'installation.json',stage/'retained-predecessor-readonly.json',stage/'resume-bootstrap.json'):
    assert not os.path.lexists(target),str(target)
failed_log=(arguments.failed_log or stage/'install.log').resolve(strict=True)
failed_log_info=failed_log.stat(follow_symlinks=False)
failed_log_sha=sha(failed_log)
profile_raw=(package/'profile.json').read_bytes()
assert hashlib.sha256(profile_raw).hexdigest()==profile_sha
profile=json.loads(profile_raw)
assert profile['operator_revision']==operator_revision and profile['native_revision']==native_revision
files=profile['files']
assert len(files)==10284
spec=importlib.util.spec_from_file_location('_fixed_entry',entry)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
helper=module._load_admission()
helper.authenticate(profile_sha,'check')
assert helper.CLOCK_REVISION==clock_revision and helper.NATIVE_REVISION==native_revision
images=json.loads((native/'manifest/package-images.json').read_bytes())
assert len(images)==14 and images[clock_name]['qualification_source_revision']==clock_revision
assert all(row['source_clean'] is True and row['qualification_source_revision']==
    (clock_revision if name==clock_name else native_revision) for name,row in images.items())
private_python=str(package/'python')
assert (package/'python/jsonschema/__init__.py').is_file()
sys.path.insert(0,private_python)
importlib.invalidate_caches()
assert sys.path_importer_cache.get(private_python,'NOT_CACHED') is not None
marker=b'module._activate_source();components=module._components()\n'
assert raw_installer.count(marker)==1
tail=raw_installer[raw_installer.index(marker):]
arguments=SimpleNamespace(operator_revision=operator_revision,archive_sha256=archive_sha,qualification_sha256=qualification_sha)
resume=dict(installer_sha256=installer_sha,operator_revision=operator_revision,source_archive_sha256=archive_sha,
    qualification_sha256=qualification_sha,profile_sha256=profile_sha,profile_file_count=len(files),
    original_failure_log=dict(path=str(failed_log),sha256=failed_log_sha,size_bytes=failed_log_info.st_size),
    resumed_at='module._activate_source()',source_bank_generated=False,hardware_qualification=False,
    operational_window_started=False,production_start_grant=False)
try:
    exec(compile(tail,str(installer)+':original-tail','exec'),globals())
except BaseException as error:
    resume.update(status='BOOTSTRAP_RESUME_STOPPED',error=str(error)[:4096])
    raise
else:
    resume['status']='BOOTSTRAP_RESUMED_INSTALLED_NOT_STARTED'
finally:
    current_log_info=failed_log.stat(follow_symlinks=False)
    assert sha(failed_log)==failed_log_sha
    assert all(getattr(current_log_info,field)==getattr(failed_log_info,field) for field in
        ('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    write(stage/'resume-bootstrap.json',(json.dumps(resume,sort_keys=True,indent=2)+'\n').encode(),0o600)
