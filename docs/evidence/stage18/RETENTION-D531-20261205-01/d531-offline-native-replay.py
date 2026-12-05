"""Bounded OFFLINE diagnostic: no source-bank authority and no research admission."""
import array,base64,hashlib,json,os,pathlib,resource,subprocess,sys,time,traceback
from contextlib import ExitStack
ROOT=pathlib.Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12')
PACKAGE=pathlib.Path('/opt/cpu-prefetch-stage18-demo-12')
SOURCE=PACKAGE/'source'
sys.path[:0]=[str(SOURCE/'tools'),str(PACKAGE/'python')]
sys.dont_write_bytecode=True
START=time.monotonic_ns();END=START+100*10**9
os.umask(0o077);os.nice(19)
resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(110,110))
resource.setrlimit(resource.RLIMIT_FSIZE,(2*1024**3,2*1024**3))
resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
SCRATCH=pathlib.Path('/tmp/d531-offline-native-'+str(os.getpid()));SCRATCH.mkdir(mode=0o700)
REPORT={'scope':'OFFLINE actual production native raw reconciliation only; no bank owner or generation replay; no research authority','scratch':str(SCRATCH),'pid':os.getpid(),'deadline_ns':END,'phases':[],'execution_authority':False,'full_live_analysis_replayed':False,'source_generation_performed':False,'source_bank_authority_reestablished':False,'raw_deleted':False,'raw_modified':False,'started_monotonic_ns':START}
def progress(stage):
 REPORT['stage']=stage;REPORT['elapsed_ns']=time.monotonic_ns()-START
 (SCRATCH/'progress.json').write_text(json.dumps(REPORT,sort_keys=True,indent=2)+'\n')
 print(stage,flush=True)
def before():assert time.monotonic_ns()<END,'bounded diagnostic deadline expired'
def epoch(p):
 s=p.stat(follow_symlinks=False);return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def load(p,limit):
 before();b=p.read_bytes();assert len(b)<=limit;return json.loads(b)
def unit():
 r=subprocess.run(['systemctl','show','cpu-prefetch-stage18-demo-operator-13.service','-p','ActiveState','-p','MainPID'],capture_output=True,text=True,timeout=5,check=True)
 fields=dict(line.split('=',1) for line in r.stdout.splitlines());assert fields['MainPID']=='0' and fields['ActiveState'] in ('inactive','failed'),'operator13 active; stop offline work before CHECK'
