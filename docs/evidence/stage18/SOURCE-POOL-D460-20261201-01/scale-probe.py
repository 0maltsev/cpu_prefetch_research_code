"""Fixed software source-cost probe; never a scientific bank or experiment."""
from dataclasses import asdict
import hashlib,json,os,sys,time
from pathlib import Path
ROOT=Path(sys.argv[1]).resolve(strict=True);sys.path.insert(0,str(ROOT/'source/tools'))
import stage18_source_pool_v1 as pool
physical={}
for cpu in sorted(os.sched_getaffinity(0)):
 p=Path(f'/sys/devices/system/cpu/cpu{cpu}/topology')
 key=((p/'physical_package_id').read_text().strip(),(p/'core_id').read_text().strip())
 physical.setdefault(key,cpu)
cpus=tuple(physical.values());assert 1<=len(cpus)<=16
jobs=[]
for ordinal,cpu in enumerate(cpus):
 spec=pool.stream.generator.ScheduleSpec(f'SOFTWARE-D460-SCALE-{ordinal}','PILOT',f'SOFTWARE-D460-SCALE/S{ordinal:02d}',
  'SOFTWARE-D460-SCALE','SOFTWARE-D460-SEED',f'SOFTWARE-D460-DERIVATION-{ordinal}',bytes(range(32)),0,60000*2000000000000//1670571,1670571,2000000000000,
  f'SOFTWARE-D460-ARTIFACT-{ordinal}',f'source-{ordinal:03d}.u64be')
 data=asdict(spec);data['master_seed_hex']=data.pop('master_seed').hex()
 jobs.append(dict(source_ordinal=ordinal,spec=data,maximum_count=120000))
start=time.monotonic_ns();folder=ROOT/'scale-candidates';folder.mkdir(mode=0o700)
def limits():return pool.Limits(512*1024**2,60,128,512*1024**2,10*10**9,time.monotonic_ns()+130*10**9)
begin=time.monotonic_ns();authored=pool.execute('AUTHOR_SCHEDULES',jobs,cpus=cpus,limits=limits(),directory=folder);author_ns=time.monotonic_ns()-begin
verification=[]
for row,job in zip(authored['results'],jobs,strict=True):
 s=job['spec'];expected={k:s[k] for k in ('schedule_id','schedule_kind','namespace_id','parent_namespace_id','seed_id','origin_ticks','horizon_ticks','master_seed_hex')}
 expected.update(offered_count=row['offered_count'],nominal_offered_rate=dict(numerator_events=s['numerator_events'],denominator_ticks=s['denominator_ticks']),source_artifact={k:row['binary'][k] for k in ('artifact_id','sha256')})
 verification.append(dict(source_ordinal=row['source_ordinal'],expected=expected,record=row))
begin=time.monotonic_ns();checked=pool.execute('VERIFY_SCHEDULES',verification,cpus=cpus,limits=limits());verify_ns=time.monotonic_ns()-begin
assert all(row['report']['accepted_generation_verified'] for row in checked['results'])
report=dict(status='PASSED_SOFTWARE_SOURCE_COST_ONLY',cpus=list(cpus),physical_core_count=len(cpus),actual_generated_events=sum(row['offered_count'] for row in authored['results']),
 source_revision='ae2b171',author_ns=author_ns,verify_ns=verify_ns,elapsed_ns=time.monotonic_ns()-start,author=authored,verification=checked,
 boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),module_sha256=hashlib.sha256((ROOT/'source/tools/stage18_source_pool_v1.py').read_bytes()).hexdigest(),
 scientific_source_artifacts_generated=0,scientific_measurements=0,software_only=True,execution_authority=False,whole_campaign_eta_qualified=False)
(ROOT/'scale-report.json').write_bytes(pool.canonical(report));print(json.dumps({k:v for k,v in report.items() if k not in ('author','verification')}),flush=True)
