"""Verify historical read-only active status; grants no live authority."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
q=json.loads((ROOT/'observed-status.json').read_bytes());p=json.loads((ROOT/'replay-processes.json').read_bytes())
f=dict(line.split('=',1) for line in q['unit']['stdout'].splitlines())
assert f['InvocationID']==q['invocation']==p['invocation']=='61ef33ece33f48899d8cc17b22374b17'
assert f['ActiveState']=='active' and f['SubState']=='running' and f['MainPID']=='640963' and f['ControlPID']=='0' and f['Restart']=='no'
assert not q['captures'] and not any(q['store_counts'].values()) and q['execution_admission_exists'] is False and not q['native_entries']
assert set(q['records'])=={'sources/preparation.json','sources/author-complete.json'}
assert 'sources/verified-bank.json' not in q['records']
launch=json.loads((ROOT.parent/'RESTART-LAUNCH-20261205-11/launch-observation-v2.json').read_bytes())
assert q['records']['sources/author-complete.json']==launch['publications']['stage18-demo-11/sources/author-complete.json']
assert p['bank_file_count']==216 and len(q['records']['sources/author-complete.json']['record']['authored'])==72
assert len(p['processes'])==18 and len([r for r in p['processes'] if r['state']=='R'])==16
assert all(r['cpu_seconds']>=740 for r in p['processes'] if r['state']=='R')
assert q['journal']['returncode']==0 and q['journal']['stdout'].strip()=='-- No entries --'
print(json.dumps(dict(status='ACTIVE_SOURCE_REPLAY_VERIFIED',invocation=q['invocation'],observed_utc=p['observed_utc'],runnable_replay_workers=16,source_files=216,acknowledged_captures=0,live_qualification_pending=True,repair_performed=False,restart_performed=False,live_authority=False,artifacts={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in ROOT.iterdir() if f.is_file() and f.name!='verification.json'}),sort_keys=True,indent=2))
