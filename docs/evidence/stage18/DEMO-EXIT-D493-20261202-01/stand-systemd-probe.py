"""SOFTWARE-only fixed systemd observer proof; no native grant or hardware writes."""
import argparse,json,os,sys,time
from pathlib import Path
BASE=Path('/tmp/cpu-prefetch-stage18-software-exit-probe-20261202-05')
SOURCE=Path('/home/omaltsev/stage18-software-preparation/exit-3df119a-20261202-01/source')
PROFILE='a'*64
UNIT='cpu-prefetch-stage18-software-exit-probe-20261202-05.service'
OBSERVER='cpu-prefetch-stage18-software-exit-observer-20261202-05.service'
sys.path[:0]=[str(SOURCE/'tools')]
import stage18_demo_exit_v1 as check
check.ROOT=BASE/'exit';check.ENTRY=BASE/'driver.py';check.OBSERVER=OBSERVER
check.platform.UNIT=UNIT;check.platform.RECOVERY_SCRIPT=BASE/'stop_post.py'
# The only physical double: these constructed files are not scientific custody.
# Manager invocation/commands/exit, process absence, group absence and file/lock
# observations below are actual kernel/systemd facts, checked by production code.
check._readbacks=lambda owner,deadline:check.need(owner=={'SOFTWARE_PHYSICAL_READBACK_DOUBLE':True},'explicit software-only physical expectations required')
p=argparse.ArgumentParser();p.add_argument('action',choices=['run','exit']);p.add_argument('--profile-sha256',required=True);a=p.parse_args();assert a.profile_sha256==PROFILE
if a.action=='exit':
 result=check.observe(operator_profile_sha256=PROFILE)
 (BASE/'observer-return.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
else:
 deadline=time.monotonic_ns()+60*10**9;check.ROOT.mkdir(mode=0o700)
 store=BASE/'store';store.mkdir(mode=0o700)
 lock=store/'owner.lock';lock.touch(mode=0o400)
 archive=store/'software.archive';archive.write_bytes(b'CONSTRUCTED SOFTWARE ARCHIVE NOT SCIENTIFIC RAW');archive.chmod(0o400)
 start=time.monotonic_ns();scope=dict(session_id='SOFTWARE_SYSTEMD_EXIT_ONLY',declaration_sha256='1'*64,exact_request_sha256='2'*64,
 source_bank_report_sha256='3'*64,program_scope_sha256='4'*64,window_start_monotonic_ns=start,window_end_monotonic_ns=start+check.platform.isolation.contract.CAP_NS)
 terminal=BASE/'final.json';raw=check.records.canonical(dict(scope=scope,status='COMPLETE',final_family_complete=True,
 native_process_exit_verified=True,final_capture_custody_verified=True,controller_process_exit_verified=False,operational_exit_verified=False));terminal.write_bytes(raw);terminal.chmod(0o400)
 props=check._unit(UNIT,deadline);check._configured(props)
 assert props['MainPID']==str(os.getpid()) and props['InvocationID']==os.environ['INVOCATION_ID']
 controller=dict(stable={k:props[k] for k in check._STABLE},invocation_id=props['InvocationID'],pid=os.getpid(),start_ticks=str(check.platform._ticks(os.getpid())),
 manager_start_us=props['ExecMainStartTimestampMonotonic'],command=check._command(props['ExecStart']),recovery=check._command(props['ExecStopPost']))
 files=[dict(path=str(path),epoch=check._epoch(path),sha256=None if path!=terminal else check.hashlib.sha256(raw).hexdigest()) for path in [lock,archive,terminal]]
 catalog=dict(files=files,directories=[dict(path=str(store),identity=check._identity(store),names=sorted(os.listdir(store)))])
 handoff=dict(schema_version=check.SCHEMA,scope=scope,boot_id=check.platform.isolation._boot(),operator_profile_sha256=PROFILE,controller=controller,
 final_terminal_path=str(terminal),final_terminal_sha256=check.hashlib.sha256(raw).hexdigest(),final_status='COMPLETE',final_family_complete=True,
 platform_owner={'SOFTWARE_PHYSICAL_READBACK_DOUBLE':True},store_lock_path=str(lock),catalog=catalog,external_exit_deadline_ns=deadline,
 root_identity=check._identity(check.ROOT),controller_process_exit_verified=False,operational_exit_verified=False,**check.FLAGS)
 check._save(check.ROOT/'controller-handoff.json',handoff,deadline)
 (BASE/'running.json').write_text(json.dumps(props,sort_keys=True,indent=2)+'\n')
