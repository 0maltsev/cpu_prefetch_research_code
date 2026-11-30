"""Conditional D402 method resource analogies with observed D404 sizes.

Unselected/inactive scientific design. Historical bytes/rates are not future
long-window, new-source, complete-custody or whole-runtime guarantees.
"""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import stage17_raw_stream_decoder_v1 as wire


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frac(value):
    return F(value['numerator'],value['denominator'])


def exact(value):
    return dict(numerator=value.numerator,denominator=value.denominator)


def ceil(value):
    return -(-value.numerator//value.denominator)


old_path = PACKET.parent/'PILOT-D402-PROPOSAL-20261130-01/budget.json'
old = read(old_path)
proposal_path = ROOT/'config/stage18/proposals/d402-qhcb8-v1.json'
assert sha(proposal_path) == old['proposal_sha256']
proposal = read(proposal_path)
assert proposal['state'] == 'PROPOSED_NOT_ACTIVE'
assert proposal['complete_blocks'] == 8 and proposal['execution_authority'] is False
contexts = {r['context_id']:r for r in proposal['contexts']}
comparison = read(PACKET/'stand-comparison.json')
assert comparison['status'] == 'PASSED'
blueprint = read(ROOT/'config/stage17/d310-s180-blueprint-v1.json')
counts = read(ROOT/'docs/evidence/stage18/LAYOUT-D400-20261130-01/stand-layout-comparison.json')
counts = {r['execution_ordinal']:r['offered_counts'] for r in counts['captures']}
volumes = {}
for row in blueprint['captures']:
    cid = row['placement']+'_'+{'L2_RESIDENT':'L2','LLC_RESIDENT':'LLC',
        'BEYOND_LLC':'BEYOND_LLC'}[row['working_set_class']]+'_'+row['load_level']
    horizon = F(contexts[cid]['measurement_horizon_ns'],10**9)
    for j,phase in enumerate(('warmup','measurement')):
        _,pw,cw,_ = wire.row_layout(row['warmup_run_id' if j == 0 else 'run_id'])
        for worker,width in (('producer',pw),('consumer',cw)):
            # No loss credit: every offered event budgeted as accepted.
            volume = counts[row['execution_ordinal']][j]*width*(1 if j == 0 else horizon)
            key = (cid,phase,worker)
            volumes[key] = volumes.get(key,F(0))+volume
assert sum(volumes.values()) == frac(old['conditional_no_loss_primary_canonical_bytes_per_block'])
samples = {(s['context']['context_id'],s['phase'],s['worker']):s
           for s in comparison['source_archives']}
assert len(samples) == 72 and set(samples) == set(volumes)
snap = comparison['filesystem_before']
reserves = 784*1024**3
capacity = min(6*10**12,min(snap['available_bytes'],comparison['filesystem_after']['available_bytes'])-reserves)
shared = frac(old['conditional_shared_source_bytes_per_block'])
control = frac(old['conditional_proportional_control_bytes_per_block'])
window_seconds = frac(old['window_seconds_per_complete_block'])+120
scenarios = []
for level in (3,):
    primary = calls = F(0)
    for key,volume in volumes.items():
        s = samples[key]
        c = next(x for x in s['levels'] if x['level'] == level)
        primary += volume*F(c['component_accounted_container_bytes'],s['canonical_bytes'])
        calls += volume*F(c['compression_call_ns'],s['canonical_bytes'])/10**9
    for main_blocks in (0,20,30,40):
        for inflation in (F(1),F(11,10),F(5,4)):
            total = 8+main_blocks
            archive = total*(primary*inflation+shared+control)
            scenarios.append(dict(level=level,pilot_blocks=8,illustrative_main_blocks=main_blocks,
                primary_cost_inflation=exact(inflation),conditional_archive_ceiling_bytes=ceil(archive),
                conditional_headroom_bytes=capacity-ceil(archive),arithmetic_fits=archive<=capacity,
                warmup_measurement_recovery_seconds=exact(total*window_seconds),
                serial_primary_compression_call_seconds_proxy=exact(total*calls),
                whole_storage_budget_qualified=False,total_elapsed_time_estimate_qualified=False,
                scientific_counts_selected=False))
print(json.dumps(dict(status='CONDITIONAL_PLANNING_ONLY',
    comparison_sha256=sha(PACKET/'stand-comparison.json'),prior_budget_sha256=sha(old_path),
    proposal_sha256=sha(proposal_path),capacity_snapshot_source='minimum available bytes in hash-bound comparison.filesystem_before/after',
    illustrative_available_archive_bytes=capacity,workspace_scratch_reserve_bytes=reserves,
    scenarios=scenarios,counts_horizons_or_codec_activated=False,execution_authority=False,
    limitations=['one retained capture per context, not all180 treatments/future long windows',
        'linear source/rate/control costs and old run-ID widths from D402',
        'all offered events budgeted accepted; no loss credit',
        'metadata/frame costs counted; no durable new container published',
        'whole lifecycle, new sources, filesystem/custody/index and analysis costs unqualified',
        'call times from separate invocation; no controlled speedup or concurrency claim']),
    sort_keys=True,indent=2))
