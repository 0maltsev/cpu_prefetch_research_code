from pathlib import Path
import hashlib,io,json,os,subprocess,sys,tarfile
repo=Path.cwd();out=repo/'build/stage17-s180-repair-prep'
assert not subprocess.check_output(['git','status','--porcelain']), 'clean source commit required'
revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
sys.path.insert(0,str(repo/'tools'))
import stage17_s180_service_v1 as service
import stage17_s180_compaction_v1 as compaction
rows=[];contents={}
for name in sorted(service.MEMBERS):
 if name=='stop_post.py':raw=compaction.stop_post_script()
 elif name=='metadata-timing.json':raw=(repo/'docs/evidence/stage17/PILOT-D364-SERVICE-EXIT-20261124-01/metadata-timing.json').read_bytes()
 elif name.startswith('support/'):raw=(repo/'build/stage17-s180-qualification-evidence-prep'/name).read_bytes()
 else:
  source='tools/stage17_s180_service_v1.py' if name=='stage17_s180_service_v1.py' else name
  raw=subprocess.check_output(['git','show',revision+':'+source])
 contents[name]=raw;rows.append(dict(path=name,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
profile=dict(schema_version=service.PROFILE_SCHEMA,source_revision=revision,files=rows)
raw=json.dumps(profile,sort_keys=True,separators=(',',':')).encode();contents['profile.json']=raw
archive=out/'d374-history-repair.tar'
with tarfile.open(archive,'w') as tf:
 for name,data in sorted(contents.items()):
  item=tarfile.TarInfo(name);item.size=len(data);item.mode=0o444;tf.addfile(item,io.BytesIO(data))
result=dict(source_revision=revision,source_clean_verified=True,profile_sha256=hashlib.sha256(raw).hexdigest(),profile_size_bytes=len(raw),files=len(rows),transport_size_bytes=archive.stat().st_size,transport_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),operational_window_started=False,execution_authority=False)
(out/'d374-history-package.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(out/'d374-history-profile.json').write_bytes(raw)
print(json.dumps(result,sort_keys=True,indent=2))
