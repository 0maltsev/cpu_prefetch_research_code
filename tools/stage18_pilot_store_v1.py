"""D443 append-only pilot byte custody. No release, ACK or execution authority.

CP18AR03 is unchanged. Only a live owner can verify a freshly published batch;
historical receipts establish recorded consistency, never a new live handle.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import os
from pathlib import Path
import secrets
import stat
import threading

import stage18_cold_archive_v1 as archive
import stage18_cold_archive_v4 as wire
import stage18_pilot_input_v1 as inputs
from stage18_checkpoint_channel_v1 import SCOPE_FIELDS

ROOT=Path(__file__).resolve().parents[1]
SCOPE='cpu-prefetch-stage18-pilot-store/1'
MANIFEST='cpu-prefetch-stage18-pilot-store-manifest/1'
VERIFICATION='cpu-prefetch-stage18-pilot-store-verification/1'
INTENT='cpu-prefetch-stage18-pilot-store-intent/1'
DIRECTORIES=('objects','intents','manifests','receipts')
BINDING=(*SCOPE_FIELDS,'execution_ordinal','run_id','warmup_run_id','prospective_capture_sha256','checkpoint_sha256')
FLAGS=dict(execution_authority=False,release_authority=False,measurement_authority=False,
    phase18_authority=False,capture_validity_verified=False,whole_pilot_resources_qualified=False)
POLICY=('config/stage18/approved-pilot-custody-d440-v1.json',
    'a58c6f837dc7a7410e295e12a5e87d86ba1d1f0bec29fec482a49a5254599082')
GOVERNANCE=('config/stage18/approved-method-d402-d433-a-d442-v1.json',
    '3a7fe1193dadd253033fd6f7596878d41e605b358aa62d0fdb21b2d9ba80fa01')
_TOKEN=object()
WORKSPACE_BYTES=512*1024**3


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 pilot store: '+message)


def digest(raw):return hashlib.sha256(raw).hexdigest()
def stamp(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def _fields(value,keys):need(type(value) is dict and set(value)==set(keys),'exact record fields required')


@dataclass(frozen=True)
class Limits:
    quota_bytes: int
    reserve_bytes: int
    max_object_bytes: int
    max_original_bytes: int
    max_files: int
    max_metadata_bytes: int
    max_metadata_nodes: int
    deadline_ns: int

    def check(self):
        for key,value in vars(self).items():archive.uint(value,key)
        need(0<self.quota_bytes<=5_000_000_000_000 and self.max_object_bytes>0
             and self.max_original_bytes>0 and self.max_files>=7 and self.max_metadata_bytes>0
             and self.max_metadata_nodes>0,'finite positive store limits required')
        archive.before(self.deadline_ns)


def _snapshot(value,limits):
    inputs._strict_controls(value,limits.deadline_ns,maximum_nodes=limits.max_metadata_nodes)
    pending=[value];text=0
    while pending:
        v=pending.pop()
        if type(v) is dict:
            text+=sum(len(k) for k in v);pending.extend(v.values())
        elif type(v) is list:pending.extend(v)
        elif type(v) is str:text+=len(v)
        need(text<=limits.max_metadata_bytes,'metadata text bound exceeded')
    raw=archive.canonical(value)
    need(len(raw)<=limits.max_metadata_bytes,'metadata byte bound exceeded')
    return archive.prior.parse_json(raw)


def _profile(codec,reference_joiner):
    from stage18_reference_join_v1 import ReferenceJoiner
    need(type(codec) is wire.Codec and type(reference_joiner) is ReferenceJoiner,
         'actual v4 codec and independent reference joiner required')
    need(reference_joiner.image_sha256!=codec.joiner.image_sha256,
         'independent join image must differ from native join image')
    return dict(codec=codec.profile(),reference_joiner=dict(profile=reference_joiner.PROFILE,
        image_sha256=reference_joiner.image_sha256))


def _approval(ref):
    path,expected=ref
    raw=(ROOT/path).read_bytes()
    need(len(raw)<=65536 and digest(raw)==expected,'exact policy/governance binding differs')
    return dict(path=path,size_bytes=len(raw),sha256=expected)


def _path(path):
    p=Path(path)
    need(p.is_absolute() and p.resolve(strict=True)==p and
         not any(v.is_symlink() for v in (p,*p.parents)),'canonical nonsymlink path required')
    return p


def _regular(s):
    need(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid() and s.st_nlink==1
         and not s.st_mode&0o022,'private singly-linked regular file required')


def _profile_binding_scope(value,limits,cap_ns):
    _fields(value,SCOPE_FIELDS);value=_snapshot(value,limits)
    need(type(value['session_id']) is str and 0<len(value['session_id'])<=256,'bounded session identity required')
    for key in SCOPE_FIELDS:
        if key.endswith('_sha256'):archive.sha(value[key])
    for key in ('window_start_monotonic_ns','window_end_monotonic_ns'):archive.uint(value[key],key)
    need(value['window_end_monotonic_ns']-value['window_start_monotonic_ns']==cap_ns,
         'one original closed-profile scope required')
    return value


def _binding_scope(value,limits):return _profile_binding_scope(value,limits,604800000000000)

class PublishedTransaction:
    def __init__(self,token,store,manifest,reference):
        need(token is _TOKEN,'only a live publication constructs a transaction')
        self._store=store;self._manifest=manifest;self._reference=reference;self._used=False


class VerifiedTransaction:
    def __init__(self,token,store,manifest,reference,receipt):
        need(token is _TOKEN,'only live complete verification constructs a handle')
        self._store=store;self._manifest=manifest;self._reference=reference;self._receipt=receipt

    def snapshot(self):
        s=self._store;s._identity()
        try:
            s._guard()
            manifest=s._record('manifests',self._reference['file_name'],self._reference)
            need(manifest==self._manifest,'owned manifest changed')
            value=s._record('receipts',self._receipt['file_name'],self._receipt)
            need(value['manifest']==self._reference,'verification/manifest lineage differs')
            result=_snapshot(dict(manifest=manifest,manifest_ref=self._reference,
                verification=value,verification_ref=self._receipt,**FLAGS),s.limits)
            s._guard();return result
        except BaseException:s.failed=True;raise


class Store:
    SCOPE=SCOPE
    DIRECTORIES=DIRECTORIES
    POLICY=POLICY
    GOVERNANCE=GOVERNANCE
    OPERATIONAL_CAP_NS=604800000000000
    CAPTURE_COUNT=1440

    @classmethod
    def binding_scope(cls,value,limits):
        return _profile_binding_scope(value,limits,cls.OPERATIONAL_CAP_NS)

    @classmethod
    def initialize(cls,root,*,store_id,binding_scope,codec,reference_joiner,limits):
        need(type(limits) is Limits,'actual limits required');limits.check()
        need(limits.max_files>=len(cls.DIRECTORIES)+3,'initial store entry budget exceeded')
        need(type(store_id) is str and 0<len(store_id)<=256,'bounded store identity required')
        root=Path(root);_path(root.parent)
        need(root.is_absolute() and root.name not in ('.','..'),'absolute fresh root required')
        binding_scope=cls.binding_scope(binding_scope,limits)
        profile=_profile(codec,reference_joiner);policy=_approval(cls.POLICY);governance=_approval(cls.GOVERNANCE)
        root.mkdir(mode=0o700) # Never adopt even an empty pre-existing root.
        fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            for name in cls.DIRECTORIES:os.mkdir(name,0o700,dir_fd=fd)
            s=os.fstat(fd)
            scope=dict(schema_version=cls.SCOPE,store_id=store_id,nonce=secrets.token_hex(16),
                root_identity=[s.st_dev,s.st_ino],binding_scope=binding_scope,policy=policy,governance=governance,
                profile=profile,limits={k:v for k,v in vars(limits).items() if k!='deadline_ns'},**FLAGS)
            raw=archive.canonical(_snapshot(scope,limits))
            fs=os.fstatvfs(fd);unit=max(4096,fs.f_frsize)
            initial=(len(cls.DIRECTORIES)+4)*unit+((len(raw)+unit-1)//unit)*unit
            need(initial<=limits.quota_bytes and fs.f_bavail*fs.f_frsize>=initial+limits.reserve_bytes
                 and fs.f_favail>=2,'initial metadata quota/free space/reserve exceeded')
            cls._create(fd,'scope.json',raw);cls._create(fd,'owner.lock',b'')
            os.fsync(fd)
            parent=os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
            try:os.fsync(parent)
            finally:os.close(parent)
            return digest(raw)
        finally:os.close(fd)

    def __init__(self,root,*,scope_sha256,codec,reference_joiner,limits):
        need(type(limits) is Limits,'actual limits required')
        self.root=Path(root);self.scope_sha256=archive.sha(scope_sha256)
        self.codec=codec;self.reference_joiner=reference_joiner;self.limits=limits
        self._bound_limits=limits
        self.fd=None;self._lock=None;self._fds={};self._deps={};self._dependency_dirs={};self._inventory={}
        self._pid=os.getpid();self._thread=threading.get_ident();self.failed=False
        self._opened=False;self._busy=False;self._pending=None;self._bindings=set()
        self._workspace_originals={};self._workspace_bytes=0

    def _identity(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'store belongs to another PID/thread')

    @staticmethod
    def _create(directory,name,raw):
        fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=directory)
        try:
            view=memoryview(raw)
            while view:
                n=os.write(fd,view);need(n>0,'short record write');view=view[n:]
            os.fchmod(fd,0o400);os.fsync(fd)
        finally:os.close(fd)
        os.fsync(directory)

    def __enter__(self):
        self._identity();need(not self._opened,'store owner is single-open');self._opened=True
        try:
            self.limits.check();_path(self.root)
            self.fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            root=os.fstat(self.fd);need(root.st_uid==os.geteuid() and not root.st_mode&0o077,'private root required')
            self._root_identity=(root.st_dev,root.st_ino)
            self._lock=os.open('owner.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=self.fd)
            _regular(os.fstat(self._lock));fcntl.flock(self._lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self._lock_stamp=stamp(os.fstat(self._lock))
            self._dir_ids={}
            for name in self.DIRECTORIES:
                fd=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=self.fd)
                self._fds[name]=fd;s=os.fstat(fd)
                need(s.st_uid==os.geteuid() and not s.st_mode&0o077 and s.st_dev==root.st_dev,'private same-device directories required')
                self._dir_ids[name]=(s.st_dev,s.st_ino)
            self.scope=self._record(None,'scope.json')
            _fields(self.scope,('schema_version','store_id','nonce','root_identity','binding_scope','policy','governance','profile','limits',*FLAGS))
            self.binding_scope(self.scope['binding_scope'],self.limits)
            self._profile=_profile(self.codec,self.reference_joiner)
            need(self.scope['schema_version']==self.SCOPE and self.scope['root_identity']==list(self._root_identity)
                 and self.scope['policy']==_approval(self.POLICY) and self.scope['governance']==_approval(self.GOVERNANCE)
                 and self.scope['profile']==self._profile
                 and self.scope['limits']=={k:v for k,v in vars(self.limits).items() if k!='deadline_ns'}
                 and all(self.scope[k] is False for k in FLAGS),'production scope/profile/limits differ')
            need(digest(archive.canonical(self.scope))==self.scope_sha256,'scope digest differs')
            self._scope_bytes=archive.canonical(self.scope)
            self._recover_inventory()
            self._guard();return self
        except BaseException:
            self.failed=True;self.close();raise

    def close(self):
        self._identity()
        held=[*self._fds.values(),*(v[0] for v in self._deps.values()),*(v[0] for v in self._dependency_dirs.values())]
        if self._lock is not None:held.append(self._lock)
        if self.fd is not None:held.append(self.fd)
        self._fds={};self._deps={};self._dependency_dirs={};self._lock=None;self.fd=None
        for fd in held:
            try:os.close(fd)
            except OSError:self.failed=True

    def __exit__(self,*unused):self.close()

    def _names(self,fd):
        result=[]
        with os.scandir(fd) as entries:
            for entry in entries:
                self.limits.check();need(len(result)<self.limits.max_files,'directory census bound')
                result.append(entry.name)
        return set(result)

    def _record(self,kind,name,expected=None):
        fd=self.fd if kind is None else self._fds[kind]
        with self._open(fd,name) as stream:
            size=os.fstat(stream.fileno()).st_size
            need(0<size<=self.limits.max_metadata_bytes,'record size bound')
            raw=stream.read(size+1);need(len(raw)==size,'short record')
        if kind is None and name=='scope.json':
            need(digest(raw)==self.scope_sha256,'scope bytes/digest differ')
        value=_snapshot(archive.prior.parse_json(raw),self.limits)
        if expected is not None:need(expected==dict(file_name=name,size_bytes=size,sha256=digest(raw)),'record binding differs')
        return value

    @contextmanager
    def _open(self,directory,name):
        need(type(name) is str and name not in ('.','..') and '/' not in name and '\0' not in name,'safe leaf required')
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=directory)
        try:
            before=os.fstat(fd);_regular(before)
            with os.fdopen(os.dup(fd),'rb') as stream:yield stream
            need(stamp(before)==stamp(os.fstat(fd))==stamp(os.stat(name,dir_fd=directory,follow_symlinks=False)),
                 'file changed during read')
        finally:os.close(fd)

    def _scan(self,*,extra_dependencies=()):
        need(self._names(self.fd)==set(self.DIRECTORIES)|{'scope.json','owner.lock'},'unknown root entry')
        result={};seen=set();directories=[os.fstat(self.fd),*(os.fstat(fd) for fd in self._fds.values())]
        charge=sum(max(s.st_size,s.st_blocks*512) for s in directories);files=len(directories)
        for kind,fd in [(None,self.fd),*self._fds.items()]:
            for name in self._names(fd):
                if kind is None and name in self.DIRECTORIES:continue
                s=os.stat(name,dir_fd=fd,follow_symlinks=False);_regular(s)
                need((s.st_dev,s.st_ino) not in seen,'aliased stored file');seen.add((s.st_dev,s.st_ino))
                result[(kind,name)]=stamp(s);charge+=max(s.st_size,s.st_blocks*512);files+=1
        for s in [*(os.fstat(fd) for fd,_,_ in self._deps.values()),*extra_dependencies]:
            _regular(s);need(s.st_dev==self._root_identity[0],'dependency must share actual store device')
            key=(s.st_dev,s.st_ino)
            if key not in seen:
                seen.add(key);charge+=max(s.st_size,s.st_blocks*512);files+=1
        need(files<=self.limits.max_files and charge<=self.limits.quota_bytes,'store quota/files exceeded')
        return result,charge,files

    def _account_original(self,original,identity):
        # Frozen high-water charges survive missing paths and repeated manifests.
        # Only a future qualified release ledger may grant workspace credits.
        _fields(original,('path','device','inode','size_bytes','allocated_bytes'))
        need(type(original['path']) is str and Path(original['path']).is_absolute(),'absolute original path required')
        for key in ('device','inode','size_bytes','allocated_bytes'):archive.uint(original[key],key)
        need(original['size_bytes']==identity['size_bytes'],'frozen original extent differs')
        key=(original['device'],original['inode']);prior=self._workspace_originals.get(key,0)
        charge=max(prior,original['size_bytes'],original['allocated_bytes'])
        total=self._workspace_bytes+charge-prior
        need(total<=WORKSPACE_BYTES,'unreleased original workspace quota exceeded')
        self._workspace_originals[key]=charge;self._workspace_bytes=total

    def accounting(self):
        self._identity()
        try:
            self._guard();_,charge,files=self._scan()
            result=dict(archive_bytes=charge,archive_files=files,
                unreleased_original_bytes=self._workspace_bytes,unreleased_original_files=len(self._workspace_originals),
                workspace_limit_bytes=WORKSPACE_BYTES,**FLAGS)
            self._guard();return result
        except BaseException:self.failed=True;raise

    def _stream_guard(self):
        self._identity();need(self.limits==self._bound_limits,'frozen limits changed')
        self.limits.check();need(self.fd is not None and not self.failed,'closed/failed store')

    def _guard(self):
        self._stream_guard()
        need(archive.canonical(_snapshot(self.scope,self.limits))==self._scope_bytes
             and digest(self._scope_bytes)==self.scope_sha256,'immutable scope changed')
        need(self._record(None,'scope.json')==self.scope,'persisted scope changed')
        need(self._workspace_bytes<=WORKSPACE_BYTES,'unreleased original workspace quota exceeded')
        root=self.root.stat(follow_symlinks=False)
        need(stat.S_ISDIR(root.st_mode) and root.st_uid==os.geteuid() and not root.st_mode&0o077
             and (root.st_dev,root.st_ino)==self._root_identity,'store root changed')
        need(stamp(os.fstat(self._lock))==self._lock_stamp==stamp(os.stat('owner.lock',dir_fd=self.fd,follow_symlinks=False)),
             'owned lock changed')
        for name,fd in self._fds.items():
            s=os.stat(name,dir_fd=self.fd,follow_symlinks=False)
            need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o077
                 and (s.st_dev,s.st_ino)==self._dir_ids[name]==(os.fstat(fd).st_dev,os.fstat(fd).st_ino),'directory changed')
        need(_profile(self.codec,self.reference_joiner)==self._profile,'codec/join profile changed')
        inventory,_,_=self._scan();need(inventory==self._inventory,'store inventory changed')
        for path,(fd,row,epoch) in self._deps.items():
            need(stamp(os.fstat(fd))==epoch==stamp(Path(path).stat(follow_symlinks=False)),'pinned source dependency changed')
        for path,(fd,identity) in self._dependency_dirs.items():
            a=os.fstat(fd);b=Path(path).stat(follow_symlinks=False)
            need(stat.S_ISDIR(b.st_mode) and b.st_uid==os.geteuid() and not b.st_mode&0o022
                 and (a.st_dev,a.st_ino)==identity==(b.st_dev,b.st_ino),'pinned dependency parent changed')
        self._stream_guard()

    def _reserve(self,amount,files=1):
        self._guard();_,charge,count=self._scan();fs=os.fstatvfs(self.fd)
        unit=max(4096,fs.f_frsize);rounded=(amount+unit-1)//unit*unit
        need(charge+rounded+files*unit<=self.limits.quota_bytes and count+files<=self.limits.max_files,'publication quota exceeded')
        need(fs.f_bavail*fs.f_frsize>=rounded+files*unit+self.limits.reserve_bytes and fs.f_favail>=files,
             'publication free space/inodes/reserve exceeded')

    def _write_record(self,kind,name,value):
        raw=archive.canonical(_snapshot(value,self.limits));self._reserve(len(raw))
        self._create(self._fds[kind],name,raw)
        self._accept_new(kind,name)
        self._guard()
        return dict(file_name=name,size_bytes=len(raw),sha256=digest(raw))

    def _accept_new(self,kind,name):
        current,_,_=self._scan()
        need(all(current.get(k)==v for k,v in self._inventory.items())
             and set(current)==set(self._inventory)|{(kind,name)},'publication changed existing inventory')
        self._inventory=current

    def _transaction_order(self,names):return sorted(names)

    def _after_restore_transaction(self,name,manifest,receipt):pass

    def _recover_inventory(self):
        intents=self._names(self._fds['intents'])
        need(intents==self._names(self._fds['manifests'])==self._names(self._fds['receipts']),
             'incomplete transaction retained; no retry')
        expected=set()
        for name in self._transaction_order(intents):
            intent=self._record('intents',name);manifest=self._record('manifests',name);receipt=self._record('receipts',name)
            _fields(intent,('schema_version','scope_sha256','transaction_id','binding',*FLAGS))
            _fields(manifest,('schema_version','scope_sha256','transaction_id','binding','intent','objects','joined','source_dependencies','verification_state',*FLAGS))
            _fields(receipt,('schema_version','scope_sha256','transaction_id','manifest','status','sweeps','readbacks',*FLAGS))
            need(name==manifest['transaction_id']+'.json' and manifest['schema_version']==MANIFEST
                 and intent['schema_version']==INTENT and receipt['schema_version']==VERIFICATION
                 and manifest['scope_sha256']==intent['scope_sha256']==receipt['scope_sha256']==self.scope_sha256
                 and manifest['transaction_id']==intent['transaction_id']==receipt['transaction_id']
                 and manifest['binding']==intent['binding'] and manifest['verification_state']=='DURABLE_UNVERIFIED'
                 and {k:manifest['binding'][k] for k in SCOPE_FIELDS}==self.scope['binding_scope']
                 and manifest['intent']==dict(file_name=name,size_bytes=len(archive.canonical(intent)),sha256=digest(archive.canonical(intent)))
                 and receipt['manifest']==dict(file_name=name,size_bytes=len(archive.canonical(manifest)),sha256=digest(archive.canonical(manifest)))
                 and receipt['status']=='VERIFIED_BYTES_ONLY' and receipt['sweeps']==['native','reference']
                 and all(v[k] is False for v in (intent,manifest,receipt) for k in FLAGS),
                 'transaction lineage differs')
            ordinal=manifest['binding']['execution_ordinal'];need(ordinal not in self._bindings,'capture already recorded');self._bindings.add(ordinal)
            for row in manifest['objects']:
                need(row['file_name'] not in expected,'stored object reused across transactions')
                expected.add(row['file_name'])
                with self._open(self._fds['objects'],row['file_name']) as stream:
                    need(list(stamp(os.fstat(stream.fileno())))==row['stamp'],'committed encoded object changed')
                self._account_original(row['original'],row['identity'])
            for row in manifest['source_dependencies']:self._pin_dependency(row,stored=True)
            self._after_restore_transaction(name,manifest,receipt)
        need(expected==self._names(self._fds['objects']),'orphan/missing objects')
        self._inventory,_,_=self._scan()

    def _pin_dependency(self,row,*,stored=False):
        extras=('device','inode','parent_device','parent_inode','retention_kind','source_provenance_verified',
                'original_file_fsync_completed','original_parent_fsync_completed') if stored else ()
        _fields(row,('path','artifact_id','canonical_format','size_bytes','sha256',*extras))
        path=_path(row['path']);need(not path.is_relative_to(self.root),'dependency aliases store')
        archive.uint(row['size_bytes'],'dependency size');archive.sha(row['sha256'])
        need(type(row['artifact_id']) is str and 0<len(row['artifact_id'])<=4096
             and row['canonical_format']=='SCHEDULE-ABS-U64BE-v1','original BE dependency identity required')
        if str(path) in self._deps:
            previous=self._deps[str(path)][1]
            need(archive.canonical({k:previous[k] for k in row})==archive.canonical(row),'dependency identity changed')
            return previous
        need(len(self._deps)<self.limits.max_files,'source descriptor budget exceeded')
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
        try:
            s=os.fstat(fd);_regular(s);need(s.st_size==row['size_bytes'],'dependency extent differs')
            need(s.st_dev==self._root_identity[0],'dependency must share actual store device')
            if stored:need((row['device'],row['inode'])==(s.st_dev,s.st_ino),'original dependency identity differs')
            # Include the candidate before hashing/fsyncing or retaining its FD.
            self._scan(extra_dependencies=(s,))
            hashed=hashlib.sha256();offset=0
            while offset<s.st_size:
                self.limits.check();data=os.pread(fd,min(archive.MAX_BLOCK,s.st_size-offset),offset)
                need(data,'short dependency');hashed.update(data);offset+=len(data)
            need(hashed.hexdigest()==row['sha256'] and stamp(s)==stamp(os.fstat(fd))==stamp(path.stat()),'dependency bytes changed')
            parent=str(path.parent)
            if parent not in self._dependency_dirs:
                directory=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
                try:
                    info=os.fstat(directory)
                    need(info.st_uid==os.geteuid() and not info.st_mode&0o022
                         and info.st_dev==s.st_dev,'private same-device source parent required')
                    self._dependency_dirs[parent]=(directory,(info.st_dev,info.st_ino))
                except BaseException:os.close(directory);raise
            directory,identity=self._dependency_dirs[parent]
            os.fsync(fd);os.fsync(directory)
            info=path.parent.stat(follow_symlinks=False)
            need(stamp(s)==stamp(os.fstat(fd))==stamp(path.stat(follow_symlinks=False))
                 and (info.st_dev,info.st_ino)==identity,'dependency changed during durable pin')
            result=dict(row,device=s.st_dev,inode=s.st_ino,parent_device=identity[0],parent_inode=identity[1],
                retention_kind='ORIGINAL_BE_PINNED_NO_RELEASE',source_provenance_verified=False,
                original_file_fsync_completed=True,original_parent_fsync_completed=True)
            if stored:need(archive.canonical(result)==archive.canonical(row),'dependency retention facts differ')
            self._deps[str(path)]=(fd,result,stamp(s));return result
        except BaseException:os.close(fd);raise

    def publish(self,*,binding,originals,joined,source_dependencies=()):
        self._identity()
        try:
            self._guard();need(not self._busy and self._pending is None,'publication busy/unverified')
            self._busy=True
            value=_snapshot(dict(binding=binding,originals=originals,joined=joined,source_dependencies=list(source_dependencies)),self.limits)
            binding=value['binding'];_fields(binding,BINDING)
            need(self.binding_scope({k:binding[k] for k in SCOPE_FIELDS},self.limits)==self.scope['binding_scope'],
                 'foreign pilot binding scope')
            for key in BINDING:
                if key.endswith('_sha256'):archive.sha(binding[key])
            for key in ('execution_ordinal','window_start_monotonic_ns','window_end_monotonic_ns'):archive.uint(binding[key],key)
            need(binding['execution_ordinal']<self.CAPTURE_COUNT and binding['execution_ordinal'] not in self._bindings
                 and binding['window_end_monotonic_ns']-binding['window_start_monotonic_ns']==self.OPERATIONAL_CAP_NS,
                 'pilot ordinal/window differs or repeats')
            for key in ('session_id','run_id','warmup_run_id'):
                need(type(binding[key]) is str and 0<len(binding[key])<=4096,'bounded binding text required')
            need(binding['run_id']!=binding['warmup_run_id'],'distinct phase identities required')
            originals=value['originals'];joins=value['joined']
            need(type(originals) is list and originals and type(joins) is list,'explicit originals/joined lists required')
            total=0;identities={};paths=set();original_stamps={};original_charges={}
            for row in originals:
                _fields(row,('path','identity'));path=_path(row['path']);ident=archive.check_identity(row['identity'])
                need(not path.is_relative_to(self.root) and str(path) not in paths
                     and ident['artifact_id'] not in identities,'original alias/duplicate/store path')
                total+=ident['size_bytes'];need(total<=self.limits.max_original_bytes,'original aggregate exceeded')
                paths.add(str(path));identities[ident['artifact_id']]=ident
                s=path.stat(follow_symlinks=False);_regular(s)
                need(s.st_size==ident['size_bytes'],'original extent differs')
                frozen=dict(path=str(path),device=s.st_dev,inode=s.st_ino,
                    size_bytes=s.st_size,allocated_bytes=s.st_blocks*512)
                self._account_original(frozen,ident)
                original_stamps[str(path)]=stamp(s);original_charges[str(path)]=frozen
            for row in value['source_dependencies']:
                _fields(row,('path','artifact_id','canonical_format','size_bytes','sha256'))
                archive.uint(row['size_bytes'],'dependency size')
                total+=row['size_bytes'];need(total<=self.limits.max_original_bytes,'original/dependency aggregate exceeded')
            dependencies=[self._pin_dependency(r) for r in value['source_dependencies']]
            need(not paths&{r['path'] for r in dependencies},'source dependency aliases capture original')
            primary={k for k,v in identities.items() if v['encoding']=='primary'};used=set();join_ids=set()
            for row in joins:
                _fields(row,('artifact_id','run_id','phase','size_bytes','sha256','producer_artifact_id','consumer_artifact_id'))
                need(row['phase'] in ('warmup','measurement') and row['run_id']==binding['warmup_run_id' if row['phase']=='warmup' else 'run_id'],'joined phase/run differs')
                need(type(row['artifact_id']) is str and 0<len(row['artifact_id'])<=4096,'bounded joined identity required')
                p=identities[row['producer_artifact_id']];c=identities[row['consumer_artifact_id']]
                need(p['worker']=='producer' and c['worker']=='consumer' and p['run_id']==c['run_id']==row['run_id']
                     and p['phase']==c['phase']==row['phase'] and c['row_count']<=p['row_count'],'joined primary identities differ')
                need(row['artifact_id'] not in identities and row['artifact_id'] not in join_ids,'joined identity repeated')
                archive.sha(row['sha256']);archive.uint(row['size_bytes'],'joined bytes')
                need(row['size_bytes']==c['row_count']*archive.prior.row_layout(row['run_id'])[3],'joined extent differs')
                pair={row['producer_artifact_id'],row['consumer_artifact_id']}
                need(not used&pair,'primary used twice in sweep');used|=pair;join_ids.add(row['artifact_id'])
            need(primary==used,'every primary must belong to exactly one joined pair')
            tx=secrets.token_hex(16);name=tx+'.json'
            intent=self._write_record('intents',name,dict(schema_version=INTENT,scope_sha256=self.scope_sha256,
                transaction_id=tx,binding=binding,**FLAGS))
            objects=[];physical_ids=set()
            for i,row in enumerate(originals):
                ident=row['identity'];bound=self.codec.maximum_size(ident)
                need(bound<=self.limits.max_object_bytes,'encoded object bound exceeded')
                self._reserve(bound)
                source=os.open(row['path'],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
                try:
                    before=os.fstat(source);_regular(before)
                    need(before.st_size==ident['size_bytes'] and (before.st_dev,before.st_ino) not in physical_ids,'original extent/physical alias')
                    need(stamp(before)==original_stamps[row['path']]
                         and before.st_blocks*512==original_charges[row['path']]['allocated_bytes'],
                         'original changed after workspace accounting')
                    physical_ids.add((before.st_dev,before.st_ino));leaf=f'{tx}-{i}.cp18'
                    out=os.open(leaf,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=self._fds['objects'])
                    with os.fdopen(out,'w+b') as stream:
                        def chunks():
                            offset=0
                            while offset<before.st_size:
                                self._stream_guard();data=os.pread(source,min(archive.MAX_BLOCK,before.st_size-offset),offset)
                                need(data,'short original');offset+=len(data);yield data
                        physical=self.codec.write(stream,chunks(),ident,max_bytes=self.limits.max_object_bytes,deadline=self.limits.deadline_ns)
                        stream.flush();os.fchmod(stream.fileno(),0o400);os.fsync(stream.fileno())
                    os.fsync(self._fds['objects'])
                    need(stamp(before)==stamp(os.fstat(source))==stamp(Path(row['path']).stat(follow_symlinks=False)),'original changed during publication')
                    encoded_stamp=stamp(os.stat(leaf,dir_fd=self._fds['objects'],follow_symlinks=False))
                    objects.append(dict(file_name=leaf,identity=ident,physical=physical,stamp=list(encoded_stamp),
                        original=original_charges[row['path']]))
                    self._accept_new('objects',leaf)
                finally:os.close(source)
            manifest=dict(schema_version=MANIFEST,scope_sha256=self.scope_sha256,transaction_id=tx,
                binding=binding,intent=intent,objects=objects,joined=joins,source_dependencies=dependencies,
                verification_state='DURABLE_UNVERIFIED',**FLAGS)
            ref=self._write_record('manifests',name,manifest)
            transaction=PublishedTransaction(_TOKEN,self,manifest,ref)
            self._pending=transaction;self._bindings.add(binding['execution_ordinal']);return transaction
        except BaseException:self.failed=True;raise
        finally:self._busy=False

    def _decoded(self,row,backend,observations):
        ident=row['identity'];hashed=hashlib.sha256();count=0
        with self._open(self._fds['objects'],row['file_name']) as stream:
            for block in self.codec.read(stream,row['physical'],ident,backend=backend,
                    max_bytes=self.limits.max_object_bytes,deadline=self.limits.deadline_ns):
                self._stream_guard();count+=len(block);hashed.update(block);yield block
        need(count==ident['size_bytes'] and hashed.hexdigest()==ident['sha256'],'complete canonical archive differs')
        observations.append(dict(artifact_id=ident['artifact_id'],size_bytes=count,sha256=hashed.hexdigest()))

    def verify(self,transaction):
        self._identity()
        try:
            self._guard();need(not self._busy and type(transaction) is PublishedTransaction
                 and transaction._store is self and transaction is self._pending and not transaction._used,
                 'actual fresh owned transaction required; no retry')
            self._busy=True;transaction._used=True
            manifest=self._record('manifests',transaction._reference['file_name'],transaction._reference)
            need(manifest==transaction._manifest,'live transaction changed')
            sweeps=[]
            for backend in ('native','reference'):
                self._guard()
                observations=[];objects={r['identity']['artifact_id']:r for r in manifest['objects']};used=set()
                joiner=self.codec.joiner if backend=='native' else self.reference_joiner
                for row in manifest['joined']:
                    p=objects[row['producer_artifact_id']];c=objects[row['consumer_artifact_id']]
                    producer=self._decoded(p,backend,observations);consumer=self._decoded(c,backend,observations)
                    hashed=hashlib.sha256();count=0
                    try:
                        for block in joiner.reconstruct(producer,consumer,run_id=row['run_id'],
                                offered_count=p['identity']['row_count'],accepted_count=c['identity']['row_count'],deadline_ns=self.limits.deadline_ns):
                            self._stream_guard();hashed.update(block);count+=len(block)
                            need(count<=row['size_bytes'],'joined output exceeds target')
                        # Even empty/all-FULL joins must finish both codec footers.
                        for _ in producer:pass
                        for _ in consumer:pass
                    finally:producer.close();consumer.close()
                    need(count==row['size_bytes'] and hashed.hexdigest()==row['sha256'],'complete joined bytes differ')
                    observations.append(dict(artifact_id=row['artifact_id'],size_bytes=count,sha256=hashed.hexdigest()))
                    used|={row['producer_artifact_id'],row['consumer_artifact_id']}
                for aid,row in objects.items():
                    if aid not in used:
                        for _ in self._decoded(row,backend,observations):pass
                need(len(observations)==len(objects)+len(manifest['joined']),'incomplete verification sweep')
                self._guard()
                sweeps.append(dict(backend=backend,artifacts=observations))
            receipt=dict(schema_version=VERIFICATION,scope_sha256=self.scope_sha256,transaction_id=manifest['transaction_id'],
                manifest=transaction._reference,status='VERIFIED_BYTES_ONLY',sweeps=['native','reference'],readbacks=sweeps,**FLAGS)
            reference=self._write_record('receipts',transaction._reference['file_name'],receipt)
            self._pending=None;self._guard()
            return VerifiedTransaction(_TOKEN,self,manifest,transaction._reference,reference)
        except BaseException:self.failed=True;raise
        finally:self._busy=False
