"""Bound D402 full/LOO numerical sizing; no raw qualification or H3 selection."""
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

from jsonschema import Draft202012Validator
import stage18_pilot_tail_v1 as tail
import stage18_pilot_layout_v1 as native

ROOT=Path(__file__).resolve().parents[1]
REQUEST='cpu-prefetch-stage18-pilot-sizing-input/1'
REPORT='cpu-prefetch-stage18-pilot-sizing/1'
NAMES=('H1','H2','H3_TRAIN','H3_VALIDATION')
WIDTHS=(7,20,270,540);FLOORS=(20,20,12,8)
FLAGS=('raw_reconciliation_performed','source_provenance_verified','measurement_zero_loss_verified','run_validity_assessed',
    'empirical_covariance_qualified','final_repetitions_selected','restricted_analysis_access_verified',
    'treatment_effects_released','h3_candidates_selected','whole_process_resources_qualified','whole_runtime_eta_qualified',
    'execution_authority','phase18_authority')


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 pilot sizing: '+message)


def _public(function):
    def checked(*args,**kwargs):
        try:return function(*args,**kwargs)
        except Error:raise
        except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,subprocess.TimeoutExpired) as error:
            raise Error('Stage18 pilot sizing: '+str(error)) from error
    return checked


def _candidate(population,candidate,deadline):
    tail.policy._before(deadline);tail.policy._approval(deadline)
    need(type(population) is tail._Population and type(candidate) is tail._Candidate and candidate._population is population,
         'same compiled numerical population and live candidate required')


@lru_cache(maxsize=2)
def _validator(kind):
    with (ROOT/'config/schemas'/('stage18-pilot-sizing-'+kind+'-v1.schema.json')).open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded sizing schema required')
    value=json.loads(raw);Draft202012Validator.check_schema(value);return Draft202012Validator(value)


def _schema(kind,value,deadline):
    limit=tail._preencode('candidate',value,deadline)
    need(len(tail.inputs.archive.canonical(value))<=limit,'bounded sizing metadata required')
    error=next(_validator(kind).iter_errors(value),None)
    need(error is None,'sizing '+kind+' schema differs: '+('' if error is None else error.message[:256]))
    tail.policy._before(deadline)


@_public
def prepare(*,declaration,population,reports,candidate,deadline_ns):
    _candidate(population,candidate,deadline_ns);selector,method=tail.policy._approval(deadline_ns)
    verified=tail.inputs.verify(declaration,deadline_ns=deadline_ns)
    need(tail._sha(verified)==population._digest and type(reports) is dict and len(reports)==1440
         and set(reports)==set(population.required_run_ids()),'full declared1440-report population required')
    candidate_raw=candidate._raw;bindings=candidate._bindings;chosen=tail.inputs.archive.parse_json(candidate_raw);tail._check_schema('candidate',chosen,deadline_ns)
    records={};actual=[];horizons=[];failed=[];unknown=[]
    for c in verified['captures']:
        run=c['run_id'];report=tail._snapshot_report(reports[run],deadline_ns);population._validated(c['execution_ordinal'],report,deadline_ns)
        digest=tail._sha(report);need(bindings.get(run)==digest,'original candidate numerical report differs')
        actual.append(dict(run_id=run,sha256=digest))
        primary=report['tail']['primary_tail'];horizons.append(primary['correlation_horizon_events'])
        if primary['primary_200000_gate']=='FAIL':failed.append(run)
        elif primary['primary_200000_gate']=='UNRESOLVED':unknown.append(run)
        key=(c['temporal_block_ordinal'],c['package'],c['requested_hardware_state'],c['placement'],c['working_set_class'],c['load_level'])
        need(key not in records,'duplicate coded complete-block cell')
        records[key]=report['tail']['exact_quantiles_ticks']['p999']
    need(len(bindings)==1440 and chosen['declaration_sha256']==population._digest and chosen['numerical_report_bindings_sha256']==tail._sha(actual)
         and chosen['required_run_ids_sha256']==tail._sha(list(population.required_run_ids())),'candidate complete numerical bindings differ')
    unresolved=[run for run,h in zip(population.required_run_ids(),horizons,strict=True) if h is None]
    hmax=None if unresolved else max(horizons)
    expected=dict(required_captures=1440,complete_declared_numerical_population_bound=True,
        status='UNRESOLVED' if unresolved else 'NUMERICAL_CANDIDATE_ONLY',unresolved_run_ids=unresolved,
        maximum_observed_horizon_events=hmax,candidate_ell_events=None if hmax is None else 2*hmax,
        primary_effective_count_failed_run_ids=failed,primary_effective_count_unresolved_run_ids=unknown,
        primary_effective_count_population_gate='FAIL' if failed else 'UNRESOLVED' if unknown else 'PASS')
    for name,value in expected.items():need(chosen[name]==value,'candidate summary contradicts bound full-run reports: '+name)
    blocks=[]
    for bi,b in enumerate(method['blocks']):
        values=[]
        for p in ('R0','R1','R2','L0','L1'):
            for h in ('H0','H1'):
                for place in ('NEAR','FAR'):
                    for w in ('L2_RESIDENT','LLC_RESIDENT','BEYOND_LLC'):
                        for load in ('L025','L050','L075'):values.append(records[(bi,p,h,place,w,load)])
        blocks.append(dict(block_id=b['block_id'],p999_ticks=values))
    result=dict(schema_version=REQUEST,approved_selector_sha256=tail.policy.SELECTOR_SHA,
        approved_method_contract_sha256=selector['approved_method_contract']['sha256'],declaration_sha256=population._digest,
        candidate_report_sha256=hashlib.sha256(candidate_raw).hexdigest(),numerical_report_bindings_sha256=chosen['numerical_report_bindings_sha256'],
        cell_order='PACKAGE_STATE_PLACEMENT_WORKING_LOAD-v1',bootstrap_profile=method['covariance']['bootstrap_profile'],
        rng_algorithm_version=method['covariance']['rng_algorithm_version'],bootstrap_replicates=method['covariance']['bootstrap_replicates'],
        analysis_deadline_monotonic_ns=deadline_ns,blocks=blocks,keys=method['covariance']['keys'])
    _schema('input',result,deadline_ns)
    need(candidate._raw==candidate_raw and candidate._bindings is bindings and set(reports)==set(population.required_run_ids()),'candidate changed while preparing sizing')
    tail.policy._before(deadline_ns);return result


