"""D402 approval/method bindings only; no run, data analysis or authority issuance."""
import hashlib
import itertools
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from check_canonical import canonicalize


def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def bound(ref):
    path=ROOT/ref['path']
    assert path.resolve().is_relative_to(ROOT) and not path.is_symlink()
    assert path.stat().st_size==ref['size_bytes'] and sha(path)==ref['sha256'],ref['path']
    return path


selector_path=ROOT/'config/stage18/approved-method-d402-v1.json'
s=read(selector_path);a=read(PACKET/'owner-acceptance.json')
assert s['state']=='OWNER_APPROVED_FOR_IMPLEMENTATION_ONLY'
assert s['method_id']=='D402-QHCB8-v1' and s['base_protocol_version']=='2.0.0-pre.3'
assert a['owner_answer']=='approve' and a['scientific_method_approved'] is True
assert a['signature_claimed'] is False
assert a['amendment_id']=='AMEND-2.0.0-pre.3-STAGE18-QHCB8-IMPLEMENTATION-v1'
for key in ('approved_method_contract','approved_method_document','accepted_amendment',
            'owner_acceptance','preserved_draft_amendment','previous_selected_science'):
    bound(s[key])
assert s['owner_acceptance']['path']==str((PACKET/'owner-acceptance.json').relative_to(ROOT))
assert s['approved_method_contract']==a['method_contract']
assert s['approved_method_document']==a['proposal'] and s['preserved_draft_amendment']==a['draft_amendment']
assert a['proposal']['sha256']=='88e151b6069ed509f2daf5338784550497ab68ff3f1948b132f0c09bfa411d59'
assert a['method_contract']['sha256']=='bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6'
assert a['draft_amendment']['sha256']=='6bf5d106bd1c339c8414bd2811121b2d739d57fce6571431a2d135012304e7f0'
assert s['previous_selected_science']['sha256']=='d53d99217959862a2a870789cd170f7ba2e52d2861825f3b384416dfcd29d45a'
p=read(bound(s['approved_method_contract']))
assert p['state']=='PROPOSED_NOT_ACTIVE' and p['proposal_id']==s['method_id']
assert p['base_selected_science']==s['previous_selected_science']
bound(p['projection_source'])
for obj in (s,a):
    for key in ('implementation_authority','software_qualification_authority'):assert obj[key] is True
    for key in ('empirical_qualification_authority','source_generation_authority','measurement_authority',
                'operational_window_start_authority','execution_authority','custody_exception_authority',
                'storage_release_authority','deletion_authority','independent_review_verified',
                'final_repetitions_selected','selected_science_profile_activated','exact_operational_budget_frozen'):
        assert obj[key] is False,key
for key in ('clock_q15_qualification_authority','phase18_authority','operational_window_reset_authority',
            'live_plan_selected','final_horizons_qualified'):assert s[key] is False
assert s['readiness_state']=='BLOCKED' and len(s['remaining_gates'])==5
assert a['phase18_execution_authority'] is False and a['final_measurement_horizons_qualified'] is False
assert p['complete_blocks']==a['complete_pilot_blocks']==8
assert p['captures_per_block']==a['captures_per_complete_block']==180
assert p['maximum_captures']==a['maximum_pilot_captures']==1440
contexts=p['contexts']
assert len(contexts)==a['context_count']==18 and len({c['context_id'] for c in contexts})==18
assert {(c['placement'],c['working_set_class'],c['load_level']) for c in contexts}==set(itertools.product(
    ('NEAR','FAR'),('L2_RESIDENT','LLC_RESIDENT','BEYOND_LLC'),('L025','L050','L075')))
assert all(c['settings_per_complete_block']==10 and 5*10**9<=c['measurement_horizon_ns']<=200*10**9 for c in contexts)
assert len(p['blocks'])==8 and sum(b['hardware_first']=='H0' for b in p['blocks'])==4
assert all(b['hardware_second']!=b['hardware_first'] and {b['hardware_first'],b['hardware_second']}=={'H0','H1'} for b in p['blocks'])
assert sum(i+1 for i,b in enumerate(p['blocks']) if b['hardware_first']=='H0')==sum(i+1 for i,b in enumerate(p['blocks']) if b['hardware_first']=='H1')
assert p['warmup']['duration_ns']==5*10**9 and p['recovery']['duration_ns']==60*10**9
assert p['primary_effective_count_threshold']==200000 and p['secondary_effective_count_threshold']==2000000
assert p['zero_loss']['measurement_full_must_equal_zero'] is True
assert p['zero_loss']['warmup_full_retained_and_reported_separately'] is True
assert p['covariance']['bootstrap_replicates']==20000
assert p['covariance']['families']==dict(H1=7,H2=20,H3_TRAIN=270,H3_VALIDATION=540)
assert len(p['covariance']['keys'])==36 and len({tuple(k['key_words_u32_le']) for k in p['covariance']['keys']})==36
for k in p['covariance']['keys']:
    d=hashlib.sha256((p['covariance']['key_derivation_label']+'\0'+k['family']+'\0'+k['subset']).encode()).digest()
    assert k['key_words_u32_le']==[int.from_bytes(d[:4],'little'),int.from_bytes(d[4:8],'little')]
assert p['prospective_operational_cap_seconds']==7*86400
assert p['stop_on_first_known_measurement_full_or_low_neff'] is True
assert p['stop_on_first_measurement_or_correctness_failure'] is True
for key in ('automatic_retry','adaptive_horizon_extension','discard_or_replace_full_or_low_neff',
            'pilot_or_confirmatory_count_promotion_permitted','source_generation_authority','execution_authority',
            'qualification_authority','phase18_authority','storage_release_authority',
            'whole_storage_budget_qualified','total_runtime_estimate_qualified'):
    assert p[key] is False,key
for obj in (a,s,p):canonicalize(obj)
print(json.dumps(dict(status='PASSED',method_id=s['method_id'],method_selector_sha256=sha(selector_path),
    owner_acceptance_sha256=sha(PACKET/'owner-acceptance.json'),accepted_amendment_sha256=s['accepted_amendment']['sha256'],
    proposal_and_draft_preserved=True,selected_science_profile_activated=False,approved_pilot_blocks=8,
    approved_candidate_contexts=18,approved_maximum_pilot_captures=1440,bootstrap_keys_verified=36,
    implementation_authority=True,software_qualification_authority=True,source_generation_authority=False,
    empirical_qualification_authority=False,execution_authority=False,release_authority=False,
    final_horizons_or_counts_qualified=False,operational_budget_qualified=False),sort_keys=True,indent=2))
