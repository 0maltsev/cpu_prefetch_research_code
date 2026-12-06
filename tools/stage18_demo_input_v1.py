"""Frozen D463/D464 demo declarations with replayed prospective randomization.

Two complete balanced blocks; fixed5s/1s windows. Pure candidate compilation:
caller seeds acquire no entropy/freshness, source, hardware or run authority.
"""
import copy
import hashlib
import json
import re

import stage17_discovery_validation_v3 as rng
import stage18_demo_contract_v1 as contract
import stage18_pilot_input_v1 as prior
import stage18_pilot_input_v2 as compact

SCHEMA='cpu-prefetch-stage18-demo-input-declaration/1'
METHOD='D463-D464-EXPLORATORY-DEMO-PROSPECTIVE-INPUT-v1'
BLOCK_IDS=('S18-DEMO-001','S18-DEMO-002')
BASE_METHOD=('config/stage18/proposals/d402-qhcb8-v1.json',18224,'bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6')
Error=prior.Error


def _shuffle(values,seed,namespace,deadline):
    values=list(values);draws=rng.draws(rng.key(seed,namespace,'demo-cell-order'))
    for remaining in range(len(values),1,-1):
        prior.policy._before(deadline);threshold=((-remaining)&prior.MAX_U64)%remaining
        while True:
            prior.policy._before(deadline);value=next(draws)
            prior.need(type(value) is int and 0<=value<=prior.MAX_U64,'bounded uniform demo order draw required')
            if value>=threshold:break
        selected=value%remaining;values[remaining-1],values[selected]=values[selected],values[remaining-1]
    return values


def _full(*,declaration_id,platform_id,build_id,block_inputs,source_limits,deadline_ns):
    approved,profile,_=contract.approval(deadline_ns)
    for value,name in ((declaration_id,'demo ID'),(platform_id,'platform ID'),(build_id,'build ID')):prior._identity(value,name)
    prior.need(type(block_inputs) is list and len(block_inputs)==2,'two exact prospective demo block seeds required')
    prior._strict_controls(block_inputs,deadline_ns);seeds=prior.archive.parse_json(prior.archive.canonical(dict(block_inputs=block_inputs)))['block_inputs'];seen=set()
    for row,block in zip(seeds,BLOCK_IDS,strict=True):
        prior.need(type(row) is dict and set(row)=={'block_id','seed_hex'} and row['block_id']==block,'exact prospective demo seed fields/identity required')
        seed=row['seed_hex'];prior.need(type(seed) is str and re.fullmatch('[0-9a-f]{64}',seed) and seed not in seen,'two distinct32-byte frozen demo seeds required');seen.add(seed)
    prefix=f'2.0.0-pre.3/STAGE18/DEMO/{platform_id}/{build_id}/{declaration_id}'
    order_namespace=prior._id(prefix+'/RANDOMIZATION/WHOLE_PLOT_ORDER')
    bit=next(rng.draws(rng.key(seeds[0]['seed_hex'],order_namespace,'demo-whole-plot-order')))&1
    first=('H0','H1')[bit];second=('H1','H0')[bit]
    blocks=[];namespaces=[order_namespace];orders=[]
    for i,seed in enumerate(seeds):
        cells={}
        for state in ('H0','H1'):
            namespace=prior._id(prefix+'/'+seed['block_id']+'/RANDOMIZATION/'+state);namespaces.append(namespace)
            cells[state]=_shuffle([row[0] for row in prior.CELLS if row[1]==state],seed['seed_hex'],namespace,deadline_ns)
        blocks.append(dict(seed,cell_orders=cells))
        orders.append(dict(block_id=seed['block_id'],hardware_first=(first,second)[i],hardware_second=(second,first)[i]))
    method=json.loads(prior.policy._bound_file(*BASE_METHOD))
    method.update(complete_blocks=2,captures_per_block=180,maximum_captures=360,blocks=orders,
        block_role='EXPLORATORY_DEMO',prospective_operational_cap_seconds=profile['operational_cap_seconds'])
    method['warmup']=dict(method['warmup'],duration_ns=5*prior.NS,regime='EXPLORATORY_FIXED_5S')
    method['contexts']=[dict(c,measurement_horizon_ns=prior.NS) for c in method['contexts']]
    method['recovery']=dict(method['recovery'],duration_ns=60*prior.NS)
    selector=dict(approved_method_contract=approved['approved_contract'],previous_selected_science=profile['fixed_loads'])
    full=prior._compile(declaration_id=declaration_id,platform_id=platform_id,build_id=build_id,
        block_inputs=blocks,source_limits=source_limits,deadline_ns=deadline_ns,selector=selector,method=method,
        selector_sha=contract.SELECTOR_SHA,schema=SCHEMA,method_id=METHOD,namespace_stage='DEMO',run_stage='STAGE18_EXPLORATORY_DEMO')
    full['block_inputs']=seeds
    full['randomization']=dict(algorithm='PHILOX-U64-REJECTION-FISHER-YATES-AND-FIRST-ORDER-BIT-v1',
        whole_plot_order_namespace=order_namespace,first_block_order_bit=bit,namespaces=namespaces,
        cell_orders_by_block=[dict(block_id=b['block_id'],cell_orders=b['cell_orders']) for b in blocks])
    full['demo_interpretation']=dict(low_or_undefined_neff_is_informational=True,formal_d402_qualification_permitted=False,
        confirmatory_or_training_validation_credit=False,labelled_summaries_only_after_integrity_and_custody=True)
    prior.need(len(full['captures'])==360 and len(full['schedules'])==72 and len(full['shared_contexts'])==12
         and len(full['whole_plots'])==4 and full['minimum_windows_and_recovery_ns']==2400*prior.NS,'complete demo matrix/window census differs')
    all_names=namespaces+[r['namespace_id'] for r in full['schedules']]+[r[k] for r in full['shared_contexts'] for k in ('arena_namespace','node_order_namespace')]
    prior.need(len(all_names)==len(set(all_names))==101,'all prospective demo namespaces must be disjoint')
    prior.policy._before(deadline_ns);return full


