import hashlib,json,os,shutil,subprocess,sys,tarfile,time
from pathlib import Path
parent=Path('/home/omaltsev/stage18-software-preparation');delivery=parent/'reconcile-d502-20261202-01'
root=parent/'demo-native-backend-d502-20261202-02';root.mkdir(mode=0o700)
source=root/'source';shutil.copytree(parent/'native-aaac33b-20261202-02/source',source,symlinks=False)
manifest=json.loads((delivery/'overlay.json').read_bytes())
with tarfile.open(delivery/'overlay.tar') as archive:
 assert set(archive.getnames())=={row['path'] for row in manifest['files']}
 for row in manifest['files']:
  raw=archive.extractfile(row['path']).read();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'];(source/row['path']).write_bytes(raw)
raw_library=delivery/manifest['raw_library']['name'];raw=raw_library.read_bytes()
assert len(raw)==manifest['raw_library']['size_bytes'] and hashlib.sha256(raw).hexdigest()==manifest['raw_library']['sha256']
package=parent/'native-aaac33b-20261202-02/package';binaries=package/'bin'
args=[]
for flag,name in [('library','predictor'),('zigzag-library','zigzag'),('reference-library','reference'),('join-library','join'),('reference-join-library','reference_join')]:args.extend(['--'+flag,str(binaries/('libcpu_prefetch_stage18_'+name+'_native.so'))])
args+=['--raw-library',str(raw_library),'--zstd','/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'];rows=[]
for mode in ('normal','debug'):
 env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1','LD_LIBRARY_PATH':str(package/'runtime')}
 if mode=='debug':env.update(PYTHONDEVMODE='1',PYTHONMALLOC='debug')
 command=[sys.executable,'-B',str(source/'tests/test_stage18_demo_execution_v1.py'),*args];start=time.monotonic_ns()
 with (root/(mode+'.log')).open('xb') as log:
  result=subprocess.run(command,cwd=source,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600)
 raw=(root/(mode+'.log')).read_bytes();rows.append(dict(mode=mode,argv=command,returncode=result.returncode,elapsed_ns=time.monotonic_ns()-start,log=dict(file_name=mode+'.log',size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=raw.decode())))
 (root/'results.json').write_text(json.dumps(dict(records=rows,source_overlay=manifest,scientific_measurements=0,hardware_qualification=False,production_start_grant=False),sort_keys=True,indent=2)+'\n')
 print(json.dumps({key:value for key,value in rows[-1].items() if key not in ('log','argv')}),flush=True)
 if result.returncode:raise SystemExit(result.returncode)
assert Path('/proc/sys/vm/compact_unevictable_allowed').read_text().strip()=='1' and Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size==0
assert not Path('/var/lib/cpu-prefetch-stage18/stage18-demo-01').exists()