def _float(value):
    need(type(value) is str and len(value)==16 and all(c in '0123456789abcdef' for c in value),'binary64 hex bits required')
    result=struct.unpack('>d',bytes.fromhex(value))[0]
    need(math.isfinite(result) and result>=0,'finite nonnegative numerical metric required');return result


def _width(se,critical,n,r):
    value=se*math.sqrt(n/r)
    return value if critical is None else value*critical


def _validate(report,request,deadline):
    _schema('output',report,deadline)
    for key in ('declaration_sha256','candidate_report_sha256','numerical_report_bindings_sha256','approved_selector_sha256','approved_method_contract_sha256'):
        need(report[key]==request[key],'native sizing '+key+' differs')
    need(report['native_request_sha256']==tail._sha(request),'native sizing request differs')
    undefined=sum(q is None or q==0 for b in request['blocks'] for q in b['p999_ticks'])
    need(report['undefined_quantile_cells']==undefined and report['bootstrap_matrix_payload_peak_bytes']==(0 if undefined else 86400000),'native input/work-matrix accounting differs')
    worst=[];all_met=True
    for f,(family,name,width,floor) in enumerate(zip(report['families'],NAMES,WIDTHS,FLOORS,strict=True)):
        need(family['family']==name and family['family_width']==width and family['minimum_count']==floor,'separate registered family differs')
        valid=True;counts=[];scales=[]
        for si,row in enumerate(family['subsets']):
            key=request['keys'][f*9+si];n=8 if si==0 else 7
            need(row['subset']==key['subset'] and row['subset_blocks']==n and row['family_width']==width and row['key_words_u32_le']==key['key_words_u32_le'],'fixed subset/key/membership differs')
            if undefined:
                need(row['status']=='UNRESOLVED_INPUT_QUANTILE' and row['bootstrap_replicates_evaluated']==0 and row['draw_ordinal']==0
                     and row['standard_errors_bits']==[] and all(row[k] is None for k in ('selected_indices_sha256','maximum_standard_error_bits','critical_value_bits','scale_bits','candidate_count','zero_standard_error_columns')),'undefined required input must stay unresolved')
                valid=False;continue
            need(row['bootstrap_replicates_evaluated']==20000 and row['draw_ordinal']>=20000*n and len(row['standard_errors_bits'])==width,'complete20000 shared-block replicates required')
            errors=[_float(x) for x in row['standard_errors_bits']];zeros=sum(x==0 for x in errors);maximum=max(errors)
            need(row['zero_standard_error_columns']==zeros and _float(row['maximum_standard_error_bits'])==maximum,'native sample-covariance diagonal summary differs')
            if zeros:
                need(row['status']=='UNRESOLVED_REQUIRED_STANDARD_ERROR' and all(row[k] is None for k in ('critical_value_bits','scale_bits','candidate_count')),'required zero standard error must not select count')
                valid=False;continue
            critical=None if row['critical_value_bits'] is None else _float(row['critical_value_bits'])
            need((critical is None)==(f==2),'training must have no critical; other families require own critical')
            scale=maximum*math.sqrt(n)*(1 if critical is None else critical)
            if row['status']=='UNRESOLVED_COUNT_OR_SCALE':
                need(row['scale_bits'] is None and row['candidate_count'] is None and (not math.isfinite(scale) or scale<=0 or _width(maximum,critical,n,(1<<64)-1)>math.log(21/20)/2),'unexplained unresolved scale/count');valid=False;continue
            need(row['status']=='NUMERICAL_CANDIDATE_ONLY' and scale>0 and _float(row['scale_bits'])==scale,'native projected family scale differs')
            count=row['candidate_count'];target=math.log(21/20)/2
            need(type(count) is int and count>=floor and _width(maximum,critical,n,count)<=target
                 and (count==floor or _width(maximum,critical,n,count-1)>target),'prospective count is not the minimal complete-block count')
            counts.append(count);scales.append(scale)
        if valid:
            ratio=max(scales)/min(scales);met=Fraction(max(scales))/Fraction(min(scales))<=Fraction(5,4)
            need(_float(family['scale_ratio_bits'])==ratio and family['sensitivity_met'] is met and family['worst_candidate_count']==max(counts),'full/LOO scale sensitivity or conservative maximum differs')
            expected_go=max(counts)<=30 if f<2 else None
            need(family['h1h2_go_no_go_met'] is expected_go,'family go/no-go scope differs')
            worst.append(max(counts));all_met=all_met and met and (f>=2 or max(counts)<=30)
        else:
            need(all(family[k] is None for k in ('scale_ratio_bits','sensitivity_met','worst_candidate_count','h1h2_go_no_go_met')),'incomplete subset family cannot use a favorable maximum')
            worst.append(None);all_met=False
    expected=None
    if all_met:
        r12=max(worst[:2]);total=max(r12,worst[2]+worst[3])
        if total<=((1<<64)-1)//180:expected=dict(r_h1=worst[0],r_h2=worst[1],r12=r12,r_train=worst[2],r_validation=worst[3],r_total=total,planned_captures=180*total)
    need(report['provisional_counts']==expected and report['status']==('NUMERICAL_SIZING_UNRESOLVED' if expected is None else 'NUMERICAL_COUNTS_ONLY'),'common-pool counts or unresolved status differs')
    tail.policy._before(deadline)


