"""Offline reviewer-gate amendment consistency; no execution action."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];PACKET=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import stage17_formal_archive_v1 as archive
v=json.loads((PACKET/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
s=json.loads((ROOT/'config/stage18/approved-method-d402-d433-a-d442-v1.json').read_bytes())
for key in ('previous_approved_method','numerical_engine_contract','accepted_amendment','acceptance_decision','approved_pilot_storage_policy'):
 row=s[key];raw=(ROOT/row['path']).read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
assert s['owner_acceptance']['exact_reply']=='delete this requirement, i approve deletion'
base=json.loads((ROOT/s['numerical_engine_contract']['path']).read_bytes());effective=json.loads(archive.canonical(base))
effective['covariance']['independent_review_required']=s['governance_overrides']['covariance.independent_review_required']
effective['readiness_prerequisites'][0]=s['governance_overrides']['readiness_prerequisites[0]']
assert effective['covariance']['independent_review_required'] is False
assert hashlib.sha256(archive.canonical(effective)).hexdigest()==s['effective_d402_contract_canonical_sha256']
effective['covariance']['independent_review_required']=base['covariance']['independent_review_required']
effective['readiness_prerequisites'][0]=base['readiness_prerequisites'][0]
assert effective==base
for key in ('independent_review_required','independent_review_verified','reviewer_identity_or_key_required','reviewer_independence_or_external_review_required'):assert s[key] is False
for key in ('treatment_blind_analysis_required','restricted_analysis_access_required','h3_chronology_required','numerical_engine_and_source_namespaces_unchanged'):assert s[key] is True
assert all(s[k] is False for k in ('source_generation_authority','empirical_qualification_authority','clock_q15_qualification_authority','measurement_authority','execution_authority','operational_window_start_authority','operational_window_reset_authority','storage_release_authority','deletion_authority'))
assert s['readiness_state']=='BLOCKED' and v['changed_document_link_failures']==[]
assert all((ROOT/n).read_text().split('\n\n')[1].startswith('**STAGE18 INDEPENDENT-REVIEWER GATE REMOVED — D442') for n in ('README.md','STATUS.md','PLAN.md'))
print(json.dumps(dict(status='PASSED',independent_review_required=False,independent_review_performed=False,numerical_method_unchanged=True,execution_authority=False),sort_keys=True))
