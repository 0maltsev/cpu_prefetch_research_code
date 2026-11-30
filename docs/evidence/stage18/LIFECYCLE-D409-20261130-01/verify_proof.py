"""Reproduce D409's scopes, fixed check counts and complete lifecycle timings."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

r=read(PACKET/'stand-proof.json');b=read(PACKET/'source-bindings.json')
old=read(PACKET.parent/'JOIN-D408-20261130-01/stand-proof.json')
assert r['status']=='PASSED' and r['profile']==old['profile']
assert r['source_family_report_sha256']==old['source_family_report_sha256']
assert r['source_bindings']==b['sources'] and len(b['sources'])==19
for n,h in b['sources'].items():assert sha(ROOT/'tools'/f'{n}.py')==h,n
for key,n in [('probe_body_sha256','probe-body.py'),('probe_launcher_sha256','probe-launcher.py')]:assert sha(PACKET/n)==b[key]
assert r['lifecycle_implementation_sha256']==b['lifecycle_implementation_sha256']
assert b['lifecycle_implementation_sha256']==hashlib.sha256(json.dumps({n:b['sources'][n] for n in ('stage18_capture_cold_lifecycle_v1','stage18_cold_qualification_pool_v1')},sort_keys=True,separators=(',',':')).encode()).hexdigest()
for key in ('release_authority','execution_authority','phase18_authority','scientific_validation_performed','d402_diagnostics_performed','whole_campaign_eta_qualified','production_pool_admitted','historical_data_changed','raw_copied_to_pc','hardware_controls_changed'):
 assert r[key] is False,key
assert r['new_research_measurements']==0
for u in (*r['pre_study_units'],*r['post_study_units']):
 assert all(k in u.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0'))
assert (r['topology']['2']['physical_package_id'],r['topology']['2']['core_id'])!=(r['topology']['3']['physical_package_id'],r['topology']['3']['core_id'])
assert r['wall_cap_seconds']==1800 and r['elapsed_ns']<1800*10**9
assert r['per_trial_wall_cap_seconds']==720 and r['child_cpu_seconds']==600
assert r['child_address_space_bytes']==r['parent_address_space_bytes']==1024**3
assert r['shared_free_space_reserve_bytes']==16*1024**3
assert r['retained_allocated_bytes']<=r['all_trial_quota_preflight_bytes']
assert r['all_trial_quota_preflight_bytes']==3*(4*1024**3+5*1024**2)
assert r['free_bytes_before']>=r['all_trial_quota_preflight_bytes']+r['shared_free_space_reserve_bytes']
assert [t['label'] for t in r['trials']]==['serial','parallel']
assert [t['execution_ordinals'] for t in r['trials']]==[[0],[0,1]]
assert [len(t['workers']) for t in r['trials']]==[1,2]
assert len(r['capture_manifests'])==3
summary=[];index=0
for trial,cpus in zip(r['trials'],([2],[2,3]),strict=True):
 assert trial['status']=='PASSED' and trial['elapsed_ns']<720*10**9
 assert trial['aggregate_quota_preflight_bytes']==len(cpus)*(4*1024**3+5*1024**2)
 assert trial['aggregate_quota_limit_bytes']==9*1024**3
 assert trial['requested_parent_address_space_bytes']==1024**3
 assert trial['verified_parent_address_space_bytes']==[1024**3]*2
 assert trial['sum_parent_and_worker_address_space_caps_bytes']==(1+len(cpus))*1024**3
 for key in ('filesystem_reservation_performed','cgroup_memory_reservation_performed','production_pool_admitted','scientific_validation_performed','execution_authority','release_authority','phase18_authority'):
  assert trial[key] is False
 for w,cpu,ordinal in zip(trial['workers'],cpus,trial['execution_ordinals'],strict=True):
  m=r['capture_manifests'][index];index+=1
  ready=w['ready'];done=w['completion']
  assert ready['pid']==ready['session']==ready['process_group']==done['pid']
  assert ready['parent_death_signal']==9 and ready['requested_cpu']==cpu and ready['verified_cpus']==[cpu]
  assert ready['requested_address_space_bytes']==1024**3 and ready['verified_address_space_bytes']==[1024**3]*2
  assert ready['requested_cpu_seconds']==600 and ready['verified_cpu_seconds']==[600]*2
  assert w['exit_code']==0 and 0<done['elapsed_ns']<=trial['elapsed_ns']
  assert done['maximum_resident_kib']*1024<=1024**3
  assert m['profile']==r['profile']
  assert m['capture_id']==done['capture_id']=='D409-retained-e'+str(ordinal)
  import sys
  sys.path.insert(0,str(ROOT/'tools'))
  from stage17_formal_archive_v1 import canonical
  raw=canonical(m)
  assert done['manifest']==dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
  assert m['status']=='VERIFIED_BYTES' and m['owned_worker_completion_and_successful_exit_required'] is True
  assert m['manifest_is_software_evidence_only'] is True
  for key in ('scientific_validation_performed','d402_diagnostics_performed','global_resource_admission_performed','source_generation_performed','release_authority','execution_authority','phase18_authority'):
   assert m[key] is False
  assert m['new_research_measurements']==0 and m['source_factories_consumed']==8
  assert m['original_artifact_identities_verified']==8 and m['original_joined_identities_verified']==2
  assert len(m['originals'])==8 and len(m['source_payloads'])==3 and len(m['joined'])==2
  assert len(m['python_qualification'])==6 and len(m['reopened_readbacks'])==20
  all_targets={ref['identity']['artifact_id']:ref['identity'] for ref in (*m['originals'].values(),*m['joined'].values())}
  assert len(all_targets)==10
  expected_python={v['identity']['artifact_id'] for v in (*m['joined'].values(),*[m['originals'][k] for k in ('control','node_order','warmup_schedule','measurement_schedule')])}
  assert {x['artifact_id'] for x in m['python_qualification']}==expected_python
  for x in (*m['python_qualification'],*m['reopened_readbacks']):
   target=all_targets[x['artifact_id']]
   assert (x['size_bytes'],x['sha256'])==(target['size_bytes'],target['sha256'])
  assert {(x['artifact_id'],x['backend']) for x in m['reopened_readbacks']}=={(n,backend) for n in all_targets for backend in ('native','reference')}
  assert all(x['backend']=='python-reference' for x in m['python_qualification'])
  refs=(*m['originals'].values(),*m['source_payloads'].values(),*m['joined'].values())
  assert len({x['identity']['artifact_id'] for x in refs})==13
  assert all(x['scope_sha256']==m['scope_sha256'] for x in refs)
  assert m['store_allocated_charge_bytes']==done['store_allocated_charge_bytes']<=4*1024**3
  assert m['store_entry_count']==done['store_entry_count']<=256
  assert all(x['physical']['size_bytes']<=2*1024**3 for x in refs)
  assert m['canonical_original_bytes']==sum(x['identity']['size_bytes'] for x in m['originals'].values())
  assert m['canonical_joined_bytes']==sum(x['identity']['size_bytes'] for x in m['joined'].values())
  timings=m['stage_timings'];groups={}
  for x in timings:
   assert x['elapsed_ns']>=0
   group=x['stage'].split('/')[0];groups[group]=groups.get(group,0)+x['elapsed_ns']
  assert sum(x['elapsed_ns'] for x in timings)<=m['elapsed_before_manifest_publication_ns']<=done['elapsed_ns']
  assert sum(x['stage'].startswith('publish/') for x in timings)==10
  assert sum(x['stage'].startswith('python/') for x in timings)==6
  assert sum(x['stage'].startswith('reopen/') for x in timings)==20
  summary.append(dict(trial=trial['label'],execution_ordinal=ordinal,worker_elapsed_ns=done['elapsed_ns'],
   stage_wall_ns=groups,after_stage_clock_and_manifest_overhead_ns=done['elapsed_ns']-sum(groups.values()),
   maximum_resident_kib=done['maximum_resident_kib'],canonical_original_bytes=m['canonical_original_bytes'],canonical_joined_bytes=m['canonical_joined_bytes'],store_allocated_charge_bytes=m['store_allocated_charge_bytes'],store_entries=m['store_entry_count']))
assert r['serial_parallel_capture0_targets_equal'] is True
for kind in ('originals','joined'):
 a=r['capture_manifests'][0][kind];b0=r['capture_manifests'][1][kind]
 assert {k:v['identity'] for k,v in a.items()}=={k:v['identity'] for k,v in b0.items()}
# Recheck continuity against D408's independently retained original targets.
m=r['capture_manifests'][0]
for key,ref in m['originals'].items():
 if ref['identity'].get('worker') is not None:
  assert ref['identity'] in [v['identity'] for v in old['archives']]
assert {(x['identity']['size_bytes'],x['identity']['sha256']) for x in m['joined'].values()}=={(v['identity']['size_bytes'],v['identity']['sha256']) for v in old['recipes']}
serial_ns=r['trials'][0]['elapsed_ns'];parallel_ns=r['trials'][1]['elapsed_ns']
# Capture1 is smaller and has no serial baseline: no equal-work speedup claim.
print(json.dumps(dict(status='PASSED',stand_proof_sha256=sha(PACKET/'stand-proof.json'),source_bindings_sha256=sha(PACKET/'source-bindings.json'),
 elapsed_ns=r['elapsed_ns'],serial_trial_elapsed_ns=serial_ns,parallel_trial_elapsed_ns=parallel_ns,
 serial_capture0_worker_elapsed_ns=summary[0]['worker_elapsed_ns'],parallel_capture0_worker_elapsed_ns=summary[1]['worker_elapsed_ns'],
 parallel_capture1_worker_elapsed_ns=summary[2]['worker_elapsed_ns'],serial_parallel_capture0_targets_equal=True,
 original_artifact_readbacks_after_reopening=48,joined_readbacks_after_reopening=12,extra_python_paths=18,
 python_complete_joined_streams=6,original_artifact_inputs_verified=24,retained_completed_stores=3,
 retained_allocated_bytes=r['retained_allocated_bytes'],completed_store_allocated_charge_bytes=sum(x['store_allocated_charge_bytes'] for x in summary),
 captures=summary,maximum_parent_plus_worker_as_caps_bytes=3*1024**3,
 scientific_validation_performed=False,d402_diagnostics_performed=False,whole_campaign_eta_qualified=False,
 seven_day_pilot_cap_feasibility_qualified=False,production_pool_admitted=False,new_research_measurements=0,
 execution_authority=False,release_authority=False,phase18_authority=False,
 limitations=['two different historical capture sizes; only capture0 has both serial and concurrent observations',
 'cold archive lifecycle only, excluding scientific validation, source generation, native collection and D402 analysis',
 'preflight quota arithmetic is not kernel filesystem or cgroup reservation',
 'no prospective long-window throughput bound, global custody/access admission or campaign ETA']),sort_keys=True,indent=2))
