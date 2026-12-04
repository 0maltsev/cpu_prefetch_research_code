"""Verify historical runtime10 metadata; no live authority."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
q=json.loads((ROOT/'observed-status.json').read_bytes())
f=dict(line.split('=',1) for line in q['unit']['stdout'].splitlines())
assert f['InvocationID']==q['invocation']=='38b55c5737ea42e989a9a5caee40daec'
assert f['ActiveState']=='failed' and f['MainPID']==f['ControlPID']=='0' and f['ExecMainStatus']=='1' and f['Restart']=='no'
assert not q['captures'] and not any(q['store_counts'].values()) and q['execution_admission_exists'] is True
records={k:v['record'] for k,v in q['records'].items()}
s=records['sources/verified-bank.json']['actual_verification_process_observation'];assert s['source_count']==72 and s['actual_workers_reaped'] is True
for role in ('near','far'):
 r=records[f'clock-qualification/{role}/result.json'];assert r['status']=='CLOCK_PAIR_QUALIFIED' and r['outcomes']['selected_pair_passed'] is True
assert records['clock-qualification/near/result.json']['outcomes']['strict_pair_passed'] is True
assert records['clock-qualification/far/result.json']['outcomes']['strict_pair_passed'] is False
r=records['q15-qualification/terminal.json'];assert r['status']=='Q15_RW_VERIFIED' and r['failure'] is None and r['clock_and_q15_evidence_complete'] is True
assert r['read_result'] and r['write_result'] and r['cleanup']['returncode']==0 and r['cleanup']['leader_reaped'] is True and r['cleanup']['process_group_gone'] is True
c=records['native/s18-e0-checkpoint.json'];assert c['native_returned'] is c['native_complete'] is c['callback_succeeded'] is True
assert c['callback_invocations']==1 and c['publication_write_attempts']==6 and len(c['verified_capture_artifacts'])==6
assert c['unconfirmed_capture_write_may_exist'] is c['archive_custody_verified'] is False
assert sum(x['size_bytes'] for x in c['verified_capture_artifacts'])==758324765
assert {x['file_name'] for x in c['verified_capture_artifacts']}<=set(q['native_entries'])
phases=c['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases']
assert [(x['producer']['accepted'],x['producer']['full']) for x in phases]==[(2087283,0),(417856,0)]
t=records['controller/terminal.json'];failure='Stage18 checkpoint channel: requested retention budget exceeds parent limit'
assert t['status']=='FAILED_STOPPED' and t['captures_acknowledged']==0 and t['failure']==failure
assert records['controller/completion-failure.json']['failure']==records['sources/failure.json']['failure']==failure
assert records['controller/grant-sent.json']['native_start_grant_sent'] is True
n=t['native_process'];assert n['native_start_grant_sent'] is n['supervisor_released'] is True and n['returncode']==-15
assert n['cleanup']['leader_reaped'] is n['cleanup']['process_group_gone'] is True and n['cleanup']['cleanup_deadline_overrun'] is False
restored=records['platform/normal-restoration.json'];assert not restored['errors'] and restored['compaction_restoration_verified'] is True
assert {r['cpu'] for r in restored['hardware']}=={0,1,8} and all(r['verified'] and r['observed_value']==r['expected_value']==0 for r in restored['hardware'])
assert all(restored['isolation'][k] for k in ('cpu_isolation_restoration_verified','controller_affinity_restoration_verified','maintenance_restoration_verified'))
assert q['compaction_control']=='1' and q['compaction_lease_bytes']==0 and not q['root_isolated'].strip()
assert q['service_cgroup_exists'] is q['recovery_cgroup_exists'] is False
print(json.dumps(dict(status='STOPPED_CHECKPOINT_RETENTION_LIMIT_VERIFIED',invocation=q['invocation'],observed_utc=q['observed_utc'],acknowledged_captures=0,native_capture_completed=True,published_original_artifacts=6,q15_passed=True,restoration_verified=True,repair_performed=False,restart_performed=False,live_authority=False,artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.iterdir() if p.is_file() and p.name!='verification.json'}),sort_keys=True,indent=2))
