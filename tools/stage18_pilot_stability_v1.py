"""Approved D402 exact stability arithmetic, not pilot/run qualification.

The caller supplies an authenticated chronological sequence and the global ell.
This module checks neither their raw provenance nor the required population of
horizons. No observations, effective counts, covariance or authority are created.
"""
import array
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import time

ROOT=Path(__file__).resolve().parents[1]
SELECTOR='config/stage18/approved-method-d402-v1.json'
SELECTOR_SIZE=3076
SELECTOR_SHA='a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382a5e2cd'
APPROVAL_MEMBERS=('approved_method_contract','approved_method_document','accepted_amendment',
                  'owner_acceptance','previous_selected_science','preserved_draft_amendment')
SCHEMA='cpu-prefetch-stage18-pilot-stability/1'
METHOD='D402-QHCB8-STABILITY-EXACT-v1'
MAX_COUNT=(1<<63)-1
U64_MAX=(1<<64)-1
UNQUALIFIED_FIELDS=('global_horizon_population_verified','aggregate_block_length_selected',
    'ips_effective_count_computed','repeated_block_covariance_estimated',
    'raw_reconciliation_performed','source_provenance_verified','run_validity_assessed',
    'prospective_horizon_qualified','long_window_resources_qualified','additional_measurements_authorized',
    'execution_authority','phase18_authority')


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 stability: '+message)


def _before(deadline):
    need(type(deadline) is int and time.monotonic_ns()<deadline,'analysis deadline expired/invalid')


def _bound_file(path,size,digest):
    need(type(size) is int and 0<size<=65536,'bounded approval bytes required')
    with (ROOT/path).open('rb') as f:raw=f.read(size+1)
    need(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'exact accepted binding differs: '+path)
    return raw


def _approval(deadline):
    _before(deadline)
    value=json.loads(_bound_file(SELECTOR,SELECTOR_SIZE,SELECTOR_SHA))
    need(value['schema_version']=='cpu-prefetch-stage18-approved-method-selector/1'
         and value['state']=='OWNER_APPROVED_FOR_IMPLEMENTATION_ONLY'
         and value['method_id']=='D402-QHCB8-v1' and value['implementation_authority'] is True
         and value['software_qualification_authority'] is True
         and all(value[k] is False for k in ('source_generation_authority','measurement_authority',
             'execution_authority','phase18_authority','live_plan_selected')),'approved method scope differs')
    blobs={}
    for name in APPROVAL_MEMBERS:
        _before(deadline);ref=value[name]
        blobs[name]=_bound_file(ref['path'],ref['size_bytes'],ref['sha256'])
    method=json.loads(blobs['approved_method_contract'])
    # Historical proposal-state flags remain inactive; the accepted selector
    # alone selects its exact method for software implementation.
    return value,method


def _fraction(value):
    value=Fraction(value)
    return dict(numerator_decimal=str(value.numerator),denominator_decimal=str(value.denominator))


def _all(values):
    if any(v is False for v in values):return False
    return None if any(v is None for v in values) else True


def _ratio(values,limit):
    if not values or any(v is None or v<=0 for v in values):return None,None
    ratio=max(values)/min(values)
    return ratio,ratio<=limit


def _snapshot(values,maximum,deadline):
    need(type(maximum) is int and 0<maximum<=MAX_COUNT,'explicit bounded offered-count ceiling required')
    need(type(values) in (list,tuple,array.array),'explicit bounded chronological latency sequence required')
    need(type(values) is not array.array or (values.typecode=='Q' and values.itemsize==8),'unsigned64 packed latencies required')
    n=len(values);need(n<=maximum,'sequence exceeds offered-count ceiling; no truncation')
    packed=array.array('Q');need(packed.itemsize==8,'actual native unsigned64 storage required')
    digest=hashlib.sha256(b'D402-PILOT-STABILITY-U64BE-v1\0'+struct.pack('>Q',n))
    for i,v in enumerate(values):
        if i%4096==0:_before(deadline)
        need(type(v) is int and 0<=v<=U64_MAX,'exact unsigned64 latency ticks required')
        packed.append(v);digest.update(struct.pack('>Q',v))
    need(len(values)==n and len(packed)==n,'sequence extent changed during snapshot')
    _before(deadline);return packed,digest.hexdigest()


