from pathlib import Path
from dataclasses import replace,asdict
import os,sys,json,time,hashlib,copy,random,subprocess,contextlib,traceback,struct
checkout=Path('/tmp/cpu-prefetch-d384-software-1');(checkout/'build').mkdir(exist_ok=True);sys.path[:0]=[str(checkout/'tools'),str(checkout/'tests')]
import stage17_s180_archive_bundle_profile_v2 as package
import stage17_archive_canonical_fast_v1 as fast
import test_stage17_s180_archive_broker_v1 as fixtures
import stage17_s180_parent_v1 as parent
old_root=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-877271c-stand-1')
new_root=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-d384-native-1')
real_program=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-23/formal-archive-program-1')
assert hashlib.sha256((real_program/'ledger/0000000000079949.json').read_bytes()).hexdigest()=='01a2413cdb2b7387a213bbc468badd6b875c34ec6dac50cbccb9d549804c5fc6'
fixture=Path('/tmp/cpu-prefetch-d384-channel-fixture140');assert fixture.stat().st_size==2345760 and hashlib.sha256(fixture.read_bytes()).hexdigest()=='8a9d8be9c437920faabc2c3f7e6fb362560c633ff55f3ee7ef6bec4ae7e6ee85';fixture.chmod(0o500)
size_by_name=dict(zip(fixtures.contract.capture_names(0),(1051973328,799817984,210345240,160263040,4104,50093968,10016440,82604420),strict=True))
results=[]
for mode,bundle in [('accelerated_parent_and_broker',new_root)]:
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
   for r in plan['captures']:r['execution_budget'].update(max_output_bytes=5*1024**3,archive_ns=140*10**9)
   return plan
 f=F();setup_start=time.monotonic_ns();process=None;worker=None;lease=None;endpoint=None;child=None;directory=None;cleaned=False
 record=dict(mode=mode,software_only=True,measurements=0,real_programme_writes=0,synthetic_admission=True,synthetic_source_bytes=sum(size_by_name.values()),archive_cap_seconds=140)
 try:
  f.setUp()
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
  rng=random.Random(384)
  for ref in f.document['artifacts']:
   name=ref['file_name'];size=size_by_name[name];role=fixtures.contract.role_profile(0,name)
   width=role.row_bytes(f.request['plan']['blueprint']['captures'][0].get('run_id')) if role.layout=='u64' else None
   # Byte opacity is intentional: these synthetic records exercise storage,
   # not scientific decoding. Their row width matches this frozen setting.
   if role.layout in ('producer','consumer'):
    order=sorted(f.request['plan']['blueprint']['captures'],key=lambda r:r['execution_ordinal']);phase='warmup' if 'warmup' in name else 'measurement'
    run_id=order[0]['warmup_run_id' if phase=='warmup' else 'run_id'];width=role.row_bytes(run_id)
    encoded=run_id.encode();prefix=struct.pack('<I',len(encoded))+encoded;prefix+=bytes((-len(prefix))%8)
    block=b''.join(prefix+rng.randbytes(width-len(prefix)) for _ in range(8192))
   else:block=rng.randbytes((width*8192) if width else 1024**2)
   digest=hashlib.sha256()
   with (f.working/name).open('wb') as stream:
    left=size
    while left:
     raw=block[:min(left,len(block))];stream.write(raw);digest.update(raw);left-=len(raw)
    stream.flush();os.fsync(stream.fileno())
   ref.update(size_bytes=size,sha256=digest.hexdigest())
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
  start=time.monotonic_ns();deadline=start+140*10**9;f.limits=replace(f.limits,cleanup_reserve_ns=10*10**9,deadline_ns=deadline,authority_expiry_monotonic_ns=deadline,max_children=24)
  f.custody_limits=replace(f.custody_limits,deadline_ns=deadline)
  process=subprocess.Popen([str(fixture),str(child.fileno()),str(directory),verified.request_sha256,f.scope,str(deadline)],pass_fds=(child.fileno(),directory),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  child.close();worker=fixtures.PinnedWorker(process.pid)
  driver=fixtures.channel.ArchiveChannel(endpoint,worker=worker,directory_fd=directory,request_sha256=verified.request_sha256,program_scope_sha256=f.scope,captures=180,maximum_checkpoint_bytes=131072,maximum_custody_receipt_bytes=131072,maximum_archive_ns=140*10**9,session_id=request['session_id'],plan_sha256=f.family)
  component=parent.CheckpointParent(verified=verified,channel=driver,program_root=f.root,profile=profile,limits=f.limits,custody_limits=f.custody_limits,identity_model=lease.identity_model,decoder_limits=parent.archive.DecodeLimits(32768,4*1024**2,4*1024**2,8*1024**3,5*1024**3,1000000,1<<22,deadline))
  try:
   outcome=component.checkpoint(deadline_ns=deadline);record.update(status='COMPLETE_ARCHIVE_PARENT_RECEIPT_ACK',elapsed_seconds=(time.monotonic_ns()-start)/1e9,acknowledged=driver.ordinal,outcome=outcome)
   assert driver.ordinal==1 and outcome['continuation_allowed']
   proof=json.loads((f.root/'metadata'/outcome['parent_receipt']['file_name']).read_bytes());assert proof['broker_processes']==25
   record['broker_cleanup']=proof['broker_cleanup']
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
 Path('/tmp/cpu-prefetch-d384-probe-progress.json').write_text(json.dumps(dict(results=results),sort_keys=True,indent=2))
assert hashlib.sha256((real_program/'ledger/0000000000079949.json').read_bytes()).hexdigest()=='01a2413cdb2b7387a213bbc468badd6b875c34ec6dac50cbccb9d549804c5fc6'
print(json.dumps(dict(software_only=True,hardware_writes=0,measurements=0,original_programme_changed=False,results=results),sort_keys=True,indent=2))
assert results[-1]['status']=='COMPLETE_ARCHIVE_PARENT_RECEIPT_ACK'
