"""Exact conditional arithmetic only: no horizon, count, admission or launch."""
from fractions import Fraction as F
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
BINDINGS={'docs/evidence/stage18/ENTRY-D388-20261129-01/planning-diagnostic.json': '9e7ce1bd6613562056407e7ac316a27934f8ea79e879677328474fca15462334', 'docs/evidence/stage18/PILOT-PREPARATION-D387-20261129-01/pilot-audit.json': '55a551ba56521bedf8c3ee5996bafc7c03cdf58d182c7cbd8fd24e1b3a7cac4c', 'docs/evidence/stage18/STORAGE-D392-20261129-01/summary.json': 'ad46822aaf579a0df13fd06154d7959f9fc247097995fd85c59c1e9bbff41204', 'docs/evidence/stage18/NEXT-D393-20261129-01/stand-state.json': '3a448cfba12b2efdd0631f800d5581b543b14f6abcd18545f7ede467399d7303'}

def read(name):
    data=(ROOT/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==BINDINGS[name],name
    return json.loads(data)

def exact(x):return dict(numerator=x.numerator,denominator=x.denominator)
def ceil(x):return -(-x.numerator//x.denominator)

planning,audit,storage,stand=[read(n) for n in BINDINGS]
assert audit['captures']==180 and len(audit['per_capture'])==180
assert len({r['cell_ordinal'] for r in audit['per_capture']})==180
assert all(r['measurement_ns']==10**9 for r in audit['per_capture'])
assert audit['conditional_linear_projection']['maximum_defined_duration_ns']==199760485695
assert len(planning['context_group_diagnostic']['matched_context_horizons'])==18
assert stand['stage18_execution_started'] is False
assert all(v['ActiveState']=='inactive' and v['MainPID']=='0' and v['NRestarts']=='0' for v in stand['units'].values())
ratio=F(storage['new_primary_container_bytes'],storage['original_primary_container_bytes'])
free=stand['filesystem']['free_bytes_for_unprivileged']
workspace=512*1024**3;scratch=256*1024**3;reserve=16*1024**3
available=free-workspace-scratch-reserve
common=F(199760485695,10**9)
contexts=planning['context_group_diagnostic']['matched_context_horizons']
context_mean=sum((F(c['conditional_maximum_ns'],10**9) for c in contexts),F(0))/18
old_pilot=planning['resource_analogy']['original_archive_bytes']
scenarios=[]
for profile,horizon in [('UNCHANGED_COMMON_WINDOW_DIAGNOSTIC',common),('UNAPPROVED_18_CONTEXT_WINDOWS_DIAGNOSTIC',context_mean)]:
    for extra in (0,2,4,8,12):
        blocks=20+extra
        old=F(old_pilot)*blocks*(5+horizon)/6
        candidate=old*ratio
        windows=180*blocks*(5+horizon)
        scenarios.append(dict(profile=profile,confirmatory_blocks_illustrative_floor=20,
            additional_pilot_blocks_illustrative_only=extra,total_complete_blocks=blocks,captures=180*blocks,
            old_archive_analogy_bytes=exact(old),candidate_archive_analogy_bytes=exact(candidate),
            candidate_archive_analogy_ceiling_bytes=ceil(candidate),
            warmup_measurement_only_seconds=exact(windows),
            byte_difference_from_illustrative_capacity=available-ceil(candidate),
            arithmetic_fits_illustrative_capacity=candidate<=available,
            maximum_whole_study_old_codec_ratio_for_capacity=exact(F(available)/old),
            scientific_adequacy_of_counts_established=False,is_admission_budget=False))
assert not scenarios[0]['arithmetic_fits_illustrative_capacity']
assert scenarios[5]['arithmetic_fits_illustrative_capacity']
assert scenarios[7]['arithmetic_fits_illustrative_capacity']
assert not scenarios[8]['arithmetic_fits_illustrative_capacity']
result=dict(schema_version='cpu-prefetch-stage18-conditional-resource-audit/1',input_bindings=BINDINGS,
    evidence_scope='EXACT_ARITHMETIC_ON_RETAINED_DIAGNOSTICS_NOT_A_FORECAST',
    source_family_report_sha256=planning['resource_analogy']['source_pilot_report_sha256'],
    observed_primary_container_ratio=exact(ratio),source_ratio_captures=1,
    observed_free_bytes=free,illustrative_workspace_bytes=workspace,illustrative_scratch_bytes=scratch,
    illustrative_reserve_bytes=reserve,illustrative_archive_capacity_bytes=available,
    source_memory_available_bytes=stand['memory']['MemAvailable_bytes'],
    common_measurement_seconds_conditional_only=exact(common),context_mean_seconds_conditional_only=exact(context_mean),
    assumes_unchanged_effective_rate=True,assumes_uniform_archived_bytes_per_window_second=True,
    assumes_single_primary_capture_ratio_for_every_context_and_artifact_role=True,
    excludes_setup_source_generation_qualification_drain_recovery_archiving_analysis_restoration_time=True,
    s180_repetitions_per_setting=1,s180_sample_covariance_denominator=0,
    s180_repeated_temporal_covariance_estimable=False,
    scenarios=scenarios,selected_horizon=None,selected_pilot_count=None,selected_confirmatory_counts=None,
    stage17_rerun_authorized=False,new_measurements_authorized=False,phase18_authority=False)
print(json.dumps(result,sort_keys=True,indent=2))
