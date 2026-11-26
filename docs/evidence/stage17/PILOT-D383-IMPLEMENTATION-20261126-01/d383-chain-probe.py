from pathlib import Path
import sys,os,json,time,ctypes,unittest,hashlib,datetime
from collections import Counter
from unittest import mock
repo=Path(sys.argv[1]);cap=int(sys.argv[2]);output=Path(sys.argv[3])
sys.path[:0]=[str(repo/'tests'),str(repo/'tools')]
import stage17_s180_execution_v1 as ex
import stage17_s180_archive_bundle_profile_v1 as bundle
import test_stage17_s180_plan_admission_v1 as test
old=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d381-1')
plan=ex.archive.parse_json((old/'source-author/plan.json').read_bytes());window=json.loads((old/'controller-intent.json').read_bytes())['window_binding']
ap=bundle.load_profile(bundle_root=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-877271c-stand-1'),runtime_root=Path('/'),expected=ex.archive.PhysicalBinding(7058,plan['storage']['implementation_profile_sha256']),deadline_ns=time.monotonic_ns()+60*10**9)
_,ledger,_,_=ex._limits(plan,ap,window['end_monotonic_ns'])
decl=json.loads(Path('/opt/cpu-prefetch-s180-common-0919b87-1/config/stage17/d362-s180-storage-commitments-v1.json').read_bytes())
unrelated={k:decl[k] for k in ('reserved_bytes','reserved_inodes','workspace_committed_bytes','scratch_committed_bytes')};unrelated['declaration_sha256']=ex.DECLARATION_SHA
envelope=json.loads((old/'resource-admission.json').read_bytes())['envelope']
family=ex._sha(plan);real_clock=time.monotonic_ns;real_statvfs=os.statvfs
started=real_clock();until=started+600*10**9;events=[];offset=[0]
with ex.programme.own_programme(plan=plan,window_binding=window,program_root=ex.PROGRAM,custody_limits=ledger,deadline_ns=until,preparation_deadline_ns=until) as owner:
 initial=owner.check(plan_sha256=family);original_snapshot=dict(owner._snapshot)
 def probe(label):
  begin=real_clock()
  with mock.patch.object(os,'statvfs',real_statvfs), mock.patch.object(ex.resources.planning,'BLUEPRINT_SHA256','e95183365023a06b9da0d6cdff042bce556b9eb60c701dfb0f9e6df6ca22685c'):
   if label=='RESOURCE':ex.resources._storage(plan,envelope,ledger,ex.PROGRAM,unrelated,owner)
   elif label=='PLAN':owner.check(plan_sha256=family)
  elapsed=real_clock()-begin
  # Conservative model covers physics/qualification/compatibility costs that
  # the explicit software test doubles do not measure. It is not a stand
  # performance claim. Actual storage checks still run at full retained scale.
  bound=(25 if label=='PREPARE' else 10)*10**9
  padding=max(0,bound-elapsed);offset[0]+=padding
  events.append(dict(operation=label,actual_ns=elapsed,conservative_charge_ns=elapsed+padding))
 test.PlanAdmissionTests.replay_probe=staticmethod(probe)
 os.environ['STAGE17_TEST_ADMISSION_NS']=str(cap)
 case=test.PlanAdmissionTests('test_bridged_carrier_reaches_signed_ext008_ext009_ext010_without_dispatch')
 result=unittest.TestResult();body_start=real_clock()
 with mock.patch.object(time,'monotonic_ns',side_effect=lambda:real_clock()+offset[0]):case.run(result)
 body_elapsed=real_clock()-body_start
 test.PlanAdmissionTests.replay_probe=None
 assert owner._scan()==original_snapshot
 if not owner.failed:assert initial==owner.check(plan_sha256=family)
 errors=[text for _,text in result.errors+result.failures]
 passed=result.wasSuccessful()
 doc=dict(observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),software_only=True,explicit_software_physics_doubles=True,real_crypto_source_store_semantics=True,real_retained_programme_checks=True,inventory_objects=initial['inventory_objects'],ledger_records=initial['ledger_records'],tested_transaction_cap_ns=cap,qualified_transaction_cap_ns=ex.journal.METADATA_NS,cumulative_metadata_cap_ns=ex.budgets.EXTERNAL_TIME['public_preflight_ns'],deadline_renewed=False,native_launched=False,captures=0,hardware_writes=0,original_programme_unchanged=True,complete_chain_and_launch_replay_passed=passed,counts=dict(Counter(e['operation'] for e in events)),events=events,actual_chain_ns=body_elapsed,conservative_chain_ns=body_elapsed+offset[0],total_actual_ns=real_clock()-started,errors=errors)
 output.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in doc.items() if k not in ('events','errors')},sort_keys=True,indent=2))
if cap==120*10**9:
 assert not passed and errors and any(message in e for e in errors for message in ('original resource deadline expired','original scoped metadata deadline expired','S180 journal: metadata deadline expired')),'old cumulative budget must reproduce exhaustion'
else:
 assert passed,errors
 assert doc['conservative_chain_ns']<cap and cap==360*10**9
