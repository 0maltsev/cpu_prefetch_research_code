INPUT={'completed': [{'root': '/home/omaltsev/stage18-d409-software-smo7rv9c/serial-e0', 'manifest': {'sha256': '6ddfe136e568acb7fc2890327f646de6be3da1cc30315bc377104764aa764cd2', 'size_bytes': 24251}, 'scope_sha256': '0ca0221c9156fa545637a78e492a8df0659b508e0acafcbbb21b159866b1d3d5', 'store_charge': 102780928, 'store_files': 61}, {'root': '/home/omaltsev/stage18-d409-software-smo7rv9c/parallel-e0', 'manifest': {'sha256': '91c78a5520aa53d2480296efa8c734230e2a137d6a7b83b4b88520cc74bf9b56', 'size_bytes': 24251}, 'scope_sha256': 'c2a064255b2a84628af57244a2fb3f222184ce53c6ed2cbb02baa1acac85b439', 'store_charge': 102780928, 'store_files': 61}, {'root': '/home/omaltsev/stage18-d409-software-smo7rv9c/parallel-e1', 'manifest': {'sha256': '597fd5636910543d06426a6e0f3c878018bf1f93afbb43beb0e3e6bf0136c3bd', 'size_bytes': 24212}, 'scope_sha256': '650976258dbad894a054a00b7af8c849fd4cf9d2b38081ab253e51981743ac17', 'store_charge': 35565568, 'store_files': 61}], 'failed_root': '/home/omaltsev/stage18-d409-software-v9lsl5hr', 'completed_parent': '/home/omaltsev/stage18-d409-software-smo7rv9c'}
import datetime,hashlib,json,os,pathlib,stat,subprocess,time
START=time.monotonic_ns()
def safe(path):
 p=pathlib.Path(path)
 assert p.is_absolute() and p.resolve(strict=True)==p and not any(x.is_symlink() for x in (p,*p.parents))
 s=p.stat(follow_symlinks=False);assert s.st_uid==os.geteuid() and not s.st_mode&0o022
 return p,s
def read(path,maximum):
 p,s=safe(path);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and 0<s.st_size<=maximum
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
 try:
  raw=os.read(fd,s.st_size+1);assert len(raw)==s.st_size and os.fstat(fd).st_ino==s.st_ino
 finally:os.close(fd)
 return raw
def tree(path):
 root,_=safe(path);rows=[]
 for p in (root,*root.rglob('*')):
  p,s=safe(p);assert len(rows)<300
  assert stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode)
  if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
  rows.append(dict(relative_path=str(p.relative_to(root)),logical_bytes=s.st_size,allocated_bytes=s.st_blocks*512,is_directory=stat.S_ISDIR(s.st_mode)))
 return rows
completed=[]
for item in INPUT['completed']:
 root,_=safe(item['root']);raw=read(root/'capture-bytes.json',4*1024**2)
 assert dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==item['manifest']
 m=json.loads(raw);assert m['status']=='VERIFIED_BYTES' and m['owned_worker_completion_and_successful_exit_required'] is True
 store=root/'store';raw=read(store/'scope.json',65536)
 assert hashlib.sha256(raw).hexdigest()==item['scope_sha256']
 scope=json.loads(raw);assert all(scope[k] is False for k in ('execution_authority','release_authority','phase18_authority'))
 counts={kind:len(list((store/kind).iterdir())) for kind in ('objects','recipes','receipts','intents','commits','pending')}
 assert counts==dict(objects=8,recipes=5,receipts=13,intents=13,commits=13,pending=0)
 files=tree(store)
 charge=sum(max(x['logical_bytes'],x['allocated_bytes']) for x in files)
 assert charge==item['store_charge'] and len(files)==item['store_files']
 rows=tree(root)
 completed.append(dict(root=str(root),scope_sha256=item['scope_sha256'],counts=counts,store_allocated_charge_bytes=charge,store_entries=len(files),tree_allocated_bytes=sum(x['allocated_bytes'] for x in rows),byte_manifest_hash_verified=True))
failed,_=safe(INPUT['failed_root']);assert not (failed/'serial-e0/capture-bytes.json').exists()
store=failed/'serial-e0/store';counts={kind:len(list((store/kind).iterdir())) for kind in ('objects','recipes','receipts','intents','commits','pending')}
assert counts['intents']>counts['commits']
failed_tree=tree(failed)
units=[subprocess.check_output(['systemctl','show',u,'--property=ActiveState,MainPID,Result,NRestarts'],text=True,timeout=10) for u in ('cpu-prefetch-s180-operator-12.service','cpu-prefetch-s180-exit-12.service')]
assert all(all(k in value.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0')) for value in units)
print(json.dumps(dict(status='PASSED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.monotonic_ns()-START,completed=completed,failed=dict(root=str(failed),counts=counts,tree_allocated_bytes=sum(x['allocated_bytes'] for x in failed_tree),incomplete_evidence_retained=True,successful_worker_completion_record=False),post_study_units=units,raw_payload_bytes_read=0,data_files_written=0,new_research_measurements=0,release_authority=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))
