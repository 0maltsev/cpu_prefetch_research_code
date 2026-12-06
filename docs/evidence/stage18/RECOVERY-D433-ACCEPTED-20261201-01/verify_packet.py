"""Offline D435 evidence integrity; no stand, source generation or run authority."""
import hashlib
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent


def read(name):
    return json.loads((PACKET / name).read_bytes())


def bound(row):
    path = ROOT / row['path']
    assert path.resolve().is_relative_to(ROOT)
    raw = path.read_bytes()
    assert len(raw) == row['size_bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256'], row['path']


runpy.run_path(str(PACKET / 'verify_acceptance.py'), run_name='__main__')
manifest = read('evidence-manifest.json')
assert len({r['path'] for r in manifest['files']}) == len(manifest['files'])
for row in manifest['files']:
    bound(row)
sources = read('source-bindings.json')
for row in sources['files']:
    bound(row)
verification = read('verification.json')
assert verification['native_cases_per_mode'] == 38
assert verification['recovery_cases_per_mode'] == 19
assert verification['hardware_cases_per_mode'] == 19
assert verification['readiness_state'] == 'BLOCKED'
assert verification['reviewer_assignment_approved'] is True
assert verification['review_completed'] is False
assert verification['execution_authority'] is False
assert verification['research_measurements'] == verification['remote_commands_executed'] == 0
assert verification['operational_window_started'] is False
assert verification['ssh_exit_code'] == 255
assert all(row['exit_code'] == 0 for row in verification['accepted_checks'])
for mode in ('normal', 'sanitizer'):
    text = (PACKET / f'final-{mode}-tests.log').read_text()
    assert '[  PASSED  ] 38 tests.' in text
    assert '100% tests passed, 0 tests failed out of 1' in text
    for line in text.splitlines():
        if ': {"accepted_generation_verified"' in line:
            proof = json.loads(line.split(': ', 1)[1])
            break
    else:
        raise AssertionError('missing native test proof')
    assert proof['native_cases'] == 38
    assert proof['recovery_profile'] == 'BASELINE_H0_THEN_APPLY'
    assert proof['recovery_clocks_and_sleep_constructed'] is True
    assert proof['hardware_observations_constructed'] is True
    assert proof['physical_restoration_verified'] is False
    assert proof['native_image_sha256'] == verification['native_images'][mode]['sha256']
    assert proof['execution_authority'] is proof['operational_window_started'] is False
assert '483 implementation Draft 2020-12 schemas' in (PACKET / 'final-repository-checks.log').read_text()
assert 'error:' not in (PACKET / 'final-static-analysis.log').read_text()
assert 'Connection refused' in (PACKET / 'ssh-check.log').read_text()
assert read('document-scope.json')['changed_document_link_failures'] == []
assert read('document-scope.json')['preexisting_missing_links'] == 17
assert all((ROOT / name).read_text().split('\n\n')[1].startswith(
    '**STAGE18 RECOVERY A ACCEPTED AND IMPLEMENTED — D435') for name in ('README.md', 'STATUS.md', 'PLAN.md'))
print(json.dumps(dict(status='PASSED', native_cases_per_mode=38,
    selected_profile='BASELINE_H0_THEN_APPLY', reviewer_assignment_approved=True,
    review_completed=False, research_measurements=0, execution_authority=False), sort_keys=True))
