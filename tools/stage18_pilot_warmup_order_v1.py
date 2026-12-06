"""D402 exact numerical warmup/order diagnostics, never a scientific freeze.

Declared D416 reports do not establish raw validity, actual clock state, losses,
restricted access, independent review or empirical qualification. No run starts.
"""
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator
import stage18_pilot_tail_v1 as tail

ROOT=Path(__file__).resolve().parents[1]
SCHEMA='cpu-prefetch-stage18-pilot-warmup-order/1'
METHOD='D402-QHCB8-WARMUP-ORDER-EXACT-v1'
TICKS_PER_SECOND=tail.inputs.SOURCE_TICKS_PER_NS*tail.inputs.NS
BOOTSTRAP_TICKS=5*TICKS_PER_SECOND
ORDER_LIMIT=Fraction(21,20)
UNQUALIFIED_FIELDS=(*tail.UNQUALIFIED_FIELDS,'hardware_state_verified','accepted_clock_verified',
    'empirical_qualification_established','independent_scientific_review_verified','restricted_analysis_access_verified',
    'treatment_effects_released','h3_candidates_selected')


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 warmup/order: '+message)


def _public(function):
    def checked(*args,**kwargs):
        try:return function(*args,**kwargs)
        except Error:raise
        except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:raise Error('Stage18 warmup/order: '+str(error)) from error
    return checked


@lru_cache(maxsize=1)
def _validator():
    with (ROOT/'config/schemas/stage18-pilot-warmup-order-v1.schema.json').open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded implementation schema required')
    value=json.loads(raw);Draft202012Validator.check_schema(value);return Draft202012Validator(value)


def _validate(result,deadline):
    limit=tail._preencode('candidate',result,deadline)
    need(len(tail.inputs.archive.canonical(result))<=limit,'bounded diagnostic metadata required')
    error=next(_validator().iter_errors(result),None)
    need(error is None,'diagnostic schema differs: '+('' if error is None else error.message[:256]))
    tail.policy._before(deadline)


def _round_warmup(horizon,minimum_rate):
    need(type(horizon) is int and 0<horizon<2**63 and type(minimum_rate) is Fraction and minimum_rate>0,'positive exact horizon/rate required')
    seconds=max(Fraction(5),10*horizon/minimum_rate);unrounded=seconds*TICKS_PER_SECOND
    ticks=(unrounded.numerator+unrounded.denominator-1)//unrounded.denominator
    return dict(status='NUMERICALLY_EQUAL_BOOTSTRAP' if ticks==BOOTSTRAP_TICKS else 'NUMERICALLY_EXCEEDS_BOOTSTRAP',
        unrounded_required_seconds=tail.policy._fraction(seconds),required_logical_ticks_decimal=str(ticks),
        rounded_required_seconds=tail.policy._fraction(Fraction(ticks,TICKS_PER_SECOND)),
        fits_u64_tick_domain=ticks<=2**64-1,bootstrap_regime_numerically_compatible=ticks==BOOTSTRAP_TICKS)


def _order_met(pairs,groups):
    need(type(pairs) in (list,tuple) and len(pairs)==8 and type(groups) in (list,tuple) and len(groups)==8
         and all(type(g) is int and g in (0,1) for g in groups) and groups.count(0)==groups.count(1)==4,'eight balanced coded order pairs required')
    products=[Fraction(1),Fraction(1)]
    for pair,group in zip(pairs,groups,strict=True):
        need(type(pair) in (list,tuple) and len(pair)==2,'coded H0/H1 pair required')
        for q in pair:need(q is None or (type(q) is int and 0<=q<=2**64-1),'exact uint64 quantile required')
        if any(q is None or q==0 for q in pair):return None
        products[group]*=Fraction(pair[1],pair[0])
    ratio=products[0]/products[1];bound=ORDER_LIMIT**4
    return 1/bound<=ratio<=bound


