"""Append-only SOFTWARE-QUALIFICATION custody; no deletion or run authority.

New private roots only. Publication requires native and independent Python
inverse readbacks. Interrupted transactions remain visible and block reopening.
References must be pinned by the caller; this store never enrolls trust.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import os
from pathlib import Path
import re
import secrets
import stat

import stage18_cold_archive_v1 as archive
import stage18_cold_archive_v2 as archive_v2
import stage18_cold_archive_v3 as archive_v3
import stage18_cold_archive_v4 as archive_v4
import stage18_join_reconstruction_v1 as joined
import stage18_source_recipe_v1 as source

DIRECTORIES=('objects','recipes','receipts','intents','commits','pending')
SCOPE='cpu-prefetch-stage18-software-custody/2'
Error=archive.Error


def need(value,message):archive.need(value,'custody: '+message)
def digest(data):return hashlib.sha256(data).hexdigest()
def stamp(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)


@dataclass(frozen=True)
class Limits:
    quota_bytes: int
    reserve_bytes: int
    max_object_bytes: int
    max_files: int
    deadline_ns: int

    def check(self):
        for key,value in vars(self).items():archive.uint(value,key)
        need(self.quota_bytes>0 and self.max_object_bytes>0 and self.max_files>0,'positive limits')
        archive.before(self.deadline_ns)


def _sync(fd):os.fsync(fd)


def _new(directory,name,data):
    fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=directory)
    try:
        view=memoryview(data)
        while view:
            n=os.write(fd,view);need(n>0,'short metadata write');view=view[n:]
        os.fsync(fd)
    finally:os.close(fd)


class Store:
    @staticmethod
    def initialize(root,*,store_id,codec,limits):
        need(type(codec) in (archive.Codec,archive_v2.Codec,archive_v3.Codec,archive_v4.Codec) and type(limits) is Limits,'explicit codec/limits')
        limits.check();root=Path(root)
        need(root.is_absolute() and '..' not in root.parts
             and not any(p.is_symlink() for p in (root,*root.parents)),'canonical new root required')
        need(type(store_id) is str and 0<len(store_id)<=256,'store identity')
        root.mkdir(mode=0o700)
        fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            for name in DIRECTORIES:os.mkdir(name,0o700,dir_fd=fd)
            st=os.fstat(fd)
            scope=dict(schema_version=SCOPE,store_id=store_id,nonce=secrets.token_hex(16),
                root_identity=[st.st_dev,st.st_ino],profile=codec.profile(),quota_bytes=limits.quota_bytes,
                execution_authority=False,release_authority=False,phase18_authority=False)
            raw=archive.canonical(scope);need(len(raw)<=archive.MAX_HEADER,'scope size')
            _new(fd,'scope.json',raw);_new(fd,'owner.lock',b'');_sync(fd)
            parent=os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            try:_sync(parent)
            finally:os.close(parent)
            return digest(raw)
        finally:os.close(fd)

    def __init__(self,root,*,scope_sha256,codec,limits):
        self.root=Path(root);self.scope_sha256=archive.sha(scope_sha256)
        need(type(codec) in (archive.Codec,archive_v2.Codec,archive_v3.Codec,archive_v4.Codec) and type(limits) is Limits,'explicit codec/limits')
        self.codec,self.limits=codec,limits;self.fd=None;self.fds={};self.poisoned=False

    def __enter__(self):
        self.limits.check()
        need(self.root.is_absolute() and self.root.resolve(strict=True)==self.root,'canonical store root')
        need(not any(p.is_symlink() for p in (self.root,*self.root.parents)),'symlink store ancestor')
        self.fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            root_stat=os.fstat(self.fd);need(root_stat.st_uid==os.geteuid() and not root_stat.st_mode&0o077,'private root')
            self.root_identity=(root_stat.st_dev,root_stat.st_ino)
            self.lock=os.open('owner.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=self.fd)
            self._regular(os.fstat(self.lock));fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.lock_stamp=stamp(os.fstat(self.lock))
            self.dir_id={}
            for name in DIRECTORIES:
                fd=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=self.fd)
                self.fds[name]=fd;s=os.fstat(fd)
                need(s.st_uid==os.geteuid() and not s.st_mode&0o077 and s.st_dev==root_stat.st_dev,'private same-device directory')
                self.dir_id[name]=(s.st_dev,s.st_ino)
            raw=self._metadata(None,'scope.json');self.scope=archive.parse(raw)
            need(set(self.scope)=={'schema_version','store_id','nonce','root_identity','profile','quota_bytes',
                 'execution_authority','release_authority','phase18_authority'}
                 and digest(raw)==self.scope_sha256 and self.scope['schema_version']==SCOPE
                 and self.scope['root_identity']==list(self.root_identity)
                 and archive.canonical(self.scope['profile'])==archive.canonical(self.codec.profile())
                 and self.scope['quota_bytes']==self.limits.quota_bytes
                 and all(self.scope[k] is False for k in ('execution_authority','release_authority','phase18_authority')),
                 'scope/profile authority binding differs')
            need(not self._names(self.fds['pending']),'incomplete publication retained')
            intents=set(self._names(self.fds['intents']));commits=set(self._names(self.fds['commits']))
            need(intents==commits,'uncommitted publication retained')
            self.known={};self.artifact_ids=set();referenced={'objects':set(),'recipes':set(),'receipts':set()}
            for name in sorted(commits):
                need(re.fullmatch('[0-9a-f]{32}\\.json',name),'transaction filename')
                intent=self._metadata('intents',name);commit=archive.parse(self._metadata('commits',name))
                need(set(commit)=={'schema_version','intent_sha256','reference'}
                     and commit['schema_version']=='cpu-prefetch-stage18-custody-commit/1'
                     and commit['intent_sha256']==digest(intent),'transaction lineage')
                ref=self._reference(commit['reference'])
                record=archive.parse(intent)
                need(set(record)=={'schema_version','artifact_id','kind'} and record['schema_version']=='cpu-prefetch-stage18-custody-intent/1'
                     and record['artifact_id']==ref['identity']['artifact_id'] and record['kind']==ref['kind'], 'intent identity differs')
                receipt=self._receipt(ref)
                aid=ref['identity']['artifact_id'];need(aid not in self.artifact_ids,'duplicate artifact identity')
                self.artifact_ids.add(aid);self.known[ref['physical']['sha256']]=archive.canonical(ref)
                referenced[ref['kind']].add(ref['file_name']);referenced['receipts'].add(ref['receipt']['file_name'])
                self._check_object_stamp(ref,receipt)
            for kind,names in referenced.items():need(set(self._names(self.fds[kind]))==names,'orphan/missing stored object')
            for name in referenced['recipes']:
                ref=archive.parse(self.known[name[:-5]])
                value=archive.parse(self._metadata('recipes',name,dict(file_name=name,**ref['physical'])))
                for ref in self._recipe_dependencies(value):self._admitted_ref(ref)
            self.inventory=None;self.active=set()
            self._usage();return self
        except BaseException:
            self.__exit__();raise

    def __exit__(self,*_):
        for fd in self.fds.values():os.close(fd)
        self.fds={}
        if hasattr(self,'lock'):os.close(self.lock);del self.lock
        if self.fd is not None:os.close(self.fd);self.fd=None

    def _guard(self):
        self.limits.check();need(self.fd is not None and not self.poisoned,'closed/failed store')
        current=self.root.stat(follow_symlinks=False)
        need(stat.S_ISDIR(current.st_mode) and current.st_uid==os.geteuid() and not current.st_mode&0o077
             and (current.st_dev,current.st_ino)==self.root_identity,'store root replaced/permissions changed')
        need(stamp(os.fstat(self.lock))==self.lock_stamp
             and stamp(os.stat('owner.lock',dir_fd=self.fd,follow_symlinks=False))==self.lock_stamp,'owner lock replaced')
        for name,fd in self.fds.items():
            s=os.stat(name,dir_fd=self.fd,follow_symlinks=False)
            need(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid() and not s.st_mode&0o077
                 and (s.st_dev,s.st_ino)==self.dir_id[name]
                 and (os.fstat(fd).st_dev,os.fstat(fd).st_ino)==self.dir_id[name],'store directory replaced')

    def _regular(self,s):
        need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.geteuid()
             and not s.st_mode&0o022,'unsafe/aliased file')

    def _names(self,fd):
        names=[]
        with os.scandir(fd) as entries:
            for entry in entries:
                self.limits.check();need(len(names)<self.limits.max_files,'directory census bound')
                names.append(entry.name)
        return names

    @contextmanager
    def _open(self,kind,name):
        self._guard();need(type(name) is str and name not in ('.','..') and '/' not in name and '\0' not in name,'unsafe leaf')
        directory=self.fd if kind is None else self.fds[kind]
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=directory)
        try:
            before=os.fstat(fd);self._regular(before)
            with os.fdopen(os.dup(fd),'rb') as stream:yield stream
            self._guard();need(stamp(before)==stamp(os.fstat(fd))==stamp(os.stat(name,dir_fd=directory,follow_symlinks=False)), 'file changed during read')
        finally:os.close(fd)

    def _metadata(self,kind,name,binding=None):
        with self._open(kind,name) as f:
            n=os.fstat(f.fileno()).st_size;need(0<n<=archive.MAX_HEADER,'record byte bound');data=f.read(n+1)
        need(len(data)==n,'short metadata');archive.parse(data)
        if binding is not None:need(set(binding)=={'file_name','size_bytes','sha256'} and binding==dict(file_name=name,size_bytes=len(data),sha256=digest(data)),'metadata binding differs')
        return data

    def _usage(self):
        self._guard();seen=set();current={}
        directories=[os.fstat(self.fd),*[os.fstat(fd) for fd in self.fds.values()]]
        charge=sum(max(s.st_size,s.st_blocks*512) for s in directories);files=len(directories)
        need(set(self._names(self.fd))==set(DIRECTORIES)|{'scope.json','owner.lock'},'unknown root entry')
        for kind in (None,*DIRECTORIES):
            fd=self.fd if kind is None else self.fds[kind]
            for name in self._names(fd):
                if kind is None and name in DIRECTORIES:continue
                s=os.stat(name,dir_fd=fd,follow_symlinks=False);self._regular(s)
                current[(kind,name)]=stamp(s)
                need((s.st_dev,s.st_ino) not in seen,'object alias');seen.add((s.st_dev,s.st_ino))
                charge+=max(s.st_size,s.st_blocks*512);files+=1
                need(files<=self.limits.max_files and charge<=self.limits.quota_bytes,'store capacity exceeded')
        if self.inventory is None:self.inventory=current
        else:
            need(all(current.get(k)==v for k,v in self.inventory.items()),'committed inventory changed/missing')
            need(set(current)<=set(self.inventory)|self.active,'unowned store entry')
        return charge,files

    def _admit(self,bound):
        charge,files=self._usage();need(bound<=self.limits.max_object_bytes,'object cap exceeded')
        fs=os.fstatvfs(self.fd);rounded=((bound+fs.f_frsize-1)//fs.f_frsize)*fs.f_frsize
        reserve=rounded+6*archive.MAX_HEADER
        need(charge+reserve<=self.limits.quota_bytes and files+4<=self.limits.max_files,'quota/metadata reservation exhausted')
        need(fs.f_bavail*fs.f_frsize>=reserve+self.limits.reserve_bytes and fs.f_favail>=4,'free space/inodes exhausted')

    def _reference(self,ref):
        need(type(ref) is dict and set(ref)=={'schema_version','scope_sha256','kind','file_name','physical','identity','receipt'}
             and ref['schema_version']=='cpu-prefetch-stage18-custody-reference/1'
             and ref['scope_sha256']==self.scope_sha256 and ref['kind'] in ('objects','recipes'),'reference fields/scope')
        p=ref['physical'];need(set(p)=={'size_bytes','sha256'},'physical binding');archive.uint(p['size_bytes'],'object size');archive.sha(p['sha256'])
        need(ref['file_name']==p['sha256']+('.cp18' if ref['kind']=='objects' else '.json'),'content-addressed filename')
        need(ref['receipt']['file_name']==p['sha256']+'.json','receipt filename')
        return ref

    def _receipt(self,ref):
        ref=self._reference(ref);receipt=archive.parse(self._metadata('receipts',ref['receipt']['file_name'],ref['receipt']))
        need(set(receipt)=={'schema_version','scope_sha256','kind','file_name','physical','identity','profile','stamp','inverse_backends','release_authority','phase18_authority'}
             and receipt['schema_version']=='cpu-prefetch-stage18-byte-custody/1'
             and all(archive.canonical(receipt[k])==archive.canonical(ref[k]) for k in ('scope_sha256','kind','file_name','physical','identity'))
             and archive.canonical(receipt['profile'])==archive.canonical(self.codec.profile())
             and receipt['inverse_backends']==['native','reference']
             and receipt['release_authority'] is False and receipt['phase18_authority'] is False,'receipt/profile differs')
        return receipt

    def _check_object_stamp(self,ref,receipt):
        with self._open(ref['kind'],ref['file_name']) as f:
            need(list(stamp(os.fstat(f.fileno())))==receipt['stamp'] and os.fstat(f.fileno()).st_size==ref['physical']['size_bytes'],'stored dependency changed/missing')

    def _admitted_ref(self,ref):
        self._guard()
        ref=archive.parse(archive.canonical(self._reference(ref)))
        need(self.known.get(ref['physical']['sha256'])==archive.canonical(ref),'uncommitted/cross-store dependency')
        receipt=self._receipt(ref);self._check_object_stamp(ref,receipt);return ref

    def _begin(self,kind,ident,bound):
        self._guard();need(not self._names(self.fds['pending']),'pending publication')
        aid=ident['artifact_id'];need(aid not in self.artifact_ids,'artifact identity already committed')
        self._admit(bound);transaction=secrets.token_hex(16)+'.json'
        raw=archive.canonical(dict(schema_version='cpu-prefetch-stage18-custody-intent/1',artifact_id=aid,kind=kind))
        self.active={('intents',transaction),('pending','data'),('pending','receipt'),('pending','commit')}
        _new(self.fds['intents'],transaction,raw);_sync(self.fds['intents'])
        return transaction,digest(raw)

    def _publish_file(self,source,kind,destination):
        self._guard()
        need(source in ('data','receipt','commit') and kind in ('objects','recipes','receipts','commits')
             and type(destination) is str and re.fullmatch('[0-9a-f]{32,64}\\.(cp18|json)',destination),
             'publication leaf/kind')
        self.active.add((kind,destination))
        os.link(source,destination,src_dir_fd=self.fds['pending'],dst_dir_fd=self.fds[kind],follow_symlinks=False)
        _sync(self.fds[kind]);os.unlink(source,dir_fd=self.fds['pending']);_sync(self.fds['pending'])
        os.chmod(destination,0o400,dir_fd=self.fds[kind],follow_symlinks=False)
        with self._open(kind,destination) as f:os.fsync(f.fileno())
        _sync(self.fds[kind]);self._guard()

    def _finish(self,kind,name,physical,ident,transaction,intent_sha):
        self._publish_file('data',kind,name)
        with self._open(kind,name) as f:
            actual=hashlib.sha256();n=0
            for block in iter(lambda:f.read(1024**2),b''):
                self._guard();actual.update(block);n+=len(block)
            need(dict(size_bytes=n,sha256=actual.hexdigest())==physical,'postpublication physical hash differs')
            object_stamp=list(stamp(os.fstat(f.fileno())))
        receipt=dict(schema_version='cpu-prefetch-stage18-byte-custody/1',scope_sha256=self.scope_sha256,
            kind=kind,file_name=name,physical=physical,identity=ident,profile=self.codec.profile(),stamp=object_stamp,
            inverse_backends=['native','reference'],release_authority=False,phase18_authority=False)
        data=archive.canonical(receipt);need(len(data)<=archive.MAX_HEADER,'receipt byte bound')
        _new(self.fds['pending'],'receipt',data);receipt_name=physical['sha256']+'.json'
        self._publish_file('receipt','receipts',receipt_name)
        ref=dict(schema_version='cpu-prefetch-stage18-custody-reference/1',scope_sha256=self.scope_sha256,
            kind=kind,file_name=name,physical=physical,identity=ident,
            receipt=dict(file_name=receipt_name,size_bytes=len(data),sha256=digest(data)))
        commit=archive.canonical(dict(schema_version='cpu-prefetch-stage18-custody-commit/1',intent_sha256=intent_sha,reference=ref))
        need(len(commit)<=archive.MAX_HEADER,'commit bound');_new(self.fds['pending'],'commit',commit)
        self._publish_file('commit','commits',transaction)
        self._receipt(ref);self._check_object_stamp(ref,receipt);self._usage()
        for kind2,name2 in self.active:
            try:self.inventory[(kind2,name2)]=stamp(os.stat(name2,dir_fd=self.fds[kind2],follow_symlinks=False))
            except FileNotFoundError:pass
        self.active=set()
        self.known[physical['sha256']]=archive.canonical(ref);self.artifact_ids.add(ident['artifact_id']);return ref

    def publish_archive(self,blocks,ident):
        ident=archive.check_identity(archive.parse(archive.canonical(ident)))
        try:
            transaction,intent=self._begin('objects',ident,self.codec.maximum_size(ident))
            fd=os.open('data',os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=self.fds['pending'])
            with os.fdopen(fd,'w+b') as stream:
                physical=self.codec.write(stream,blocks,ident,max_bytes=self.limits.max_object_bytes,deadline=self.limits.deadline_ns)
                stream.flush();os.fsync(stream.fileno())
            _sync(self.fds['pending'])
            for backend in ('native','reference'):
                with self._open('pending','data') as f:
                    for _ in self.codec.read(f,physical,ident,backend=backend,max_bytes=self.limits.max_object_bytes,deadline=self.limits.deadline_ns):pass
            return self._finish('objects',physical['sha256']+'.cp18',physical,ident,transaction,intent)
        except BaseException:self.poisoned=True;raise

    def read_archive(self,ref,*,backend):
        ref=self._admitted_ref(ref);need(ref['kind']=='objects','archive reference required')
        with self._open('objects',ref['file_name']) as f:
            yield from self.codec.read(f,ref['physical'],ref['identity'],backend=backend,
                max_bytes=self.limits.max_object_bytes,deadline=self.limits.deadline_ns)

    def _recipe_dependencies(self,value):
        if value.get('schema_version') == source.SCHEMA:
            return (source.dependency(value,self.codec.profile()),)
        need(value.get('schema_version') == 'cpu-prefetch-stage18-joined-recipe/1',
             'unknown recipe schema')
        return (value['producer'],value['consumer'])

    def _reconstruct(self,value,backend):
        if value.get('schema_version') == source.SCHEMA:
            payload=source.dependency(value,self.codec.profile())
            yield from source.reconstruct(value,self.read_archive(payload,backend=backend),
                deadline_ns=self.limits.deadline_ns)
            return
        need(set(value)=={'schema_version','profile','reconstruction_profile','identity','producer','consumer','prior_validation','release_authority','phase18_authority'}
             and value['schema_version']=='cpu-prefetch-stage18-joined-recipe/1'
             and value['reconstruction_profile']==self._joined_profile()
             and archive.canonical(value['profile'])==archive.canonical(self.codec.profile())
             and value['release_authority'] is False and value['phase18_authority'] is False,'recipe profile/fields differ')
        p=self._admitted_ref(value['producer']);c=self._admitted_ref(value['consumer']);target=value['identity']
        need(set(target)=={'artifact_id','run_id','phase','size_bytes','sha256'} and type(target['artifact_id']) is str
             and 0<len(target['artifact_id'])<=4096,'joined target identity')
        archive.sha(target['sha256']);archive.uint(target['size_bytes'],'joined size')
        need(p['kind']==c['kind']=='objects' and p['identity']['worker']=='producer' and c['identity']['worker']=='consumer'
             and p['identity']['encoding']==c['identity']['encoding']=='primary'
             and p['identity']['run_id']==c['identity']['run_id']==target['run_id']
             and p['identity']['phase']==c['identity']['phase']==target['phase'],'recipe dependency identities differ')
        v=value['prior_validation'];need(set(v)=={'record_id','size_bytes','sha256'} and type(v['record_id']) is str
            and 0<len(v['record_id'])<=4096,'named prior validation binding');archive.sha(v['sha256']);archive.uint(v['size_bytes'],'prior validation size')
        count=c['identity']['row_count'];width=archive.prior.row_layout(target['run_id'])[3]
        need(target['size_bytes']==count*width,'joined size/count differs')
        content=hashlib.sha256();size=0
        reconstructor=self.codec.joiner.reconstruct if type(self.codec) is archive_v4.Codec and backend!='python-reference' else joined.reconstruct
        for block in reconstructor(self.read_archive(p,backend=backend),self.read_archive(c,backend=backend),
                run_id=target['run_id'],offered_count=p['identity']['row_count'],accepted_count=count,deadline_ns=self.limits.deadline_ns):
            content.update(block);size+=len(block);yield block
        need(size==target['size_bytes'] and content.hexdigest()==target['sha256'],'complete joined binding differs')

    def publish_recipe(self,*,artifact_id,run_id,phase,size_bytes,sha256,producer,consumer,prior_validation):
        value=archive.parse(archive.canonical(dict(schema_version='cpu-prefetch-stage18-joined-recipe/1',profile=self.codec.profile(),
            reconstruction_profile=self._joined_profile(),identity=dict(artifact_id=artifact_id,run_id=run_id,phase=phase,size_bytes=size_bytes,sha256=sha256),
            producer=producer,consumer=consumer,prior_validation=prior_validation,release_authority=False,phase18_authority=False)))
        return self._publish_recipe_value(value)

    def _joined_profile(self):
        return self.codec.joiner.PROFILE if type(self.codec) is archive_v4.Codec else joined.PROFILE

    def publish_source_recipe(self,*,identity,payload,prior_validation):
        value=archive.parse(archive.canonical(dict(schema_version=source.SCHEMA,profile=self.codec.profile(),
            reconstruction_profile=source.PROFILE,identity=identity,payload=payload,prior_validation=prior_validation,
            release_authority=False,phase18_authority=False)))
        self._admitted_ref(source.dependency(value,self.codec.profile()))
        return self._publish_recipe_value(value)

    def _publish_recipe_value(self,value):
        try:
            transaction,intent=self._begin('recipes',value['identity'],archive.MAX_HEADER)
            for backend in ('native','reference'):
                for _ in self._reconstruct(value,backend):pass
            data=archive.canonical(value);need(len(data)<=archive.MAX_HEADER,'recipe record bound')
            _new(self.fds['pending'],'data',data);_sync(self.fds['pending'])
            physical=dict(size_bytes=len(data),sha256=digest(data))
            return self._finish('recipes',physical['sha256']+'.json',physical,value['identity'],transaction,intent)
        except BaseException:self.poisoned=True;raise

    def read_recipe(self,ref,*,backend):
        ref=self._admitted_ref(ref);need(ref['kind']=='recipes','recipe reference required')
        value=archive.parse(self._metadata('recipes',ref['file_name'],dict(file_name=ref['file_name'],**ref['physical'])))
        need(archive.canonical(value['identity'])==archive.canonical(ref['identity']),'recipe target binding differs')
        yield from self._reconstruct(value,backend)
