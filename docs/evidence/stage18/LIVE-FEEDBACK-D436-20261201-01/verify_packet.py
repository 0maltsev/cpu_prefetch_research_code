"""Offline D436 evidence integrity, not a launch or scientific-validity grant."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent


def read(name):
    return json.loads((PACKET / name).read_bytes())


def bound(row):
    path = ROOT / row['path']
    assert path.resolve().is_relative_to(ROOT)
    raw = path.read_bytes()
    assert len(raw) == row['size_bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256'], row['path']


manifest = read('evidence-manifest.json')
assert len({r['path'] for r in manifest['files']}) == len(manifest['files'])
for row in manifest['files']:
    bound(row)
sources = read('source-bindings.json')
for row in [*sources['changed_files'], *sources['preserved_files']]:
    bound(row)
v = read('verification.json')
assert sources['base_revision'] == v['base_revision'] == manifest['base_revision']
assert v['controller_cases_per_mode'] == 24 and v['hardware_recovery_cases_per_mode'] == 38
assert v['live_cases_per_mode'] == 15
assert v['red_regression_observed'] is True and v['red_regression_exit_code'] == 8
assert v['readiness_state'] == 'BLOCKED'
assert v['review_completed'] is v['execution_authority'] is v['raw_release_authority'] is False
assert v['research_measurements'] == v['scientific_stand_commands'] == 0
assert v['operational_window_started'] is v['full_native_parent_bridge_complete'] is False
assert v['live_adapter_establishes_durability'] is False
assert v['final_cleanup_and_custody_still_required'] is True
assert all(c['exit_code'] == 0 for c in v['accepted_checks'])
for mode in ('normal', 'sanitizer'):
    log = (PACKET / f'{mode}-native-tests.log').read_text()
    assert '[  PASSED  ] 24 tests.' in log and '[  PASSED  ] 38 tests.' in log
    assert '100% tests passed, 0 tests failed out of 2' in log
    proofs = [json.loads(line.split(': ', 1)[1]) for line in log.splitlines()
              if ': {"accepted_generation_verified"' in line]
    assert len(proofs) == 2
    for kind, count in (('session', 24), ('hardware', 38)):
        proof = next(p for p in proofs if p['native_cases'] == count)
        assert proof['native_image_sha256'] == v['native_images'][mode][kind]['sha256']
        assert proof['execution_authority'] is proof['operational_window_started'] is False
        if kind == 'session':
            assert proof['capture_cannot_supply_primary_gate'] is True
            assert proof['validated_archive_feedback_required'] is True
for name in ('live-tests.log', 'live-debug-tests.log'):
    log = (PACKET / name).read_text()
    assert 'Ran 15 tests' in log and '100% tests passed, 0 tests failed out of 1' in log
assert 'Which is: 1440' in (PACKET / 'before-tests.log').read_text()
assert '1 FAILED TEST' in (PACKET / 'before-tests.log').read_text()
assert '483 implementation Draft 2020-12 schemas' in (PACKET / 'repository-checks.log').read_text()
assert 'error:' not in (PACKET / 'static-analysis.log').read_text()
stand = read('stand-observation.json')
assert stand['host'] == 'cpu-prefetch-v5' and stand['effective_uid'] == 0
assert stand['live_research_services'] == [] and stand['service_query_exit'] == 0
assert stand['observation_only'] is True
assert stand['experiment_started'] is stand['hardware_modified'] is False
docs = read('document-scope.json')
assert docs['changed_document_link_failures'] == [] and docs['preexisting_missing_links'] == 17
assert all((ROOT / name).read_text().split('\n\n')[1].startswith(
    '**STAGE18 LIVE CONTINUATION FEEDBACK VERIFIED — D436') for name in ('README.md', 'STATUS.md', 'PLAN.md'))
print(json.dumps(dict(status='PASSED', native_cases_per_mode=62, live_cases_per_mode=15,
    full_native_parent_bridge_complete=False, research_measurements=0, execution_authority=False), sort_keys=True))
