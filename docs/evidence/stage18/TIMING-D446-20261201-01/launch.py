"""One supervised cold software proof; no service, CPU-research or MSR entry."""
import ctypes,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def units():
 rows=subprocess.check_output(['systemctl','list-units','--all','--type=service','--plain','--no-pager','--no-legend','cpu-prefetch*'],text=True,timeout=10).splitlines()
 names=[r.split()[0] for r in rows if r.strip()];values={}
 for name in names:
  fields=subprocess.check_output(['systemctl','show',name,'--property=ActiveState,MainPID'],text=True,timeout=10).splitlines()
  if not ('MainPID=0' in fields and any(x in fields for x in ('ActiveState=inactive','ActiveState=failed'))):raise RuntimeError('active research service')
  values[name]=fields
 return values
before=units();start=time.monotonic_ns();parent=os.getpid()
def owned_child():
 libc=ctypes.CDLL(None,use_errno=True)
 if libc.prctl(1,signal.SIGKILL,0,0,0)!=0 or os.getppid()!=parent:os._exit(125)
with (ROOT/'worker.stdout').open('xb') as out,(ROOT/'worker.stderr').open('xb') as err:
 child=subprocess.Popen([sys.executable,'-B',str(ROOT/'probe.py'),'--root',str(ROOT)],stdin=subprocess.DEVNULL,
  stdout=out,stderr=err,close_fds=True,start_new_session=True,preexec_fn=owned_child)
 timed_out=False
 try:code=child.wait(timeout=720)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=10)
 result=dict(status='FAILED_RETAINED_PREFIX',worker_pid=child.pid,observed_wait_returncode=code,timed_out=timed_out,
  worker_reaped=child.poll() is not None,elapsed_ns=time.monotonic_ns()-start,pre_units=before,post_units=units(),
  execution_authority=False,whole_campaign_eta_qualified=False)
 if code==0 and not timed_out:
  raw=(ROOT/'complete.json').read_bytes();report=json.loads(raw)
  if report['status']!='VERIFIED_BYTES_ONLY':raise RuntimeError('missing byte completion')
  result.update(status='PASSED_RETAINED_BYTE_TIMING_ONLY',completion=dict(file_name='complete.json',size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 raw=json.dumps(result,indent=2,sort_keys=True).encode()+b'\n'
 fd=os.open(ROOT/'parent-completion.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC,0o400)
 try:
  view=memoryview(raw)
  while view:
   n=os.write(fd,view)
   if n<=0:raise OSError('short parent completion write')
   view=view[n:]
  os.fsync(fd)
 finally:os.close(fd)
 directory=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:os.fsync(directory)
 finally:os.close(directory)
 print(json.dumps(dict(status=result['status'],output_root=str(ROOT),observed_wait_returncode=code,worker_reaped=result['worker_reaped'],elapsed_ns=result['elapsed_ns']),sort_keys=True))
sys.exit(0 if result['status']=='PASSED_RETAINED_BYTE_TIMING_ONLY' else 1)
