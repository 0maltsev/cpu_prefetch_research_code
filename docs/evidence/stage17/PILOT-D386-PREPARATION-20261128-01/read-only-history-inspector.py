from pathlib import Path
import datetime, hashlib, importlib.util, json, os, stat, time
package=Path('/opt/cpu-prefetch-s180-service-11')
spec=importlib.util.spec_from_file_location('qualified_s180_service',package/'stage17_s180_service_v1.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
profile,execution,_=service.authenticate('5f2b04f3d6d0568721cc802e69db3e907d1ceb7a8df1b3f549dbcec4346394da')
root=execution.ROOT;program=execution.PROGRAM
family='bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6'
deadline=time.monotonic_ns()+120*10**9
def bound(path,document=False):
    with execution.archive.open_regular(path) as stream:
        before=execution.archive.file_stamp(os.fstat(stream.fileno()));raw=stream.read(16*1024**2+1)
        assert len(raw)<=16*1024**2 and before==execution.archive.file_stamp(os.fstat(stream.fileno()))
    st=path.stat(follow_symlinks=False)
    assert stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not st.st_mode&0o022
    row=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),uid=st.st_uid,gid=st.st_gid)
    if document:row['document']=json.loads(raw)
    return row
limits=execution.custody.CustodyLimits(16*1024**2,200000,300000,2*1024**2,deadline)
scope=bound(program/'scope.json')['sha256']
with execution.stores.ProgramStore(program,scope_sha256=scope,family_id=family,ext009_resolution_sha256=None,limits=limits) as store:
    assert store._sequence==93198 and store._previous=='2e30989b9f17da40cac164bc9888d5e741122dec03a7ae42af2606ab13d5ec9e'
    assert not store._capture_pending and all(r['kind']=='RELEASED' for r in store._states.values())
    extensions=sorted(k for k,v in store._families.items() if v.get('storage_extension') is not None)
    assert len(extensions)==8 and family in extensions
    records={}
    for ref in store._record_bindings[79951:]:
        records[ref.file_name]=dict(size_bytes=ref.size_bytes,sha256=ref.sha256)
    first=store.read_verified_record(store._record_bindings[79951]);assert first['kind']=='FAMILY' and first['payload']['family_id']==family
    states={k:v for k,v in store._states.items() if k.startswith(family+':')}
    assert len(states)==179*8
    working=program/'working'/family;working_files={p.name:bound(p) for p in sorted(working.iterdir())}
    assert not (working/'s180-session-result.json').exists()
    assert sum(name.endswith('-checkpoint.json') for name in working_files)==179
    assert sum(name.endswith('-archive-custody.json') for name in working_files)==179
    assert sum(name.endswith('-attempt.json') for name in working_files)==179
    names={p.name for p in (program/'metadata').iterdir() if family in p.name}
    archives=[]
    for ordinal in range(179):
        base=f's180-e{ordinal}'
        checkpoint=json.loads((working/(base+'-checkpoint.json')).read_bytes())
        custody=json.loads((working/(base+'-archive-custody.json')).read_bytes())
        parent_name=f's180-parent-{family}-e{ordinal}.json'
        parent=json.loads((program/'metadata'/parent_name).read_bytes())
        assert checkpoint['native_complete'] is True and len(checkpoint['artifacts'])==8
        assert custody['status']==parent['status']=='ARCHIVED_AND_RELEASED'
        assert custody['execution_ordinal']==parent['execution_ordinal']==ordinal
        assert custody['plan_sha256']==parent['plan_sha256']==family
        assert parent['checkpoint']['sha256']==working_files[base+'-checkpoint.json']['sha256']
        assert parent['custody_receipt']['sha256']==working_files[base+'-archive-custody.json']['sha256']
        names.add('checkpoint-'+parent['checkpoint']['sha256']+'.json')
        for artifact in custody['artifacts']:
            name=artifact['archive_name'];path=program/'archives'/name;st=path.stat(follow_symlinks=False)
            assert stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_uid==0 and not st.st_mode&0o022
            assert st.st_size==artifact['physical']['size_bytes']
            archives.append(dict(path=str(path),device=st.st_dev,inode=st.st_ino,size_bytes=st.st_size,
                mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns,nlink=st.st_nlink,uid=st.st_uid,gid=st.st_gid,mode=st.st_mode&0o777))
            names.add(hashlib.sha256(artifact['artifact_id'].encode()).hexdigest()+'.encoder-result.json')
    metadata={name:bound(program/'metadata'/name,document=name in (f's180-launch-terminal-{family}.json',f's180-extension-{family}.json',f's180-reservation-{family}.json',f's180-admission-{family}.json')) for name in sorted(names)}
    terminal=metadata[f's180-launch-terminal-{family}.json']['document']
    assert terminal['status']=='STOPPED' and terminal['acknowledged_captures']==178
    assert terminal['failure']=='original archive deadline expired before acknowledgement' and terminal['automatic_retries']==0
    programme=dict(ledger_sequence=store._sequence,ledger_tip=dict(file_name=store._record_bindings[-1].file_name,size_bytes=store._record_bindings[-1].size_bytes,sha256=store._previous),
        family_record=store._families[family],family_record_binding=dict(file_name=store._record_bindings[79951].file_name,**records[store._record_bindings[79951].file_name]),
        family_ids=extensions,ledger_records=records,metadata=metadata,working_files=working_files,archive_epochs=archives,
        family_states_sha256=hashlib.sha256(execution.archive.canonical(states)).hexdigest(),family_states_count=len(states),
        no_pending_custody=True,all_states_released=True)
files={}
for path in sorted(root.rglob('*')):
    if not path.is_file() or path.suffix not in ('.json','.sig'):continue
    relative=str(path.relative_to(root))
    if path.stat().st_size>262144:continue
    files[relative]=bound(path,document=path.suffix=='.json')
unit=dict(row.split('=',1) for row in execution.compaction._systemctl('show','cpu-prefetch-s180-operator-11.service',
    '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',deadline=deadline).splitlines())
assert unit['InvocationID']=='5e74c3263ed9441295d0e4dd50946cb8' and unit['MainPID']==unit['ControlPID']==unit['NRestarts']=='0'
assert unit['ActiveState']=='failed' and 'status=0' in unit['ExecStopPost']
print(json.dumps(dict(schema_version='cpu-prefetch-stage17-d386-preserved-d385/1',family=family,unit=unit,
    observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,
    owner=bound(root/'compaction/owner.json'),source_plan=bound(root/'source-author/plan.json'),programme=programme,
    raw_payload_bytes_read=0,measurements_added=0,execution_authority=False),sort_keys=True,separators=(',',':')))