def build(**arguments):
    try:
        full=_full(**arguments);deadline=arguments['deadline_ns'];result=copy.deepcopy(full);aliases=[];seen=set()
        for row in result['captures']:
            for field,phase in (('warmup_run_id','warmup'),('run_id','measurement')):
                original=row[field];alias=compact.alias(original)
                prior.need(alias not in seen,'demo row alias collision; stop without selection/retry');seen.add(alias);row[field]=alias
                aliases.append(dict(execution_ordinal=row['execution_ordinal'],phase=phase,run_id=alias,full_run_id=original))
        prior.need(len(seen)==720,'complete demo alias census required')
        result['run_id_encoding']=dict(encoding_id=compact.ENCODING,full_identity_declaration_sha256=hashlib.sha256(prior.archive.canonical(full)).hexdigest(),aliases=aliases)
        prior._strict_controls(result,deadline,maximum_nodes=200000)
        prior.need(len(prior.archive.canonical(result))<=prior.DECLARATION_LIMIT,'demo declaration exceeds metadata ceiling')
        prior.policy._before(deadline);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:raise Error('Stage18 demo input: '+str(error)) from error


def verify(document,*,deadline_ns):
    try:
        prior.policy._before(deadline_ns)
        prior.need(type(document) is dict and document.get('schema_version')==SCHEMA,'distinct demo declaration required')
        prior._strict_controls(document,deadline_ns,maximum_nodes=200000)
        raw=prior.archive.canonical(document);prior.need(len(raw)<=prior.DECLARATION_LIMIT,'bounded demo declaration required')
        expected=build(**{k:document[k] for k in ('declaration_id','platform_id','build_id','block_inputs','source_limits')},deadline_ns=deadline_ns)
        prior.need(raw==prior.archive.canonical(expected),'complete prospective demo declaration drift; no runnable input')
        prior.policy._before(deadline_ns);return expected
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:raise Error('Stage18 demo replay: '+str(error)) from error


def full_identity_declaration(document,*,deadline_ns):
    verified=verify(document,deadline_ns=deadline_ns)
    full=_full(**{k:verified[k] for k in ('declaration_id','platform_id','build_id','block_inputs','source_limits')},deadline_ns=deadline_ns)
    prior.need(hashlib.sha256(prior.archive.canonical(full)).hexdigest()==verified['run_id_encoding']['full_identity_declaration_sha256'],'full demo identity reconstruction differs')
    return full
