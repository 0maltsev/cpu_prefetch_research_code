"""Phase/role conditional storage worksheet, not an admission or storage policy."""
from collections import defaultdict
from fractions import Fraction as F
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
BINDINGS={'docs/evidence/stage18/ENTRY-D394-20261129-01/archive-census.json': '6cd3d7a352c552455b5473a88cbf3440c03a0633e306dce6d7eb6c95fb49cb52', 'docs/evidence/stage18/ENTRY-D388-20261129-01/planning-diagnostic.json': '9e7ce1bd6613562056407e7ac316a27934f8ea79e879677328474fca15462334', 'docs/evidence/stage18/STORAGE-D392-20261129-01/summary.json': 'ad46822aaf579a0df13fd06154d7959f9fc247097995fd85c59c1e9bbff41204', 'docs/evidence/stage18/NEXT-D393-20261129-01/stand-state.json': '3a448cfba12b2efdd0631f800d5581b543b14f6abcd18545f7ede467399d7303'}

def read(name):
 data=(ROOT/name).read_bytes();assert hashlib.sha256(data).hexdigest()==BINDINGS[name],name
 return json.loads(data)
def exact(x):return dict(numerator=x.numerator,denominator=x.denominator)
def ceil(x):return -(-x.numerator//x.denominator)
census,planning,storage,stand=[read(name) for name in BINDINGS]
assert census['status']=='PASSED' and census['archives']==1440 and len(census['contexts'])==18
assert census['compressed_payload_bytes_read']==0 and census['source_physical_hashes_freshly_reverified'] is False
ratio=F(storage['new_primary_container_bytes'],storage['original_primary_container_bytes'])
h={(r['placement'],r['working_set_class'],r['load_level']):F(r['conditional_maximum_ns'],10**9) for r in planning['context_group_diagnostic']['matched_context_horizons']}
context_lookup={r['context_id']:r for r in census['contexts']}
free=stand['filesystem']['free_bytes_for_unprivileged'];reserved=784*1024**3;available=free-reserved
primary_old=F(0);schedule=F(0);controls=nodes=F(0)
for row in census['contexts']:
 t=h[(row['placement'],row['working_set_class'],row['load_level'])];roles=row['roles']
 primary_old+=roles['S180_PRIMARY_RAW:warmup']['physical_bytes']+t*roles['S180_PRIMARY_RAW:measurement']['physical_bytes']
 schedule+=roles['S180_PREPARED_SCHEDULE:warmup']['physical_bytes']+t*roles['S180_PREPARED_SCHEDULE:measurement']['physical_bytes']
 controls+=roles['S180_CAPTURE_CONTROL:None']['physical_bytes'];nodes+=roles['S180_NODE_ORDER:None']['physical_bytes']
groups=defaultdict(list)
for row in census['source_header_manifest']:
 if row['role'] in ('S180_PREPARED_SCHEDULE','S180_NODE_ORDER'):
  groups[(row['role'],row['phase'],row['canonical_sha256'],row['canonical_size_bytes'])].append(row)
shared=F(0);group_report=[]
for (role,phase,digest,size),members in sorted(groups.items(),key=lambda x:str(x[0])):
 scale=F(1)
 if role=='S180_PREPARED_SCHEDULE' and phase=='measurement':
  windows={h[(context_lookup[m['context_id']]['placement'],context_lookup[m['context_id']]['working_set_class'],context_lookup[m['context_id']]['load_level'])] for m in members}
  assert len(windows)==1,'sharing may not cross different future measurement horizons'
  scale=windows.pop()
  assert len({m['context_id'] for m in members})==1
 assert len({m['canonical_size_bytes'] for m in members})==1
 representative=max(m['source_physical']['size_bytes'] for m in members)
 shared+=representative*scale
 group_report.append(dict(role=role,phase=phase,canonical_sha256=digest,canonical_size_bytes=size,
  retained_original_copies=len(members),contexts=sorted({m['context_id'] for m in members}),
  original_representative_physical_bytes=representative,future_scale_conditional=exact(scale)))
assert sum(len(v) for v in groups.values())==540
assert len(groups)==42
assert sum(r['role']=='S180_PREPARED_SCHEDULE' for r in group_report)==36
assert sum(r['role']=='S180_NODE_ORDER' for r in group_report)==6
rows=[]
for mode,other in [('NO_NEW_SOURCE_SHARING',schedule+controls+nodes),('UNQUALIFIED_PROSPECTIVE_SOURCE_SHARING',shared+controls)]:
 for extra in (0,2,4,8,12):
  count=20+extra;projected=count*(primary_old*ratio+other)
  max_ratio=(F(available,count)-other)/primary_old
  rows.append(dict(mode=mode,illustrative_confirmatory_floor=20,illustrative_additional_pilot_blocks=extra,
   total_complete_blocks=count,conditional_archive_bytes=exact(projected),conditional_archive_ceiling_bytes=ceil(projected),
   illustrative_capacity_difference_bytes=available-ceil(projected),arithmetic_fits_illustrative_capacity=projected<=available,
   required_primary_container_ratio_at_capacity=exact(max_ratio),pilot_count_scientifically_justified=False,
   source_sharing_policy_approved=False,is_admission_budget=False))
assert rows[0]['arithmetic_fits_illustrative_capacity'] is False
assert rows[5]['arithmetic_fits_illustrative_capacity'] is True
assert rows[7]['arithmetic_fits_illustrative_capacity'] is False
print(json.dumps(dict(schema_version='cpu-prefetch-stage18-d394-phase-role-storage-diagnostic/1',input_bindings=BINDINGS,
 source_family_report_sha256=census['source_family_report_sha256'],contexts=18,captures_per_block=180,
 observed_primary_ratio=exact(ratio),observed_free_bytes=free,illustrative_reserved_bytes=reserved,
 illustrative_archive_capacity_bytes=available,
 phase_role_weighted_conditional_per_block=dict(primary_at_old_codec=exact(primary_old),primary_at_sampled_codec=exact(primary_old*ratio),
  schedules_at_old_codec=exact(schedule),node_orders_at_old_codec=exact(nodes),controls_fixed_at_old_sizes=exact(controls),
  unqualified_shared_sources_at_old_representative_sizes=exact(shared)),
 original_schedule_and_node_archives=540,unique_canonical_source_contents=42,source_content_groups=group_report,
 assumptions=['unchanged per-context bytes per measurement second','five-second warmup retained for analogy only',
 'single-capture primary compression ratio extrapolated to every primary stream','existing schedule codec ratio unchanged',
 'controls and node orders held at prior sizes; control growth unbudgeted',
 'source sharing is an unqualified future representation, not permission to delete historical files',
 'new wrapper/index/receipt/integrity costs and new representation effects not budgeted',
 'retained original one-second schedule sharing does not prove sharing for ungenerated long sources'],
 scenarios=rows,actual_durations_selected=False,pilot_count_selected=False,covariance_estimated=False,
 observed_hash_identity_is_not_new_byte_reconstruction_qualification=True,
 old_files_changed=False,raw_payload_transferred=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
