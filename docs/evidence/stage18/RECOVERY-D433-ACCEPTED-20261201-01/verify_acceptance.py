"""Check preserved proposal/acceptance bindings; does not grant run authority."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def bound(ref):
    path = ROOT / ref['path']
    assert path.resolve().is_relative_to(ROOT) and not path.is_symlink()
    data = path.read_bytes()
    assert len(data) == ref['size_bytes'], ref['path']
    assert hashlib.sha256(data).hexdigest() == ref['sha256'], ref['path']
    return path


selector = read(ROOT / 'config/stage18/approved-method-d402-d433-a-v1.json')
for name in ('previous_approved_method', 'recovery_proposal', 'accepted_amendment',
             'owner_acceptance', 'reviewer_designation'):
    bound(selector[name])
acceptance = read(bound(selector['owner_acceptance']))
for name in ('proposal', 'proposal_document', 'preserved_draft', 'previous_approved_method'):
    bound(acceptance[name])
expected = {
    'proposal': 'f84fa7356ae8e73dd851602b028f3e829161966e6218bc15d928a7e589052fd8',
    'proposal_document': 'a8e80350c568f901f51c194b7a7aa4a1dce4946e3398e15b3cae85fc90c4de9f',
    'preserved_draft': '371471dbdb2a521283072002191f3e945ebae323fae05f1e7e466cc267b81451',
    'previous_approved_method': 'a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382a5e2cd',
}
assert all(acceptance[key]['sha256'] == sha for key, sha in expected.items())
proposal = read(bound(acceptance['proposal']))
assert proposal['selected_profile'] is None and proposal['owner_approved'] is False
profile = proposal['profiles'][0]
profile_sha = hashlib.sha256(json.dumps(
    profile, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
assert profile == acceptance['selected_profile']
assert profile['profile_id'] == selector['selected_recovery_profile'] == 'BASELINE_H0_THEN_APPLY'
assert profile_sha == acceptance['selected_profile_canonical_sha256'] == selector['selected_profile_canonical_sha256']
assert profile_sha == '1a83c806ca55b5f012a4a82150fe53d939e1080484284cf43760b61b336fdec2'
assert acceptance['owner_answer'] == 'Approve A: recover at H0, then apply (recommended)'
assert acceptance['signature_claimed'] is False
assert selector['readiness_state'] == 'BLOCKED'
for obj in (selector, acceptance):
    assert obj['implementation_authority'] is True and obj['software_qualification_authority'] is True
    for key in ('execution_authority', 'measurement_authority', 'source_generation_authority',
                'empirical_qualification_authority', 'clock_q15_qualification_authority',
                'operational_window_start_authority', 'operational_window_reset_authority',
                'storage_release_authority', 'deletion_authority', 'independent_review_verified'):
        assert obj[key] is False, key
reviewer = read(bound(selector['reviewer_designation']))
assert reviewer['designated_name'] == reviewer['designation_owner_answer'] == 'oleg'
assert reviewer['assignment_approval_owner_answer'] == 'just approve it'
assert reviewer['assignment_approved'] is True
for key in ('independence_verified', 'authenticated_identity_verified', 'restricted_access_verified',
            'review_completed', 'signature_claimed', 'access_requirement_waived', 'execution_authority'):
    assert reviewer[key] is False, key
assert reviewer['signing_key'] is None and reviewer['account'] is None
print(json.dumps(dict(status='PASSED', selected_profile=profile['profile_id'],
    proposal_and_original_selector_preserved=True, reviewer='oleg', assignment_approved=True,
    review_completed=False, execution_authority=False), sort_keys=True))
