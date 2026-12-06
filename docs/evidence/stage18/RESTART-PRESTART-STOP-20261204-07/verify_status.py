"""Verify saved stopped-runtime07 records; grant no live authority."""
import hashlib
import json
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parent
status=json.loads((root/'stopped-status.json').read_bytes())
diagnosis=json.loads((root/'budget-diagnosis.json').read_bytes())
fields=dict(line.split('=',1) for line in status['unit']['stdout'].splitlines())
assert fields['InvocationID']==status['invocation']=='e8a4814b2cf8492cb02ec1e11511d34a'
assert fields['ActiveState']=='failed' and fields['ExecMainStatus']=='1' and fields['Restart']=='no'
assert fields['MainPID']==fields['ControlPID']=='0'
assert status['captures']==status['native_entries']==[]
assert all(n==0 for n in status['store_counts'].values())
assert not status['service_cgroup_exists'] and not status['recovery_cgroup_exists']
assert status['root_isolated'].strip()=='' and status['compaction_control']=='1'
assert status['compaction_lease_bytes']==0 and status['execution_admission_exists']
records={name:value['record'] for name,value in status['records'].items()}
source=records['sources/verified-bank.json']['actual_verification_process_observation']
assert source['source_count']==72 and source['actual_workers_reaped']
for name in ('near','far'):
    value=records[f'clock-qualification/{name}/result.json']
    assert value['status']=='CLOCK_PAIR_QUALIFIED' and value['outcomes']['selected_pair_passed']
    cleanup=value['cleanup']
    assert cleanup['returncode']==0 and cleanup['leader_reaped'] and cleanup['process_group_gone']
    assert not cleanup['cleanup_deadline_overrun']
q15=records['q15-qualification/terminal.json']
assert q15['status']=='Q15_RW_VERIFIED' and q15['failure'] is None
restored=records['platform/normal-restoration.json']
assert restored['errors']==[] and restored['compaction_restoration_verified']
assert {r['cpu'] for r in restored['hardware']}=={0,1,8}
assert all(r['verified'] and r['observed_value']==r['expected_value']==0 for r in restored['hardware'])
assert all(restored['isolation'][k] for k in ('cpu_isolation_restoration_verified',
    'controller_affinity_restoration_verified','maintenance_restoration_verified'))
assert restored['isolation']['native_start_grant_sent'] is False
assert 'Stage18 complete native sink budget differs' in status['journal']['stdout']
def historical(revision,path):
    return subprocess.run(['git','show',revision+':'+path],capture_output=True,check=True).stdout
plan_raw=historical(diagnosis['operator_revision'],diagnosis['plan_path'])
native=historical(diagnosis['native_revision'],'src/runner/stage18_native_worker.cpp')
validator=historical(diagnosis['operator_revision'],'tools/stage18_demo_service_plan_v1.py')
for raw,key in ((plan_raw,'plan_sha256'),(native,'native_source_sha256'),(validator,'validator_source_sha256')):
    assert hashlib.sha256(raw).hexdigest()==diagnosis[key]
plan=json.loads(plan_raw)
assert b'constexpr std::uint64_t maximum_entry = 65536U;' in native
assert b"native_budgets['total_output_bytes']+32768" in validator
assert plan['sink_limits']['total_bytes']-plan['native_budgets']['total_output_bytes']==32768
assert diagnosis['shortfall_bytes']==65536-32768
assert diagnosis['research_code_changed'] is diagnosis['experiment_started_here'] is False
print(json.dumps(dict(status='STOPPED_PRESTART_BUDGET_MISMATCH_AND_RESTORATION_VERIFIED',
    invocation=status['invocation'],observed_utc=status['observed_utc'],captures=0,
    source_count=72,selected_clock_pairs_passed=2,q15_passed=True,
    sink_headroom_bytes=32768,required_headroom_bytes=65536,restoration_verified=True,
    live_authority=False,artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.iterdir()) if p.is_file() and p.name!='verification.json'}),
    sort_keys=True,indent=2))
