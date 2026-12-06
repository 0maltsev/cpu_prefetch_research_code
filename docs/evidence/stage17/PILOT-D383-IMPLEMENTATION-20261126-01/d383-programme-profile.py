from pathlib import Path
import importlib.util,time,json,cProfile,pstats,io,datetime
package=Path('/opt/cpu-prefetch-s180-service-8')
spec=importlib.util.spec_from_file_location('diagnostic_service',package/'stage17_s180_service_v1.py');service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
profile,ex,_=service.authenticate('649550f2cca7d4cee3a9038322c58700b4545eacac079925d18ec36aa5dfa9b5')
plan=ex.archive.parse_json((ex.ROOT/'source-author/plan.json').read_bytes());window=json.loads((ex.ROOT/'controller-intent.json').read_bytes())['window_binding']
import stage17_s180_archive_bundle_profile_v1 as bundle
ap=bundle.load_profile(bundle_root=service.ARCHIVE,runtime_root=Path('/'),expected=ex.archive.PhysicalBinding(7058,plan['storage']['implementation_profile_sha256']),deadline_ns=time.monotonic_ns()+60*10**9)
native,ledger,_,_=ex._limits(plan,ap,window['end_monotonic_ns']);family=ex._sha(plan)
decl=json.loads((service.COMMON/'config/stage17/d362-s180-storage-commitments-v1.json').read_bytes())
unrelated={k:decl[k] for k in ('reserved_bytes','reserved_inodes','workspace_committed_bytes','scratch_committed_bytes')};unrelated['declaration_sha256']=ex.DECLARATION_SHA
# Existing proved arithmetic is read-only input for timing filesystem checks;
# it cannot build a resource/source/qualification/experiment owner.
envelope=json.loads((ex.ROOT/'resource-admission.json').read_bytes())['envelope']
start=time.monotonic_ns();timings=[];deadline=start+300*10**9
with ex.programme.own_programme(plan=plan,window_binding=window,program_root=ex.PROGRAM,custody_limits=ledger,deadline_ns=deadline,preparation_deadline_ns=deadline) as owner:
 timings.append(dict(operation='original_replay_and_snapshot',seconds=(time.monotonic_ns()-start)/1e9))
 for label,fn in [('complete_stamp_check',lambda:owner.check(plan_sha256=family)),('full_physical_accounting',lambda:owner._store.physical_accounting()),('complete_resource_storage_replay',lambda:ex.resources._storage(plan,envelope,ledger,ex.PROGRAM,unrelated,owner))]:
  start=time.monotonic_ns();prof=cProfile.Profile();prof.enable();fn();prof.disable();stream=io.StringIO();pstats.Stats(prof,stream=stream).sort_stats('cumulative').print_stats(12)
  timings.append(dict(operation=label,seconds=(time.monotonic_ns()-start)/1e9,profile=stream.getvalue()))
 inventory=len(owner._snapshot);records=owner._store._sequence
print(json.dumps(dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),software_only=True,hardware_writes=0,source_payload_bytes_read=0,native_launched=False,original_programme_changed=False,inventory_objects=inventory,ledger_records=records,timings=timings),sort_keys=True,indent=2))