def _quantile(values,start,end,deadline):
    _before(deadline);n=end-start
    if not n:return None
    def members():
        for i in range(start,end):
            if (i-start)%4096==0:_before(deadline)
            yield values[i]
    ordered=sorted(members());_before(deadline)
    return ordered[(999*n+999)//1000-1]


def _dispersion(bits,n,k,b,deadline):
    _before(deadline);windows=max(0,n-b+1)
    result=dict(status='UNDEFINED_EMPTY_WINDOW',window_count=windows,value=None,positive=None,
                sum_squared_centered_counts_decimal=None,normalizer_decimal=None)
    if not windows:return result
    denominator=windows*b*k*(n-k);result['normalizer_decimal']=str(denominator)
    if not k or k==n:
        result.update(status='UNDEFINED_ZERO_TAIL_VARIANCE',sum_squared_centered_counts_decimal='0')
        return result
    count=sum(bits[:b]);total=0
    for j in range(windows):
        if j%4096==0:_before(deadline)
        total+=(n*count-b*k)**2
        if j+1<windows:count+=bits[j+b]-bits[j]
    _before(deadline)
    value=Fraction(total,denominator)
    result.update(status='DEFINED',value=_fraction(value),positive=value>0,
                  sum_squared_centered_counts_decimal=str(total))
    return result


def _split(values,n,b,full,limit,deadline):
    index=(n//(2*b))*b
    first=_quantile(values,0,index,deadline);remaining=_quantile(values,index,n,deadline)
    quantiles=(full,first,remaining)
    positive=_all([None if q is None else q>0 for q in quantiles])
    ratio,met=_ratio([None if q is None else Fraction(q) for q in quantiles],limit)
    return dict(status=('UNDEFINED_EMPTY_PART' if any(q is None for q in quantiles) else
                        'UNDEFINED_ZERO_QUANTILE' if not positive else 'DEFINED'),
        index=index,first_count=index,remaining_count=n-index,first_p999_ticks=first,
        remaining_p999_ticks=remaining,quantiles_positive=positive,
        ratio=None if ratio is None else _fraction(ratio),ratio_met=met)


def analyze(latencies,*,ell,maximum_samples,deadline_ns):
    """Three exact diagnostic rows; no overall scientific PASS/FAIL is issued.

    ell must be the caller's complete-population 2*max(h), or None if unresolved.
    An even integer alone does not establish that population or select ell.
    Owned process memory/time bounds are required for real long-window inputs;
    this in-memory reference implementation establishes no scalability claim.
    """
    _before(deadline_ns);selector,method=_approval(deadline_ns)
    need(ell is None or (type(ell) is int and 2<=ell<MAX_COUNT and ell%2==0),'global ell must be unresolved or bounded positive even integer')
    values,digest=_snapshot(latencies,maximum_samples,deadline_ns);n=len(values)
    full=_quantile(values,0,n,deadline_ns);bits=bytearray()
    for i,v in enumerate(values):
        if i%4096==0:_before(deadline_ns)
        bits.append(int(v>full))
    k=sum(bits);event=method['event_block'];stability=method['quantile_stability']
    minimum=event['minimum_sensitivity_blocks_per_run']
    dispersion_limit=Fraction(**event['maximum_sensitivity_ratio'])
    split_limit=Fraction(**stability['maximum_pairwise_ratio'])
    lengths=(None,None,None) if ell is None else ((ell+1)//2,ell,2*ell)
    rows=[];diagnostics=[]
    for role,b in zip(('HALF','BASE','DOUBLE'),lengths,strict=True):
        _before(deadline_ns)
        if b is None:
            dispersion=dict(status='UNRESOLVED_GLOBAL_ELL',window_count=None,value=None,positive=None,
                sum_squared_centered_counts_decimal=None,normalizer_decimal=None)
            split=dict(status='UNRESOLVED_GLOBAL_ELL',index=None,first_count=None,remaining_count=None,
                first_p999_ticks=None,remaining_p999_ticks=None,quantiles_positive=False if full==0 else None,ratio=None,ratio_met=None)
        else:
            dispersion=_dispersion(bits,n,k,b,deadline_ns)
            split=_split(values,n,b,full,split_limit,deadline_ns)
        diagnostics.append(None if dispersion['value'] is None else Fraction(int(dispersion['value']['numerator_decimal']),int(dispersion['value']['denominator_decimal'])))
        rows.append(dict(length_role=role,block_events=b,minimum_required_samples_decimal=None if b is None else str(minimum*b),
            minimum_count_met=None if b is None else n>=minimum*b,dispersion=dispersion,split=split))
    ratio,met=_ratio(diagnostics,dispersion_limit)
    result=dict(schema_version=SCHEMA,method_id=METHOD,approved_selector_sha256=SELECTOR_SHA,
        approved_method_contract_sha256=selector['approved_method_contract']['sha256'],
        ordered_integer_latency_sha256=digest,sample_count=n,declared_maximum_samples=maximum_samples,
        global_ell_events=ell,full_p999_ticks=full,strict_exceedance_count=k,blocks=rows,
        minimum_blocks_required=minimum,dispersion_ratio_limit=_fraction(dispersion_limit),
        split_ratio_limit=_fraction(split_limit),
        all_minimum_counts_met=_all([r['minimum_count_met'] for r in rows]),
        all_dispersion_positive=_all([r['dispersion']['positive'] for r in rows]),
        dispersion_sensitivity_ratio=None if ratio is None else _fraction(ratio),dispersion_sensitivity_ratio_met=met,
        all_split_quantiles_positive=_all([r['split']['quantiles_positive'] for r in rows]),
        all_split_ratios_met=_all([r['split']['ratio_met'] for r in rows]),
        diagnostic_not_confidence_interval=True,event_blocks_are_independent_repetitions=False,
        **{name:False for name in UNQUALIFIED_FIELDS})
    _before(deadline_ns);return result
