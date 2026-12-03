"""Fixed demo package and prospective admission checks, before any Window.

Only the installed source package is accepted. The externally pinned profile
authenticates bytes; the actual original-seven replay authenticates signing trust.
No saved qualification report can create a live physical qualification owner.
"""
from contextlib import contextmanager
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time

PACKAGE=Path('/opt/cpu-prefetch-stage18-demo-04')
SOURCE=PACKAGE/'source'
NATIVE=PACKAGE/'native'
DATA=Path('/var/lib/cpu-prefetch-stage18')
CAMPAIGN=DATA/'stage18-demo-04'
PREDECESSOR=DATA/'stage18-demo-03'
PRIOR_AUTHOR_SHA='9ff2916f3fc9d5b5489e84c94820de443c579e8af761b81fd3b437642f4b92a4'
PRIOR_SOURCE_ADMISSION_SHA='e78a5592b0beb7ee179274cc44a89b6b67a83657b214f4b61b323624b1bdebe0'
PRIOR_FILES={
    'start.json':'dc1371429b27617f76970fa5a2757a42e7c9358fde852f67aedc95c4f33c8b2c',
    'sources/author-complete.json':PRIOR_AUTHOR_SHA,
    'sources/failure.json':'ed5ec46de4d1065a793b783a92e9aa8974233f66c94ffefcf93c861d4b5c83b8',
    'clock-qualification/failure.json':'b6c0198790b4e0d7bc3a5789a2adff96ccac5d08de0baee6946ecaf68335d717',
    'clock-qualification/near/result.json':'16c39b6ee5cfef4a53126a43346a022736fc6e55152d120a55508f55686888d1',
    'clock-qualification/near/clock-raw.json':'a557b6712bc66ec20780cd532f9f1a7445f937c836e41e68a271ec21944c9492',
    'platform/normal-restoration.json':'0587eefbe8736548adf32c6fbf810595f1244d14280fa891f497a0b6412b17bd',
}
PLAN='config/stage18/candidates/demo360-restart04-20261203/service-plan.json'
DECLARATION='config/stage18/candidates/demo360-20261202-01/declaration.json'
NATIVE_REVISION='aaac33b769c525698e450766a400c70fc6b21815'
CLOCK_REVISION='33912bd856352dab6b0a9588e35cbd48ddeeba12'
CLOCK_IMAGE='cpu_prefetch_q15_clock_qualification_tool'
CLOCK_QUALIFIED='docs/evidence/stage18/CLOCK-D514-20261203-01/clock-image.json'
QUALIFIED='docs/evidence/stage18/NATIVE-SOFTWARE-D500-20261202-01'
PYTHON=Path('/usr/bin/python3.14')
KEY=Path('/home/omaltsev/.ssh/id_ed25519')
SIGNATURE_NAMESPACE='stage17-owner-acceptance'
SIGNATURE_PRINCIPAL='maltsev.oiu@phystech.edu'
PROFILE_SCHEMA='cpu-prefetch-stage18-demo-service-profile/1'
PLAN_SCHEMA='cpu-prefetch-stage18-demo-service-plan/1'
MAX_PROFILE=8*1024**2
MAX_ENTRIES=20000
GIB=1024**3
NS=10**9


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 fixed admission: '+message)


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()


def _pairs(rows):
    out={}
    for key,value in rows:
        need(key not in out,'duplicate JSON key');out[key]=value
    return out


def parse(raw):
    return json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda value:(_ for _ in ()).throw(Error('nonfinite JSON')))


def before(deadline):need(type(deadline) is int and time.monotonic_ns()<deadline,'original preparation deadline expired')
def epoch(info):return (info.st_dev,info.st_ino,info.st_mode,info.st_uid,info.st_gid,info.st_nlink,info.st_size,info.st_mtime_ns,info.st_ctime_ns)


def protected(path,*,directory=False):
    need(path.is_absolute() and path.resolve(strict=True)==path,'canonical protected path required')
    for parent in path.parents:
        info=parent.stat(follow_symlinks=False)
        need(stat.S_ISDIR(info.st_mode) and info.st_uid==0 and not info.st_mode&0o022,'unprotected software ancestor')
    info=path.stat(follow_symlinks=False)
    need(info.st_uid==0 and not info.st_mode&0o022,'unprotected file owner/mode')
    need(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink==1,
         'protected directory or singly-linked regular file required')
    return info


