from pathlib import Path
from dataclasses import replace,asdict
import os,sys,json,time,hashlib,copy,random,subprocess,contextlib,traceback,struct,resource
checkout=Path('/tmp/cpu-prefetch-d386-software-1');(checkout/'build').mkdir(exist_ok=True);sys.path[:0]=[str(checkout/'tools'),str(checkout/'tests'),'/home/omaltsev/stage17-owner-evidence/s180-archive-component-d384-native-1/tools']
import stage17_s180_archive_bundle_profile_v2 as package
import stage17_archive_canonical_fast_v1 as fast
import test_stage17_s180_archive_broker_v1 as fixtures
import stage17_s180_parent_v1 as parent
import stage17_s180_compaction_v1 as compaction
import test_stage17_s180_environment_v1 as hardware_tests
import s180_compaction_fixture
real_plan=json.loads(Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d385-1/source-author/plan.json').read_bytes())
old_root=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-877271c-stand-1')
new_root=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-d384-native-1')
real_program=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
assert hashlib.sha256((real_program/'ledger/0000000000079949.json').read_bytes()).hexdigest()=='01a2413cdb2b7387a213bbc468badd6b875c34ec6dac50cbccb9d549804c5fc6'
fixture=Path('/tmp/cpu-prefetch-d386-software-1/channel-fixture180');assert fixture.stat().st_size==2345624 and hashlib.sha256(fixture.read_bytes()).hexdigest()=='1343f460e2550ff78b0019b00dc5f55ee37bd83473e10d7ab1046c0f6ad660db';fixture.chmod(0o500)
size_by_name=dict(zip(fixtures.contract.capture_names(0),(1051973328,799817984,210345240,160263040,4104,50093968,10016440,82604420),strict=True))
results=[]
for mode,bundle in [('accelerated_exact_retained_bytes_future_density',new_root)]:
 expected=package.base.binding(bundle,package.PROFILE_PATH)
 profile=package.load_profile(bundle_root=bundle,runtime_root=Path('/'),expected=package.archive.PhysicalBinding(expected['size_bytes'],expected['sha256']),deadline_ns=time.monotonic_ns()+60*10**9)
 os.environ['STAGE17_TEST_ZSTD_LIBRARY']=str(profile.decoder.zstd_library_path)
 class F(fixtures.S180BrokerTests):
  encoder=profile.encoder.path
  channel_fixture=fixture
  reserve_before_admission=True
  store_class=parent.stores.ProgramStore
  def configure_profile(self,previous):return profile
  def configure_plan(self,plan):
   plan=copy.deepcopy(plan);plan['storage']['archive_staging_bytes']=8*1024**3
   for r in plan['captures']:r['execution_budget'].update(max_output_bytes=5*1024**3,archive_ns=180*10**9)
   for row in plan['captures']:row['monitoring']=dict(environment_sources=[])
   plan=compaction.monitored_plan(plan);plan['software_guard_payload']=real_plan['captures']
   return plan
 f=F();setup_start=time.monotonic_ns();process=None;worker=None;lease=None;endpoint=None;child=None;directory=None;cleaned=False
 record=dict(mode=mode,software_only=True,measurements=0,real_programme_writes=0,synthetic_admission=True,synthetic_source_bytes=sum(size_by_name.values()),archive_cap_seconds=180)
 try:
  f.setUp();f.limits=replace(f.limits,max_input_bytes=8*1024**2)
  with f.store() as store:sequence=store._sequence;previous=store._previous
  # Preserve the real retained prefix's payload shapes and number of records;
  # scope, chain and RECOVERY meaning are new software-fixture data.
  for i,p in enumerate(sorted((real_program/'ledger').iterdir())):
   if i==0:continue
   old=json.loads(p.read_bytes())
   r=dict(schema_version=fixtures.custody.LEDGER_SCHEMA,scope_sha256=f.scope,sequence=sequence,previous_sha256=previous,kind='RECOVERY',artifact_id=None,payload=dict(software_fixture_only=True,original_kind=old['kind'],original_payload=old['payload']),timestamp_unix_ns=old['timestamp_unix_ns'])
   raw=fast.canonical(r);(f.root/'ledger'/f'{sequence:016d}.json').write_bytes(raw);previous=hashlib.sha256(raw).hexdigest();sequence+=1
  for name in ('metadata','archives'):
   for p in (real_program/name).iterdir():
    target=f.root/name/p.name
    if name=='metadata':target.write_bytes(p.read_bytes())
    else:
     with target.open('xb') as stream:stream.truncate(p.stat().st_size)
  # Materialize the projected final prefix, including every codec record.
  target_records=93198+180*(2+9*8)+16
  templates=[json.loads(p.read_bytes()) for p in sorted((real_program/'ledger').iterdir()) if int(p.stem)>=79874]
  while sequence<target_records:
   template=templates[(sequence-79950)%len(templates)]
   r=dict(schema_version=fixtures.custody.LEDGER_SCHEMA,scope_sha256=f.scope,sequence=sequence,previous_sha256=previous,kind='RECOVERY',artifact_id=None,payload=dict(software_fixture_only=True,original_kind=template['kind'],original_payload=template['payload']),timestamp_unix_ns=template['timestamp_unix_ns'])
   raw=fast.canonical(r);(f.root/'ledger'/f'{sequence:016d}.json').write_bytes(raw);previous=hashlib.sha256(raw).hexdigest();sequence+=1
  for i in range(180*14+16):
   (f.root/'metadata'/f'd384-software-future-{i}.json').write_bytes(b'{"software_fixture_only":true}')
  for i in range(180*8):
   with (f.root/'archives'/f'd384-software-future-{i}.cpfa').open('xb') as stream:stream.truncate(406105000)
  # Exact original bytes are reconstructed into the isolated software fixture.
  # The original archive/header/profile never changes and no scientific credit
  # or live owner is inferred. This is the already proved private inverse seam.
  old_bound=package.base.binding(old_root,package.PROFILE_PATH)
  old_profile=package.load_profile(bundle_root=old_root,runtime_root=Path('/'),expected=package.archive.PhysicalBinding(old_bound['size_bytes'],old_bound['sha256']),deadline_ns=time.monotonic_ns()+60*10**9)
  import stage17_archive_inverse_native_v1 as native
  values={};raw_image=(new_root/'tools/stage17_archive_inverse_image_v1.py').read_bytes();package.image_binding(raw_image,package.IMAGES['stage17_archive_inverse_image_v1']);exec(raw_image,values)
  inverse=native.NativeInverse(values['IMAGE_B85'],values['IMAGE_SIZE_BYTES'],values['IMAGE_SHA256'])
  family='8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d'
  original_receipt=json.loads((real_program/'working'/family/'s180-e0-archive-custody.json').read_bytes())
  saved_inverse=fixtures.archive.inverse_columns;old_limit=resource.getrlimit(resource.RLIMIT_AS)
  record['source_kind']='EXACT_D383_RECONSTRUCTED_BYTES_SOFTWARE_ONLY_NO_MEASUREMENT_CREDIT'
  record['historical_header_profile_unchanged']=True;record['input_hashes']=[]
  try:
   resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,old_limit[1]));fixtures.archive.inverse_columns=inverse.inverse
   for ref,old in zip(f.document['artifacts'],original_receipt['artifacts'],strict=True):
    released=json.loads((real_program/'ledger'/old['released_record']['file_name']).read_bytes())['payload']
    limits=fixtures.archive.DecodeLimits(32768,4*1024**2,4*1024**2,8*1024**3,5*1024**3,1000000,1<<22,time.monotonic_ns()+180*10**9)
    with (f.working/ref['file_name']).open('wb') as sink:
     proof=fixtures.archive.verify_archive(real_program/'archives'/old['archive_name'],expected_header=released['header'],role=fixtures.archive.RoleProfile(**released['role']),physical=fixtures.archive.PhysicalBinding(**old['physical']),profile=old_profile.decoder,limits=limits,sink=sink)
     sink.flush();os.fsync(sink.fileno())
    assert proof.canonical.size_bytes==size_by_name[ref['file_name']]
    ref.update(size_bytes=proof.canonical.size_bytes,sha256=proof.canonical.sha256)
    record['input_hashes'].append(dict(file_name=ref['file_name'],size_bytes=ref['size_bytes'],sha256=ref['sha256']))
  finally:
   fixtures.archive.inverse_columns=saved_inverse;resource.setrlimit(resource.RLIMIT_AS,old_limit)
  f.write_checkpoint();record.update(prefix_records=sequence,inventory_baseline_files=sum(1 for n in ('metadata','archives','ledger') for _ in (f.root/n).iterdir()),setup_seconds=(time.monotonic_ns()-setup_start)/1e9)
  # Synthetic VerifiedRequest is the same upstream seam as registered parent
  # integration tests. No real admission, hardware or measurement is invoked.
  request=copy.deepcopy(f.request);native=dict(role=parent.authority.ROLE,profile=parent.authority.PROFILE,sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),size_bytes=fixture.stat().st_size)
  request.update(request_id='d384-software-request',authorization_id='d384-software-authorization',attempt_id='d384-software-attempt',stand_id=request['plan']['blueprint']['stand_id'],runtime_binding=native,release_binding=dict(source_revision='0'*40,worker_sha256=native['sha256']),synthetic_test_only=False,phase18_authority=False)
  now=time.monotonic_ns();st=f.working.stat();authorization={k:request[k] for k in ('session_id','request_id','authorization_id','attempt_id','stand_id','runtime_binding','release_binding','synthetic_test_only','phase18_authority')}
  authorization.update(schema_version=parent.authority.SCHEMA,plan_sha256=f.family,prerequisite_bindings=copy.deepcopy(request['prerequisite_bindings']),evidence_root_binding=dict(absolute_path=str(f.working),device=st.st_dev,inode=st.st_ino),window_binding=dict(boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),start_monotonic_ns=now,end_monotonic_ns=now+86400*10**9),issued_at_epoch_seconds=time.time_ns()//10**9-1,expires_at_epoch_seconds=time.time_ns()//10**9+86420)
  raw=parent.archive.canonical(authorization);request['prerequisite_bindings']['ext010_authorization_sha256']=hashlib.sha256(raw).hexdigest();verified=parent.authority.VerifiedRequest(raw,parent.archive.canonical(request))
  f.custody_limits=replace(f.custody_limits,max_ledger_records=500000,max_inventory_files=500000,deadline_ns=time.monotonic_ns()+600*10**9)
  with f.store() as store:parent.consume_attempt(verified=verified,store=store)
  lease=fixtures.supervisor.SupervisorLease();lease.enter();endpoint,child=fixtures.channel.create_channel();directory=os.open(f.working,os.O_RDONLY|os.O_DIRECTORY)
  start=time.monotonic_ns();deadline=start+180*10**9;f.limits=replace(f.limits,cleanup_reserve_ns=10*10**9,deadline_ns=deadline,authority_expiry_monotonic_ns=deadline,max_children=24)
  f.custody_limits=replace(f.custody_limits,deadline_ns=deadline)
  hardware=hardware_tests.EnvironmentTests();hardware.setUp();f.addCleanup(hardware.doCleanups)
  io=hardware.io();io.__enter__();f.addCleanup(io.close)
  environment_owner=compaction.environment._PreparedEnvironment(token=compaction.environment._TOKEN,plan=request['plan'],window=authorization['window_binding'],core=hardware.core,preparation=hardware.pre,devices=hardware.devices,affinity=hardware.affinity,command_state=dict(deadline=authorization['window_binding']['end_monotonic_ns']))
  guard,control,supervision=s180_compaction_fixture.attach(f,environment_owner,hardware.root)
  record['guard_owner_bytes']=len(guard.owner_raw);record['real_guard_software_platform_only']=True
  process=subprocess.Popen([str(fixture),str(child.fileno()),str(directory),verified.request_sha256,f.scope,str(deadline)],pass_fds=(child.fileno(),directory),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  child.close();worker=fixtures.PinnedWorker(process.pid)
  driver=fixtures.channel.ArchiveChannel(endpoint,worker=worker,directory_fd=directory,request_sha256=verified.request_sha256,program_scope_sha256=f.scope,captures=180,maximum_checkpoint_bytes=131072,maximum_custody_receipt_bytes=131072,maximum_archive_ns=180*10**9,session_id=request['session_id'],plan_sha256=f.family)
  component=parent.CheckpointParent(verified=verified,channel=driver,program_root=f.root,profile=profile,limits=f.limits,custody_limits=f.custody_limits,identity_model=lease.identity_model,platform_guard=guard,decoder_limits=parent.archive.DecodeLimits(32768,4*1024**2,4*1024**2,8*1024**3,5*1024**3,1000000,1<<22,deadline))
  try:
   outcome=component.checkpoint(deadline_ns=deadline);record.update(status='COMPLETE_ARCHIVE_PARENT_RECEIPT_ACK',elapsed_seconds=(time.monotonic_ns()-start)/1e9,acknowledged=driver.ordinal,outcome=outcome)
   assert driver.ordinal==1 and outcome['continuation_allowed']
   proof=json.loads((f.root/'metadata'/outcome['parent_receipt']['file_name']).read_bytes());assert proof['broker_processes']==25
   record['broker_cleanup']=proof['broker_cleanup'];record['platform_guard']=proof['platform_guard'];record['archive_margin_seconds']=180-record['elapsed_seconds']
  except BaseException as e:
   record.update(status='STOPPED',elapsed_seconds=(time.monotonic_ns()-start)/1e9,failure=str(e),error_type=type(e).__name__,cause=str(e.__cause__),acknowledged=driver.ordinal,traceback=traceback.format_exc())
   proof=getattr(e,'cleanup_proof',None)
   if proof is not None:record['broker_cleanup']=fixtures.runtime._jsonable(asdict(proof))
  clean=fixtures.supervisor.cleanup_process_group(process,force_stop=record['status']=='STOPPED',leader_wait_deadline_ns=time.monotonic_ns()+10*10**9,global_deadline_ns=time.monotonic_ns()+30*10**9,identity_model=lease.identity_model);cleaned=True
  stdout,stderr=process.communicate(timeout=10);record.update(fixture_cleanup=fixtures.runtime._jsonable(asdict(clean)),fixture_stdout=stdout.decode(),fixture_stderr=stderr.decode())
 finally:
  if child:child.close()
  if endpoint:endpoint.close()
  if directory is not None:os.close(directory)
  if process is not None and not cleaned:fixtures.supervisor.cleanup_process_group(process,force_stop=True,leader_wait_deadline_ns=time.monotonic_ns()+10*10**9,global_deadline_ns=time.monotonic_ns()+30*10**9,identity_model=lease.identity_model)
  if worker:worker.close()
  if lease:lease.close(suppress=True)
  f.doCleanups()
 results.append(record)
 Path('/tmp/cpu-prefetch-d386-probe-progress.json').write_text(json.dumps(dict(results=results),sort_keys=True,indent=2))
assert hashlib.sha256((real_program/'ledger/0000000000079949.json').read_bytes()).hexdigest()=='01a2413cdb2b7387a213bbc468badd6b875c34ec6dac50cbccb9d549804c5fc6'
print(json.dumps(dict(software_only=True,hardware_writes=0,measurements=0,original_programme_changed=False,results=results),sort_keys=True,indent=2))
assert results[-1]['status']=='COMPLETE_ARCHIVE_PARENT_RECEIPT_ACK'
assert results[-1]['archive_margin_seconds']>=20, 'insufficient projected end-of-family margin'
