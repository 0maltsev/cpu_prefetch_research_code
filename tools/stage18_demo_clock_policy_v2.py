"""D518 exploratory clock policy; strict outcomes remain independently visible."""
import copy
import hashlib
import json
from pathlib import Path

POLICY_ID='CLOCK-QUAL-LMRV2-DEMO-ONLY'
RAW_SCHEMA='cpu-prefetch-stage18-demo-clock-pair-raw/2'
POLICY_LIMITS=dict(interval_width_picoseconds=500000,offset_lower_picoseconds=-250000,
    offset_upper_picoseconds=250000,midpoint_range_twice_picoseconds=200000)
STRICT_LIMITS=dict(interval_width_picoseconds=200000,offset_lower_picoseconds=-100000,
    offset_upper_picoseconds=100000,midpoint_range_twice_picoseconds=100000)
OWNER_SHA256='59289edbfc9e2df34eb523633d460353d5aae8a7a4c35e16f1a34b5742b6d7b6'
CONFIG='config/stage18/clock-policy-demo-v2.json'
_CONTRACT=dict(schema_version='cpu-prefetch-stage18-demo-clock-policy/2',policy_id=POLICY_ID,
    policy_limits=POLICY_LIMITS,strict_policy_limits=STRICT_LIMITS,exploratory_only=True,
    latency_correction_applied=False,accepted_offset_bound_picoseconds=250000,
    continuous_latency_error_guarantee=False,owner_instruction_sha256=OWNER_SHA256)


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


CONTRACT_SHA256=hashlib.sha256(canonical(_CONTRACT)).hexdigest()


class Error(ValueError):pass


def need(condition,message):
    if not condition:raise Error('Stage18 demo clock policy: '+message)


def contract():return copy.deepcopy(_CONTRACT)


def verify_binding(value,digest):
    need(canonical(value)==canonical(_CONTRACT) and digest==CONTRACT_SHA256,'exact protected policy binding required')


def parse_raw(raw):
    need(type(raw) is bytes and 0<len(raw)<8192,'bounded raw-v2 bytes required')
    def pairs(rows):
        value={}
        for key,item in rows:
            need(key not in value,'duplicate raw-v2 JSON key');value[key]=item
        return value
    def invalid_number(value):raise Error('raw-v2 JSON requires exact integer numbers')
    try:value=json.loads(raw,object_pairs_hook=pairs,parse_float=invalid_number,parse_constant=invalid_number)
    except (UnicodeError,json.JSONDecodeError,RecursionError) as error:raise Error('invalid raw-v2 JSON') from error
    need(type(value) is dict and canonical(value)==raw,'exact canonical raw-v2 object bytes required')
    return value


def disclosure(proof):
    need(proof['clock_policy']==contract(),'clock proof policy differs')
    need(set(proof['pair_outcomes'])=={'near','far'} and all(
        row['selected_pair_passed'] is True for row in proof['pair_outcomes'].values()),'qualified selected outcomes required')
    return dict(clock_policy=contract(),clock_policy_sha256=CONTRACT_SHA256,
        outcome_informed_policy=True,pair_outcomes=copy.deepcopy(proof['pair_outcomes']))


def verify_raw(value,pair,*,require_pass=True):
    from jsonschema import Draft202012Validator
    schema=json.loads((Path(__file__).resolve().parents[1]/'config/schemas/stage18-demo-clock-pair-raw-v2.schema.json').read_bytes())
    need(len(canonical(value))<8192,'raw evidence exceeds fixed byte bound')
    parse_raw(canonical(value))
    need(next(Draft202012Validator(schema).iter_errors(value),None) is None,'exact raw-v2 schema required')
    need(value['pair']==pair and (value['producer_cpu'],value['consumer_cpu'])==({'near':(0,1),'far':(0,8)}[pair]),
         'selected physical pair differs')
    for label in ('producer_prime_read_count','consumer_prime_read_count'):
        need(value[label]==100000,'original prime read counts required')
    for label in ('producer_delta_count','consumer_delta_count'):
        need(value[label]==10000000,'original delta counts required')
    need(value['producer_to_consumer_window_count']==value['consumer_to_producer_window_count']==3
         and value['exchanges_per_window']==100000,'original three-window exchange counts required')
    per_core=all(value[label] for label in ('producer_pinned','consumer_pinned','producer_per_core_passed','consumer_per_core_passed'))
    outcomes={}
    for name,direction in value['cross_core_observations'].items():
        windows=direction['windows'];midpoints=[]
        for window in windows:
            lower=window['lower_picoseconds'];upper=window['upper_picoseconds']
            nonempty=lower<=upper
            need(window['interval_nonempty'] is nonempty,'interval nonempty flag differs')
            need(window['width_picoseconds']==(upper-lower if nonempty else (1<<64)-1),'window width differs')
            midpoint=lower+upper if nonempty else 0
            need(window['midpoint_twice_picoseconds']==midpoint,'doubled midpoint differs')
            midpoints.append(midpoint)
        spread=max(midpoints)-min(midpoints)
        need(direction['midpoint_range_twice_picoseconds']==spread,'direction midpoint range differs')
        common=(direction['exchange_count_per_window']==100000 and direction['causal_regressions']==0
            and direction['window_start_span_nanoseconds']>=60000000000)
        def passes(limits):
            return common and spread<=limits['midpoint_range_twice_picoseconds'] and all(
                window['interval_nonempty'] and window['width_picoseconds']<=limits['interval_width_picoseconds']
                and window['lower_picoseconds']>=limits['offset_lower_picoseconds']
                and window['upper_picoseconds']<=limits['offset_upper_picoseconds'] for window in windows)
        outcomes[name]=dict(strict_passed=passes(STRICT_LIMITS),selected_passed=passes(POLICY_LIMITS))
    strict=all(row['strict_passed'] for row in outcomes.values())
    selected=all(row['selected_passed'] for row in outcomes.values())
    need(value['strict_cross_core_passed'] is strict and value['strict_pair_passed'] is (strict and per_core),
         'native strict outcomes disagree with original gates')
    need(value['cross_core_passed'] is selected,'native selected outcome disagrees with demo gates')
    if require_pass:need(per_core and selected,'selected demo or original per-core gates failed')
    return dict(strict_cross_core_passed=strict,strict_pair_passed=strict and per_core,
        selected_cross_core_passed=selected,selected_pair_passed=selected and per_core,
        cross_core_observations=copy.deepcopy(value['cross_core_observations']))
