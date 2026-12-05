import datetime,hashlib,json,os,stat,subprocess
from pathlib import Path
stage=Path('/home/omaltsev/stage18-software-preparation/operator-d529-20261205-12');source=Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7');cache=Path('/root/.debug/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7/5d0cccfdd88c4d7dfc9d0ffbe46cdc2d8f19afbd/elf');unit='cpu-prefetch-stage18-demo-operator-12.service';inv='3250fcdca5ac46be9c08403b4c14c792';digest='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80'
def run(argv):return subprocess.check_output(argv,text=True,timeout=30)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def metadata(p):
 s=p.lstat();return dict(device=s.st_dev,inode=s.st_ino,links=s.st_nlink,size=s.st_size,mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,sha256=sha(p))
def save(p,v):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as stream:json.dump(v,stream,indent=2,sort_keys=True);stream.write('\n');stream.flush();os.fsync(stream.fileno())
assert os.getresuid()==(0,0,0)
state=dict(x.split('=',1) for x in run(['systemctl','show',unit,'--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus,OnSuccess,OnFailure']).splitlines());assert state==dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID=inv,ExecMainStatus='1',OnSuccess='',OnFailure=''),state
installed=json.loads((stage/'installation.json').read_bytes());unit_path=Path('/run/systemd/system')/unit;assert unit_path.read_text()==installed['units'][unit]
for p in [Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12'),Path('/var/lib/cpu-prefetch-stage18/source-admission-12.json'),Path('/var/lib/cpu-prefetch-stage18/source-admission-12.json.sig'),stage/'run-start-attempt.json',stage/'run-started.json',stage/'successful-check.json',stage/'run-unit.json']:assert not os.path.lexists(p),p
before=metadata(source);alias=metadata(cache)
assert source.resolve()==source and cache.resolve()==cache
assert stat.S_ISREG(before['mode']) and before['mode']==alias['mode'] and before['uid']==alias['uid']==0 and before['gid']==alias['gid']==0 and not before['mode']&0o022
assert before['inode']==alias['inode']==97202346 and before['device']==alias['device'] and before['links']==alias['links']==2 and before['size']==alias['size']==796824 and before['sha256']==alias['sha256']==digest
failed=stage/'failed-check-01';assert not failed.exists();failed.mkdir(mode=0o700)
originals={n:metadata(stage/n) for n in ('check-start-attempt.json','check-started.json')};started=json.loads((stage/'check-started.json').read_bytes());assert started['unit']['InvocationID']==inv and started['profile_sha256']==installed['profile_sha256']
journal=run(['journalctl','_SYSTEMD_INVOCATION_ID='+inv,'-n','100','--no-pager','-o','cat']);assert 'protected directory or singly-linked regular file required' in journal
save(failed/'before.json',dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),unit_state=state,source=before,cache_alias=alias,original_receipts=originals,profile_sha256=installed['profile_sha256'],unit_sha256=sha(unit_path),operational_window_started=False))
with (failed/'journal.txt').open('x') as stream:stream.write(journal);stream.flush();os.fsync(stream.fileno())
cache.unlink();after=metadata(source)
for k in ('device','inode','size','mode','uid','gid','mtime_ns','sha256'):assert after[k]==before[k],k
assert after['links']==1 and not os.path.lexists(cache)
for name,row in originals.items():
 p=stage/name;assert sha(p)==row['sha256'] and not (failed/name).exists();p.rename(failed/name);assert sha(failed/name)==row['sha256']
subprocess.run(['systemctl','reset-failed',unit],check=True,timeout=15)
post=dict(x.split('=',1) for x in run(['systemctl','show',unit,'--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus,OnSuccess,OnFailure']).splitlines());assert post['ActiveState']=='inactive' and post['MainPID']==post['ControlPID']=='0' and post['OnSuccess']==post['OnFailure']=='';assert unit_path.read_text()==installed['units'][unit]
receipt=dict(status='CACHE_ALIAS_ONLY_REMOVED_FAILED_CHECK_PRESERVED_READY_FOR_ONE_CHECK',source_before=before,source_after=after,removed_cache_alias=str(cache),failed_check_invocation=inv,preserved_receipt_directory=str(failed),original_receipt_hashes={k:v['sha256'] for k,v in originals.items()},profile_sha256=installed['profile_sha256'],unit_state_after=post,source_bytes_changed=False,production_bytes_changed=False,operational_window_started=False,automatic_retry=False)
save(failed/'repair.json',receipt);print(json.dumps(receipt,sort_keys=True,indent=2))
