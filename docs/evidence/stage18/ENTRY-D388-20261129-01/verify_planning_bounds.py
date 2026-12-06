"""Reproduce planning arithmetic; synthetic probes are never stand evidence."""
from dataclasses import replace
from decimal import Decimal, ROUND_CEILING, localcontext
from fractions import Fraction
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools'))
import calibration_statistics as stats


def bound(value):
    return dict(numerator=value.numerator, denominator=value.denominator)


def calculate():
    # Existing synthetic fixtures, with minimal positive future exposure and
    # 59 all-zero, equal-weight independent probe runs in every cell.
    fixture = runpy.run_path(str(ROOT / 'tests/test_calibration_statistics.py'))
    config = replace(fixture['config'](), planned_blocks=20, planned_runs=3600)
    cells = []
    for cell in fixture['cells']():
        runs = tuple(replace(cell.runs[0], run_id=f'{cell.cell_id}-probe-{i}') for i in range(59))
        cells.append(replace(cell, runs=runs, planned_run_ids=tuple(r.run_id for r in runs),
                             planned_confirmatory_runs=20, scheduled_events_per_run=1))
    result = stats.evaluate_matrix(config, cells)
    assert result.planned_offered_events == 3600
    assert result.matrix_probability_lower == 0 and not result.passes
    _, squared, upper = stats.p_upper([(100, 0)] * 59)
    assert squared == Fraction(1, 59)
    assert all(row.p_hat == 0 and row.p_upper == upper for row in result.cell_bounds)

    # Independently invert the ideal equal-weight formula at two precisions.
    required = []
    for precision in (80, 160):
        with localcontext() as context:
            context.prec = precision
            value = (Decimal(3600) / Decimal('0.05'))**2 * Decimal(18000).ln() / 2
            required.append(int(value.to_integral_value(rounding=ROUND_CEILING)))
    assert required == [25396745280, 25396745280]
    n = required[0]
    # Use the original accepted outward arithmetic; no billion-row allocation.
    at = Fraction(stats._margin_up(Fraction(1, n), stats.WORK_PRECISION))
    below = Fraction(stats._margin_up(Fraction(1, n-1), stats.WORK_PRECISION))
    assert 1 - 3600 * at >= Fraction(19, 20)
    assert 1 - 3600 * below < Fraction(19, 20)

    pilot_path = ROOT / 'docs/evidence/stage17/PILOT-D386-COMPLETE-20261129-01/family-validation.json'
    pilot_raw = pilot_path.read_bytes()
    pilot = json.loads(pilot_raw)
    archives = sum(row['expected_physical']['size_bytes'] for row in pilot['original_archive_epochs'])
    assert archives == 44192728025
    audit = json.loads((ROOT / 'docs/evidence/stage18/PILOT-PREPARATION-D387-20261129-01/pilot-audit.json').read_bytes())
    longest = audit['conditional_linear_projection']['maximum_defined_duration_ns']
    contexts = json.loads((Path(__file__).parent/'pilot-contexts.json').read_bytes())
    assert contexts['source_plan_sha256'] == audit['plan_sha256']
    assert len(contexts['captures']) == 180
    assert {row['execution_ordinal'] for row in contexts['captures']} == set(range(180))
    by_ordinal = {row['execution_ordinal']:row for row in audit['per_capture']}
    groups = defaultdict(list)
    for row in contexts['captures']:
        assert row['measurement_ns'] == 10**9 and row['warmup_ns'] == 5*10**9
        assert row['cell_ordinal'] == by_ordinal[row['execution_ordinal']]['cell_ordinal']
        groups[(row['placement'], row['working_set_class'], row['load_level'])].append(
            by_ordinal[row['execution_ordinal']]['conditional_linear_primary_duration_ns'])
    assert len(groups) == 18 and all(len(values) == 10 for values in groups.values())
    context_mean = Fraction(sum(max(values) for values in groups.values()), 18*10**9)
    context_size = Fraction(archives * 20) * (5 + context_mean) / 6
    scenarios = []
    for duration in (10**9, 10*10**9, 60*10**9, longest, 200*10**9):
        horizon = Fraction(duration, 10**9)
        windows = 3600 * (5 + horizon)
        size = Fraction(archives * 20) * (5 + horizon) / 6
        scenarios.append(dict(measurement_ns=duration, blocks_per_platform=20,
            captures_per_platform=3600, illustrative_bootstrap_warmup_ns=5*10**9,
            windows_only_seconds=bound(windows), windows_only_hours=bound(windows/3600),
            archive_bytes_linear_analogy=bound(size),
            archive_bytes_linear_analogy_ceiling=-(-size.numerator//size.denominator),
            excludes_setup_drain_recovery_archiving_analysis_and_restoration=True,
            same_archive_bytes_per_window_second_assumed=True,
            is_admission_budget=False, is_selected_horizon=False))
    return dict(schema_version='cpu-prefetch-stage18-entry-planning-diagnostic/1',
        evidence_scope='SYNTHETIC_ARITHMETIC_AND_CONDITIONAL_RESOURCE_ANALOGIES_ONLY',
        zero_loss_bound=dict(method_id=stats.MATRIX_METHOD_ID, arithmetic_profile=stats.ARITHMETIC_PROFILE_ID,
            synthetic=True, cells=180, blocks=20, future_events_per_capture=1,
            independent_all_zero_probe_runs_per_cell=59, p_upper=str(upper),
            matrix_probability_lower=str(result.matrix_probability_lower), passes=result.passes,
            required_equal_weight_all_zero_probe_runs_per_cell_in_optimistic_example=n,
            boundary_checked_with_original_outward_arithmetic=True,
            real_calibration_or_feasibility_evidence=False),
        resource_analogy=dict(source_pilot_report_sha256=hashlib.sha256(pilot_raw).hexdigest(),
            original_archives=1440, original_archive_bytes=archives,
            original_pilot_captures=180, original_warmup_seconds=5, original_measurement_seconds=1,
            final_repetitions_chosen=False, archive_quota_available_not_evaluated=True,
            compression_or_runtime_guarantee=False, scenarios=scenarios),
        context_group_diagnostic=dict(not_an_authorized_design=True,
            assumes_uniform_archive_bytes_per_window_second_across_contexts=True,
            contexts=18, paired_package_hardware_cases_per_context=10,
            mean_of_context_maximum_conditional_seconds=bound(context_mean),
            archive_bytes_linear_analogy=bound(context_size),
            archive_bytes_linear_analogy_ceiling=-(-context_size.numerator//context_size.denominator),
            matched_context_horizons=[dict(placement=k[0],working_set_class=k[1],load_level=k[2],
                conditional_maximum_ns=max(v)) for k,v in sorted(groups.items())]),
        execution_authority=False, phase18_authority=False)


if __name__ == '__main__':
    print(json.dumps(calculate(), sort_keys=True, indent=2))
