"""D453 mechanical native-ledger projection for unchanged D425 validation.

Recorded consistency only. The supervisor authenticates files, process identity,
released-prefix lineage and observed exit separately; metadata is not authority.
Unknown/failed clocks, mappings and readbacks are never filled with requests.
"""
from functools import lru_cache
import json

from jsonschema import Draft202012Validator
import stage18_pilot_family_v1 as family


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 native family projection: '+message)


@lru_cache(maxsize=2)
def _validator(demo=False):
    path=family.capture.phase.ROOT/'config/schemas'/('stage18-demo-native-session-ledger-v1.schema.json' if demo else 'stage18-native-session-ledger-v2.schema.json')
    raw=path.read_bytes();need(len(raw)<=1024**2,'bounded native ledger schema required')
    schema=json.loads(raw);schema.pop('oneOf');schema['$ref']='#/$defs/ledger'
    Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _clock(value,label):
    need(type(value) is dict and set(value)=={'status','absolute_nanoseconds'} and value['status']==0,
         label+' requires successful actual clock observation')
    return family.uint(value['absolute_nanoseconds'],label)


def _project(*,declaration,ledger,expected_scope,observation_binding,hardware_control,
            store_scope_sha256,execution_admission_sha256,retained_ordinals,
            maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns,_demo=False):
    """Return D425 metadata and all original shared cleanup observations.

    ``retained_ordinals`` is the complete parent-verified released prefix, not a
    scientific selection. It must equal the native acknowledged-analysis prefix.
    Prepared contexts without retained captures stay separately visible and must
    pass cleanup; D425 receives exactly the contexts present in its frame stream.
    No process-exit, live restoration or physical claim is made by this function.
    """
    try:
        before=family.before;before(deadline_ns)
        declaration=family.capture.phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns)
        is_demo=declaration['schema_version']=='cpu-prefetch-stage18-demo-input-declaration/1'
        need(is_demo is _demo,'projection public profile/declaration differs')
        captures=len(declaration['captures']);contexts_count=len(declaration['shared_contexts'])
        plots_count=len(declaration['whole_plots'])
        copy=lambda v:family._copy(v,maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
        ledger=copy(ledger);expected_scope=copy(expected_scope);binding=copy(observation_binding)
        hardware=copy(hardware_control);prestate=family._hardware(hardware)
        need(next(_validator(_demo).iter_errors(ledger),None) is None,'encoded native ledger schema differs')
        family.obj(binding,'family_id boot_id','observed native host binding')
        need(ledger['binding']==expected_scope and ledger['binding']['declaration_sha256']==family.sha(declaration),
             'native original scope/declaration differs')
        need(binding['family_id']==ledger['family_id'] and binding['boot_id']==ledger['requested_boot_id'],
             'observed native family/boot differs from frozen request')
        custody=ledger['requested_encoded_custody']
        need(custody['store_scope_sha256']==store_scope_sha256
             and custody['execution_admission_sha256']==execution_admission_sha256,
             'original encoded Store/admission binding differs')
        need(ledger['recovery_profile']=='BASELINE_H0_THEN_APPLY','accepted recovery A required')
        need(not ledger['unconfirmed_write_may_exist'] and not ledger['monotonic_clock_failed']
             and ledger['clock_failure_observation'] is None,'uncertain native publication/clock cannot be projected')
        result=ledger['session_result_before_final_publication']
        need(type(retained_ordinals) is tuple and all(type(i) is int for i in retained_ordinals)
             and retained_ordinals==tuple(range(result['analyzed'])),
             'all and only acknowledged retained prefix required')
        need(result['analyzed']<=result['retained']<=result['attempted']<=captures
             and result['restoration_verified'] and result['cleanup_attempted'] and result['cleanup_verified'],
             'native prefix/restoration/cleanup incomplete')
        n=len(retained_ordinals)
        observations=ledger['capture_records']
        need(len(observations)>=n,'acknowledged native record is missing')
        for i,row in enumerate(observations):
            before(deadline_ns)
            need(row['execution_ordinal']==i,'native records are not a contiguous original prefix')
            if i<n:need(row['deadline_met'] and row['write_end_monotonic_ns'] is not None,
                        'acknowledged record publication deadline failed')
        context_ids={row['shared_context_ordinal'] for row in declaration['captures'][:n]}
        plot_ids={row['whole_plot_ordinal'] for row in declaration['captures'][:n]}
        cleanups={};contexts=[];unobserved=[]
        need(len(ledger['contexts'])==contexts_count,'complete shared-context cleanup census required')
        for ordinal,row in enumerate(ledger['contexts']):
            before(deadline_ns);need(row['ordinal']==ordinal,'shared context census order differs')
            if not row['preparation_entered']:
                need(ordinal not in context_ids and not row['preparation_succeeded'] and not row['worker_calls'],
                     'retained capture lacks actual shared preparation')
                unobserved.append(ordinal);continue
            need(all(row[k] for k in ('preparation_attempted','preparation_succeeded','preparation_timing_verified',
                 'release_attempted','release_succeeded','release_timing_verified')),
                 'entered shared context lacks successful actual preparation/release')
            times=[_clock(row[k],k) for k in ('preparation_begin','preparation_end','release_begin','release_end')]
            need(times[0]<=times[1]<times[2]<=times[3],'shared preparation/release clock order differs')
            context=declaration['shared_contexts'][ordinal]
            cleanup=dict(binding={k:context[k] for k in ('shared_context_ordinal','block_id','arena_namespace','node_order_namespace')},
                         mappings=row['mappings'])
            need(type(row['mappings']) is dict and set(row['mappings'])=={'records','queues'},'both original mappings required')
            for mapping in row['mappings'].values():
                need(mapping['cleanup_attempted'] and mapping['stop']==10
                     and mapping['unlock']==dict(return_value=0,error_number=0)
                     and mapping['unmap']==dict(return_value=0,error_number=0),
                     'shared mapping cleanup observation failed')
            cleanups[ordinal]=cleanup
            if ordinal in context_ids:
                contexts.append(dict(shared_context_ordinal=ordinal,begin_absolute_nanoseconds=times[0],
                    release_begin_absolute_nanoseconds=times[2],release_end_absolute_nanoseconds=times[3],cleanup=cleanup))
            else:unobserved.append(ordinal)
        need(context_ids<=set(cleanups),'retained context cleanup missing')
        need(len(ledger['recovery'])==len(ledger['hardware']),'recovery/hardware census differs')
        plots=[]
        for i,(r,h) in enumerate(zip(ledger['recovery'],ledger['hardware'],strict=True)):
            before(deadline_ns)
            need(i<plots_count and r['ordinal']==h['ordinal']==i,'whole plot original order differs')
            expected=declaration['whole_plots'][i]
            need(r['profile']=='BASELINE_H0_THEN_APPLY' and h['requested_state']==expected['requested_hardware_state'],
                 'whole plot recovery/state differs')
            need(all(r[k] for k in ('recovery_verified','application_verified','restoration_attempted',
                 'hardware_restored','restoration_timing_verified')) and not r['restoration_interval_conservative'],
                 'whole plot recovery/application/restoration not verified')
            need(all(h[k] for k in ('identity_verified','entry_succeeded','restoration_attempted','restoration_verified')),
                 'actual whole plot hardware boundary failed')
            observed=[dict(cpu=v['cpu'],requested_prestate=v['value'],observed_value=v['value']) for v in prestate]
            for baseline in (r['before_idle'],r['after_idle']):
                need(baseline['identity_verified'] and baseline['verified'] and baseline['cpus']==observed,
                     'actual H0 baseline differs')
            need(h['independent_restore_observations']==observed,'actual independent restore readbacks differ')
            begin=_clock(r['recovery_begin'],'recovery begin');end=_clock(r['application_begin'],'recovery end')
            applied=_clock(r['application_end'],'application end')
            restored=[_clock(r[k],k) for k in ('restore_begin','restore_end')]
            need(end-begin>=expected['recovery_before_ns'] and end<=applied<=restored[0]<=restored[1],
                 'whole plot actual RAW clock order/recovery differs')
            h1=expected['requested_hardware_state']=='H1'
            need(h['apply_readbacks']==([dict(cpu=v['cpu'],complete_value=v['value']|15) for v in prestate] if h1 else [])
                 and h['restore_readbacks']==([dict(cpu=v['cpu'],complete_value=v['value']) for v in reversed(prestate)] if h1 else []),
                 'complete per-plot hardware values differ')
            if i in plot_ids:
                plots.append(dict(whole_plot_ordinal=i,block_id=expected['block_id'],requested_hardware_state=expected['requested_hardware_state'],
                    recovery=dict(begin_absolute_nanoseconds=begin,end_absolute_nanoseconds=end,begin_status=0,end_status=0),
                    restore_begin_absolute_nanoseconds=restored[0],restore_end_absolute_nanoseconds=restored[1],
                    apply_readbacks=h['apply_readbacks'],restore_readbacks=h['restore_readbacks'],
                    independent_restore_observations=[dict(v,read_succeeded=True) for v in h['independent_restore_observations']]))
        need(plot_ids=={p['whole_plot_ordinal'] for p in plots},'retained whole plot restoration missing')
        complete=result['stop']==1
        need(not complete or n==captures,'complete native result lacks full retained matrix')
        if _demo and complete:
            need(all(result[k]==captures for k in ('attempted','completed','retained','analyzed'))
                 and result['plots_attempted']==result['restoration_attempts']==plots_count
                 and not any(result[k] for k in ('clock_or_deadline_failed','archive_failed','validation_failed')),
                 'complete demo native census/operational status differs')
        native=dict(schema_version='cpu-prefetch-stage18-demo-family-observations/1' if _demo else family.NATIVE,declaration_sha256=family.sha(declaration),**binding,
            clock_suite_id=family.capture.phase.kernel.raw.CLOCK_SUITE_ID,status='COMPLETE' if complete else 'STOPPED',
            whole_plots=plots,contexts=contexts,execution_authority=False,phase18_authority=False)
        before(deadline_ns)
        return dict(native_result=copy(native),context_cleanups=cleanups,
            contexts_without_retained_frames=unobserved,native_ledger_sha256=family.sha(ledger),
            native_process_exit_verified=False,host_binding_authenticated=False,physical_qualification_verified=False,
            final_custody_verified=False,execution_authority=False,phase18_authority=False)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:
        raise Error('Stage18 native family projection: '+str(error)) from error


def project(*,declaration,ledger,expected_scope,observation_binding,hardware_control,
            store_scope_sha256,execution_admission_sha256,retained_ordinals,
            maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns):
    return _project(declaration=declaration,ledger=ledger,expected_scope=expected_scope,
        observation_binding=observation_binding,hardware_control=hardware_control,
        store_scope_sha256=store_scope_sha256,execution_admission_sha256=execution_admission_sha256,
        retained_ordinals=retained_ordinals,maximum_metadata_bytes=maximum_metadata_bytes,
        maximum_metadata_nodes=maximum_metadata_nodes,deadline_ns=deadline_ns,_demo=False)
