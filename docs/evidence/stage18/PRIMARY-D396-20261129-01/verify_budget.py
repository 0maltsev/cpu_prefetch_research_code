"""Exact conditional phase/codec/control sensitivity; no scientific freeze."""
from fractions import Fraction as F
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
BINDINGS={'docs/evidence/stage18/PRIMARY-D396-20261129-01/stand-comparison.json': '1dd786e5c50a3477a66212ad895f9c0f5a5430ea80e2a4a3294b9ded03f326d0', 'docs/evidence/stage18/ENTRY-D394-20261129-01/archive-census.json': '6cd3d7a352c552455b5473a88cbf3440c03a0633e306dce6d7eb6c95fb49cb52', 'docs/evidence/stage18/ENTRY-D388-20261129-01/planning-diagnostic.json': '9e7ce1bd6613562056407e7ac316a27934f8ea79e879677328474fca15462334', 'docs/evidence/stage18/ENTRY-D394-20261129-01/role-budget-diagnostic.json': 'd1008d1f70b90ba5a64314beca22510b7642e1375fa44e46825523633e89d908', 'docs/evidence/stage18/SOURCE-D395-20261129-01/post-proof-stand-state.json': '639660218ae6846b57aa35c3d4f9025bf556fdf7044233f642315ccd188420ac'}

