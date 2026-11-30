import datetime,json,pathlib,resource,os,signal,time,subprocess
START=time.monotonic_ns();DEADLINE=START+180*10**9
resource.setrlimit(resource.RLIMIT_CPU,(150,160));resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
os.sched_setaffinity(0,{2})
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('180-second fresh-process cap')));signal.alarm(180)
archive=sys.modules['stage18_cold_archive_v3'];custody=sys.modules['stage18_cold_store_v1']
with open('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7','rb') as f:zstd_image=f.read(8*1024**2+1)
zstd=archive.PinnedZstd(zstd_image,'060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80')
codec=sys.modules['stage18_cold_archive_v4'].Codec(_engine,zstd,IMPLEMENTATION_SHA,zigzag=_zigzag,zigzag_implementation_sha256=ZIGZAG_IMPLEMENTATION_SHA,independent=_reference,independent_implementation_sha256=REFERENCE_IMPLEMENTATION_SHA,joiner=_joiner,joined_implementation_sha256=JOINED_IMPLEMENTATION_SHA)
limits=custody.Limits(quota_bytes=4*1024**3,reserve_bytes=16*1024**3,max_object_bytes=2*1024**3,max_files=256,deadline_ns=DEADLINE)
root=pathlib.Path(READBACK['root']);results=[]
with custody.Store(root,scope_sha256=READBACK['scope_sha256'],codec=codec,limits=limits) as store:
 assert len(store.known)==6 and store.scope['profile']==codec.profile()
 before=store._usage();assert list(before)==READBACK['usage']
 ref=READBACK['reference']
 for backend in ('native','reference','python-reference'):
  content=hashlib.sha256();size=0;t=time.monotonic_ns()
  for block in store.read_recipe(ref,backend=backend):content.update(block);size+=len(block)
  assert size==ref['identity']['size_bytes'] and content.hexdigest()==ref['identity']['sha256']
  results.append(dict(backend=backend,canonical_bytes=size,canonical_sha256=content.hexdigest(),elapsed_ns=time.monotonic_ns()-t))
 assert store._usage()==before
units=[subprocess.check_output(['systemctl','show',u,'--property=ActiveState,MainPID,Result,NRestarts'],text=True,timeout=10) for u in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service')]
assert all(all(k in u.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0')) for u in units)
signal.alarm(0)
print(json.dumps(dict(status='PASSED',source_proof_sha256=READBACK['proof_sha256'],scope_sha256=READBACK['scope_sha256'],qualification_root=str(root),implementation_sha256=IMPLEMENTATION_SHA,profile=codec.profile(),metadata_references_replayed=6,fully_read_recipe_count=1,readbacks=results,store_usage=list(before),post_study_units=units,elapsed_ns=time.monotonic_ns()-START,wall_cap_seconds=180,cpu_cap_seconds=[150,160],address_space_cap_bytes=1024**3,affinity_requested=2,affinity_verified=sorted(os.sched_getaffinity(0)),data_files_written=0,new_research_measurements=0,release_authority=False,execution_authority=False),sort_keys=True,indent=2))
