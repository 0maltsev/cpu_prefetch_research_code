import json,shutil,hashlib,os
from pathlib import Path
parent=Path('/home/omaltsev/stage18-software-preparation');new=parent/'operator-d531-20261205-13';old=parent/'operator-d529-20261205-12'
assert os.getresuid()==(0,0,0) and not new.exists();new.mkdir(mode=0o700)
names=['cpu_prefetch_runner','cpu_prefetch_q15_probe_tests','cpu_prefetch_stage18_worker','cpu_prefetch_q15_clock_qualification_tool','cpu_prefetch_s180_clock_fixture','cpu_prefetch_stage18_native_session_tests','cpu_prefetch_stage18_demo_checkpoint_peer']
for n in names:
 p=old/n;assert p.is_file() and not p.is_symlink();shutil.copy2(p,new/n)
shutil.copytree(old/'software-runtime',new/'software-runtime')
print(json.dumps({'stage':str(new),'no_window_started':True,'copied_unchanged_files':{n:hashlib.sha256((new/n).read_bytes()).hexdigest() for n in names},'free_bytes':shutil.disk_usage(new).free},sort_keys=True,indent=2))
