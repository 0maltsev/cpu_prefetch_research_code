import hashlib,json,os,pathlib,subprocess
root=pathlib.Path('/home/omaltsev/research/cpu_prefetch_research_code')
build=root/'build/stage18-native-release-build-d529'
source=root/'build/stage18-native-release-d529'
prefix=root/'build/ext007-toolchain-20261101/root/usr'
env=dict(os.environ,LD_LIBRARY_PATH=str(prefix/'lib'))
cpp=pathlib.Path('/tmp/runtime12-q15-fault-diagnostic-after.cpp')
binary=pathlib.Path('/tmp/runtime12-q15-fault-diagnostic-after')
libs=[build/('libcpu_prefetch_'+n+'.a') for n in ('platform','workload','protocol','queue')]
command=[str(prefix/'bin/g++'),'-std=c++20','-O3','-DNDEBUG','-g','-fno-omit-frame-pointer','-fno-pie','-no-pie','-Wall','-Wextra','-Wpedantic','-I'+str(source/'include'),'-I'+str(build/'generated/include'),str(cpp),'-Wl,--start-group',*map(str,libs),'-Wl,--end-group','-lcrypto','-ldl','-pthread','-Wl,--build-id=sha1','-o',str(binary)]
with open('/tmp/runtime12-q15-fault-after-build.log','w') as log:
    log.write(json.dumps(command)+'\n');log.flush()
    subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
manifest={'scope':'SOFTWARE ONLY; no production edits; real PMU/affinity/NUMA/MSR unused','command':command,'clean_metadata':json.loads((build/'generated/version_metadata.json').read_text()),'files':{str(p):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [cpp,binary,*libs]},'runtime_LD_LIBRARY_PATH_local':str(prefix/'lib')}
pathlib.Path('/tmp/runtime12-q15-fault-after-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
for name,cmd in [('symbols',['nm','-n','-C',str(binary)]),('elf',['readelf','-h','-n','-d',str(binary)]),('ldd',['ldd',str(binary)])]:
    with open('/tmp/runtime12-q15-fault-after-'+name+'.log','w') as log: subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
print(json.dumps(manifest['files'][str(binary)]))
