"""Constructed native publication double for an actual SOFTWARE Session.

No native capture dispatch. The separate Python peer exercises actual IPC; these
predetermined ledger/control observations are not physical measurements.
"""
import copy
import json
from pathlib import Path
import time

import stage18_demo_finalization_v1 as final

ROOT=Path(__file__).resolve().parents[1]


def reference(root,name,value,role,schema):
    raw=final.base.archive.canonical(value);final.platform._save(root/name,value)
    return dict(file_name=name,size_bytes=len(raw),sha256=final.base.digest(raw),role=role,schema_identity=schema,media_type='application/json')


def publish(f,session):
    """After the test peer's one real ACK, before Session completion is sealed."""
    parent=json.loads((session.root/'capture-0.json').read_bytes());ack=parent['checkpoint']['ack']
    row=f.c.declaration['captures'][0];scope=session.scope;output=f.output
    native_dir=ROOT/'docs/evidence/stage18/NATIVE-D450-20261201-01'
    marker=json.loads((native_dir/'software-packet-0.json').read_bytes())
    record=json.loads((native_dir/'software-packet-1.json').read_bytes())
    ledger=json.loads((native_dir/'software-packet-3.json').read_bytes())
    binding=dict(scope,execution_ordinal=0,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],prospective_capture_sha256=final.execution.native.sha(row))
    source_end=parent['source_transfer']['deadline_monotonic_ns'];b=session._budgets
    deadlines=dict(marked_monotonic_ns=source_end-b['source_loading_ns'],source_deadline_monotonic_ns=source_end,
        worker_deadline_monotonic_ns=source_end+b['worker_ns'],checkpoint_deadline_monotonic_ns=source_end+b['worker_ns']+b['checkpoint_ns'],
        feedback_deadline_monotonic_ns=ack['deadline_monotonic_ns'])
    marker.update(binding=binding,deadlines=deadlines)
    attempt=reference(output,'s18-e0-attempt.json',marker,'STAGE18_NATIVE_ATTEMPT','cpu-prefetch-stage18-native-attempt/1')
    release=dict(ack['receipt'],role='STAGE18_PILOT_RELEASE',schema_identity='cpu-prefetch-stage18-pilot-release-receipt/1',media_type='application/json')
    record.update(binding=binding,deadlines=deadlines,attempt=attempt,checkpoint=f.c.checkpoint_ref,outcome=ack['analyzed_capture'],
        feedback=dict(retained=True,primary_gate=ack['primary_gate'],analyzed_capture=ack['analyzed_capture'],receipt=release))
    transfer=parent['source_transfer']
    record['source_transfer']=dict(schema_version='cpu-prefetch-stage18-source-transfer-native-proof/1',binding=binding,
        transfer_sha256=transfer['transfer_sha256'],sources=transfer['sources'],owned_capture_prepared=True,original_descriptors_closed=True,
        parent_release_observed=True,accepted_generation_verified=False,hardware_access_performed=False,native_capture_executed=False,
        execution_authority=False,phase18_authority=False)
    worker=record['worker_result'];worker.update(native_final=f.c.checkpoint['native_result_after_private_cleanup'],
        verified_capture_artifacts=f.c.checkpoint['verified_capture_artifacts'],checkpoint=f.c.checkpoint_ref)
    origin=f.c.f.control['native_result_before_publication_returns']['clock_origin']['absolute_nanoseconds']
    record['worker_interval'].update(begin=dict(status=0,absolute_nanoseconds=origin),end=dict(status=0,absolute_nanoseconds=origin+7*10**9))
    record_ref=reference(output,'s18-e0-native-record.json',record,'STAGE18_NATIVE_CAPTURE_RECORD','cpu-prefetch-stage18-native-capture-record/1')
    ledger.update(schema_version='cpu-prefetch-stage18-demo-native-session-ledger/1',binding=scope,
        family_id=session.waiting._request['session']['family_id'],requested_boot_id=session.waiting._preparation._boot,
        capture_records=[dict(execution_ordinal=0,artifact=record_ref,write_end_monotonic_ns=time.monotonic_ns(),
            deadline_monotonic_ns=ack['deadline_monotonic_ns'],deadline_met=True)])
    ledger['session_result_before_final_publication'].update(session._summary or final.execution._native_return(
        dict(stdout=final.base.archive.canonical(dict(schema_version='cpu-prefetch-stage18-native-worker-return/1',stop=8,
            attempted=1,completed=0,retained=1,analyzed=1,restoration_verified=True,cleanup_verified=True,final_publication_succeeded=True,
            synthetic_test_only=False,native_process_exit_verified=False,final_custody_verified=False,execution_authority=False)).decode()+'\n',returncode=1),
        acknowledged=1,full=True))
    # Ledger captures the earlier publication stage, not the stdout grammar.
    for key in ('schema_version','synthetic_test_only','native_process_exit_verified','final_custody_verified','execution_authority'):
        ledger['session_result_before_final_publication'].pop(key,None)
    ledger['session_result_before_final_publication'].update(plots_attempted=1,restoration_attempts=1,unresolved=0)
    custody=ledger['requested_encoded_custody'];custody.update(store_scope_sha256=session.store.scope_sha256,
        execution_admission_sha256=session.checkpoint._execution_admission_sha256)
    ledger['contexts']=ledger['contexts'][:12]
    ci=row['shared_context_ordinal']
    for i,c in enumerate(ledger['contexts']):
        c['worker_calls']=int(i==ci)
        if i==ci:c['mappings']=copy.deepcopy(f.c.f.cleanup['mappings'])
        for key,value in dict(preparation_begin=origin-10,preparation_end=origin-9,
                              release_begin=origin+20*10**9,release_end=origin+20*10**9+1).items():
            c[key]=dict(status=0,absolute_nanoseconds=value)
    r=ledger['recovery'][0];h=ledger['hardware'][0];ledger['recovery']=[r];ledger['hardware']=[h]
    observed=[dict(cpu=v['cpu'],requested_prestate=v['value'],observed_value=v['value']) for v in f.c.f.hardware['prestate']]
    r.update(ordinal=0,before_idle=dict(cpus=observed,identity_verified=True,verified=True),
        after_idle=dict(cpus=observed,identity_verified=True,verified=True),restoration_timing_verified=True)
    for key,value in dict(recovery_begin=origin-60*10**9-1000,application_begin=origin-1000,
                          application_end=origin-999,restore_begin=origin+10*10**9,restore_end=origin+10*10**9+1).items():
        r[key]=dict(status=0,absolute_nanoseconds=value)
    state=row['requested_hardware_state'];pre=f.c.f.hardware['prestate']
    h.update(ordinal=0,requested_state=state,identity_verified=True,entry_succeeded=True,restoration_attempted=True,
        restoration_verified=True,independent_restore_observations=observed,
        apply_readbacks=[dict(cpu=v['cpu'],complete_value=v['value']|15) for v in pre] if state=='H1' else [],
        restore_readbacks=[dict(cpu=v['cpu'],complete_value=v['value']) for v in reversed(pre)] if state=='H1' else [])
    ledger.update(final_monotonic_ns=time.monotonic_ns(),finalization_deadline_monotonic_ns=time.monotonic_ns()+b['finalization_ns'],
        artifacts=[attempt,*f.c.checkpoint['verified_capture_artifacts'],f.c.checkpoint_ref,release,record_ref])
    reference(output,'s18-native-session-ledger.json',ledger,'STAGE18_NATIVE_SESSION_LEDGER','cpu-prefetch-stage18-demo-native-session-ledger/1')
