from pathlib import Path
import sys,json,time,hashlib,copy
repo=Path.cwd();sys.path[:0]=[str(repo/'tools')]
import stage17_s180_plan_prepare_v1 as planning
import stage17_formal_archive_runtime_v1 as runtime
import subprocess
sizing=json.loads((repo/'config/stage17/d362-s180-stand-sizing-v1.json').read_bytes())
proof=repo/'docs/evidence/stage17/PILOT-S180-STOP-20261124T113434Z/failure-details.json'
bank=json.loads(proof.read_bytes())['bank.json'];assert bank['source_count']==len(bank['sources'])==36
lookup={tuple(row['record'][key] for key in ('placement','working_set_class','load_level','phase')):row for row in bank['sources']}
exact=copy.deepcopy(sizing);exact['source_count_basis']='EXACT_DECLARED_COUNTS'
for bp,entry in zip(sorted(exact['blueprint']['captures'],key=lambda r:r['execution_ordinal']),exact['captures'],strict=True):
 for phase,p in zip(('warmup','measurement'),entry['phases'],strict=True):
  source=lookup[tuple(bp[k] for k in ('placement','working_set_class','load_level'))+(phase,)]
  p['offered_count']=source['offered_count'];p['source_artifact']={k:source['record']['binary'][k] for k in ('artifact_id','sha256')}
outputs=[]
for label,path in [('ORIGINAL_FROZEN',repo/'build/stage17-s180-release-34247ce/cpu_prefetch_runner'),('REPAIRED_CLEAN_RELEASE',repo/'build/stage17-s180-repair-release-55f4065/cpu_prefetch_runner')]:
 identity=json.loads(subprocess.check_output([str(path),'--stage17-s180-runtime-identity-v1'],timeout=30))
 document=copy.deepcopy(exact);document['source_revision']=identity['source_revision']
 worker=runtime.ImageBinding(path.resolve(),path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
 try:
  result=planning.native_layouts(document,worker=worker,deadline_ns=time.monotonic_ns()+120*10**9)
  assert label=='REPAIRED_CLEAN_RELEASE' and len(result['captures'])==180 and identity['source_dirty'] is False
  assert result['execution_authority'] is False
  outputs.append(dict(worker=label,status='PASSED_REALIZED_ID_LAYOUTS',worker_sha256=worker.sha256,source_revision=identity['source_revision'],source_dirty=identity['source_dirty'],captures=180))
 except planning.PlanError as error:
  assert label=='ORIGINAL_FROZEN' and 'bounded opaque ID' in str(error)
  outputs.append(dict(worker=label,status='REPRODUCED_ORIGINAL_REJECTION',error=str(error),worker_sha256=worker.sha256))
print(json.dumps(dict(status='RETAINED_BANK_METADATA_NATIVE_CONTRACT_VERIFIED',source_jobs=36,original_generation_repeated=False,retained_research_payload_read=False,bank_metadata_origin_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),outputs=outputs,source_provenance_verified=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
