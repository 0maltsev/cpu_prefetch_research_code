from pathlib import Path
import subprocess,hashlib,json,os,sys,datetime
transport=Path('/tmp/cpu-prefetch-d384-source.pack');assert transport.stat().st_size==51164235 and hashlib.sha256(transport.read_bytes()).hexdigest()=='b7e9323c84e2ac195d6d1e321d617869e8fe1f1aed23c86f3b30299cf1bb2f60'
root=Path('/tmp/cpu-prefetch-d384-software-1');assert not root.exists();root.mkdir(mode=0o700)
revision='f418e006f36580fc5d7c6650bed94ba8a8fb2298'
def git(*args,**kwargs):return subprocess.run(['git','-C',str(root),*args],capture_output=True,check=True,timeout=180,**kwargs)
git('init','-q')
with transport.open('rb') as stream:
 subprocess.run(['git','-C',str(root),'index-pack','--stdin'],stdin=stream,capture_output=True,check=True,timeout=180)
(root/'.git/shallow').write_text(revision+'\n');git('update-ref','refs/heads/d384-build',revision);git('symbolic-ref','HEAD','refs/heads/d384-build');git('reset','--hard','HEAD')
assert not git('status','--porcelain').stdout
sys.path.insert(0,str(root/'tools'))
import stage17_s180_archive_bundle_profile_v2 as package
images=root/'docs/evidence/stage17/PILOT-D384-NATIVE-IMAGES-20261126-01'
destination=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-d384-native-1')
manifest=package.create_package(repository_root=root,baseline_root=Path('/home/omaltsev/stage17-owner-evidence/s180-archive-component-877271c-stand-1'),bundle_root=destination,runtime_root=Path('/'),image_sources={n:images/(n+'.py') for n in package.IMAGES})
for p in sorted(destination.rglob('*'),key=lambda p:len(p.parts),reverse=True):
 p.chmod(0o555 if p.is_dir() else 0o444)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
destination.chmod(0o555)
binding=package.base.binding(destination,package.MANIFEST_PATH);package.verify_package(bundle_root=destination,runtime_root=Path('/'),expected_manifest=binding)
assert not git('status','--porcelain').stdout
transport.unlink()
print(json.dumps(dict(status='D384_CLEAN_ACCELERATED_ARCHIVE_COMPONENT_VERIFIED',observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_revision=revision,source_clean_verified=True,source_checkout=str(root),component_root=str(destination),manifest_binding=binding,profile_binding=manifest['archive_profile'],files=len(manifest['files']),native_images=manifest['native_images'],tmp_free_bytes=os.statvfs('/tmp').f_bavail*os.statvfs('/tmp').f_frsize,measurements=0,execution_authority=False,operational_window_started=False),indent=2))
