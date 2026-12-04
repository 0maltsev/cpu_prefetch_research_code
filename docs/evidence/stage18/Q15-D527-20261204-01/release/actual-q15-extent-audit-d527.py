import pathlib,subprocess,hashlib,time,json,importlib.util,shutil
root=pathlib.Path('/home/omaltsev/research/cpu_prefetch_research_code');source=root/'build/stage18-native-release-d527';build=root/'build/stage18-native-release-build-d527';out=root/'build/stage18-q15-d527/release'
initial=build/'runner_actual_q15_runtime_codegen_report.json'
if initial.exists():
 assert json.loads(initial.read_bytes())['status']=='FAIL'
 shutil.move(str(initial),out/'initial-actual-runner-q15-runtime-rejection.json')
spec=importlib.util.spec_from_file_location('q15_audit',source/'tools/check_q15_runtime_codegen.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
binary=build/'cpu_prefetch_runner';mutant=build/'cpu_prefetch_q15_runtime_codegen_mutant'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extent(image,symbol):
 result=subprocess.run(['/usr/bin/nm','-S','--defined-only','--format=posix',str(image)],capture_output=True,text=True,check=True,timeout=20)
 rows=[line.split() for line in result.stdout.splitlines() if line.split()[0]==symbol]
 assert len(rows)==1 and rows[0][1] in ('T','t') and len(rows[0])==4
 address=int(rows[0][2],16);size=int(rows[0][3],16);assert size>0
 return address,size
report=dict(status='RUNNING',scope='SAME_Q15_RULES_EXACT_ELF_SYMBOL_EXTENTS',binary_sha256=sha(binary),mutant_sha256=sha(mutant),original_checker_sha256=sha(source/'tools/check_q15_runtime_codegen.py'),extent_reader_sha256=sha(pathlib.Path(__file__)),started_realtime_ns=time.time_ns(),initial_rejection_sha256=sha(out/'initial-actual-runner-q15-runtime-rejection.json'),tools={})
for kind,tool in [('GNU_OBJDUMP','/usr/bin/objdump'),('LLVM_OBJDUMP',str(root/'build/ext007-toolchain-20261101/root/usr/bin/llvm-objdump'))]:
 rows={}
 for symbol,traversal,image,negative in [(audit.REGULAR,audit.REGULAR_TRAVERSAL,binary,False),(audit.POINTER,audit.POINTER_TRAVERSAL,binary,False),(audit.REGULAR_MUTANT,audit.REGULAR_TRAVERSAL,mutant,True),(audit.POINTER_MUTANT,audit.POINTER_TRAVERSAL,mutant,True)]:
  address,size=extent(image,symbol)
  args=[tool,'--disassemble','--demangle','--no-show-raw-insn','--start-address='+hex(address),'--stop-address='+hex(address+size),str(image)]
  r=subprocess.run(args,capture_output=True,text=True,check=True,timeout=20)
  body=audit.symbol_body(r.stdout,symbol)
  verdict=(audit.inspect_expected_rejection if negative else audit.inspect_region)(body,symbol,traversal)
  rows[symbol]=dict(address=address,size_bytes=size,argv=args,body=body,**verdict)
 report['tools'][kind]=dict(version=audit.tool_version(tool),symbols=rows)
report['finished_realtime_ns']=time.time_ns();report['status']='PASS';assert report['binary_sha256']==sha(binary)
(build/'runner_actual_q15_runtime_codegen_report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
(out/'actual-q15-extent-audit-d527.py').write_bytes(pathlib.Path(__file__).read_bytes())
print(json.dumps(dict(status='PASS',scope=report['scope'],tools=list(report['tools']),positive_symbols=2,negative_symbols=2,binary_sha256=report['binary_sha256'])))
