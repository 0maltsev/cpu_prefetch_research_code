"""Nested timing accounting and explicitly conditional single-capture analogies.

These are not future campaign ETAs, admission budgets or necessary lower bounds.
No concurrency, future entropy, source-write or analysis saving is credited.
"""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(x):return dict(numerator=x.numerator,denominator=x.denominator)
def frac(x):return F(x['numerator'],x['denominator'])


r=read(PACKET/'stand-proof.json');s=read(PACKET/'summary.json')
assert r['status']==s['status']=='PASSED' and s['stand_proof_sha256']==sha(PACKET/'stand-proof.json')
timings=r['codec_timings'];reads=[x for x in timings if x['operation']=='codec_read']
joined_stages=s['publish_joined_elapsed_ns']+s['reopened_joined_elapsed_ns']
joined_read_ns=sum(x['active_ns'] for x in reads if x['stage'].startswith(('PUBLISH_JOINED/','REOPEN_JOINED/')))
outside_joined_ns=joined_stages-joined_read_ns
assert outside_joined_ns>=0
transactions=s['source_publication_elapsed_ns']+s['publish_joined_elapsed_ns']
other_setup=r['elapsed_ns']-transactions-s['reopened_joined_elapsed_ns']-s['python_qualification_elapsed_ns']
assert other_setup>=0
ref=next(x['active_ns'] for x in s['active_read_times'] if x['backend']=='reference')
native=next(x['active_ns'] for x in s['active_read_times'] if x['backend']=='native')
python_read=next(x['active_ns'] for x in s['active_read_times'] if x['backend']=='python-reference')
assert ref+native+python_read<=r['elapsed_ns']
future_path=PACKET.parent/'PILOT-D402-PROPOSAL-20261130-01/budget.json'
future=read(future_path)
canonical_per_block=frac(future['conditional_no_loss_primary_canonical_bytes_per_block'])
ratio=canonical_per_block/s['primary_canonical_bytes']
pilot_transactions_seconds=8*ratio*F(transactions,10**9)
pilot_proof_seconds=8*ratio*F(s['core_proof_excluding_extra_python_qualification_elapsed_ns'],10**9)
print(json.dumps(dict(status='MEASURED_COMPONENTS_AND_UNQUALIFIED_ANALOGIES',
    stand_proof_sha256=sha(PACKET/'stand-proof.json'),summary_sha256=sha(PACKET/'summary.json'),
    proposed_future_budget_sha256=sha(future_path),measured_source_canonical_bytes=s['primary_canonical_bytes'],
    measured_total_elapsed_ns=r['elapsed_ns'],measured_extra_python_qualification_elapsed_ns=s['python_qualification_elapsed_ns'],
    measured_core_proof_excluding_extra_python_ns=s['core_proof_excluding_extra_python_qualification_elapsed_ns'],measured_cold_transaction_elapsed_ns=transactions,
    measured_reopened_joined_elapsed_ns=s['reopened_joined_elapsed_ns'],measured_other_setup_elapsed_ns=other_setup,
    measured_write_including_source_walk_ns=s['write_with_source_walk_elapsed_ns'],
    measured_native_read_active_ns=native,measured_reference_read_active_ns=ref,measured_python_oracle_read_active_ns=python_read,
    measured_joined_total_elapsed_ns=joined_stages,measured_joined_read_active_ns=joined_read_ns,
    measured_joined_processing_and_stage_overhead_ns=outside_joined_ns,
    reference_read_fraction_of_core_proof=exact(F(ref,s['core_proof_excluding_extra_python_qualification_elapsed_ns'])),
    joined_processing_and_stage_overhead_fraction_of_core_proof=exact(F(outside_joined_ns,s['core_proof_excluding_extra_python_qualification_elapsed_ns'])),
    conditional_pilot_serial_transaction_seconds_analogy=exact(pilot_transactions_seconds),
    conditional_pilot_serial_full_proof_seconds_analogy=exact(pilot_proof_seconds),
    nested_timings_must_not_be_added=True,whole_campaign_eta_qualified=False,
    seven_day_pilot_cap_feasibility_qualified=False,scientific_counts_or_codec_activated=False,
    limitations=['one historical context/capture, not all settings or prospective long-window data',
        'write includes reading/decoding old archives; future raw source I/O differs',
        'joined stages include reference/native dependency reads and reconstruction',
        'reopened proof passes include extra qualification work, not a production lower bound',
        'new source generation, controls/dependence analysis, access/restoration and global inventory unqualified',
        'no serial analogy is a future ETA, resource upper bound or permission to collect'],
    execution_authority=False,release_authority=False),sort_keys=True,indent=2))
