from pathlib import Path
import importlib.util,time,json,resource,hashlib,datetime,types,os,subprocess,fcntl,stat,sys
SOURCE='"""D384: once-only cold custody completion for the stopped D383 checkpoint.\n\nThis grants no measurement, live-owner reconstruction, native ACK or retry.\nThe caller authenticates the original stopped/restored service, original profile,\nexplicit owner instruction and a fresh finite administrative recovery deadline.\n"""\nfrom dataclasses import asdict\nimport hashlib\n\nimport stage17_formal_archive_v1 as archive\nimport stage17_formal_archive_custody_v1 as custody\nimport stage17_s180_archive_broker_v1 as broker\nfrom stage17_formal_archive_jobs_v1 import build_capture_jobs\n\nFAMILY = \'8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d\'\nCHECKPOINT = \'ee58852078116658aca7c6be3a2718fc8076848e99019bd6592189d5e7d0ca53\'\nSEQUENCE = 79889\nTIP = \'441346e85a636137f37a66189f50cff4fc17b2dcc5cea8defccac8524c56f809\'\n\n\ndef require(condition, message):\n    if not condition:\n        raise custody.CustodyError(\'S180 stopped custody recovery: \' + message)\n\n\ndef recover(*, store, checkpoint, request, engine, confirm_stopped):\n    """Continue only PUBLISHED first artifact + seven SOURCE_BOUND artifacts.\n\n    Every original readback, durable publication, quota check, working-copy\n    release and final receipt remains required. No interrupted recovery is\n    automatically adopted. All mutation follows an exclusive durable intent.\n    """\n    require(callable(confirm_stopped), \'qualified stopped-owner verifier required\')\n    require(confirm_stopped() is None, \'stopped-owner verifier must raise on failure\')\n    require(store.family_id == FAMILY and checkpoint.sha256 == CHECKPOINT,\n            \'only the exact failed original checkpoint is eligible\')\n    require(store._sequence == SEQUENCE and store._previous == TIP,\n            \'original pending ledger tip changed\')\n    require(store._capture_pending == {(FAMILY, CHECKPOINT)}, \'different pending custody\')\n    require(hashlib.sha256(archive.canonical(request[\'plan\'])).hexdigest() == FAMILY,\n            \'original failed plan differs\')\n    reservation, _ = store.inspect_reservation()\n    require(reservation[\'family_id\'] == FAMILY, \'original directory reservation differs\')\n    binding = store._families[FAMILY]\n    store._family_identity = (binding[\'device\'], binding[\'inode\'])\n    store._family_scope_fields()\n    raw = store._read_bound(store.working / checkpoint.file_name,\n                            checkpoint.binding(), store.limits.max_checkpoint_bytes)\n    retained = \'checkpoint-\' + CHECKPOINT + \'.json\'\n    require(store._read_bound(store.root / \'metadata\' / retained,\n                             checkpoint.binding(), store.limits.max_checkpoint_bytes) == raw,\n            \'retained and native checkpoint differ\')\n    document = archive.parse_json(raw)\n    require(document[\'execution_ordinal\'] == 0 and document[\'native_complete\'] is True,\n            \'only the complete first checkpoint is eligible\')\n    capture = broker.capture_contract(request, 0)\n    sources, jobs = build_capture_jobs(store=store, action=\'S180\', capture=capture,\n        document=document, profile=engine.profile, storage=request[\'plan\'][\'storage\'],\n        maximum_capture_bytes=request[\'plan\'][\'captures\'][0][\'execution_budget\'][\'max_output_bytes\'],\n        deadline_ns=engine.limits.final_deadline_ns, verify_quiescence=confirm_stopped)\n    require(len(sources) == len(jobs) == 8, \'all eight original artifacts required\')\n    expected = {s.artifact_id for s in sources}\n    require({k for k in store._states if k.startswith(FAMILY + \':\')} == expected,\n            \'original artifact state inventory differs\')\n    for ordinal, source in enumerate(sources):\n        state = store._states[source.artifact_id]\n        require(state[\'kind\'] == (\'PUBLISHED\' if ordinal == 0 else \'SOURCE_BOUND\'),\n                \'original partial state changed\')\n        require(state[\'payload\'][\'source\'] == asdict(source)\n                and state[\'payload\'][\'checkpoint_sha256\'] == CHECKPOINT,\n                \'original ledger source binding differs\')\n    def verified(document_now, sources_now):\n        require(confirm_stopped() is None, \'stopped-owner verifier returned a value\')\n        require(archive.canonical(document_now) == raw and tuple(sources_now) == tuple(sources),\n                \'original checkpoint or source inventory changed\')\n        broker.contract.require_private_cleanup_for_codec(document_now[\'native_result_after_private_cleanup\'])\n        broker.contract.validate_checkpoint(document_now, plan_sha256=FAMILY,\n            program_scope_sha256=store.scope_sha256, session_id=request[\'session_id\'],\n            ordinal=0, sources=sources_now)\n    store._checkpoint = (checkpoint, retained, document)\n    store._sources = {s.artifact_id: s for s in sources}\n    store._verify_checkpoint = verified\n    store._quiescent()\n    intent_name = \'s180-d384-custody-recovery-intent-\' + FAMILY + \'.json\'\n    intent = store.retain_metadata(intent_name, archive.canonical(dict(\n        schema_version=\'cpu-prefetch-stage17-s180-stopped-custody-recovery-intent/1\',\n        family_id=FAMILY, checkpoint=asdict(checkpoint), original_tip=TIP,\n        deadline_monotonic_ns=engine.limits.final_deadline_ns,\n        original_profile_sha256=engine.profile.decoder.implementation_profile_sha256,\n        native_ack_authorized=False, measurement_authority=False, automatic_retry=False)))\n    store.append(\'RECOVERY\', None, dict(operation=\'D384_COMPLETE_FAILED_CAPTURE_CUSTODY_ONLY\',\n        family_id=FAMILY, intent=asdict(intent), checkpoint_sha256=CHECKPOINT))\n    for source, job in zip(sources, jobs, strict=True):\n        if store._states[source.artifact_id][\'kind\'] == \'SOURCE_BOUND\':\n            stem = hashlib.sha256(source.artifact_id.encode()).hexdigest()\n            stage = store.reserve_archive(source.artifact_id, staging_name=stem + \'.staging\',\n                maximum_archive_bytes=job.encoder_limits[\'maximum_archive_bytes\'])\n            physical, result, transport = engine.encode(job, stage)\n            store.retain_metadata(stem + \'.encoder-result.json\', result)\n            store.append(\'CODEC_RESULT\', source.artifact_id, transport)\n            store.verify_and_publish(source.artifact_id, archive_name=stem + \'.cpfa\',\n                expected_header=job.header, role=job.role, physical=physical,\n                profile=engine.profile.decoder, limits=job.decoder_limits, readback=engine.readback)\n            store.append(\'CODEC_RESULT\', source.artifact_id, engine.last_transport)\n        store.release_working_copy(source.artifact_id, profile=engine.profile.decoder,\n            limits=job.decoder_limits, readback=engine.readback)\n        store.append(\'CODEC_RESULT\', source.artifact_id, engine.last_transport)\n    artifacts = []\n    for source in sources:\n        state = store._states[source.artifact_id]\n        require(state[\'kind\'] == \'RELEASED\', \'original artifact custody not released\')\n        artifacts.append(dict(logical=dict(file_name=source.expected.file_name, **asdict(source.actual)),\n            expected_logical=asdict(source.expected), failure_receipt=None,\n            artifact_id=source.artifact_id, released_record=asdict(store.ledger_binding(state)),\n            archive_name=state[\'payload\'][\'archive_name\'], physical=state[\'payload\'][\'physical\']))\n    name, receipt = store.capture_archive_receipt(checkpoint, artifacts,\n        store.capture_archive_status(sources))\n    receipt_binding = store.retain_custody_receipt(name, archive.canonical(receipt))\n    require(not store._capture_pending and all(s[\'kind\'] == \'RELEASED\' for s in store._states.values()),\n            \'whole original programme remains incomplete\')\n    require(confirm_stopped() is None, \'stopped owner changed after recovery\')\n    return dict(status=\'FAILED_CAPTURE_CUSTODY_RECOVERED_NO_ACK_NO_RETRY\',\n        family_id=FAMILY, checkpoint=asdict(checkpoint), custody_receipt=asdict(receipt_binding),\n        final_ledger_tip=asdict(store.ledger_binding()), codec_children=engine.child_count,\n        measurement_captures_added=0, native_acknowledgements=0,\n        scientific_validity=\'NOT_ASSESSED\', execution_authority=False, phase18_authority=False)\n'
ACCEPTANCE='{\n  "additional_invocations": 1,\n  "approved": true,\n  "authorization_basis": "Explicit current owner instruction; no claim of prior review of unseen implementation",\n  "automatic_retry": false,\n  "cold_failed_capture_custody_recovery_authorized": true,\n  "decision": "D384",\n  "fresh_verification_and_qualification_authorized": true,\n  "measurement_captures": 180,\n  "new_window_authorized": true,\n  "operational_cap_seconds": 86400,\n  "owner_instruction": "fix it and start new run",\n  "recovery_maximum_seconds": 1800,\n  "recovery_measurement_authority": false,\n  "schema_version": "cpu-prefetch-stage17-owner-instruction-acceptance/1",\n  "scientific_settings_changed": false,\n  "source_generation_authorized": false,\n  "stage18_authority": false,\n  "stand_only_lossless_custody_preserved": true\n}\n'
SOURCE_REVISION='376c37094ef3e084097fd6c67427a238617950ba'
assert hashlib.sha256(ACCEPTANCE.encode()).hexdigest()=='57915d3362ec16c01a2715014e74b9e53b0f5a83a5d4c928ecc251ef86fa054e'
p=Path('/opt/cpu-prefetch-s180-service-9/stage17_s180_service_v1.py');spec=importlib.util.spec_from_file_location('d384_original_service',p);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
_,ex,_=service.authenticate('019b0046ce5613ca7e2a8a233f63138f5d197883d3f56606acd56b3b1ecded8d')
assert ex.ROOT.name=='s180-d383-1'
resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
root=ex.ROOT;directory=root/'d384-custody-recovery-1';assert not directory.exists()
started=time.monotonic_ns();deadline=started+1800*10**9
plan=json.loads((root/'source-author/plan.json').read_bytes());auth=json.loads((root/'pilot-authorization.json').read_bytes())
family=hashlib.sha256(ex.archive.canonical(plan)).hexdigest();assert family=='8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d'
request=dict(schema_version='cpu-prefetch-stage17-s180-session-request/1',session_id=auth['session_id'],plan=plan,prerequisite_bindings=auth['prerequisite_bindings'])
pre=json.loads((root/'pre-hardware-state.json').read_bytes())
def unit():
 p=subprocess.run(['systemctl','show','cpu-prefetch-s180-operator-9.service','--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,InvocationID,ExecStopPost'],capture_output=True,text=True,check=True,timeout=10)
 return dict(row.split('=',1) for row in p.stdout.splitlines())
