from pathlib import Path
import hashlib,json
p=Path('/tmp/qualify_stage18_operator_d526.py');s=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='b700282418efeac39ac508e008c3a8f19f6226520eec69f7d23c9b6f1277397d'
libs={}
for name in ['libgtest.so.1.17.0','libgtest_main.so.1.17.0']:
 q=Path('build/ext007-toolchain-20261101/root/usr/lib')/name
 libs[name]={'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'size_bytes':q.stat().st_size}
s=s.replace("assert not os.path.lexists(stage/'results-qualified.json')",'''initial_raw=(stage/'results-qualified.json').read_bytes()
initial=json.loads(initial_raw)
assert len(initial['records'])==35 and all(r['returncode']==0 for r in initial['records'][:34])
failed=initial['records'][-1]
assert failed['label']=='publication_thread-normal' and failed['returncode']==1
assert 'libgtest_main.so.1.17.0: cannot open shared object file' in failed['stderr']
backup=stage/'results-initial-missing-gtest.json'
with backup.open('xb') as f:f.write(initial_raw);f.flush();os.fsync(f.fileno())''')
a=s.index("source=stage/'source';source.mkdir(mode=0o755)");b=s.index('\nconstants_spec=',a)
s=s[:a]+'''source=stage/'source'
with tarfile.open(archive) as transport:
    assert transport.pax_headers.get('comment')==revision
    members=transport.getmembers()
    assert 0<len(members)<20000 and sum(m.size for m in members)<1024**3
    for member in members:
        assert member.isdir() or member.isreg()
        assert not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
        path=source/member.name
        assert not path.is_symlink() and path.stat().st_uid==0 and not path.stat().st_mode&0o022
        if member.isreg():assert path.read_bytes()==transport.extractfile(member).read()
        else:assert path.is_dir()
''' +s[b:]
replacement='''assert initial['operator_revision']==revision and initial['source_archive_sha256']==archive_sha
assert initial['clock_revision']==clock_revision and initial['worker_revision']==arguments.worker_revision
assert initial['worker_image']==worker_record and initial['publication_fixture']==publication_record
assert [r['label'] for r in initial['records'][:34]]==expected_labels[:34]
assert [r['argv'] for r in initial['records'][:34]]==[c[1] for c in commands[:34]]
software_runtime=stage/'software-runtime'
libraries=LIBRARIES
assert set(os.listdir(software_runtime))==set(libraries)|{'LICENSE'}
for name,binding in libraries.items():
    p=software_runtime/name;raw=p.read_bytes()
    assert p.stat().st_uid==0 and not p.stat().st_mode&0o022 and not p.is_symlink()
    assert len(raw)==binding['size_bytes'] and hashlib.sha256(raw).hexdigest()==binding['sha256']
software_environment=dict(environment,LD_LIBRARY_PATH=str(software_runtime)+':'+environment['LD_LIBRARY_PATH'])
loader=subprocess.run(['/usr/bin/ldd',str(publication_fixture)],capture_output=True,text=True,env=software_environment,check=True,timeout=10)
assert 'not found' not in loader.stdout
for name in libraries:assert name+' => '+str(software_runtime/name) in loader.stdout
continuation=dict(status='SOFTWARE_DEPENDENCY_REPAIR_ONLY',initial_report_sha256=hashlib.sha256(initial_raw).hexdigest(),
    retained_successful_records=34,failed_label=failed['label'],libraries=libraries,library_directory=str(software_runtime),
    resume_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),loader=loader.stdout,
    production_changed=False,experiment_restarted=False,operational_window_started=False)
with (stage/'software-dependency-continuation.json').open('x') as f:json.dump(continuation,f,sort_keys=True,indent=2);f.flush();os.fsync(f.fileno())
records=initial['records'][:34]
for label,command,mode in commands[34:]:'''.replace('LIBRARIES',repr(libs))
s=s.replace('records=[]\nfor label,command,mode in commands:',replacement)
s=s.replace('    settings=dict(environment)','    settings=dict(software_environment if label in (\'publication_thread-normal\',\'publication_thread-debug\',\'private-runtime-resolution\') else environment)')
s=s.replace('    records.append(record)','    records.append(record)\n    record[\'software_dependency_continuation_sha256\']=hashlib.sha256((stage/\'software-dependency-continuation.json\').read_bytes()).hexdigest()')
s=s.replace('report=dict(operator_revision=revision,','report=dict(software_dependency_continuation=continuation,operator_revision=revision,')
Path('/tmp/resume_stage18_software_d526.py').write_text(s)
compile(s,'resume_stage18_software_d526.py','exec')
print(json.dumps(libs))
