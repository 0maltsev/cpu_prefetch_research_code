"""D402 long-window exact tail numerics and complete numerical-population bridge.

Inputs remain declared observations. This in-memory reference path authenticates
neither raw/source correctness nor hardware, losses, restricted access or a run.
It supplies no whole-process resource/runtime budget or experiment authority.
"""
import array
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from types import MappingProxyType

from jsonschema import Draft202012Validator
import stage17_s180_tail_numerics_v1 as conventions
import stage18_pilot_input_v1 as inputs
import stage18_pilot_stability_v1 as policy

ROOT=Path(__file__).resolve().parents[1]
SCHEMA='cpu-prefetch-stage18-pilot-tail/1'
RUN_SCHEMA='cpu-prefetch-stage18-pilot-run-tail/1'
CANDIDATE_SCHEMA='cpu-prefetch-stage18-pilot-horizon-candidate/1'
STABILITY_SCHEMA='cpu-prefetch-stage18-pilot-run-stability/1'
METHOD='D402-QHCB8-TAIL-EXACT-v1'
ALGORITHM='EXACT_BINARY_BITSET_LAGS_UNTIL_BOTH_STOPS-v1'
UNQUALIFIED_FIELDS=('raw_reconciliation_performed','source_provenance_verified','measurement_zero_loss_verified',
    'run_validity_assessed','prospective_horizon_qualified','warmup_frozen','confirmatory_horizon_frozen',
    'repeated_block_covariance_estimated','long_window_resources_qualified','additional_measurements_authorized',
    'execution_authority','phase18_authority')
SCHEMA_FILES={'tail':'stage18-pilot-tail-v1.schema.json','run':'stage18-pilot-run-tail-v1.schema.json',
    'candidate':'stage18-pilot-horizon-candidate-v1.schema.json','stability':'stage18-pilot-run-stability-v1.schema.json'}


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 pilot tail: '+message)


def _public(function):
    def checked(*args,**kwargs):
        try:return function(*args,**kwargs)
        except Error:raise
        except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:raise Error('Stage18 pilot tail: '+str(error)) from error
    return checked


def _sha(value):return hashlib.sha256(inputs.archive.canonical(value)).hexdigest()


@lru_cache(maxsize=4)
def _validator(kind):
    with (ROOT/'config/schemas'/SCHEMA_FILES[kind]).open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded implementation schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _preencode(kind,value,deadline):
    # Charge all keys/scalars before encoding. The character/structure budget
    # bounds worst-case escaped encoding to six times this ceiling; the actual
    # canonical byte ceiling is checked afterward. Integers are bounded before
    # decimal conversion. No arbitrarily long scalar reaches the encoder.
    inputs._strict_controls(value,deadline,maximum_nodes=20000)
    limit=2*1024**2 if kind=='candidate' else 32768
    pending=[value];charged=0
    while pending:
        item=pending.pop()
        if type(item) is dict:
            charged+=2+len(item);pending.extend(item.keys());pending.extend(item.values())
        elif type(item) is list:charged+=2+len(item);pending.extend(item)
        elif type(item) is str:charged+=len(item)+2
        elif type(item) is bool:charged+=5
        elif item is None:charged+=4
        else:
            need(item.bit_length()<=64,'bounded numerical integer required before encoding')
            charged+=len(str(item))
        need(charged<=limit,'aggregate numerical metadata budget exceeded before encoding')
    policy._before(deadline);return limit


def _check_schema(kind,value,deadline):
    limit=_preencode(kind,value,deadline)
    need(len(inputs.archive.canonical(value))<=limit,'bounded individual numerical report required')
    error=next(_validator(kind).iter_errors(value),None)
    need(error is None,'invalid '+kind+' report schema: '+('' if error is None else error.message[:256]))
    policy._before(deadline)


