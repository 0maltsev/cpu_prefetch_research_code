from pathlib import Path
import hashlib,json,io,tarfile,subprocess
repo=Path.cwd();out=repo/'build/stage17-s180-repair-prep';source=repo/'build/stage17-s180-repair-source-d385';build=repo/'build/stage17-s180-repair-release-d385'
revision=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip();assert not subprocess.check_output(['git','-C',str(source),'status','--porcelain'])
meta=json.loads((build/'generated/version_metadata.json').read_bytes());assert meta['source_revision']==revision and not meta['source_dirty']
def binding(name,raw):return dict(path=name,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contents={};source_rows=[];release_rows=[]
names=subprocess.check_output(['git','-C',str(source),'ls-tree','-r','--name-only','HEAD','include','src','tools'],text=True).splitlines()
for name in names:
 raw=(source/name).read_bytes();contents['source/'+name]=raw;source_rows.append(binding(name,raw))
manifest=dict(schema_version='cpu-prefetch-stage17-frozen-source-manifest/1',source_revision=revision,source_clean_snapshot=True,execution_authority=False,files=source_rows)
raw=json.dumps(manifest,sort_keys=True,separators=(',',':')).encode();contents['source/FROZEN_SOURCE_MANIFEST.json']=raw;source_binding=binding('FROZEN_SOURCE_MANIFEST.json',raw)
release_names=['cpu_prefetch_runner','generated/version_metadata.json']+[p.name for p in build.glob('lib*.a')]+[p.name for p in build.glob('*codegen_report.json')]
for name in sorted(set(release_names)):
 raw=(build/name).read_bytes();contents['release/'+name]=raw;release_rows.append(binding(name,raw))
rm=dict(schema_version='cpu-prefetch-stage17-d385-native-release/1',source_revision=revision,files=release_rows,execution_authority=False)
raw=json.dumps(rm,sort_keys=True,separators=(',',':')).encode();contents['release/D385_NATIVE_RELEASE_MANIFEST.json']=raw
archive=out/'d385-native.tar.gz'
with tarfile.open(archive,'w:gz',compresslevel=3) as tf:
 for name,data in sorted(contents.items()):
  item=tarfile.TarInfo(name);item.size=len(data);item.mode=0o444;tf.addfile(item,io.BytesIO(data))
result=dict(source_revision=revision,source_root='/opt/cpu-prefetch-s180-native-sources-ae22104-1',release_root='/opt/cpu-prefetch-s180-release-ae22104-1',source_manifest=source_binding,source_files=len(source_rows),release_files=len(release_rows),release_manifest=binding('D385_NATIVE_RELEASE_MANIFEST.json',raw),worker=next(r for r in release_rows if r['path']=='cpu_prefetch_runner'),transport=binding(archive.name,archive.read_bytes()),files=len(contents),operational_window_started=False)
(out/'d385-native-package.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(out/'d385-native-source-manifest.json').write_bytes(contents['source/FROZEN_SOURCE_MANIFEST.json'])
print(json.dumps(result,indent=2))
# Exact reviewed software edge: unchanged libraries and source deltas only.
rules=json.loads((repo/'config/stage17/s180-calibration-compatibility-review-v2.json').read_bytes());rules['current_source_revision']=revision
for key,name in [('current_worker','cpu_prefetch_runner'),('current_build_metadata','generated/version_metadata.json'),('current_codegen','s180_codegen_report.json')]:rules[key]=binding(name,(build/name).read_bytes())
for row in rules['libraries']:
 name=row['current']['path'];actual=binding(name,(build/name).read_bytes());assert actual==row['current'],row['library']
for name in ('include/cpu_prefetch/runner/stage17_fixed_action.hpp','src/runner/stage17_fixed_action.cpp'):
 before=subprocess.check_output(['git','show','55f40650521ebe4e11378781437fccfcb3a29251:'+name]);after=(source/name).read_bytes()
 rules['changed_native_sources'].append(dict(path=name,original_sha256=hashlib.sha256(before).hexdigest(),current_sha256=hashlib.sha256(after).hexdigest()))
(repo/'config/stage17/s180-calibration-compatibility-review-v3.json').write_text(json.dumps(rules,sort_keys=True,indent=2)+'\n')
