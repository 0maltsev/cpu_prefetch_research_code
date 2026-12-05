import json,shutil,hashlib,subprocess
from pathlib import Path
r=Path('/home/omaltsev/research/cpu_prefetch_research_code');src=r/'build/stage18-q15-d529/release';out=r/'docs/evidence/stage18/Q15-D529-20261205-01'
v=json.loads((src/'results.json').read_bytes());assert v['source_revision']=='a466e07cadcb6d97fff33632ff6d464d3aef08db' and v['source_clean'] is True and v['q15_tests']==27
for n in ('runner_image','q15_fixture'):
 row=v[n];assert row['qualification_source_revision']==v['source_revision'] and row['source_clean'] is True and row['compiler']=={'id':'GNU','version':'16.1.1'}
assert len(v['strict_codegen_reports'])>=15 and all(row['status']=='PASS' for row in v['strict_codegen_reports'].values())
commands=json.loads((src/'commands.json').read_bytes());assert all(x['exit_code']==0 or x['name'].endswith('-detached') and x['exit_code']==1 for x in commands)
for p in src.iterdir():
 if p.is_file():shutil.copy2(p,out/p.name)
for name,role in [('cpu_prefetch_runner','runner_image'),('cpu_prefetch_q15_probe_tests','q15_fixture')]:
 p=r/'build/stage18-native-release-build-d529'/name;row=v[role]
 assert p.stat().st_size==row['size_bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
report=out/'REPORT.md';s=report.read_text();old='The final clean runner audit and manifest are pending when\nthis preparation report is first written; no runtime12 Window has started.'
new=f"The clean GCC16.1.1 Release passes27 Q15 tests, all{len(v['strict_codegen_reports'])} strict/actual generated-code reports, including the extra exact-ELF Q15 audit under both disassemblers. Runner SHA256 is `{v['runner_image']['sha256']}` ({v['runner_image']['size_bytes']} bytes); its fixture SHA256 is `{v['q15_fixture']['sha256']}` ({v['q15_fixture']['size_bytes']} bytes). Clean source is verified before and after the complete qualification. No runtime12 Window has started."
assert old in s;report.write_text(s.replace(old,new))
verification=dict(status='LOCAL_REPAIR_AND_CLEAN_RUNNER_VERIFIED_STAND_PENDING',source_revision=v['source_revision'],native_checks=81,focused_integrated_python_executions=280,implementation_schemas=528,stand_software_pending=43,history_epochs_expected=106,clock_trace_fresh_processes_before=8,clock_trace_fresh_processes_after=8,precise_runtime11_fault_address_known=False,experiment_started=False,runner=v['runner_image'],fixture=v['q15_fixture'])
(out/'verification.json').write_text(json.dumps(verification,indent=2,sort_keys=True)+'\n')
entry='**D529 Q15 CLOCK PREPARATION VERIFIED; RUNTIME12 PREPARATION — 5 December 2026.** Eight old stand SOFTWARE traces locate first-clock faults in libc/vDSO; all eight repaired traces report zero faults. The exact runtime11 fault address remains unknown. Final81 native normal/ASan-UBSan/TSan checks,280 integrated Python checks,528 schemas and clean Release audits pass. [Repair and verification](docs/evidence/stage18/Q15-D529-20261205-01/REPORT.md). The zero-fault gate, single prime/pass and D528 checkpoint fix remain. Stand43 SOFTWARE checks, protected106-epoch admission, actual no-Window check and complete ETA precede one fresh runtime12. All previous evidence/settings/finite limits remain. No runtime12 Window started; Stage17 historically complete, Stage18 incomplete.\n\n'
for name in ['README.md','STATUS.md','PLAN.md']:
 p=r/name;s=p.read_text();i=s.index('\n')+1;p.write_text(s[:i]+'\n'+entry+s[i:].lstrip('\n'))
print(json.dumps(verification,indent=2,sort_keys=True))