def confirm():
 assert time.monotonic_ns()<deadline
 v=unit()
 for k,w in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',Result='exit-code',InvocationID='395085a6f6eb4674ba9dbad6f81cdb01').items():assert v[k]==w,(k,v[k])
 assert 'code=exited ; status=0 }' in v['ExecStopPost']
 assert not Path('/proc/456240').exists() and not Path('/proc/454025').exists()
 assert not ex.environment.CG.exists() and not ex.environment.CG.parent.exists()
 assert ex.compaction.environment._boot()==pre['window_binding']['boot_id']
 assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1'
def restored_observation():
 confirm();core=ex.environment._load_core();maintenance={};hardware=[]
 for name in sorted(set(core.TIMER_SERVICES)|set(core.TIMER_SERVICES.values())):
  raw=ex.compaction._systemctl('show',name,'--property=UnitFileState,ActiveState',deadline=min(deadline,time.monotonic_ns()+120*10**9));fields=dict(row.split('=',1) for row in raw.splitlines());maintenance[name]={'UnitFileState':fields['UnitFileState']}
  if name in core.TIMER_SERVICES:maintenance[name]['ActiveState']=fields['ActiveState']
 for expected in plan['hardware']['prestate']:
  fd,identity=ex.environment._open_msr(expected['cpu'])
  try:
   value=ex.environment._read_msr(fd);assert value==expected['value'];hardware.append(dict(cpu=expected['cpu'],observed_value=value,device=list(identity)))
  finally:os.close(fd)
 lease=ex.compaction.original.LEASE;fd=os.open(lease,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  fcntl.flock(fd,fcntl.LOCK_SH|fcntl.LOCK_NB);st=os.fstat(fd);assert stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1 and not st.st_mode&0o022 and st.st_size==0
  identity=[st.st_dev,st.st_ino];assert identity==ex.compaction._identity(lease)
 finally:os.close(fd)
 return dict(root=core.root_state(),maintenance=maintenance,hardware=hardware,compaction_value=ex.compaction.original.LinuxControl().read(),lease_identity=identity)
confirm()
assert ex.archive.canonical(restored_observation())==ex.archive.canonical(pre['observation'])
terminal=ex.PROGRAM/'metadata'/('s180-launch-terminal-'+family+'.json');raw=terminal.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e77350dd37c8a7e174ec6fc7ed76e1369d049f15bdf0247baae20ca654df7f5f'
terminal_doc=json.loads(raw);assert terminal_doc['acknowledged_captures']==0 and terminal_doc['failure']=='broker cleanup incomplete/descendant/deadline failure'
import stage17_s180_archive_bundle_profile_v1 as bundle
ap=bundle.load_profile(bundle_root=service.ARCHIVE,runtime_root=Path('/'),expected=ex.archive.PhysicalBinding(7058,plan['storage']['implementation_profile_sha256']),deadline_ns=min(deadline,time.monotonic_ns()+60*10**9))
module=types.ModuleType('d384_bound_recovery');exec(compile(SOURCE,'D384-clean-'+SOURCE_REVISION,'exec'),module.__dict__)
_,ledger,limits,_=ex._limits(plan,ap,deadline)
checkpoint=ex.custody.BoundFile('s180-e0-checkpoint.json',15464,'ee58852078116658aca7c6be3a2718fc8076848e99019bd6592189d5e7d0ca53')
def save(name,doc):
 data=ex.archive.canonical(doc);p=directory/name
 with p.open('xb') as stream:stream.write(data);stream.flush();os.fsync(stream.fileno())
 os.chmod(p,0o444)
 fd=os.open(directory,os.O_DIRECTORY|os.O_RDONLY)
 try:os.fsync(fd)
 finally:os.close(fd)
 return dict(path=str(p),size_bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
if '--check' in sys.argv:
 print(json.dumps(dict(status='D384_COLD_RECOVERY_PRECHECK_PASSED',source_revision=SOURCE_REVISION,hardware_writes=0,native_measurements=0)));sys.exit(0)
directory.mkdir(mode=0o700)
save('intent.json',dict(schema_version='cpu-prefetch-stage17-d384-storage-recovery/1',source_revision=SOURCE_REVISION,source_sha256=hashlib.sha256(SOURCE.encode()).hexdigest(),approval_sha256=hashlib.sha256(ACCEPTANCE.encode()).hexdigest(),started_monotonic_ns=started,deadline_monotonic_ns=deadline,measurement_authority=False,automatic_retry=False))
try:
 with ex.stores.ProgramStore(ex.PROGRAM,scope_sha256=plan['storage']['program_scope_sha256'],family_id=family,limits=ledger,ext009_resolution_sha256=auth['prerequisite_bindings']['ext009_resolution_sha256']) as store:
  engine=ex.runtime.ColdArchiveRuntime(store,profile=ap,limits=limits)
  result=module.recover(store=store,checkpoint=checkpoint,request=request,engine=engine,confirm_stopped=confirm)
  result['elapsed_seconds']=(time.monotonic_ns()-started)/1e9
  result['original_terminal_unchanged']=terminal.read_bytes()==raw
  assert result['original_terminal_unchanged']
  current=restored_observation()
  assert ex.archive.canonical(current)==ex.archive.canonical(pre['observation'])
  result['restoration_rechecked']=True;result['original_profile_sha256']=ap.decoder.implementation_profile_sha256
  result['reported_at_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
  binding=save('completion.json',result)
 print(json.dumps(dict(result=result,binding=binding),sort_keys=True))
except BaseException as error:
 save('failure.json',dict(failure=str(error),error_type=type(error).__name__,automatic_retry=False,measurement_authority=False,partial_evidence_retained=True))
 raise
