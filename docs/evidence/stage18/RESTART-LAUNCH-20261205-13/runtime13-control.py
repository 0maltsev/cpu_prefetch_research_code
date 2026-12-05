import subprocess,pathlib,json,hashlib,shlex,sys,re
ROOT=pathlib.Path('/home/omaltsev/research/cpu_prefetch_research_code')
V=json.loads((ROOT/'build/stage18-retention-d531/deployment-inputs.json').read_text())
OUT=ROOT/'docs/evidence/stage18/RESTART-LAUNCH-20261205-13';OUT.mkdir(exist_ok=True)
STAGE='/home/omaltsev/stage18-software-preparation/operator-d531-20261205-13'
OPTS=['-F','/dev/null','-o','ProxyCommand=none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=12']
HOST='root@94.126.205.83'
def remote(args):
 result=subprocess.run(['ssh',*OPTS,HOST,shlex.join([str(x) for x in args])],capture_output=True)
 if result.returncode:
  print(result.stdout.decode(),file=sys.stderr);print(result.stderr.decode(),file=sys.stderr);result.check_returncode()
 return result.stdout
def get(name):
 raw=remote(['cat',STAGE+'/'+name]);(OUT/name).write_bytes(raw);return json.loads(raw)
def sha(name):return hashlib.sha256((OUT/name).read_bytes()).hexdigest()
def script(name,extra):
 raw=remote(['/usr/bin/python3.14','-S','-B',STAGE+'/'+name+'_d531.py',*extra]);(OUT/(name+'-driver.log')).write_bytes(raw);print(raw.decode()[-1500:])
def common():
 i=get('installation.json')
 return ['--stage',STAGE,'--operator-revision',V['operator_revision'],'--clock-revision',V['clock_revision'],'--worker-revision',V['worker_revision'],'--runner-revision',V['runner_revision'],'--installation-sha256',sha('installation.json')],i
act=sys.argv[1]
if act=='status':
 q=get('results-qualified.json');r=q['records'];assert all(x['returncode']==0 for x in r)
 print(json.dumps({'passed':len(r),'latest':r[-1]['label'],'elapsed_s':round(sum(x['elapsed_ns'] for x in r)/1e9,1)}))
elif act=='install':
 q=get('results-qualified.json');assert len(q['records'])==43 and all(x['returncode']==0 for x in q['records'])
 script('install_stage18_operator',['--operator-revision',V['operator_revision'],'--clock-revision',V['clock_revision'],'--worker-revision',V['worker_revision'],'--runner-revision',V['runner_revision'],'--stage',STAGE,'--archive-sha256',V['archive_sha256'],'--clock-image',STAGE+'/cpu_prefetch_q15_clock_qualification_tool','--qualification-sha256',sha('results-qualified.json')])
 i=get('installation.json');print(json.dumps({'profile':i['profile_sha256'],'installation':sha('installation.json'),'epochs':i['predecessor_readonly']['bindings']}))
 for name in ['private-runtime-loader.json','retained-predecessor-readonly.json']:get(name)
elif act=='check':
 args,i=common();script('check_stage18_service',args+['--profile-sha256',i['profile_sha256']]);get('check-start-attempt.json');get('check-started.json')
elif act=='check-status':
 print(remote(['systemctl','show','cpu-prefetch-stage18-demo-operator-13.service','-p','ActiveState','-p','SubState','-p','MainPID','-p','InvocationID','-p','ExecMainStatus']).decode())
 started=get('check-started.json');print(remote(['journalctl','_SYSTEMD_INVOCATION_ID='+started['unit']['InvocationID'],'-n','6','--no-pager','-o','cat']).decode())
elif act=='arm':
 args,i=common();started=get('check-started.json');script('arm_stage18_restart',args+['--check-invocation',started['unit']['InvocationID']]);get('successful-check.json');get('run-unit.json')
elif act=='run':
 args,i=common();assert (OUT/'prelaunch-estimate.json').is_file();script('start_stage18_service',args+['--action','run','--profile-sha256',i['profile_sha256']]);get('run-start-attempt.json');get('run-started.json')
elif act=='capture':
 s=get('run-started.json');script('capture_stage18_restart',[STAGE,s['unit']['InvocationID'],'--worker-revision',V['worker_revision'],'--runner-revision',V['runner_revision']]);get('launch-observation-v2.json')
else:raise RuntimeError(act)
