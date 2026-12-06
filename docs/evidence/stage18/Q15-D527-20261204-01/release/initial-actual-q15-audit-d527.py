import pathlib,subprocess,hashlib,time,json
root=pathlib.Path('/home/omaltsev/research/cpu_prefetch_research_code');source=root/'build/stage18-native-release-d527';build=root/'build/stage18-native-release-build-d527';out=root/'build/stage18-q15-d527/release'
args=['/usr/bin/python3.14','-B',str(source/'tools/check_q15_runtime_codegen.py'),'--binary',str(build/'cpu_prefetch_runner'),'--mutant',str(build/'cpu_prefetch_q15_runtime_codegen_mutant'),'--output',str(build/'runner_actual_q15_runtime_codegen_report.json'),'--gnu-objdump','/usr/bin/objdump','--llvm-objdump',str(root/'build/ext007-toolchain-20261101/root/usr/bin/llvm-objdump')]
metadata=json.loads((build/'generated/version_metadata.json').read_text());assert metadata['source_revision']=='9fc6e444ac38d9b8c2d7bbf1996956269dd51f84' and metadata['source_dirty'] is False
before=hashlib.sha256((build/'cpu_prefetch_runner').read_bytes()).hexdigest();started=time.time_ns();r=subprocess.run(args,capture_output=True,timeout=120)
(out/'actual-runner-q15-runtime-codegen.log').write_bytes(r.stdout+r.stderr)
(out/'actual-runner-q15-runtime-command.json').write_text(json.dumps({'argv':args,'exit_code':r.returncode,'started_realtime_ns':started,'finished_realtime_ns':time.time_ns(),'binary_sha256_before':before,'binary_sha256_after':hashlib.sha256((build/'cpu_prefetch_runner').read_bytes()).hexdigest(),'source_metadata':metadata},sort_keys=True,indent=2)+'\n')
r.check_returncode();assert before==hashlib.sha256((build/'cpu_prefetch_runner').read_bytes()).hexdigest();print(r.stdout.decode())
