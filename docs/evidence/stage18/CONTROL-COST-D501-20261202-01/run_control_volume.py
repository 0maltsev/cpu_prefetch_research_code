"""One fixed software-only control-volume cost probe on the authorized stand.

No research source seed, qualification, hardware control or start grant is used.
Timings are processing proxies, never empirical queue-performance observations.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import sys
import time

START=time.monotonic_ns();END=START+1800*10**9
PARENT=Path('/home/omaltsev/stage18-software-preparation')
ROOT=PARENT/'control-volume-aaac33b-20261202-01'
RELEASE=PARENT/'native-aaac33b-20261202-02'
SOURCE=RELEASE/'source';PACKAGE=RELEASE/'package'
sys.path.insert(0,str(SOURCE/'tools'))
import stage18_control_reader_v1 as reader
import stage18_demo_child_supervision_v1 as supervision
from stage17_archive_inverse_native_v1 import NativeInverse
from stage18_archive_predictor_native_v1 import NativePredictor
from stage18_zigzag_byteplanes_v1 import NativeZigzagByteplanes
from stage18_reference_decoder_v1 import ReferenceDecoder
from stage18_join_native_v1 import NativeJoiner
from stage18_reference_join_v1 import ReferenceJoiner
import stage18_cold_archive_v1 as archive
import stage18_cold_archive_v4 as wire


def need(ok,message):
    if not ok:raise ValueError(message)


def before():need(time.monotonic_ns()<END-30*10**9,'original software cost deadline exhausted')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stamp(path):
    s=path.stat(follow_symlinks=False)
    return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]


def save(name,value):
    with (ROOT/name).open('x') as f:
        f.write(json.dumps(value,sort_keys=True,indent=2)+'\n');f.flush();os.fsync(f.fileno())


def child(argv,name):
    before();lifetime=supervision.Lifetime();primary=None
    try:
        lifetime.spawn(argv,pass_fds=(),environment={'PATH':'/usr/bin:/bin','LC_ALL':'C',
            'PYTHONDONTWRITEBYTECODE':'1','LD_LIBRARY_PATH':str(PACKAGE/'runtime')})
        while not lifetime.exited():
            lifetime.drain();before();time.sleep(.01)
    except BaseException as error:primary=error;raise
    finally:
        try:result=lifetime.close(force_stop=primary is not None)
        except BaseException as error:
            if primary is None:raise
            primary.add_note('software child cleanup also failed: '+str(error))
    save(name+'-child.json',result)
    need(result['returncode']==0 and result['supervisor_released'] and result['console_complete'],name+' failed: '+result['stderr'])
    return json.loads(result['stdout'])


need(os.geteuid()==0,'root software test required')
need(not ROOT.exists(),'fresh software prefix required')
ROOT.mkdir(mode=0o700)
need(2 in os.sched_getaffinity(0),'declared controller CPU2 unavailable')
os.sched_setaffinity(0,{2});need(os.sched_getaffinity(0)=={2},'software affinity readback differs')
resource.setrlimit(resource.RLIMIT_AS,(16*1024**3,16*1024**3))
resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
need(os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=18*1024**3,'software workspace/reserve unavailable')
manifest=json.loads((PARENT/'control-volume-inputs.json').read_bytes())
for row in manifest['files']:
    raw=(PARENT/row['file_name']).read_bytes()
    need(len(raw)==row['size_bytes'] and sha(raw)==row['sha256'],'software tool input differs')
scratch=ROOT/'scratch';scratch.mkdir(mode=0o700)
data=ROOT/'synthetic-control.json'
generated=child([sys.executable,'-B',str(PARENT/'generate_control_volume.py'),
    '--software-root',str(SOURCE),
    '--request',str(PARENT/'native-plan-60c7cc1-20261202-01/native-ceiling-request.json'),
    '--layouts',str(PARENT/'source-phase-d425239-20261202-01/development-native-layouts.json'),
    '--output',str(data)],'generation')
need(generated['engineering_only'] and generated['scientific_measurements']==0,'synthetic marker differs')
save('generation.json',generated);epoch=stamp(data)
start=time.monotonic_ns();native=child([str(PARENT/'native-json-volume'),str(data)],'native-json')
native['parent_elapsed_ns']=time.monotonic_ns()-start;save('native-json.json',native)
need(native['canonical_equal_input'] and native['input_bytes']==generated['size_bytes'],'native JSON bytes differ')


def parse_control():
    before();started=time.monotonic_ns();queried=0
    limits=reader.Limits(generated['size_bytes'],128*1024**2,108,4096,END-30*10**9,resident_nodes=32_000_000)
    with data.open('rb') as f,reader.open_control(f,expected_size=generated['size_bytes'],expected_sha256=generated['sha256'],
            limits=limits,scratch_parent=scratch) as parsed:
        need(parsed.document['engineering_only'] is True,'reader software marker differs')
        for sample in parsed.document['common']['residency']:
            for key,expected in (('page_addresses',2**64-1),('page_status',-2147483648)):
                for value in sample[key]:
                    need(value==expected,'synthetic page value differs');queried+=1
        usage=dict(parsed.usage)
    need(not list(scratch.iterdir()),'scratch context did not retire')
    return dict(elapsed_ns=time.monotonic_ns()-started,iterated_synthetic_page_values=queried,
        usage=usage,reader_limits=vars(limits),semantic_hardware_validation_performed=False)


parsed=parse_control();save('python-reader.json',parsed)
images=json.loads((PACKAGE/'manifest/package-images.json').read_bytes());owners=[]


def image(name,kind):
    path=PACKAGE/'bin'/name;raw=path.read_bytes();bound=images[name]
    need(len(raw)==bound['size_bytes'] and sha(raw)==bound['sha256'],'codec image differs')
    value=kind(base64.b85encode(raw),len(raw),sha(raw));owners.append(value);return value


native_codec=NativePredictor(image('libcpu_prefetch_stage18_predictor_native.so',NativeInverse))
zigzag=NativeZigzagByteplanes(image('libcpu_prefetch_stage18_zigzag_native.so',NativeInverse))
reference=image('libcpu_prefetch_stage18_reference_native.so',ReferenceDecoder)
joined=image('libcpu_prefetch_stage18_join_native.so',NativeJoiner)
reference_joined=image('libcpu_prefetch_stage18_reference_join_native.so',ReferenceJoiner)
zraw=Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7').read_bytes()
need(sha(zraw)=='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80','accepted stand Zstd differs')
zstd=archive.PinnedZstd(zraw,sha(zraw))
source_bindings=[]
for path in sorted((SOURCE/'tools').glob('*.py')):
    raw=path.read_bytes();source_bindings.append(dict(path='tools/'+path.name,size_bytes=len(raw),sha256=sha(raw)))
closure=sha(json.dumps(dict(images=images,sources=source_bindings),sort_keys=True,separators=(',',':')).encode())
codec=wire.Codec(native_codec,zstd,closure,zigzag=zigzag,zigzag_implementation_sha256=closure,
    independent=reference,independent_implementation_sha256=closure,joiner=joined,joined_implementation_sha256=closure)
ident=archive.identity(artifact_id='SOFTWARE-CONTROL-VOLUME-ONLY',size_bytes=generated['size_bytes'],
    sha256=generated['sha256'],canonical_format='SOFTWARE-JSON-CONTROL-VOLUME-v1')
archive_path=ROOT/'synthetic-control.archive';bound=codec.maximum_size(ident)
started=time.monotonic_ns()
with data.open('rb') as source,archive_path.open('xb') as target:
    def blocks():
        while block:=source.read(4*1024**2):before();yield block
    physical=codec.write(target,blocks(),ident,max_bytes=bound,deadline=END-30*10**9)
    target.flush();os.fsync(target.fileno())
fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
publication_ns=time.monotonic_ns()-started;reconstructions=[]
for backend in ('native','reference'):
    started=time.monotonic_ns();digest=hashlib.sha256();size=0
    with archive_path.open('rb') as stream:
        for block in codec.read(stream,physical,ident,backend=backend,max_bytes=bound,deadline=END-30*10**9):
            digest.update(block);size+=len(block)
    need(size==generated['size_bytes'] and digest.hexdigest()==generated['sha256'],'full software reconstruction differs')
    reconstructions.append(dict(backend=backend,elapsed_ns=time.monotonic_ns()-started,size_bytes=size,sha256=digest.hexdigest()))
need(stamp(data)==epoch,'synthetic original epoch changed')
result=dict(status='SOFTWARE_CONTROL_VOLUME_COSTS_PASSED_NOT_WHOLE_ETA',generation=generated,native_json=native,
    python_reader=parsed,archive_publication_ns=publication_ns,archive=physical,archive_upper_bytes=bound,
    independent_full_readbacks=reconstructions,codec_profile=codec.profile(),source_bindings=source_bindings,
    total_elapsed_ns=time.monotonic_ns()-START,peak_parent_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    python_version=sys.version,interpreter_path=sys.executable,
    observed_affinity=sorted(os.sched_getaffinity(0)),observed_rlimit_as=list(resource.getrlimit(resource.RLIMIT_AS)),
    control=int(Path('/proc/sys/vm/compact_unevictable_allowed').read_text()),
    lease_bytes=Path('/run/cpu-prefetch-locked-compaction-v1.lease').stat().st_size,
    fresh_campaign_leaf_absent=not Path('/var/lib/cpu-prefetch-stage18/stage18-demo-01').exists(),
    compression_ratio_not_a_budget_guarantee=True,semantic_hardware_validation_performed=False,
    whole_operational_eta_qualified=False,scientific_measurements=0,execution_authority=False)
need(result['control']==1 and result['lease_bytes']==0 and result['fresh_campaign_leaf_absent'],'unexpected actual platform change')
save('completion.json',result)
print(json.dumps({key:result[key] for key in ('status','total_elapsed_ns','peak_parent_rss_kib',
    'control','lease_bytes','fresh_campaign_leaf_absent','whole_operational_eta_qualified',
    'scientific_measurements','execution_authority')},sort_keys=True),flush=True)
