"""Exact conditional budget arithmetic; proposal remains inactive and unqualified."""
import hashlib,json,sys
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'));import stage17_raw_stream_decoder_v1 as wire

def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(x):return dict(numerator=x.numerator,denominator=x.denominator)
def ceil(x):return -(-x.numerator//x.denominator)
# Independent elementary variance identity check, synthetic bits only. This
# verifies the written diagnostic algebra, not its scientific adequacy.
algebra_cases=0
for bits in ([0,0,1,0,1,0,0],[1,0,0,0,0,1,0,0,1], [0,1]*8):
 N=len(bits);K=sum(bits);mean=F(K,N)
 for b in (1,2,3):
  sums=[sum(bits[j:j+b]) for j in range(N-b+1)];M=len(sums)
  direct=b*sum((F(v,b)-mean)**2 for v in sums)/M/(mean*(1-mean))
  formula=F(sum((N*v-b*K)**2 for v in sums),M*b*K*(N-K))
  assert direct==formula;algebra_cases+=1
proposal_path=ROOT/'config/stage18/proposals/d402-qhcb8-v1.json';p=read(proposal_path)
assert p['state']=='PROPOSED_NOT_ACTIVE' and p['complete_blocks']==8 and p['maximum_captures']==8*180==1440
for key in ('qualification_authority','source_generation_authority','execution_authority','phase18_authority','storage_release_authority'):assert p[key] is False
for key in ('base_selected_science','projection_source'):
 b=p[key];assert sha(ROOT/b['path'])==b['sha256'] and (ROOT/b['path']).stat().st_size==b['size_bytes']
assert len(p['contexts'])==18 and len({r['context_id'] for r in p['contexts']})==18
assert len(p['blocks'])==8 and sum(b['hardware_first']=='H0' for b in p['blocks'])==4
assert sum(i+1 for i,b in enumerate(p['blocks']) if b['hardware_first']=='H0')==sum(i+1 for i,b in enumerate(p['blocks']) if b['hardware_first']=='H1')
assert len(p['covariance']['keys'])==36 and len({tuple(k['key_words_u32_le']) for k in p['covariance']['keys']})==36
for key in p['covariance']['keys']:
 digest=hashlib.sha256((p['covariance']['key_derivation_label']+'\x00'+key['family']+'\x00'+key['subset']).encode()).digest()
 assert key['key_words_u32_le']==[int.from_bytes(digest[:4],'little'),int.from_bytes(digest[4:8],'little')]
project=read(ROOT/p['projection_source']['path']);h={}
for r in project['context_group_diagnostic']['matched_context_horizons']:
 w={'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC','BEYOND_LLC':'BEYOND_LLC'}[r['working_set_class']];h[r['placement']+'_'+w+'_'+r['load_level']]=r['conditional_maximum_ns']
for row in p['contexts']:assert row['measurement_horizon_ns']==ceil(F(h[row['context_id']],10**9))*10**9
contexts={r['context_id']:r for r in p['contexts']}
comparison_path=ROOT/'docs/evidence/stage18/CONTEXT-CODEC-D401-20261130-01/stand-comparison.json';c=read(comparison_path);assert c['status']=='PASSED' and len(c['source_archives'])==72
snap=read(PACKET/'capacity-snapshot.json');reserves=784*1024**3;capacity=min(6*10**12,snap['filesystem']['free_bytes_for_unprivileged']-reserves)
assert capacity>0
old_blueprint=read(ROOT/'config/stage17/d310-s180-blueprint-v1.json');by_ordinal={r['execution_ordinal']:r for r in old_blueprint['captures']}
old_report_path=ROOT/'docs/evidence/stage18/LAYOUT-D400-20261130-01/stand-layout-comparison.json';old_report=read(old_report_path);assert old_report['status']=='PASSED'
old_counts={r['execution_ordinal']:r['offered_counts'] for r in old_report['captures']};volumes={}
for row in old_blueprint['captures']:
 cid=row['placement']+'_'+{'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC','BEYOND_LLC':'BEYOND_LLC'}[row['working_set_class']]+'_'+row['load_level'];seconds=F(contexts[cid]['measurement_horizon_ns'],10**9)
 for j,phase in enumerate(('warmup','measurement')):
  _,pw,cw,_=wire.row_layout(row['warmup_run_id' if j==0 else 'run_id']);scale=F(1) if j==0 else seconds
  # Budget consumer as if every offered event is accepted: no loss credit.
  for worker,width in [('producer',pw),('consumer',cw)]:volumes[(cid,phase,worker)]=volumes.get((cid,phase,worker),F(0))+old_counts[row['execution_ordinal']][j]*width*scale
samples={}
for source in c['source_archives']:samples[(source['context']['context_id'],source['phase'],source['worker'])]=source
assert set(samples)==set(volumes)
census=read(ROOT/'docs/evidence/stage18/ENTRY-D394-20261129-01/archive-census.json');control_fixed=control_growth=F(0)
for row in census['contexts']:
 cid=row['context_id'];physical=row['roles']['S180_CAPTURE_CONTROL:None']['physical_bytes'];control_fixed+=physical;control_growth+=physical*(5+F(contexts[cid]['measurement_horizon_ns'],10**9))/6
# Shared sources are conditional analogies, not admissions of all42 contents.
headers=census['source_header_manifest'];distinct={}
for row in headers:
 if row['role'] not in ('S180_NODE_ORDER','S180_PREPARED_SCHEDULE'):continue
 key=(row['role'],row['canonical_sha256']);old=distinct.get(key)
 if old is None or row['source_physical']['size_bytes']>old['source_physical']['size_bytes']:distinct[key]=row
assert len(distinct)==42
shared=F(0)
for row in distinct.values():
 scale=F(contexts[row['context_id']]['measurement_horizon_ns'],10**9) if row['role']=='S180_PREPARED_SCHEDULE' and row['phase']=='measurement' else F(1)
 shared+=row['source_physical']['size_bytes']*scale
# The D392 full custody proof includes additional independent/reopened joined
# readbacks. Its cost is an overhead analogy, not a production ETA or bound.
proof_path=ROOT/'docs/evidence/stage18/STORAGE-D392-20261129-01/summary.json';proof=read(proof_path)
life_seconds_per_byte=F(str(proof['elapsed_seconds']))/proof['primary_canonical_bytes']
canonical_per_block=sum(volumes.values())
window_seconds=F(180*5)+10*sum(F(r['measurement_horizon_ns'],10**9) for r in p['contexts'])
recovery_seconds=2*60;profiles=[];scenarios=[]
for level in (7,9):
 primary=calls=F(0)
 for key,volume in volumes.items():
  s=samples[key];cost=next(x for x in s['levels'] if x['level']==level)
  primary+=volume*F(cost['component_accounted_container_bytes'],s['canonical_bytes'])
  calls+=volume*F(cost['compression_call_ns'],s['canonical_bytes'])
 profiles.append(dict(level=level,conditional_no_loss_primary_bytes_per_block=exact(primary),conditional_primary_compression_call_ns_per_block=exact(calls)))
 for main_blocks in (0,20,30,40):
  total=8+main_blocks
  for inflation in (F(1),F(11,10),F(5,4)):
   archive=total*(primary*inflation+shared+control_growth)
   scenarios.append(dict(level=level,pilot_blocks=8,illustrative_main_blocks=main_blocks,main_count_scientifically_selected=False,primary_cost_inflation=exact(inflation),
    conditional_archive_ceiling_bytes=ceil(archive),conditional_available_archive_bytes=capacity,conditional_headroom_bytes=capacity-ceil(archive),arithmetic_fits=archive<=capacity,
    warmup_measurement_recovery_seconds=exact(total*(window_seconds+recovery_seconds)),single_core_primary_compression_call_seconds_proxy=exact(total*calls/10**9),
    total_elapsed_time_estimate_qualified=False,whole_storage_budget_qualified=False))
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-d402-proposal-budget/1',proposal_sha256=sha(proposal_path),source_codec_comparison_sha256=sha(comparison_path),
 source_retained_native_report_sha256=sha(old_report_path),capacity_snapshot_sha256=sha(PACKET/'capacity-snapshot.json'),pilot_captures=1440,overlapping_tail_variance_algebra_synthetic_cases=algebra_cases,
 conditional_no_loss_primary_canonical_bytes_per_block=exact(canonical_per_block),
 d392_custody_proof_summary_sha256=sha(proof_path),pilot_serial_d392_full_proof_seconds_analogy=exact(8*canonical_per_block*life_seconds_per_byte),
 d392_full_proof_cost_is_production_eta=False,window_seconds_per_complete_block=exact(window_seconds),pilot_windows_and_recovery_hours_lower_bound=exact(8*(window_seconds+recovery_seconds)/3600),
 illustrative_available_archive_bytes=capacity,workspace_scratch_reserve_bytes=reserves,profiles=profiles,scenarios=scenarios,
 conditional_fixed_control_bytes_per_block=exact(control_fixed),conditional_proportional_control_bytes_per_block=exact(control_growth),conditional_shared_source_bytes_per_block=exact(shared),
 assumptions=['one historical capture per context, not all180 treatments or future long windows','source counts and old run-ID widths scaled linearly; consumer budgeted at all offered events',
 'control growth and old representative source costs are unqualified analogies','wrappers, custody/index, filesystem charges and full operational costs are not complete',
 'no compression concurrency or actual all-in campaign ETA inferred','scientific adequacy/LOO review and final repetition counts unresolved'],
 counts_or_horizons_activated=False,scientific_or_resource_admission=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
