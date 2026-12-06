"""Read-only qualification of D394 planning metadata, never run admission."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PROPOSAL = 'docs/decisions/0394-stage18-context-specific-horizons-proposal.md'
EXPECTED = 'a829e4fee0ed10983adee7d1b64e68a7c1f46dd89eed015a8a5176e3e0347e24'
PROFILE = 'config/stage18/selected-science-d388-d389-d394-v1.json'


def read(path):
    return json.loads((ROOT/path).read_bytes())


def verify_binding(ref):
    assert set(ref) == {'path', 'size_bytes', 'sha256'}
    path = ROOT/ref['path']
    assert path.resolve().is_relative_to(ROOT) and '..' not in Path(ref['path']).parts
    raw = path.read_bytes()
    assert len(raw) == ref['size_bytes'] and hashlib.sha256(raw).hexdigest() == ref['sha256']
    return ref['path']


profile = read(PROFILE)
old_path = verify_binding(profile['predecessor'])
old = read(old_path)
assert profile['schema_version'] == 'cpu-prefetch-stage18-selected-science/2'
assert profile['profile_id'] == 'STAGE18-RESEARCH-D388-D389-D394-v1'
assert hashlib.sha256((ROOT/PROPOSAL).read_bytes()).hexdigest() == EXPECTED
assert profile['amendments'][:2] == old['amendments']
assert profile['owner_acceptances'][:2] == old['owner_acceptances']
for ref in profile['amendments'] + profile['owner_acceptances']:
    verify_binding(ref)
acceptance = read(profile['owner_acceptances'][-1]['path'])
assert acceptance['owner_answer'] == 'allow'
assert acceptance['proposal']['path'] == PROPOSAL
assert acceptance['proposal']['sha256'] == EXPECTED
verify_binding(acceptance['proposal'])
assert acceptance['architecture_approved'] is True
assert acceptance['planning_implementation_authorized'] is True
assert all(acceptance[k] is False for k in (
    'actual_measurement_horizons_selected', 'pilot_count_selected', 'final_repetitions_selected',
    'scientific_freeze_established', 'independent_review_verified', 'measurement_authority',
    'qualification_authority', 'phase18_execution_authority', 'storage_release_authority', 'deletion_authority'))

assert profile['captures_per_complete_block'] == 180
assert profile['primary_effective_count_threshold'] == 200000
assert profile['delta_star_symbolic'] == 'ln(21/20)'
assert all(profile[k] is False for k in (
    'exact_operational_budget_frozen', 'execution_authority', 'independent_review_verified',
    'phase18_authority', 'scientific_freeze_established', 'qualification_authority', 'storage_release_authority'))
assert all(profile[k] is None for k in ('final_repetitions', 'pilot_count', 'bootstrap_configuration'))
for key in ('load_reference', 'loss_contract', 'budget_planning_preference'):
    assert profile[key] == old[key]
verify_binding(profile['budget_planning_preference'])

horizons = profile['measurement_horizons']
assert horizons['context_count'] == 18 and len(horizons['contexts']) == 18
assert horizons['one_fixed_horizon_per_context'] is True
assert horizons['matched_package_hardware_windows_required'] is True
assert horizons['horizons_frozen'] is False
assert all(horizons[k] is None for k in (
    'numerical_selector', 'quantile_stability_criteria', 'event_block_sensitivity_freeze',
    'warmup_recovery_freeze', 'qualification_pilot_design', 'repeated_temporal_covariance'))
expected = set(itertools.product(('NEAR', 'FAR'), ('L2_RESIDENT', 'LLC_RESIDENT', 'BEYOND_LLC'),
                                 ('L025', 'L050', 'L075')))
actual = {(r['placement'], r['working_set_class'], r['load_level']) for r in horizons['contexts']}
assert actual == expected
assert len({r['context_id'] for r in horizons['contexts']}) == 18
for row in horizons['contexts']:
    assert set(row) == {'context_id', 'placement', 'working_set_class', 'load_level',
                        'settings_per_complete_block', 'measurement_horizon_ns'}
    w = {'L2_RESIDENT': 'L2', 'LLC_RESIDENT': 'LLC', 'BEYOND_LLC': 'BEYOND_LLC'}[row['working_set_class']]
    assert row['context_id'] == f"{row['placement']}_{w}_{row['load_level']}"
    assert row['settings_per_complete_block'] == 10 and row['measurement_horizon_ns'] is None
assert sum(r['settings_per_complete_block'] for r in horizons['contexts']) == 180
interpretation = profile['interpretation']
assert interpretation['h2'] == 'CONTEXT_SPECIFIC_FINITE_WINDOW_RESPONSES_DURATION_INCLUDED'
assert interpretation['disclosure_required'] is True
assert all(interpretation[k] is False for k in (
    'common_duration_factor_isolation_claim', 'stationary_population_claim', 'horizon_invariant_effect_claim'))
assert 'measurement_horizon_ns' not in profile  # version1 consumers cannot assume a global field
print('PASS: exact D394 approval/amendment lineage, 18 complete contexts/180 settings, unchanged gates/rates, no numerical or execution authority.')
