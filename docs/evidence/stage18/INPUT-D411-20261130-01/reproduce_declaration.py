"""Compact proof of a synthetic candidate; never a selected/runnable campaign."""
import hashlib
import json
from pathlib import Path
import sys
import time
from fractions import Fraction

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_input_v1 as inputs
from test_stage18_pilot_input_v1 import fixture
from jsonschema import Draft202012Validator


def main():
    value=inputs.build(**fixture(),deadline_ns=time.monotonic_ns()+60*10**9)
    inputs.verify(value,deadline_ns=time.monotonic_ns()+60*10**9)
    path=ROOT/'config/schemas/stage18-pilot-input-declaration-v1.schema.json'
    validator=Draft202012Validator(json.loads(path.read_bytes()));validator.validate(value)
    assert all(value[k] is False for k in inputs.UNQUALIFIED_FIELDS)
    raw=inputs.archive.canonical(value)
    prior_path=ROOT/'docs/evidence/stage18/PILOT-D402-PROPOSAL-20261130-01/budget.json'
    prior=json.loads(prior_path.read_bytes())['pilot_windows_and_recovery_hours_lower_bound']
    floor=Fraction(prior['numerator'],prior['denominator'])*3600*10**9
    assert floor.denominator==1 and floor.numerator==value['minimum_windows_and_recovery_ns']
    run_ids=[row[k] for row in value['captures'] for k in ('run_id','warmup_run_id')]
    assert len(set(run_ids))==2880
    uses={s['source_ordinal']:0 for s in value['schedules']}
    for row in value['captures']:
        for phase in row['native_phase_windows']:uses[phase['source_ordinal']]+=1
    assert set(uses.values())=={10}
    print(json.dumps(dict(schema_version='cpu-prefetch-stage18-input-declaration-software-proof/1',
        status='SOFTWARE_CONTRACT_VERIFIED',data_kind='SYNTHETIC_CANDIDATE_NOT_SELECTED',
        declaration_sha256=hashlib.sha256(raw).hexdigest(),declaration_bytes=len(raw),
        implementation_sha256=hashlib.sha256((ROOT/'tools/stage18_pilot_input_v1.py').read_bytes()).hexdigest(),
        schema_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        prior_budget_sha256=hashlib.sha256(prior_path.read_bytes()).hexdigest(),
        approved_selector_sha256=value['approved_selector_sha256'],
        captures=len(value['captures']),complete_blocks=len(value['block_inputs']),whole_plots=len(value['whole_plots']),
        unique_run_ids=len(set(run_ids)),schedule_slots=len(value['schedules']),
        declared_arena_namespaces=len({s['arena_namespace'] for s in value['shared_contexts']}),
        declared_node_order_namespaces=len({s['node_order_namespace'] for s in value['shared_contexts']}),
        consumers_per_schedule=10,
        first_hardware_states=[x['requested_hardware_state'] for x in value['whole_plots']][::2],
        recovery_before_each_plot_ns=60*10**9,minimum_windows_and_recovery_ns=value['minimum_windows_and_recovery_ns'],
        fixed_window_floor_matches_prior_approved_worksheet=True,
        source_artifact_format='SCHEDULE-ABS-U64BE-v1',source_tick_domain=value['source_tick_domain'],
        source_count_basis=value['source_count_basis'],synthetic_source_ceiling_model=value['source_ceiling_model'],
        first_capture_identity=value['captures'][0]['run_identity'],last_capture_identity=value['captures'][-1]['run_identity'],
        actual_counts_bound=False,physical_sources_generated=False,randomization_provenance_verified=False,
        native_adapter_implemented=False,whole_operational_eta_qualified=False,research_data_read=False,
        new_research_measurements=0,stand_commands_issued=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))


if __name__=='__main__':main()
