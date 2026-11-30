"""Offline D433 proposal integrity; no approval, native backend or experiment."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent
PROPOSAL='config/stage18/proposals/d433-recovery-order-v1.json'
AUTHORITY=('implementation_authority','software_qualification_authority','source_generation_authority',
    'clock_q15_qualification_authority','native_qualification_authority','empirical_qualification_authority',
    'measurement_authority','operational_window_start_authority','operational_window_reset_authority',
    'storage_release_authority','deletion_authority','execution_authority','phase18_authority')


def read(name):return json.loads((PACKET/name).read_bytes())


def verify(row):
    path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
    raw=path.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']


def main():
    manifest=read('evidence-manifest.json');sources=read('source-bindings.json');review=read('review-bindings.json');docs=read('document-scope.json');v=read('verification.json')
    assert manifest['base_revision']==sources['base_revision']==v['base_revision']=='26f2d62'
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert len(sources['preserved_files'])==158 and not sources['existing_production_components_modified']
    assert sources['immutable_scientific_sources_unchanged'] is sources['stage17_evidence_unchanged'] is sources['approved_selector_unchanged'] is True
    proposal=json.loads((ROOT/PROPOSAL).read_bytes())
    for row in [*manifest['files'],*sources['preserved_files'],*docs['preexisting_documents'],review['proposal'],*review['documents'],*proposal['references'],*proposal['review_documents']]:verify(row)
    assert review['proposal']['path']==PROPOSAL and review['documents']==proposal['review_documents']
    assert review['selected_profile'] is proposal['selected_profile'] is None
    assert review['owner_approved'] is proposal['owner_approved'] is False
    assert proposal['state']=='PROPOSED_REQUIRES_OWNER_PROFILE_SELECTION' and proposal['readiness_state']=='BLOCKED'
    for key in AUTHORITY:assert proposal[key] is False,key
    assert proposal['independent_review_verified'] is proposal['main_study_recovery_selected'] is False
    assert proposal['scope']=='D402_EIGHT_BLOCK_NONCONFIRMATORY_PILOT_ONLY'
    expected={
        'BASELINE_H0_THEN_APPLY':('ORIGINAL_COMPLETE_H0_PRESTATE',['VERIFY_COMPLETE_H0_BASELINE','RECOVER_60S_AT_H0','RECHECK_H0_AND_ORIGINAL_WINDOW','APPLY_AND_VERIFY_DECLARED_NEXT_STATE','EXISTING_WARMUP_DRAIN_RESET_AND_CAPTURE']),
        'APPLY_THEN_RECOVER_TARGET':('VERIFIED_DECLARED_NEXT_H0_OR_H1',['VERIFY_COMPLETE_H0_BASELINE','APPLY_AND_VERIFY_DECLARED_NEXT_STATE','RECOVER_60S_AT_TARGET','RECHECK_TARGET_AND_ORIGINAL_WINDOW','EXISTING_WARMUP_DRAIN_RESET_AND_CAPTURE'])}
    assert proposal['recommended_profile']=='BASELINE_H0_THEN_APPLY' and len(proposal['profiles'])==2
    assert {row['profile_id'] for row in proposal['profiles']}==set(expected)
    for profile,binding in zip(proposal['profiles'],review['profiles'],strict=True):
        state,sequence=expected[profile['profile_id']]
        assert profile==dict(profile_id=profile['profile_id'],recovery_hardware_state=state,chronology=sequence)
        assert binding['profile_id']==profile['profile_id'] and binding['canonical_sha256']==hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    common=proposal['common'];assert common['recovery_applications']==16
    assert common['target_recovery_ns']==common['minimum_observed_recovery_ns']==60000000000
    assert common['recovery_evidence_clock']=='CLOCK_MONOTONIC_RAW' and common['operational_window_clock']=='CLOCK_MONOTONIC'
    for key in ('one_profile_for_all_plots','including_first_plot','clock_domains_must_not_be_subtracted','scheduler_overshoot_retained','complete_cpu_prestate_required','unknown_or_failed_readback_prohibits_capture','no_automatic_retry','profile_id_bound_to_every_plot','baseline_readback_records_required','application_begin_end_observations_required','application_and_recovery_evidence_use_same_raw_clock'):assert common[key] is True,key
    assert common['intentional_experiment_work_during_recovery'] is common['profile_label_alone_establishes_observed_chronology'] is False
    base=json.loads((ROOT/'config/stage18/proposals/d402-qhcb8-v1.json').read_bytes())
    conserved=proposal['unchanged_method']
    assert conserved.pop('all_other_terms_bound_by_original_contract') is True
    assert conserved=={key:base[key] for key in conserved}
    assert (base['complete_blocks'],base['captures_per_block'],base['maximum_captures'])==(8,180,1440)
    assert len(base['contexts'])==18 and base['warmup']['duration_ns']==5000000000 and base['prospective_operational_cap_seconds']==604800
    selector=json.loads((ROOT/'config/stage18/approved-method-d402-v1.json').read_bytes())
    for key in ('approved_method_contract','approved_method_document','accepted_amendment','owner_acceptance','previous_selected_science','preserved_draft_amendment'):verify(selector[key])
    assert selector['implementation_authority'] is True and selector['execution_authority'] is False and selector['readiness_state']=='BLOCKED'
    assert read('before.json')['recovery_order_proposal_absent_at_base'] is True
    assert read('repository-checks-result.json')['exit_code']==0
    assert '483 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert docs['baseline_revision']=='26f2d62' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==7 and not docs['changed_document_link_failures']
    assert v['selected_profile'] is None and v['owner_approval_recorded'] is False
    for key in ('native_behavior_changed','native_tests_executed','new_native_sanitizer_claim','stand_commands_executed','operational_window_started','execution_authority'):assert v[key] is False,key
    assert v['research_measurements']==0 and v['metadata_consistency_verified'] is True
    for name in ('README.md','STATUS.md','PLAN.md'):
        assert (ROOT/name).read_text().split('\n\n')[1].startswith('**STAGE18 RECOVERY ORDER PROPOSAL — D433')
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=158,
        proposal_sha256=review['proposal']['sha256'],profiles=2,selected_profile=None,
        research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