def read(path,maximum,deadline):
    before(deadline);info=protected(path);need(0<info.st_size<=maximum,'bounded software input required')
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        need(epoch(os.fstat(fd))==epoch(info),'software open epoch differs')
        with os.fdopen(os.dup(fd),'rb') as stream:raw=stream.read(info.st_size+1)
        need(len(raw)==info.st_size and epoch(os.fstat(fd))==epoch(info)==epoch(path.stat(follow_symlinks=False)),
             'software changed during read')
    finally:os.close(fd)
    before(deadline);return raw


def _hash_file(path,maximum,deadline):
    before(deadline);info=protected(path);need(0<=info.st_size<=maximum,'bounded package member required')
    total=0;digest=hashlib.sha256()
    with path.open('rb') as stream:
        need(epoch(os.fstat(stream.fileno()))==epoch(info),'package member changed before read')
        while block:=stream.read(1024**2):
            before(deadline);total+=len(block);need(total<=info.st_size,'package member grew');digest.update(block)
        need(total==info.st_size and epoch(os.fstat(stream.fileno()))==epoch(info)==epoch(path.stat(follow_symlinks=False)),
             'package member changed during hash')
    return dict(size_bytes=total,sha256=digest.hexdigest())


def _leaf(name):
    entry_path=Path(name)
    need(type(name) is str and entry_path.as_posix()==name and not entry_path.is_absolute() and entry_path.parts
         and all(part not in ('.','..','') for part in entry_path.parts),'safe package-relative member required')
    return entry_path


def authenticate(expected,action):
    """Authenticate the entire fixed package before importing research controllers."""
    need(action in ('check','run','exit'),'fixed service action required')
    need(os.getresuid()==(0,0,0),'actual full root service required')
    need(type(expected) is str and re.fullmatch('[0-9a-f]{64}',expected),'externally pinned profile SHA256 required')
    need(Path(__file__).resolve(strict=True)==SOURCE/'tools/stage18_demo_service_admission_v1.py',
         'fixed installed admission source required')
    deadline=time.monotonic_ns()+600*NS
    raw=read(PACKAGE/'profile.json',MAX_PROFILE,deadline);need(sha(raw)==expected,'external profile binding differs')
    profile=parse(raw)
    need(type(profile) is dict and set(profile)=={'schema_version','operator_revision','native_revision','files','interpreter','plan_sha256'},
         'exact installed profile fields required')
    need(profile['schema_version']==PROFILE_SCHEMA and profile['native_revision']==NATIVE_REVISION
         and re.fullmatch('[0-9a-f]{40}',profile['operator_revision']),'clean operator/native component identities required')
    need(type(profile['files']) is list and 0<len(profile['files'])<=MAX_ENTRIES,'bounded complete package manifest required')
    seen=set()
    for row in profile['files']:
        need(type(row) is dict and set(row)=={'path','size_bytes','sha256'},'exact package binding required')
        relative=_leaf(row['path']);need(row['path'] not in seen and row['path']!='profile.json','duplicate/self package binding')
        seen.add(row['path']);need(_hash_file(PACKAGE/relative,512*1024**2,deadline)=={key:row[key] for key in ('size_bytes','sha256')},
                                  'package bytes differ: '+row['path'])
    actual=set();count=0
    for current,dirs,names in os.walk(PACKAGE,followlinks=False):
        for name in (*dirs,*names):
            before(deadline);entry_path=Path(current)/name;count+=1;need(count<=MAX_ENTRIES,'package inventory bound exceeded')
            info=entry_path.stat(follow_symlinks=False);need(info.st_uid==0 and not info.st_mode&0o022,'unprotected package entry')
            need(stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode) and info.st_nlink==1,'unsupported package entry')
            if stat.S_ISREG(info.st_mode):actual.add(str(entry_path.relative_to(PACKAGE)))
    need(actual==seen|{'profile.json'},'complete installed package inventory differs')
    need('stage18_demo_service_v1.py' in seen and 'source/tools/stage18_demo_service_v1.py' in seen,
         'fixed entry source missing')
    need(read(PACKAGE/'stage18_demo_service_v1.py',1024**2,deadline)==read(SOURCE/'tools/stage18_demo_service_v1.py',1024**2,deadline),
         'installed entry differs from qualified source')
    need(type(profile['interpreter']) is dict and set(profile['interpreter'])=={'size_bytes','sha256'},'actual interpreter binding required')
    need(_hash_file(PYTHON,32*1024**2,deadline)==profile['interpreter'],'actual interpreter differs')
    need(Path(sys.executable).resolve(strict=True)==PYTHON,'fixed interpreter required')
    plan_raw=read(SOURCE/PLAN,MAX_PROFILE,deadline);need(sha(plan_raw)==profile['plan_sha256'],'prospective plan binding differs')
    profile['_plan']=parse(plan_raw);profile['_profile_sha256']=expected;profile['_profile_epoch']=list(epoch((PACKAGE/'profile.json').stat()))
    profile['_action']=action
    return profile