try:
 unit();progress('imports')
 import stage18_session_archive_v1 as live
 import stage18_demo_operator_v1 as operator
 import stage18_reconcile_native_v1 as native
 plan=load(SOURCE/'config/stage18/candidates/demo360-restart12-20261205/service-plan.json',1024**2)
 declaration=load(SOURCE/'config/stage18/candidates/demo360-20261202-01/declaration.json',1024**2)
 verified=live.phase.tail.inputs.verify(declaration,deadline_ns=END)
 bank=load(ROOT/'sources/verified-bank.json',2*1024**2)['report']
 checkpoint_path=ROOT/'native/s18-e0-checkpoint.json';checkpoint=load(checkpoint_path,2*1024**2)
 assert live.checkpoint.family.sha(verified)==bank['declaration_sha256']==checkpoint['declaration_sha256']
 assert live.checkpoint.family.sha(bank)=='524806e0d904092bf307e4c40fefa161d74fbd310191159cc4b55ce7e79ad866'
 capture=verified['captures'][0];assert checkpoint['prospective_capture']==capture
 refs=checkpoint['verified_capture_artifacts'];control_ref=next(r for r in refs if r['role']=='STAGE18_CAPTURE_CONTROL')
 source_rows=bank['sources'][:2]
 originals=[checkpoint_path,*[ROOT/'native'/r['file_name'] for r in refs],*[pathlib.Path(row['binary']['path']) for row in source_rows]]
 epochs={str(p):epoch(p) for p in originals};REPORT['original_epochs_before']=epochs
 (SCRATCH/'reader').mkdir()
 progress('actual_control_reader')
 with ExitStack() as stack:
  fd=os.open(ROOT/'native',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,fd)
  binding=live.checkpoint._artifact(control_ref)
  stream=live.phase.kernel.raw._open_stream(stack,fd,binding,'original control')
  limits=live.reader.Limits(**plan['reader_limits'],deadline_ns=END)
  with live.reader.open_control(stream,expected_size=control_ref['size_bytes'],expected_sha256=control_ref['sha256'],limits=limits,scratch_parent=SCRATCH/'reader') as parsed:
   stream.finish();control={k:parsed.document[k] for k in live.CONTROL_FIELDS}
  # Retain exactly the production projection, not the large monitor arrays.
  assert control['declaration_sha256']==bank['declaration_sha256'] and control['prospective_capture']==capture
  contexts,requests=operator.compile_requests(verified,declared_prestate=plan['declared_prestate'],deadline_ns=END)
  geometry={k:contexts[capture['shared_context_ordinal']]['requested_geometry'][k] for k in ('capacity','cache_line_bytes','base_page_bytes')}
  assert geometry=={k:control['requested_geometry'][k] for k in geometry}
  progress('actual_arena_replay')
  replay=live.arena.compile_context(verified,shared_context_ordinal=capture['shared_context_ordinal'],geometry=geometry,maximum_record_count=plan['analysis']['maximum_record_count'],maximum_replay_payload_bytes=32*geometry['capacity']+12,maximum_record_bytes=geometry['capacity']*geometry['cache_line_bytes'],deadline_ns=END,valid_until_ns=END)
  order,payloads,arena_digest=live.phase._arrays(replay._order,replay._payload,plan['analysis']['maximum_record_count'],END)
  node=control['node_order'];node_bytes=(ROOT/'native'/node['file_name']).read_bytes()
  assert len(node_bytes)==node['size_bytes'] and hashlib.sha256(node_bytes).hexdigest()==node['sha256']==replay._meta['original_node_sha256']
  bounds=[dict(row,producer_attempt_limit=max(1,source_rows[i]['offered_count'])) for i,row in enumerate(requests[0]['phases'])]
  caps=[{w+'_primary_rows':row[w+'_snapshot']['row_capacity'] for w in ('producer','consumer')} for row in control['phases']]
  pub=live.arena.publication
  native_before=pub.lifecycle._projection(control['native_result_before_publication_returns'],END)
  observations,checksums,bindings=pub._prepare(capture,native_before,control['phases'],caps,bounds,source_rows,plan['capacity_policy'],control['phases'][0]['initial_checksum'])
  # The same production lifecycle checker, without a fabricated source owner.
  final=pub.lifecycle._projection(checkpoint['native_result_after_private_cleanup'],END)
  pub.lifecycle._session(native_before,final,capture,bounds,observations,[dict(row,horizon_ticks=row['origin_ticks']+row['horizon_ticks']) for row in source_rows],control['phases'][0]['initial_checksum'])
  name='libcpu_prefetch_stage18_reconcile_native.so'
  image=(PACKAGE/'native/bin'/name).read_bytes()
  qualified=load(SOURCE/'docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/reconciler-image.json',1024**2)[name]
  assert len(image)==qualified['size_bytes'] and hashlib.sha256(image).hexdigest()==qualified['sha256']
  REPORT['native_image_sha256']=qualified['sha256'];REPORT['arena_input_digest']=arena_digest;REPORT['source_bank_report_sha256_recorded_only']=live.checkpoint.family.sha(bank)
  backend=native.NativeReconciler(base64.b85encode(image),len(image),qualified['sha256'],maximum_array_bytes=plan['raw_maximum_array_bytes'])
  stack.callback(os.close,backend._image.descriptor)
  for i,phase in enumerate(('WARMUP','MEASUREMENT')):
   unit();before();progress('native_raw_'+phase)
   row=source_rows[i];expected=capture['native_phase_windows'][i];observation=observations[i]
   assert row['source_ordinal']==expected['source_ordinal'] and row['origin_ticks']==expected['source_origin_ticks'] and row['origin_ticks']+row['horizon_ticks']==expected['source_horizon_ticks']
   source_fd=live.phase.sources.sealed._pin(row['binary'],deadline=END);stack.callback(os.close,source_fd)
   schedule=array.array('Q');position=0;digest=hashlib.sha256()
   while position<row['binary']['size_bytes']:
    before();block=os.pread(source_fd,min(65536,row['binary']['size_bytes']-position),position);assert block;digest.update(block);schedule.frombytes(block);position+=len(block)
   assert digest.hexdigest()==row['binary']['sha256'] and len(schedule)==row['offered_count']
   if sys.byteorder=='little':schedule.byteswap()
   run=capture['warmup_run_id' if i==0 else 'run_id'];_,pb,cb,jb=live.phase.kernel.codec.row_layout(run)
   streams={role:dict(live.phase.kernel.raw._binding(observation['streams'][role],role,width)) for role,width in (('producer',pb),('consumer',cb))}
   contract=dict(schema_version='cpu-prefetch-stage18-primary-join-contract/1',run_id=run,phase=phase,clock_origin_absolute_nanoseconds=observation['clock_origin_absolute_nanoseconds'],phase_origin_relative_picoseconds=observation['phase_origin_relative_picoseconds'],duration_ticks=expected['duration_ticks'],drain_deadline_ticks=observation['drain_deadline_ticks'],source_origin_ticks=row['origin_ticks'],source_horizon_ticks=row['origin_ticks']+row['horizon_ticks'],maximum_offered=expected['count_ceiling'],initial_checksum=observation['initial_checksum'],expected_checksum=observation['expected_checksum'],streams=streams)
   (SCRATCH/(phase.lower()+'-contract.json')).write_text(json.dumps(contract,sort_keys=True,indent=2)+'\n')
   with (SCRATCH/(phase.lower()+'-joined.bin')).open('x+b') as candidate:
    audit,latencies=backend.derive(ROOT/'native',contract,order,payloads,schedule,candidate,END)
    candidate_before=live.phase._stamp(candidate)
    live.phase._verified_candidate_epoch(candidate,audit,candidate_before,END,raw_backend=backend)
   REPORT['phases'].append(dict(phase=phase,audit=audit,source_binary=row['binary'],source_hash_verified=True,source_generation_verified_here=False,source_descriptor_sealed=True,latency_count=len(latencies)))
   progress('completed_'+phase)
  replay.check(END)
 for path,before_epoch in epochs.items():assert epoch(pathlib.Path(path))==tuple(before_epoch),'original epoch changed'
 REPORT['original_epochs_unchanged']=True;REPORT['status']='PASS_SCOPED_NATIVE_RAW_RECONCILIATION'
 REPORT['not_verified']=['live bank ownership','fresh accepted-generation bank replay','full validated_capture','numerical tail analysis','encoded archive/custody','continuation or research admission']
except BaseException as e:
 REPORT.update(status='FAIL_SCOPED_DIAGNOSTIC',error=repr(e),traceback=traceback.format_exc())
 traceback.print_exc()
finally:
 REPORT['elapsed_ns']=time.monotonic_ns()-START
 REPORT['module_hashes']={n:hashlib.sha256(pathlib.Path(m.__file__).read_bytes()).hexdigest() for n,m in tuple(sys.modules.items()) if n.startswith(('stage17_','stage18_')) and getattr(m,'__file__',None) and pathlib.Path(m.__file__).is_file()}
 (SCRATCH/'result.json').write_text(json.dumps(REPORT,sort_keys=True,indent=2)+'\n')
 print(json.dumps({'scratch':str(SCRATCH),'status':REPORT.get('status'),'elapsed_s':REPORT['elapsed_ns']/1e9,'error':REPORT.get('error')}),flush=True)
if REPORT.get('status')!='PASS_SCOPED_NATIVE_RAW_RECONCILIATION':sys.exit(1)
