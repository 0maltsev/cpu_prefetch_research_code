"""Pure D482 interpretation of the six retained demo compaction snapshots.

Delivery/schema/page-policy checks remain separate. No filesystem, hardware,
continuous-state inference, source generation or execution authority.
"""
import stage17_discovery_environment_v1 as environment

PATH='/proc/sys/vm/compact_unevictable_allowed'
PLAN=dict(path=PATH,byte_capacity=32,chunk_bytes=32,max_data_reads=2,requested=[True]*6)


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo retained compaction: '+message)


def verify(control,plans):
    need(type(plans) is list,'explicit frozen source plans required')
    selected=[]
    for i,plan in enumerate(plans):
        normalized=environment._source_plan(plan,'demo.environment_sources['+str(i)+']')
        if bytes(normalized['path_bytes'])==PATH.encode('ascii'):selected.append((i,plan,normalized))
    need(len(selected)==1,'exactly one D482 monitor required')
    index,plan,normalized=selected[0]
    need(normalized==environment._source_plan(PLAN,'accepted D482 monitor'),'unchanged D482 monitor/count/capacity required')
    samples=control.get('environment_samples')
    need(type(samples) is list and len(samples)==6*len(plans),'complete original six-group samples required')
    for group in range(6):
        raw=environment._sample(samples[index*6+group],normalized,index,group)
        # Same numeric text interpretation as the actual fixed sysctl guard.
        need(raw is not None and raw.strip()==b'0','D482 zero readback missing or enabled at group '+str(group))
    return dict(policy='D482',source_index=index,recorded_group_count=6,requested_value=0,
                recorded_values=[0]*6,continuous_state_inferred=False,execution_authority=False)


def verify_original(control):
    """Use only the six target samples while the original parser/guard is live."""
    preparations=control.get('environment_preparations')
    need(type(preparations) is list,'original retained preparations required')
    need(all(type(p) is dict and 'plan' in p for p in preparations),'original retained source plans required')
    result=verify(control,[p['plan'] for p in preparations]);index=result['source_index']
    prep=environment._object(preparations[index],'attempted released stop open close plan','D482 preparation')
    for key,wanted in (('attempted',True),('released',True),('stop',environment.PREPARATION_READY)):
        environment._equal(prep[key],wanted,'D482 preparation.'+key)
    environment._call(prep['open'],'D482 preparation.open')
    environment._equal(environment._call(prep['close'],'D482 preparation.close'),0,'D482 preparation.close.return_value')
    environment._equal(control.get('environment_group_order'),list(environment.GROUP_ORDER),'D482 original group order')
    return result