@_public
def analyze(*,declaration,population,reports,candidate,deadline_ns):
    tail.policy._before(deadline_ns);selector,method=tail.policy._approval(deadline_ns)
    need(type(population) is tail._Population and type(candidate) is tail._Candidate and candidate._population is population,
         'live numerical candidate from same compiled D416 population required')
    verified=tail.inputs.verify(declaration,deadline_ns=deadline_ns)
    need(tail._sha(verified)==population._digest,'complete numerical declaration differs')
    need(verified['source_tick_domain']=='LOGICAL_PICOSECONDS_NOT_HARDWARE_TSC' and verified['verified_tsc_hz'] is None
         and method['warmup']['duration_ns']==5*tail.inputs.NS and method['warmup']['require_final_warmup_ns_equal_to_bootstrap'] is True
         and Fraction(**method['recovery']['order_effect_tolerance_ratio'])==ORDER_LIMIT,'accepted tick/warmup/order method differs')
    raw_candidate=candidate._raw;binding_owner=candidate._bindings;chosen=candidate.report()
    tail._check_schema('candidate',chosen,deadline_ns)
    need(chosen['declaration_sha256']==population._digest and type(reports) is dict and len(reports)==1440
         and set(reports)==set(population.required_run_ids()),'complete1440 numerical report population required')
    bindings=[];members=[];horizons=[];rates=[];quantiles={};failed=unknown=0
    for capture in verified['captures']:
        tail.policy._before(deadline_ns);ordinal=capture['execution_ordinal'];run=capture['run_id']
        report=tail._snapshot_report(reports[run],deadline_ns);population._validated(ordinal,report,deadline_ns)
        digest=tail._sha(report);need(binding_owner.get(run)==digest,'original candidate numerical input differs')
        bindings.append(dict(run_id=run,sha256=digest));numeric=report['tail'];primary=numeric['primary_tail']
        h=primary['correlation_horizon_events'];count=numeric['raw_accepted_count']
        rate=Fraction(count*tail.inputs.NS,capture['measurement_ns'])
        members.append(run);horizons.append(h);rates.append(rate)
        failed+=primary['primary_200000_gate']=='FAIL';unknown+=primary['primary_200000_gate']=='UNRESOLVED'
        key=(capture['package'],capture['context_id'],capture['temporal_block_ordinal'],capture['requested_hardware_state'])
        need(key not in quantiles,'duplicate declared coded-state pair')
        quantiles[key]=(run,numeric['exact_quantiles_ticks']['p999'])
    need(len(binding_owner)==1440 and chosen['numerical_report_bindings_sha256']==tail._sha(bindings)
         and chosen['required_run_ids_sha256']==tail._sha(members),'complete candidate numerical binding differs')
    undefined=[r for r,h in zip(members,horizons,strict=True) if h is None]
    zero=[r for r,rate in zip(members,rates,strict=True) if not rate]
    hmax=None if undefined else max(horizons);minimum=min(rates)
    need(chosen['maximum_observed_horizon_events']==hmax and chosen['candidate_ell_events']==(None if hmax is None else 2*hmax)
         and chosen['unresolved_run_ids']==undefined,'candidate horizon population differs')
    need(len(chosen['primary_effective_count_failed_run_ids'])==failed and len(chosen['primary_effective_count_unresolved_run_ids'])==unknown,
         'candidate effective-count summary differs')
    warmup=dict(maximum_horizon_events=hmax,maximum_horizon_run_ids=[] if hmax is None else [r for r,h in zip(members,horizons,strict=True) if h==hmax],
        minimum_rate_events_per_second=tail.policy._fraction(minimum),minimum_rate_run_ids=[r for r,rate in zip(members,rates,strict=True) if rate==minimum],
        undefined_horizon_run_ids=undefined,zero_count_run_ids=zero,bootstrap_duration_logical_ticks=BOOTSTRAP_TICKS,
        rounding_unit='LOGICAL_PICOSECOND',logical_ticks_per_second=TICKS_PER_SECOND,
        status='UNRESOLVED',unrounded_required_seconds=None,required_logical_ticks_decimal=None,rounded_required_seconds=None,
        fits_u64_tick_domain=None,bootstrap_regime_numerically_compatible=None)
    if hmax is not None and minimum>0:warmup.update(_round_warmup(hmax,minimum))
    groups=tuple(0 if b['hardware_first']=='H0' else 1 for b in method['blocks'])
    need(groups.count(0)==groups.count(1)==4,'balanced approved order groups required')
    group_rows=[dict(group_ordinal=g,hardware_first='H0' if g==0 else 'H1',block_ids=[b['block_id'] for b,i in zip(method['blocks'],groups,strict=True) if i==g]) for g in (0,1)]
    rows=[]
    for package in ('R0','R1','R2','L0','L1'):
        for context in method['contexts']:
            tail.policy._before(deadline_ns);pairs=[];empty=[];nonpositive=[]
            for bi in range(8):
                pair=[]
                for state in ('H0','H1'):
                    run,q=quantiles[(package,context['context_id'],bi,state)];pair.append(q)
                    if q is None:empty.append(run)
                    elif q==0:nonpositive.append(run)
                pairs.append(tuple(pair))
            met=_order_met(pairs,groups)
            rows.append(dict(diagnostic_ordinal=len(rows),package=package,context_id=context['context_id'],block_pairs=8,
                status='UNRESOLVED_NONPOSITIVE_OR_EMPTY_QUANTILE' if met is None else 'DEFINED',
                order_tolerance_met=met,undefined_quantile_run_ids=empty,zero_quantile_run_ids=nonpositive))
    result=dict(schema_version=SCHEMA,method_id=METHOD,approved_selector_sha256=tail.policy.SELECTOR_SHA,
        approved_method_contract_sha256=selector['approved_method_contract']['sha256'],declaration_sha256=population._digest,
        candidate_report_sha256=hashlib.sha256(raw_candidate).hexdigest(),numerical_report_bindings_sha256=chosen['numerical_report_bindings_sha256'],
        required_captures=1440,complete_declared_numerical_population_bound=True,verified_tsc_hz=None,
        primary_effective_count_failed_runs=failed,primary_effective_count_unresolved_runs=unknown,
        warmup=warmup,order=dict(groups=group_rows,diagnostics=rows,log_tolerance_ratio=tail.policy._fraction(ORDER_LIMIT),
            comparison_method='EXACT_GROUP_PRODUCT_RATIO_WITH_FOURTH_POWER_LIMIT',
            all_order_tolerances_met=tail.policy._all([r['order_tolerance_met'] for r in rows]),
            failed_diagnostic_ordinals=[r['diagnostic_ordinal'] for r in rows if r['order_tolerance_met'] is False],
            unresolved_diagnostic_ordinals=[r['diagnostic_ordinal'] for r in rows if r['order_tolerance_met'] is None]),
        diagnostic_not_confidence_interval=True,full_outcomes_filtered=False,
        **{name:False for name in UNQUALIFIED_FIELDS})
    _validate(result,deadline_ns)
    need(candidate._raw==raw_candidate and candidate._bindings is binding_owner
         and set(reports)==set(population.required_run_ids()),'candidate/population changed before result')
    tail.policy._before(deadline_ns);return result
