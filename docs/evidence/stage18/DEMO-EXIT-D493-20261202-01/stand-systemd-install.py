import json,subprocess,time,shutil
from pathlib import Path
base=Path('/tmp/cpu-prefetch-stage18-software-exit-probe-20261202-05');base.mkdir(mode=0o700)
shutil.copyfile('/tmp/stage18_demo_systemd_exit_probe-20261202-05.py',base/'driver.py');(base/'driver.py').chmod(0o444)
(base/'stop_post.py').write_text('from pathlib import Path\nPath("'+str(base/'stop-post-completed')+'").write_text("SOFTWARE STOP POST EXIT 0\\n")\n');(base/'stop_post.py').chmod(0o444)
unit='cpu-prefetch-stage18-software-exit-probe-20261202-05.service';observer='cpu-prefetch-stage18-software-exit-observer-20261202-05.service'
shared='[Service]\nType=exec\nUser=root\nGroup=root\nSlice=-.slice\nKillMode=control-group\nSendSIGKILL=yes\nRestart=no\nUMask=0077\nEnvironment=PYTHONDONTWRITEBYTECODE=1\nTimeoutStopSec=240\n'
option=' --profile-sha256 '+'a'*64+'\n'
contents=['[Unit]\nOnSuccess='+observer+'\n'+shared+'RemainAfterExit=no\nRuntimeMaxSec=15\nExecStart=/usr/bin/python3.14 -B '+str(base/'driver.py')+' run'+option+'ExecStopPost=/usr/bin/python3.14 -B '+str(base/'stop_post.py')+'\n',shared+'RemainAfterExit=yes\nRuntimeMaxSec=30\nExecStart=/usr/bin/python3.14 -B '+str(base/'driver.py')+' exit'+option]
paths=[Path('/run/systemd/system')/n for n in (unit,observer)]
for path,content in zip(paths,contents):
 with path.open('x') as f:f.write(content)
 (base/(path.name+'.txt')).write_text(content)
def ctl(*args):return subprocess.run(['/usr/bin/systemctl',*args],capture_output=True,text=True,check=True,timeout=15).stdout
try:
 ctl('daemon-reload');ctl('start',unit)
 state=None
 for _ in range(25):
  if (base/'observer-return.json').exists():
   state=ctl('show',observer,'--all','--property=Result,ExecMainCode,ExecMainStatus,MainPID,ControlPID,ActiveState,SubState')
   if 'SubState=exited' in state:break
  time.sleep(1)
 (base/'observer-service-state.txt').write_text(state or 'NOT_COMPLETED')
 journal=subprocess.run(['/usr/bin/journalctl','-u',observer,'-u',unit,'--no-pager','-n','60'],capture_output=True,text=True,check=True,timeout=15).stdout
 (base/'journal.log').write_text(journal)
 if not (base/'observer-return.json').exists() or 'ExecMainCode=1' not in state or 'ExecMainStatus=0' not in state or 'SubState=exited' not in state:
  print(journal);raise RuntimeError('SOFTWARE observer did not complete successfully')
 print((base/'observer-return.json').read_text());print(state)
finally:
 ctl('stop',observer,unit)
 for path in paths:path.unlink()
 ctl('daemon-reload')
