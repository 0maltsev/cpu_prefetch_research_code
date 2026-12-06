import hashlib,json,time
from pathlib import Path
r=Path('/home/omaltsev/research/cpu_prefetch_research_code');out=r/'docs/evidence/stage18/RESTART-LAUNCH-20261205-13';v=json.loads((r/'build/stage18-retention-d531/deployment-inputs.json').read_bytes());installed=json.loads((out/'installation.json').read_bytes())
p=r/'build/stage18-retention-d531/source.tar.gz';assert p.is_file() and p.stat().st_size==v['size_bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==v['archive_sha256']==installed['source_archive_sha256']
assert installed['private_runtime_verified'] and installed['status']=='INSTALLED_NOT_STARTED';i=hashlib.sha256((out/'installation.json').read_bytes()).hexdigest()
row=dict(failed_evidence_deleted=False,path=str(p),removed=True,removed_realtime_ns=time.time_ns(),scientific_raw_deleted=False,sha256=v['archive_sha256'],size_bytes=p.stat().st_size,verified_installation_sha256=i)
assert not (out/'pc-cleanup.json').exists();p.unlink();(out/'pc-cleanup.json').write_text(json.dumps(row,indent=2,sort_keys=True)+'\n');print(json.dumps(row))