def read(name):
 raw=(ROOT/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==BINDINGS[name],name
 return json.loads(raw)
def exact(x):return dict(numerator=x.numerator,denominator=x.denominator)
def ceil(x):return -(-x.numerator//x.denominator)
def frac(value):return F(value['numerator'],value['denominator'])
comparison,census,planning,prior,stand=[read(n) for n in BINDINGS]
assert comparison['status']=='PASSED' and len(comparison['sources'])==4
assert all(s['full_source_hashes_verified'] for s in comparison['sources'])
assert comparison['level3_matches_original_d392_published_byte_count'] is True
assert sum(s['canonical_bytes'] for s in comparison['sources'])==2222380392
assert census['archives']==1440 and len(census['contexts'])==18
levels=(3,5,7,9);phases=('warmup','measurement')
h={(r['placement'],r['working_set_class'],r['load_level']):F(r['conditional_maximum_ns'],10**9) for r in planning['context_group_diagnostic']['matched_context_horizons']}
shared=frac(prior['phase_role_weighted_conditional_per_block']['unqualified_shared_sources_at_old_representative_sizes'])
free=stand['filesystem']['free_bytes_for_unprivileged'];reserves=784*1024**3;available=free-reserves
controls_fixed=F(0);controls_proportional=F(0);volumes={phase:F(0) for phase in phases}
for row in census['contexts']:
 t=h[(row['placement'],row['working_set_class'],row['load_level'])];roles=row['roles']
 control=roles['S180_CAPTURE_CONTROL:None']['physical_bytes'];controls_fixed+=control
 controls_proportional+=control*(5+t)/6
 for phase in phases:
  volumes[phase]+=roles['S180_PRIMARY_RAW:'+phase]['canonical_bytes']*(1 if phase=='warmup' else t)
models=[];scenarios=[]
for level in levels:
 ratios={};cost={};per_phase=[]
 for phase in phases:
  streams=[s for s in comparison['sources'] if s['phase']==phase]
  rows=[next(x for x in s['levels'] if x['level']==level) for s in streams]
  assert all(x['all_block_roundtrips_match'] for x in rows)
  old=sum(s['original_physical']['size_bytes'] for s in streams)
  new=sum(x['component_accounted_container_bytes'] for x in rows)
  ns=sum(x['compression_call_ns'] for x in rows)
  canonical=sum(s['canonical_bytes'] for s in streams)
  ratios[phase]=F(new,old);cost[phase]=F(ns,canonical)
  per_phase.append(dict(phase=phase,original_container_bytes=old,component_accounted_candidate_bytes=new,
   observed_container_ratio=exact(ratios[phase]),observed_compression_call_ns=ns,canonical_bytes=canonical,
   observed_call_ns_per_canonical_byte=exact(cost[phase])))
 primary=F(0)
 for row in census['contexts']:
  t=h[(row['placement'],row['working_set_class'],row['load_level'])];roles=row['roles']
  primary+=ratios['warmup']*roles['S180_PRIMARY_RAW:warmup']['physical_bytes']
  primary+=ratios['measurement']*roles['S180_PRIMARY_RAW:measurement']['physical_bytes']*t
 call_proxy=sum((volumes[p]*cost[p] for p in phases),F(0))
 models.append(dict(level=level,phases=per_phase,conditional_primary_bytes_per_complete_block=exact(primary),
  conditional_primary_compression_call_ns_per_complete_block=exact(call_proxy)))
 for mode,control in [('FIXED_CONTROL_SIZE_DIAGNOSTIC',controls_fixed),('PROPORTIONAL_CONTROL_GROWTH_SENSITIVITY',controls_proportional)]:
  for extra in (0,2,4,8,12):
   count=20+extra;archive=count*(primary+shared+control)
   scenarios.append(dict(level=level,control_model=mode,illustrative_confirmatory_blocks=20,
    illustrative_additional_pilot_blocks=extra,total_complete_blocks=count,captures=180*count,
    conditional_archive_bytes=exact(archive),conditional_archive_ceiling_bytes=ceil(archive),
    illustrative_archive_capacity_difference_bytes=available-ceil(archive),arithmetic_fits=archive<=available,
    conditional_primary_compression_call_ns=exact(count*call_proxy),
    pilot_count_scientifically_justified=False,is_admission_budget=False,is_total_elapsed_time_estimate=False))
selected=lambda level,mode:next(r for r in scenarios if r['level']==level and r['control_model']==mode and r['illustrative_additional_pilot_blocks']==4)
assert not selected(5,'FIXED_CONTROL_SIZE_DIAGNOSTIC')['arithmetic_fits']
assert selected(7,'FIXED_CONTROL_SIZE_DIAGNOSTIC')['arithmetic_fits']
assert selected(9,'FIXED_CONTROL_SIZE_DIAGNOSTIC')['arithmetic_fits']
assert not selected(7,'PROPORTIONAL_CONTROL_GROWTH_SENSITIVITY')['arithmetic_fits']
assert not selected(9,'PROPORTIONAL_CONTROL_GROWTH_SENSITIVITY')['arithmetic_fits']
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-d396-profile-budget-sensitivity/1',input_bindings=BINDINGS,
 evidence_scope='EXACT_ARITHMETIC_ON_ONE_CAPTURE_CODEC_OBSERVATIONS_AND_UNVALIDATED_PLANNING_PROJECTIONS',
 observed_free_bytes=free,illustrative_workspace_scratch_reserve_bytes=reserves,illustrative_archive_capacity_bytes=available,
 contexts=18,captures_per_block=180,observed_compression_source_captures=1,
 conditional_shared_source_bytes_per_block=exact(shared),fixed_control_bytes_per_block=exact(controls_fixed),
 proportional_control_bytes_per_block=exact(controls_proportional),models=models,scenarios=scenarios,
 lowest_tested_level_crossing_four_extra_blocks_fixed_controls=7,
 four_extra_blocks_selected_as_pilot_count=False,proportional_control_model_is_not_a_measured_forecast_or_upper_bound=True,
 source_sharing_software_verified_contents=2,all_context_source_sharing_costs_qualified=False,
 new_durable_candidate_container_publication_verified=False,all_context_or_long_window_codec_ratio_qualified=False,
 scientific_count_or_horizon_selected=False,production_profile_selected=False,phase18_authority=False,
 assumptions=['S180 linear effective-rate projections are not validated horizons',
 'one-capture phase-specific primary ratios extrapolated to all contexts',
 'future shared schedule/node sizes use historical representative codec sizes',
 'new wrapper/index/recipe/custody costs and failed/replacement retention not fully budgeted',
 'fixed-control baseline holds old controls constant',
 'proportional-control sensitivity scales old control sizes by total proposed-window time; actual growth unknown',
 'single-core call-time proxy excludes all other work and is not a campaign runtime estimate']),sort_keys=True,indent=2))