@_public
def describe(*,declaration,population,reports,candidate,image,deadline_ns):
    request=prepare(declaration=declaration,population=population,reports=reports,candidate=candidate,deadline_ns=deadline_ns)
    candidate_raw=candidate._raw;chosen=tail.inputs.archive.parse_json(candidate_raw)
    need(hashlib.sha256(candidate_raw).hexdigest()==request['candidate_report_sha256'],'candidate changed after preparation')
    report=native._run(image,tail.inputs.archive.canonical(request),deadline_ns);_validate(report,request,deadline_ns)
    _candidate(population,candidate,deadline_ns)
    need(population._digest==request['declaration_sha256'] and hashlib.sha256(candidate._raw).hexdigest()==request['candidate_report_sha256'],'candidate changed before numerical sizing proof')
    proof=dict(schema_version='cpu-prefetch-stage18-pilot-sizing-software-proof/1',declaration_sha256=request['declaration_sha256'],
        native_image_sha256=image.sha256,native_image_size_bytes=image.size_bytes,native_report=report,
        primary_effective_count_population_gate=chosen['primary_effective_count_population_gate'],
        all36_numerical_subsets_retained=True,**{k:False for k in FLAGS})
    need(candidate._raw==candidate_raw,'candidate changed during proof construction')
    tail.policy._before(deadline_ns);return proof
