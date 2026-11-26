from pathlib import Path
import importlib.util,time,json,datetime,dataclasses,hashlib
p=Path('/opt/cpu-prefetch-s180-service-9/stage17_s180_service_v1.py');spec=importlib.util.spec_from_file_location('diagnostic_service',p);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
profile,ex,_=service.authenticate('019b0046ce5613ca7e2a8a233f63138f5d197883d3f56606acd56b3b1ecded8d')
plan=json.loads((ex.ROOT/'source-author/plan.json').read_bytes());window=json.loads((ex.ROOT/'controller-intent.json').read_bytes())['window_binding']
import stage17_s180_archive_bundle_profile_v1 as bundle
ap=bundle.load_profile(bundle_root=service.ARCHIVE,runtime_root=Path('/'),expected=ex.archive.PhysicalBinding(7058,plan['storage']['implementation_profile_sha256']),deadline_ns=time.monotonic_ns()+60*10**9)
_,ledger,broker,_=ex._limits(plan,ap,window['end_monotonic_ns']);family=ex._sha(plan);start=time.monotonic_ns()
ledger=dataclasses.replace(ledger,deadline_ns=start+180*10**9)
with ex.stores.ProgramStore(ex.PROGRAM,scope_sha256=plan['storage']['program_scope_sha256'],family_id=family,limits=ledger,ext009_resolution_sha256=json.loads((ex.ROOT/'pilot-authorization.json').read_bytes())['prerequisite_bindings']['ext009_resolution_sha256']) as store:
 report=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),replay_seconds=(time.monotonic_ns()-start)/1e9,sequence=store._sequence,tip=store._previous,pending=list(store._capture_pending),family_states={k:v for k,v in store._states.items() if k.startswith(family)},limits=dataclasses.asdict(broker),directories=list(store.DIRECTORIES),metadata_count=sum(1 for _ in (store.root/'metadata').iterdir()),archive_count=sum(1 for _ in (store.root/'archives').iterdir()),staging_files=[])
print(json.dumps(report,sort_keys=True,indent=2))