@contextmanager
def _hard_preflight_deadline(deadline):
    """Before any Window/hardware change, a stuck legacy reader must stop service.

    The historical reader owns descendants using its unchanged validator. Its
    fail-stop cleanup can outlive its deadline. This outer hard stop exits the
    still-unqualified controller; parent-death and systemd control-group cleanup
    then apply. It cannot publish a successful replay or proceed to a Window.
    """
    need(threading.current_thread() is threading.main_thread() and threading.active_count()==1,
         'single-threaded preflight required')
    need(signal.getsignal(signal.SIGALRM)==signal.SIG_DFL and signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0),
         'unowned alarm state required')
    before(deadline)
    def expired(number,frame):
        os.write(2,b'Stage18 preflight deadline expired; no Window/source/qualification admitted\n')
        os._exit(124)
    old=signal.signal(signal.SIGALRM,expired)
    signal.setitimer(signal.ITIMER_REAL,max(.001,(deadline-time.monotonic_ns())/NS))
    try:yield
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)


def _save(path,value):
    raw=canonical(value);need(0<len(raw)<=MAX_PROFILE,'bounded admission record required')
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC|os.O_NOFOLLOW,0o400)
    try:
        view=memoryview(raw)
        while view:
            written=os.write(fd,view);need(written>0,'short admission record');view=view[written:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(fd)
    finally:os.close(fd)
    return sha(raw)


def _signed(path,trust,deadline):
    before(deadline)
    measurements=trust.get('measurements',{})
    need(measurements.get('principal')==SIGNATURE_PRINCIPAL
         and measurements.get('sshsig_namespace')==SIGNATURE_NAMESPACE,
         'original admitted signer principal/namespace differs')
    signature=Path(str(path)+'.sig')
    need(not os.path.lexists(signature),'existing signature cannot be adopted or overwritten')
    result=subprocess.run(['/usr/bin/ssh-keygen','-Y','sign','-f',str(KEY),'-n',SIGNATURE_NAMESPACE,str(path)],
        stdin=subprocess.DEVNULL,capture_output=True,timeout=max(.001,min(30,(deadline-time.monotonic_ns())/NS)),
        env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
    need(result.returncode==0 and len(result.stdout)<=16384 and len(result.stderr)<=16384,'fixed offline signer failed')
    signature.chmod(0o400)
    read(signature,16384,deadline)
    import stage17_s180_q15_authority_v1 as authority
    authority.pilot.signatures._verify_signature(read(path,MAX_PROFILE,deadline),signature,trust)
    descriptor=os.open(signature,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
    descriptor=os.open(signature.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
    before(deadline)
    return signature


class Prepared:
    """Actual preflight owner, retaining its exclusive namespace lease."""
    def _state(self):
        return canonical(dict(plan=self.plan,trust=self.trust,profile=self.profile,predecessor=self.prior_epochs,
            retained_owner=id(self.retained_bank)))

    def _guard(self):
        need(self.pid==os.getpid() and self.thread==threading.get_ident() and not self.closed,'same live admission owner required')
        need(self._state()==self._state_raw,'original plan/trust/profile binding changed')
        need(epoch(os.fstat(self.lock))==self.lock_epoch==epoch((DATA/'admission.lock').stat(follow_symlinks=False)),
             'original namespace lease changed')
        need(list(epoch((PACKAGE/'profile.json').stat(follow_symlinks=False)))==self.profile['_profile_epoch'],
             'original installed profile changed')
        if self.permit_epoch is not None:
            need(epoch((DATA/'source-admission-04.json').stat(follow_symlinks=False))==self.permit_epoch,
                 'original prospective source permission changed')
        self.base.view()
        if self.retained_bank is not None:
            self.retained_bank.check(time.monotonic_ns()+30*NS)
            for name,binding in self.prior_epochs.items():
                path=DATA/'source-admission-03.json' if name=='original-source-admission' else PREDECESSOR/name
                need(list(epoch(protected(path)))==binding,'preserved predecessor metadata changed')

    def sign(self,path):
        self._guard();need(path.parent==CAMPAIGN/'q15-qualification' and path.name in
            ('q15-r-authorization.json','q15-w-authorization.json'),'fixed demo Q15 signing path required')
        return _signed(path,self.trust,self.q15_deadline_ns)

    def admit_execution(self,preparation,store,q15):
        self._guard();need(not self.execution_used,'execution admission consumed; no retry');self.execution_used=True
        import stage18_demo_native_process_v1 as native
        import stage18_demo_store_v1 as custody
        import stage18_demo_q15_session_v1 as physical
        need(type(preparation) is native.Preparation and type(store) is custody.Store and type(q15) is physical.CompletedQ15,
             'actual native, Store and successful physical owners required')
        need(store.scope['binding_scope']==preparation.scope==q15.prepared.owner.owner['binding_scope'],
             'same exact qualified program scope required')
        proof=q15.proof();need(proof['q15_verified'] is True,'successful actual Q15 required')
        path=CAMPAIGN/'execution-admission.json'
        digest=_save(path,dict(schema_version='cpu-prefetch-stage18-demo-exact-execution-admission/1',
            operator_profile_sha256=self.profile_sha256,native_revision=self.native_revision,
            namespace_admission_sha256=self.namespace_admission_sha256,program_scope=preparation._program,
            binding_scope=preparation.scope,store_scope_sha256=store.scope_sha256,q15=proof,
            automatic_retry_allowed=False,formal_d402_credit=False))
        _signed(path,self.trust,min(preparation._until,preparation.scope['window_end_monotonic_ns']))
        return digest

    def close(self):
        if self.closed:return
        need(self.pid==os.getpid(),'original admission owner required');self.closed=True
        if self.lock is not None:
            fd=self.lock;self.lock=None
            try:fcntl.flock(fd,fcntl.LOCK_UN)
            finally:os.close(fd)


def preflight(profile,deadline_ns):
    """Qualified outer preflight; never called by the separate exit observer."""
    before(deadline_ns)
    need(os.getresuid()==(0,0,0) and deadline_ns<=time.monotonic_ns()+600*NS,'bounded root preflight required')
    result=Prepared();result.pid=os.getpid();result.thread=threading.get_ident();result.closed=False
    result.lock=None;result.execution_used=False;result.permit_epoch=None
    result.retained_bank=None;result.prior_epochs={}
    result.profile=profile;result.profile_sha256=profile['_profile_sha256'];result.plan=profile['_plan']
    result.operator_revision=profile['operator_revision'];result.native_revision=NATIVE_REVISION
    try:
        with _hard_preflight_deadline(deadline_ns):
            _preflight(result,deadline_ns)
        return result
    except BaseException:
        result.close();raise


def _preflight(result,deadline):
    result.python_dependencies=_python_dependencies()
    import stage18_demo_service_plan_v1 as plans
    import stage18_demo_campaign_budget_v1 as campaign
    import stage18_demo_input_v1 as inputs
    import stage17_s180_owner_replay_v1 as original
    import stage18_pilot_layout_v1 as layouts
    plan=plans.validate(result.plan)
    result.measured_budget=plans.verify_evidence(plan,SOURCE,deadline)
    raw=read(SOURCE/DECLARATION,2*1024**2,deadline)
    need(len(raw)==905880 and sha(raw)=='60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97','frozen declaration differs')
    result.declaration=inputs.verify(parse(raw),deadline_ns=deadline)
    data_info=protected(DATA,directory=True);need(stat.S_IMODE(data_info.st_mode)==0o700,'private data parent required')
    need(not os.path.lexists(CAMPAIGN),'campaign already attempted; no adoption or reset')
    result.lock=os.open(DATA/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
    info=os.fstat(result.lock);need(stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o600,
                               'protected namespace lease required')
    fcntl.flock(result.lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result.lock_epoch=epoch(info)
    need(set(os.listdir(DATA))=={'admission.lock','source-admission-01.json','source-admission-01.json.sig','stage18-demo-01',
         'source-admission-02.json','source-admission-02.json.sig','stage18-demo-02',
         'source-admission-03.json','source-admission-03.json.sig','stage18-demo-03','diagnostics-d513'},
         'only the exact preserved predecessor and fresh replacement namespace are admissible')
    diagnostics=DATA/'diagnostics-d513'
    need(stat.S_IMODE(protected(diagnostics,directory=True).st_mode)==0o700 and
         not Path('/sys/fs/cgroup/cpu-prefetch-recovery-stage18-clock-diag-d513.service').exists(),
         'retained private diagnostics and completed diagnostic restoration required')
    _retained_predecessor(result,deadline)
    import stage18_demo_platform_v1 as platform
    script=platform.stop_post_script()
    result.preflight_supervision=platform.verify_supervision(recovery_script=layouts.runtime.ImageBinding(
        platform.RECOVERY_SCRIPT,len(script),sha(script)),deadline_ns=deadline)
    evidence_root=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32')
    name='cpu-prefetch-pilot-candidate-2.0.0-7b7c263-clean-5e100e05e49b.tar.gz'
    result.base=original.verify_original(base_replay_arguments=dict(repository_root=evidence_root/'admission-root',evidence_root=evidence_root,
        latest_journal=evidence_root/'journal/stage17-state-journal-000010.json',journal_directory=evidence_root/'journal',
        pilot_archive=evidence_root.parent/name,pilot_sidecar=evidence_root.parent/(name+'.sha256')),deadline_ns=deadline)
    result.trust=result.base.view().resolutions['S17-EXT-003'].semantic_context['trust']
    with tempfile.TemporaryDirectory(prefix='stage18-signer-readiness-',dir='/run') as temporary:
        challenge=Path(temporary)/'challenge';challenge.write_bytes(b'SOFTWARE SIGNER READINESS; NO EXECUTION AUTHORITY\n'+os.urandom(32));challenge.chmod(0o600)
        _signed(challenge,result.trust,deadline)
    result.original_seven_sha256=sha(canonical(result.base.proof()))
    result.source_revision_sha256=sha(canonical(dict(operator=result.operator_revision,native=result.native_revision,
        clock=CLOCK_REVISION)))
    resources=plans.observe_resources(plan)
    resources['python_dependencies']=result.python_dependencies
    result.observed_resources=resources
    qualified=_qualified_images(deadline)
    actual=parse(read(NATIVE/'manifest/package-images.json',MAX_PROFILE,deadline))
    need(set(actual)==set(qualified),'complete qualified image family required')
    result.images={}
    for name,row in qualified.items():
        need(actual[name]['sha256']==row['sha256'] and actual[name]['size_bytes']==row['size_bytes'],'qualified native image differs')
        bound=_hash_file(NATIVE/'bin'/name,256*1024**2,deadline)
        need(bound=={key:row[key] for key in bound},'native executable differs')
        result.images[name]=layouts.runtime.ImageBinding(NATIVE/'bin'/name,row['size_bytes'],row['sha256'])
    _codecs(result,deadline)
    bindings=dict(profile_sha256=result.profile_sha256,declaration_sha256=sha(raw),
        source_revision_sha256=result.source_revision_sha256,original_seven_sha256=result.original_seven_sha256,
        measured_budget_sha256=plan['measured_budget_sha256'])
    result.budget=campaign.prepare(bindings=bindings,allowances_ns=plan['allowances_ns'])
    need(time.time_ns()+result.budget.total_ns<campaign.TARGET_REALTIME_NS,'complete admitted runtime misses named article target')
    result.preflight_supervision.check()
    _window_coverage(plan,time.time_ns(),600*NS)
    _source_permission(result,data_info,deadline)
    result._state_raw=result._state()
    result.q15_deadline_ns=None
    before(deadline)


def _qualified_images(deadline):
    qualified=parse(read(SOURCE/QUALIFIED/'package-images.json',MAX_PROFILE,deadline))
    supplement=parse(read(SOURCE/'docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/reconciler-image.json',MAX_PROFILE,deadline))
    need(set(supplement)=={'libcpu_prefetch_stage18_reconcile_native.so'} and not set(qualified).intersection(supplement),
         'separate qualified cold reconciler component required')
    qualified.update(supplement)
    corrected=parse(read(SOURCE/CLOCK_QUALIFIED,MAX_PROFILE,deadline))
    need(set(corrected)=={CLOCK_IMAGE} and CLOCK_IMAGE in qualified,'only the corrected clock component may replace its legacy image')
    qualified[CLOCK_IMAGE]=corrected[CLOCK_IMAGE]
    for name,row in qualified.items():
        revision=CLOCK_REVISION if name==CLOCK_IMAGE else NATIVE_REVISION
        need(row['qualification_source_revision']==revision and row['source_clean'] is True,
             'actual clean qualified native component required')
        need(type(row['size_bytes']) is int and row['size_bytes']>0 and
             type(row['sha256']) is str and re.fullmatch('[0-9a-f]{64}',row['sha256']),
             'exact qualified native image bytes required')
    return qualified


def _window_coverage(plan,now_ns,start_delay_ns):
    interval=plan['authorization']
    need(interval['issued_at_epoch_seconds']*NS<=now_ns
         and now_ns+start_delay_ns+345600*NS+2*NS<interval['expires_at_epoch_seconds']*NS,
         'authorization cannot cover the original four-day window and bounded remaining preflight')


def _retained_predecessor(result,deadline):
    import stage18_demo_platform_v1 as platform
    from stage18_demo_retained_sources_v1 import RetainedBank
    acceptance=read(SOURCE/'docs/evidence/stage18/RESTART-D516-REQUESTED-20261203-04/owner-instruction.json',65536,deadline)
    need(sha(acceptance)=='b60d64dbe35f42c15b5ba5ef6d8425407203f1bfa4704948ed65f1c14a504791',
         'exact D516 newly requested finite recovery policy required')
    prior={}
    for name,digest in PRIOR_FILES.items():
        raw=read(PREDECESSOR/name,2*1024**2,deadline)
        need(sha(raw)==digest,'preserved predecessor bytes differ: '+name)
        prior[name]=parse(raw)
        result.prior_epochs[name]=list(epoch(protected(PREDECESSOR/name)))
    admission=read(DATA/'source-admission-03.json',2*1024**2,deadline)
    need(sha(admission)==PRIOR_SOURCE_ADMISSION_SHA,
         'original source reservation differs')
    original=parse(admission)
    result.prior_epochs['original-source-admission']=list(epoch(protected(DATA/'source-admission-03.json')))
    need(original['declaration_sha256']==sha(canonical(result.declaration)), 'retained declaration differs')
    need(not os.path.lexists(PREDECESSOR/'execution-admission.json'), 'predecessor already admitted execution')
    native=PREDECESSOR/'native'
    need(native.is_dir() and not any(native.iterdir()), 'predecessor native namespace is not empty')
    near=prior['clock-qualification/near/result.json']
    need(near['pair']=='near' and near['status']=='STOPPED' and near['cleanup']['returncode']==1
         and near['cleanup']['leader_reaped'] and near['cleanup']['process_group_gone']
         and not near['cleanup']['cleanup_deadline_overrun'], 'exact stopped near-clock predecessor required')
    need(not os.path.lexists(PREDECESSOR/'q15-qualification')
         and not os.path.lexists(PREDECESSOR/'clock-qualification/far'), 'unexpected predecessor continuation')
    restored=prior['platform/normal-restoration.json']
    need(sha(canonical(restored['isolation']))=='69879a73872f472d3ae5184f23c48dbdf758d86d47249f553e7ab867e83a85e0',
         'exact root-published isolation restoration proof required')
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and all(row['verified'] and row['observed_value']==row['expected_value'] for row in restored['hardware'])
         and restored['isolation']['cpu_isolation_restoration_verified'] is True
         and restored['isolation']['native_start_grant_sent'] is False, 'predecessor restoration or no-grant proof differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-03.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    fields=dict(line.split('=',1) for line in raw.splitlines())
    need(fields==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='6ff0c248105e47df8980bdd3b7f10a6f',ExecMainStatus='1'), 'predecessor service is not the stopped original invocation')
    result.retained_bank=RetainedBank(PREDECESSOR/'sources',declaration=result.declaration,
        expected_author_sha256=PRIOR_AUTHOR_SHA,deadline_ns=deadline)


def _source_permission(result,data_info,deadline):
    before(deadline)
    declaration_sha=sha(canonical(result.declaration))
    need(declaration_sha==result.budget.snapshot()['bindings']['declaration_sha256'],
         'source permission must bind the actual approved declaration')
    names=result.declaration['randomization']['namespaces']+[row['namespace_id'] for row in result.declaration['schedules']]+[
        row[key] for row in result.declaration['shared_contexts'] for key in ('arena_namespace','node_order_namespace')]
    need(len(names)==len(set(names))==101,'all prospective source and arena namespaces required')
    permission=dict(schema_version='cpu-prefetch-stage18-demo-prospective-source-admission/4',
        profile_sha256=result.profile_sha256,
        declaration_sha256=declaration_sha,original_seven_sha256=result.original_seven_sha256,
        budget_sha256=result.budget.sha256,data_parent_identity=[data_info.st_dev,data_info.st_ino],
        prospective_namespace_ids=names,
        history_scope='D516_PACING_LOADER_REPAIR_RETAINED_SOURCES_FROM_FAILED_RUNTIME03',source_permission='DEMO360_ONLY_ONCE',
        automatic_retry_allowed=False,observed_resources=result.observed_resources)
    result.namespace_admission_sha256=sha(canonical(permission))
    if result.profile['_action']=='run':
        path=DATA/'source-admission-04.json'
        need(_save(path,permission)==result.namespace_admission_sha256,'prospective admission bytes differ')
        _signed(path,result.trust,deadline)
        result.permit_epoch=epoch(path.stat(follow_symlinks=False))
    else:need(result.profile['_action']=='check','only run or software check may preflight')
    before(deadline)


def _codecs(result,deadline):
    from stage17_archive_inverse_native_v1 import NativeInverse
    from stage18_archive_predictor_native_v1 import NativePredictor
    from stage18_zigzag_byteplanes_v1 import NativeZigzagByteplanes
    from stage18_reference_decoder_v1 import ReferenceDecoder
    from stage18_join_native_v1 import NativeJoiner
    from stage18_reference_join_v1 import ReferenceJoiner
    from stage18_reconcile_native_v1 import NativeReconciler
    import stage18_cold_archive_v1 as archive
    import stage18_cold_archive_v4 as wire
    owners=[]
    def image(name,kind):
        image_binding=result.images[name];raw=read(image_binding.path,1024**2,deadline)
        value=kind(base64.b85encode(raw),image_binding.size_bytes,image_binding.sha256);owners.append(value);return value
    native=NativePredictor(image('libcpu_prefetch_stage18_predictor_native.so',NativeInverse))
    zigzag=NativeZigzagByteplanes(image('libcpu_prefetch_stage18_zigzag_native.so',NativeInverse))
    reference=image('libcpu_prefetch_stage18_reference_native.so',ReferenceDecoder)
    joined=image('libcpu_prefetch_stage18_join_native.so',NativeJoiner)
    result.reference_joiner=image('libcpu_prefetch_stage18_reference_join_native.so',ReferenceJoiner)
    zraw=read(Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'),16*1024**2,deadline)
    need(sha(zraw)=='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80','accepted actual Zstd differs')
    zstd=archive.PinnedZstd(zraw,sha(zraw));closure=result.profile_sha256
    result.codec=wire.Codec(native,zstd,closure,zigzag=zigzag,zigzag_implementation_sha256=closure,
        independent=reference,independent_implementation_sha256=closure,joiner=joined,joined_implementation_sha256=closure)
    name='libcpu_prefetch_stage18_reconcile_native.so';image_binding=result.images[name];raw=read(image_binding.path,1024**2,deadline)
    result.raw_backend=NativeReconciler(base64.b85encode(raw),len(raw),sha(raw),maximum_array_bytes=result.plan['raw_maximum_array_bytes'])
    owners.extend([native,zigzag,zstd,result.raw_backend]);result.codec_owners=tuple(owners)


def _python_dependencies():
    import importlib
    import importlib.metadata
    versions={'jsonschema':'4.26.0','attrs':'26.1.0','rpds-py':'2026.5.1',
              'referencing':'0.37.0','jsonschema-specifications':'2025.9.1'}
    dependencies=PACKAGE/'python';observed={}
    for name,expected in versions.items():
        actual=importlib.metadata.version(name)
        need(actual==expected,'qualified Python dependency version differs: '+name)
        observed[name]=actual
    modules={}
    for name in ('jsonschema','attr','attrs','referencing','rpds','rpds.rpds','jsonschema_specifications'):
        module=importlib.import_module(name);path=Path(module.__file__).resolve(strict=True)
        need(path.is_relative_to(dependencies),'Python module escaped qualified private package: '+name)
        modules[name]=str(path)
    return dict(versions=observed,module_paths=modules,system_packages_modified=False)