def _snapshot_report(report,deadline):
    limit=_preencode('run',report,deadline)
    # Preserve scalar types through the copy; JCS deliberately normalizes an
    # integral float, which must never turn a mutated float into accepted ticks.
    raw=json.dumps(report,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    need(len(raw)<=limit,'bounded run snapshot required')
    result=json.loads(raw);_preencode('run',result,deadline);return result


def _dependence(packed,threshold,deadline):
    """Exact fixed-N D346 math, computing only the lags actually inspected.

    The bitset stores one bit per event. Shift/intersection gives each observed
    lag's exact binary cross-count; there is no FFT, all-pair histogram, arbitrary
    lag limit, unobserved zero padding or float comparison. A fixed deadline
    interrupts unfinished analysis rather than manufacturing a stopping point.
    """
    policy._before(deadline);n=len(packed);positions=array.array('Q');bits=bytearray((n+7)//8)
    for i,value in enumerate(packed):
        if i%4096==0:policy._before(deadline)
        if value>threshold:positions.append(i);bits[i//8]|=1<<(i%8)
    k=len(positions)
    if not n or k in (0,n):
        result=conventions._undefined(n,k,'NO_ACCEPTED_EVENTS' if not n else 'ZERO_TAIL_INDICATOR_VARIANCE')
        result.pop('sparse_pair_contributions');result['evaluated_cross_count_lags']=0;return result
    mask=int.from_bytes(bits,'little');del bits
    denominator=n*k*(n-k);n_squared=n*n;nk=n*k;k_squared=k*k
    a=k;b=0;below=0;horizon=None;endpoint=None;positive_pairs=0;pair_sum=0
    even=None;stop_index=None;stop_pair=None;last=None
    for lag in range(n):
        policy._before(deadline)
        cross=k if lag==0 else (mask & (mask>>lag)).bit_count()
        while a and positions[a-1]>=n-lag:
            a-=1
            if a%4096==0:policy._before(deadline)
        while b<k and positions[b]<lag:
            b+=1
            if b%4096==0:policy._before(deadline)
        numerator=n_squared*cross-nk*(a+k-b)+(n-lag)*k_squared;last=lag
        if horizon is None and lag>=1:
            below=below+1 if conventions._below_threshold(numerator,denominator,n) else 0
            if below==10:horizon=lag-9;endpoint=lag
        if stop_index is None:
            if lag%2==0:even=numerator
            else:
                pair=even+numerator
                if pair<=0:stop_index=lag//2;stop_pair=policy._fraction(Fraction(pair,denominator))
                else:positive_pairs+=1;pair_sum+=pair
        if horizon is not None and stop_index is not None:break
    policy._before(deadline)
    result=dict(status='DEFINED' if horizon is not None else 'HORIZON_UNRESOLVED',
        reason=None if horizon is not None else 'NO_OBSERVED_TEN_LAG_INTERVAL',raw_count=n,exceedance_count=k,
        variance_numerator_decimal=str(k*(n-k)),variance_denominator_decimal=str(n*n),
        correlation_horizon_events=horizon,horizon_confirmation_endpoint=endpoint,
        ips_status='UNRESOLVED',ips_reason=None,ips_positive_pairs=positive_pairs,
        ips_first_nonpositive_pair=stop_index,ips_stop_pair=stop_pair,tau_raw=None,tau=None,effective_count=None,
        primary_200000_gate='UNRESOLVED',secondary_2000000_gate='UNRESOLVED',
        evaluated_max_lag=last,evaluated_cross_count_lags=last+1)
    if stop_index is None:
        result['ips_reason']='NO_OBSERVED_NONPOSITIVE_COMPLETE_PAIR';return result
    raw_tau=Fraction(-denominator+2*pair_sum,denominator);result['tau_raw']=policy._fraction(raw_tau)
    if raw_tau<=0:
        result['ips_reason']='NONPOSITIVE_RAW_AUTOCORRELATION_TIME';return result
    tau=max(Fraction(1),raw_tau);effective=Fraction(n,1)/tau
    need(0<effective<=n,'effective count exceeds raw count')
    result.update(ips_status='DEFINED',tau=policy._fraction(tau),effective_count=policy._fraction(effective),
        primary_200000_gate='PASS' if effective>=200000 else 'FAIL',
        secondary_2000000_gate='PASS' if effective>=2000000 else 'FAIL')
    return result


@_public
def analyze(latencies,*,maximum_samples,deadline_ns):
    policy._before(deadline_ns);selector,method=policy._approval(deadline_ns)
    values,digest=policy._snapshot(latencies,maximum_samples,deadline_ns);n=len(values)
    ordered=sorted(values);policy._before(deadline_ns)
    def quantile(num,den):return ordered[(num*n+den-1)//den-1] if n else None
    quantiles={name:quantile(num,den) for name,num,den in [('p50',1,2),('p90',9,10),('p99',99,100),('p999',999,1000)]}
    secondary=quantile(9999,10000);maximum=ordered[-1] if n else None;del ordered
    primary_tail=_dependence(values,quantiles['p999'],deadline_ns)
    secondary_tail=_dependence(values,secondary,deadline_ns)
    secondary_reported=secondary_tail['secondary_2000000_gate']=='PASS'
    result=dict(schema_version=SCHEMA,method_id=METHOD,approved_selector_sha256=policy.SELECTOR_SHA,
        approved_method_contract_sha256=selector['approved_method_contract']['sha256'],correlation_algorithm=ALGORITHM,
        declared_maximum_samples=maximum_samples,ordered_integer_latency_sha256=digest,raw_accepted_count=n,
        exact_quantiles_ticks=quantiles,secondary_p9999_ticks=secondary if secondary_reported else None,
        secondary_p9999_reported=secondary_reported,maximum_ticks=maximum,primary_tail=primary_tail,secondary_tail=secondary_tail,
        primary_log_status=('UNDEFINED_NO_ACCEPTED_EVENTS' if not n else 'UNDEFINED_ZERO_QUANTILE' if quantiles['p999']==0 else 'NOT_COMPUTED_BY_EXACT_TAIL_METHOD'),
        **{name:False for name in UNQUALIFIED_FIELDS})
    validate_tail(result,deadline_ns=deadline_ns);return result


def _fraction(value):
    return None if value is None else Fraction(int(value['numerator_decimal']),int(value['denominator_decimal']))


@_public
def validate_tail(report,*,deadline_ns):
    _check_schema('tail',report,deadline_ns)
    n=report['raw_accepted_count'];need(n<=report['declared_maximum_samples'],'raw count exceeds declared ceiling')
    quantiles=[report['exact_quantiles_ticks'][name] for name in ('p50','p90','p99','p999')]
    need((all(q is None for q in quantiles) and report['maximum_ticks'] is None) if not n else
        (all(type(q) is int for q in quantiles) and quantiles==sorted(quantiles) and quantiles[-1]<=report['maximum_ticks']),
        'quantiles inconsistent with raw extent/order')
    ranks=[(num*n+den-1)//den for num,den in ((1,2),(9,10),(99,100),(999,1000))]
    if n:
        for i,q in enumerate(quantiles):
            if ranks[i]==n:need(q==report['maximum_ticks'],'terminal ECDF rank must equal maximum')
            for j in range(i):
                if ranks[i]==ranks[j]:need(q==quantiles[j],'coincident ECDF ranks differ')
        kp=report['primary_tail']['exceedance_count'];ks=report['secondary_tail']['exceedance_count']
        need(ks<=kp,'secondary strict exceedances exceed primary')
        need((kp==0)==(quantiles[-1]==report['maximum_ticks']),'primary exceedance/maximum relation differs')
        secondary_rank=(9999*n+9999)//10000
        if ranks[-1]==secondary_rank:need(kp==ks,'coincident tail ranks have distinct exceedances')
        secondary=report['secondary_p9999_ticks']
        if secondary is not None:
            need(quantiles[-1]<=secondary<=report['maximum_ticks'],'secondary quantile ordering/maximum differs')
            if ranks[-1]==secondary_rank:need(secondary==quantiles[-1],'coincident reported tail quantiles differ')
            if secondary_rank==n:need(secondary==report['maximum_ticks'],'terminal secondary rank differs from maximum')
            need((ks==0)==(secondary==report['maximum_ticks']),'secondary exceedance/maximum relation differs')
    expected_log='UNDEFINED_NO_ACCEPTED_EVENTS' if not n else 'UNDEFINED_ZERO_QUANTILE' if quantiles[-1]==0 else 'NOT_COMPUTED_BY_EXACT_TAIL_METHOD'
    need(report['primary_log_status']==expected_log,'primary log status differs')
    for key,tail_factor in [('primary_tail',1000),('secondary_tail',10000)]:
        row=report[key];k=row['exceedance_count'];h=row['correlation_horizon_events'];stop=row['ips_first_nonpositive_pair']
        need(row['raw_count']==n and k<=n//tail_factor and row['variance_numerator_decimal']==str(k*(n-k))
             and row['variance_denominator_decimal']==str(n*n),'tail count/variance differs')
        if not n or k in (0,n):
            expected=conventions._undefined(n,k,'NO_ACCEPTED_EVENTS' if not n else 'ZERO_TAIL_INDICATOR_VARIANCE')
            expected.pop('sparse_pair_contributions');expected['evaluated_cross_count_lags']=0
            need(row==expected,'undefined tail fields differ');continue
        last=row['evaluated_max_lag']
        need(type(last) is int and 0<=last<n and row['evaluated_cross_count_lags']==last+1,'evaluated lag extent differs')
        if h is None:
            need(row['status']=='HORIZON_UNRESOLVED' and row['reason']=='NO_OBSERVED_TEN_LAG_INTERVAL'
                 and row['horizon_confirmation_endpoint'] is None,'unresolved horizon fields differ')
        else:
            need(type(h) is int and 1<=h and h+9<n and row['horizon_confirmation_endpoint']==h+9
                 and row['status']=='DEFINED' and row['reason'] is None,'horizon endpoint/status differs')
        if stop is None:
            need(row['ips_positive_pairs']==n//2 and row['ips_stop_pair'] is None and row['tau_raw'] is None
                 and row['ips_status']=='UNRESOLVED' and row['ips_reason']=='NO_OBSERVED_NONPOSITIVE_COMPLETE_PAIR',
                 'unresolved IPS stopping fields differ')
        else:
            need(type(stop) is int and 0<=stop<n//2 and row['ips_positive_pairs']==stop
                 and _fraction(row['ips_stop_pair']) is not None and -2<=_fraction(row['ips_stop_pair'])<=0
                 and (_fraction(row['ips_stop_pair'])*n*k*(n-k)).denominator==1
                 and row['tau_raw'] is not None,'observed IPS stop fields differ')
            raw=_fraction(row['tau_raw']);pairs=row['ips_positive_pairs']
            positive_sum=(raw+1)*n*k*(n-k)/2
            need(positive_sum.denominator==1 and positive_sum>=pairs and (raw==-1 if pairs==0 else -1<raw<=4*pairs-1),
                 'IPS raw time contradicts observed positive pair sum')
            if raw<=0:need(row['ips_status']=='UNRESOLVED' and row['ips_reason']=='NONPOSITIVE_RAW_AUTOCORRELATION_TIME','nonpositive IPS must remain unresolved')
            else:need(row['ips_status']=='DEFINED' and row['ips_reason'] is None and _fraction(row['tau'])==max(Fraction(1),raw)
                      and _fraction(row['effective_count'])==Fraction(n)/max(Fraction(1),raw),'IPS effective count differs')
        expected_last=max(h+9,2*stop+1) if h is not None and stop is not None else n-1
        need(last==expected_last,'unobserved early stopping or extra lag computation')
        effective=_fraction(row['effective_count'])
        if row['ips_status']!='DEFINED':need(row['tau'] is None and effective is None,'unresolved effective count must remain null')
        for field,limit in [('primary_200000_gate',200000),('secondary_2000000_gate',2000000)]:
            need(row[field]==('UNRESOLVED' if effective is None else 'PASS' if effective>=limit else 'FAIL'),'effective count gate differs')
    reported=report['secondary_tail']['secondary_2000000_gate']=='PASS'
    need(report['secondary_p9999_reported'] is reported and (report['secondary_p9999_ticks'] is not None if reported else report['secondary_p9999_ticks'] is None),'secondary quantile reporting differs')
    policy._before(deadline_ns)


class _Candidate:
    def __init__(self,population,report,bindings):
        self._population=population;self._raw=inputs.archive.canonical(report);self._bindings=MappingProxyType(dict(bindings))
    def report(self):return inputs.archive.parse_json(self._raw)


class _Population:
    def __init__(self,declaration):
        self._demo=declaration['schema_version']=='cpu-prefetch-stage18-demo-input-declaration/1'
        self._digest=_sha(declaration)
        self._runs=tuple((c['run_id'],c['measurement_ns'],c['native_phase_windows'][1]['source_ordinal'],c['native_phase_windows'][1]['count_ceiling']) for c in declaration['captures'])
    def required_run_ids(self):return tuple(r[0] for r in self._runs)
    def _check(self,deadline):
        policy._before(deadline);policy._approval(deadline)
        if self._demo:
            import stage18_demo_contract_v1 as demo
            demo.approval(deadline)
    def _run(self,ordinal):
        need(type(ordinal) is int and 0<=ordinal<len(self._runs),'required capture ordinal differs');return self._runs[ordinal]
    @_public
    def analyze_run(self,ordinal,latencies,*,maximum_samples,deadline_ns):
        self._check(deadline_ns);run,window,source,ceiling=self._run(ordinal)
        need(type(maximum_samples) is int and 0<maximum_samples<=ceiling,'explicit measurement ceiling differs')
        report=dict(schema_version=RUN_SCHEMA,declaration_sha256=self._digest,execution_ordinal=ordinal,run_id=run,
            measurement_ns=window,measurement_source_ordinal=source,
            tail=analyze(latencies,maximum_samples=maximum_samples,deadline_ns=deadline_ns))
        _check_schema('run',report,deadline_ns);policy._before(deadline_ns);return report
    def _validated(self,ordinal,report,deadline):
        _check_schema('run',report,deadline);run,window,source,ceiling=self._run(ordinal)
        need((report['declaration_sha256'],report['execution_ordinal'],report['run_id'],report['measurement_ns'],report['measurement_source_ordinal'])
             ==(self._digest,ordinal,run,window,source),'required numerical run/declaration/window binding differs')
        need(report['tail']['declared_maximum_samples']<=ceiling,'numerical ceiling exceeds required source ceiling')
        validate_tail(report['tail'],deadline_ns=deadline)
    @_public
    def candidate(self,reports,*,deadline_ns):
        self._check(deadline_ns)
        need(not self._demo,'exploratory demo cannot issue a formal D402 horizon candidate')
        need(type(reports) is dict and len(reports)==1440 and set(reports)==set(self.required_run_ids()),'exact complete1440 numerical population required; no subset')
        horizons=[];unresolved=[];failed=[];unknown=[];bindings=[]
        for ordinal,(run,*_) in enumerate(self._runs):
            # Copy each bounded report before checking and binding it. Caller
            # mutation cannot change the candidate's retained numerical inputs.
            report=_snapshot_report(reports[run],deadline_ns);self._validated(ordinal,report,deadline_ns)
            bindings.append((run,_sha(report)));primary=report['tail']['primary_tail'];h=primary['correlation_horizon_events']
            horizons.append(h)
            if h is None:unresolved.append(run)
            gate=primary['primary_200000_gate']
            if gate=='FAIL':failed.append(run)
            elif gate=='UNRESOLVED':unknown.append(run)
        need(set(reports)==set(self.required_run_ids()),'numerical population changed during validation')
        h=None if unresolved else max(horizons)
        result=dict(schema_version=CANDIDATE_SCHEMA,method_id=METHOD,approved_selector_sha256=policy.SELECTOR_SHA,
            declaration_sha256=self._digest,required_captures=1440,required_run_ids_sha256=_sha(list(self.required_run_ids())),
            numerical_report_bindings_sha256=_sha([dict(run_id=r,sha256=d) for r,d in bindings]),
            complete_declared_numerical_population_bound=True,status='UNRESOLVED' if unresolved else 'NUMERICAL_CANDIDATE_ONLY',
            unresolved_run_ids=unresolved,maximum_observed_horizon_events=h,candidate_ell_events=None if h is None else 2*h,
            primary_effective_count_failed_run_ids=failed,primary_effective_count_unresolved_run_ids=unknown,
            primary_effective_count_population_gate='FAIL' if failed else 'UNRESOLVED' if unknown else 'PASS',
            **{name:False for name in UNQUALIFIED_FIELDS})
        _check_schema('candidate',result,deadline_ns);candidate=_Candidate(self,result,bindings)
        policy._before(deadline_ns);return candidate
    @_public
    def stability(self,ordinal,latencies,*,tail_report,candidate,deadline_ns):
        self._check(deadline_ns);run,*_=self._run(ordinal)
        need(type(candidate) is _Candidate and candidate._population is self,'candidate from same verified declaration instance required')
        report=_snapshot_report(tail_report,deadline_ns);self._validated(ordinal,report,deadline_ns)
        need(_sha(report)==candidate._bindings[run],'original candidate numerical report differs')
        chosen=candidate.report();values=policy.analyze(latencies,ell=chosen['candidate_ell_events'],
            maximum_samples=report['tail']['declared_maximum_samples'],deadline_ns=deadline_ns)
        need((values['ordered_integer_latency_sha256'],values['sample_count'],values['full_p999_ticks'])==
            (report['tail']['ordered_integer_latency_sha256'],report['tail']['raw_accepted_count'],report['tail']['exact_quantiles_ticks']['p999']),
            'stability trace differs from complete-population full-run tail input')
        result=dict(schema_version=STABILITY_SCHEMA,declaration_sha256=self._digest,execution_ordinal=ordinal,run_id=run,
            tail_report_sha256=_sha(report),candidate_report_sha256=hashlib.sha256(candidate._raw).hexdigest(),
            complete_declared_numerical_population_bound=True,chronological_tail_stability_binding_verified=True,
            stability=values,**{name:False for name in UNQUALIFIED_FIELDS})
        _check_schema('stability',result,deadline_ns);policy._before(deadline_ns);return result


@_public
def compile_population(declaration,*,deadline_ns):
    verified=inputs.verify(declaration,deadline_ns=deadline_ns);population=_Population(verified)
    policy._before(deadline_ns);return population
