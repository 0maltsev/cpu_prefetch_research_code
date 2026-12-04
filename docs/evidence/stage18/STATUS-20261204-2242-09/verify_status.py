"""Verify historical status capsules; grants no live authority."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
raw=(ROOT/'observed-status.json').read_bytes();q=json.loads(raw)
f=dict(line.split('=',1) for line in q['unit']['stdout'].splitlines())
assert f['InvocationID']==q['invocation']=='dfa043625ff440cfa1c514e9583aa275'
assert f['ActiveState']=='failed' and f['MainPID']==f['ControlPID']=='0' and f['ExecMainStatus']=='1' and f['Restart']=='no'
assert not q['captures'] and not any(q['store_counts'].values())
assert not q['execution_admission_exists'] and not q['native_entries']
for capsule in q['records'].values():assert len(capsule['sha256'])==64 and capsule['size_bytes']>0
records={k:v['record'] for k,v in q['records'].items()}
s=records['sources/verified-bank.json']['actual_verification_process_observation']
assert s['source_count']==72 and s['actual_workers_reaped'] is True
for pair in ('near','far'):
 r=records[f'clock-qualification/{pair}/result.json']
 assert r['status']=='CLOCK_PAIR_QUALIFIED' and r['outcomes']['selected_pair_passed'] is True
assert records['clock-qualification/near/result.json']['outcomes']['strict_pair_passed'] is True
assert records['clock-qualification/far/result.json']['outcomes']['strict_pair_passed'] is False
r=records['q15-qualification/terminal.json'];diagnostic=bytes.fromhex(r['console_hex']).decode()
assert r['status']=='STOPPED' and r['automatic_retries']==0 and r['failure']=='worker exited or pidfd is invalid'
assert r['read_barrier'] is r['read_result'] is r['write_barrier'] is r['write_result'] is None
assert 'H0 probe evidence rejected; expected_cpu=0 expected_node=0 expected_pages=12800' in diagnostic
assert 'regular_stream minor_faults=1 major_faults=0' in diagnostic
assert 'pointer_dependent minor_faults=0 major_faults=0' in diagnostic
assert r['cleanup']['returncode']==1 and r['cleanup']['leader_reaped'] is True and r['cleanup']['process_group_gone'] is True and r['cleanup']['cleanup_deadline_overrun'] is False
restored=records['platform/normal-restoration.json']
assert not restored['errors'] and restored['compaction_restoration_verified'] is True
assert {r['cpu'] for r in restored['hardware']}=={0,1,8}
assert all(r['verified'] and r['observed_value']==r['expected_value']==0 for r in restored['hardware'])
assert all(restored['isolation'][k] for k in ('cpu_isolation_restoration_verified','controller_affinity_restoration_verified','maintenance_restoration_verified'))
assert q['compaction_control']=='1' and q['compaction_lease_bytes']==0 and not q['root_isolated'].strip()
assert q['service_cgroup_exists'] is q['recovery_cgroup_exists'] is False
print(json.dumps(dict(status='STOPPED_Q15_MINOR_FAULT_BEFORE_COLLECTION_VERIFIED',invocation=q['invocation'],observed_utc=q['observed_utc'],captures=0,source_replay_passed=72,selected_clock_pairs_passed=2,restoration_verified=True,repair_performed=False,restart_performed=False,live_authority=False,artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.iterdir() if p.is_file() and p.name!='verification.json'}),sort_keys=True,indent=2))
