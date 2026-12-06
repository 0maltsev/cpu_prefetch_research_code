"""One live Stage18 source pair, derived from actual whole-bank D413 verification.

Sources remain original BE bytes. No source author, hardware, capture plan,
namespace lease or run authority is provided. Resource limits are explicit.
"""
import contextlib
import fcntl
import hashlib
import os
from pathlib import Path
import resource
import selectors
import subprocess
import threading
import time

import stage17_formal_archive_runtime_v1 as runtime
import stage17_s180_verified_sources_v1 as sealed
import stage18_pilot_sources_v1 as provenance

inputs=provenance.inputs
layouts=provenance.layouts
archive=provenance.original.archive
_TOKEN=object()
METADATA_LIMIT=65536
STDERR_LIMIT=65536
MAX_IMAGE=256*1024**2


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 owned sources: '+message)


def _before(deadline):inputs.policy._before(deadline)


def _boot():return Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def _originals(records):
    stamps={}
    for record in records:
        for name in ('binary','envelope','derivation'):
            path=Path(record[name]['path'])
            need(path.is_absolute() and str(path)==record[name]['path'] and path not in stamps,'absolute unique original paths required')
            stamps[path]=sealed._stamp(path)
    return stamps


def _no_aliases(identities):
    physical={(v[0],v[1]) for v in identities}
    for path in Path('/proc/self/fd').iterdir():
        try:info=os.fstat(int(path.name))
        except OSError:continue
        need((info.st_dev,info.st_ino) not in physical,'released pair has a surviving descriptor alias')


class _Pair:
    def __init__(self,token,owner,rows,deadline):
        need(token is _TOKEN,'only a live verified owner constructs a pair')
        self._owner=owner;self._rows=rows;self._until=deadline;self._closed=False
        self._fds=tuple(fd for fd,_ in owner._held)
        self._identities=tuple(identity for _,identity in owner._held)

    @property
    def deadline_ns(self):return self._until

    def _check(self):
        try:
            need(not self._closed and self._owner._active is self,'source pair is closed or detached')
            self._owner._check();_before(self._until)
            for fd,identity in zip(self._fds,self._identities,strict=True):
                need(sealed._fd_identity(fd)==identity and fcntl.fcntl(fd,fcntl.F_GET_SEALS)&sealed.SEALS==sealed.SEALS
                     and fcntl.fcntl(fd,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY
                     and fcntl.fcntl(fd,fcntl.F_GETFD)&fcntl.FD_CLOEXEC,'source descriptor identity/seals/access changed')
            _before(self._until)
        except Error:raise
        except (ValueError,OSError) as error:raise Error('source pair validation failed: '+str(error)) from error

    def native_input(self,*,deadline_ns):
        self._check()
        deadline=inputs._u(deadline_ns,'native loading deadline',minimum=1)
        need(time.monotonic_ns()<deadline<=self._until,'native loading deadline exceeds pair lifetime')
        rows=[]
        for row,fd in zip(self._rows,self._fds,strict=True):
            rows.append(dict(source_ordinal=row['source_ordinal'],phase=row['phase'],artifact_id=row['binary']['artifact_id'],
                canonical_sha256=row['binary']['sha256'],offered_count=row['offered_count'],origin_ticks=row['origin_ticks'],
                horizon_ticks=row['origin_ticks']+row['horizon_ticks'],descriptor=fd))
        ordinal=rows[0]['source_ordinal']
        request=dict(schema_version='cpu-prefetch-stage18-demo-source-pair-native-input/1' if self._owner._demo else 'cpu-prefetch-stage18-source-pair-native-input/1',
            approved_selector_sha256=self._owner._selector,approved_method_contract_sha256=self._owner._method,
            declaration_sha256=self._owner._declaration_sha,source_bank_report_sha256=self._owner._report_sha,
            block_ordinal=ordinal//36,context_ordinal=ordinal%36//2,
            maximum_vector_bytes=self._owner._vector,deadline_monotonic_ns=deadline,sources=rows)
        request=layouts._metadata(request,deadline)
        need(len(archive.canonical(request))<=METADATA_LIMIT,'bounded native pair metadata required')
        self._check();return request,self._fds

    def inspect_native(self,*,image,deadline_ns):
        try:
            request,fds=self.native_input(deadline_ns=deadline_ns)
            self._owner._fd_budget(12)
            offsets=tuple(os.lseek(fd,0,os.SEEK_CUR) for fd in fds)
            report=_run(image,archive.canonical(request),deadline_ns,fds)
            self._check();_before(deadline_ns)
            inputs._strict_controls(report,deadline_ns)
            need(offsets==tuple(os.lseek(fd,0,os.SEEK_CUR) for fd in fds),'native child changed borrowed offsets')
            layouts._fields(report,('schema_version','native_request_sha256','declaration_sha256','source_bank_report_sha256',
                'block_ordinal','context_ordinal','sources','owned_deadline_vectors_created','accepted_generation_verified',
                'native_capture_plan_prepared','hardware_access_performed','execution_authority','phase18_authority'))
            need(report['schema_version']=='cpu-prefetch-stage18-loaded-source-pair/1'
                 and report['native_request_sha256']==layouts.sha(request)
                 and report['declaration_sha256']==self._owner._declaration_sha
                 and report['source_bank_report_sha256']==self._owner._report_sha,'native source input binding differs')
            for key in ('block_ordinal','context_ordinal'):
                need(type(report[key]) is int and report[key]==request[key],'native source coordinates differ')
            need(report['owned_deadline_vectors_created'] is True,'native vectors not created')
            for key in ('accepted_generation_verified','native_capture_plan_prepared','hardware_access_performed','execution_authority','phase18_authority'):
                need(report[key] is False,'native source scope differs')
            need(type(report['sources']) is list and len(report['sources'])==2,'both native source results required')
            for row,expected,before_offset in zip(report['sources'],request['sources'],offsets,strict=True):
                layouts._fields(row,(*[k for k in expected if k!='descriptor'],'loaded_count','first_deadline','last_deadline','original_descriptor_offset'))
                need(archive.canonical({k:row[k] for k in expected if k!='descriptor'})==archive.canonical({k:v for k,v in expected.items() if k!='descriptor'}),'native source identity differs')
                need(type(row['loaded_count']) is int and row['loaded_count']==expected['offered_count'],'native source count differs')
                offset=inputs._u(row['original_descriptor_offset'],'borrowed source offset')
                need(offset==before_offset,'native source offset differs')
                if row['loaded_count']==0:need(row['first_deadline'] is None and row['last_deadline'] is None,'empty native source must stay empty')
                else:
                    first=inputs._u(row['first_deadline'],'first native deadline');last=inputs._u(row['last_deadline'],'last native deadline')
                    need(expected['origin_ticks']<=first<=last<expected['horizon_ticks'],'native endpoint outside window')
            return dict(schema_version='cpu-prefetch-stage18-owned-pair-native-proof/1',native_image_sha256=image.sha256,
                native_report=report,live_owner_d413_provenance_verified=True,native_check_process_completed=True,
                native_vectors_retained_after_child_exit=False,native_capture_plan_prepared=False,
                resource_admission_performed=False,execution_authority=False,phase18_authority=False)
        except Error:raise
        except (ValueError,TypeError,KeyError,OSError,RuntimeError,ArithmeticError,subprocess.TimeoutExpired) as error:
            raise Error('Stage18 native source inspection: '+str(error)) from error


class _Owner:
    def __init__(self,token,verified,report,originals,limits,verification_observation=None):
        need(token is _TOKEN,'only whole-bank verification creates a source owner')
        self._pid=os.getpid();self._thread=threading.get_ident();self._boot_id=_boot()
        self._until,self._pair_bytes,self._vector,self._loading,self._reserve=limits
        self._declaration_sha=report['declaration_sha256'];self._report=archive.canonical(report)
        self._report_sha=hashlib.sha256(self._report).hexdigest();self._rows=tuple(report['sources'])
        self._captures=tuple(tuple(p['source_ordinal'] for p in row['native_phase_windows']) for row in verified['captures'])
        self._demo=layouts._demo(verified)
        self._selector=verified['approved_selector_sha256'];self._method=verified['approved_method_contract_sha256']
        self._verification_observation=None if verification_observation is None else archive.canonical(verification_observation)
        self._originals=originals;self._active=None;self._held=[];self._closed=False;self._failed=False

    def _identity(self):
        need(os.getpid()==self._pid and threading.get_ident()==self._thread,'source owner belongs to another process/thread')

    def _check(self):
        try:
            self._identity();need(not self._closed and not self._failed,'source owner closed or poisoned')
            _before(self._until);need(_boot()==self._boot_id,'source owner belongs to another boot')
            sealed._check_originals(self._originals);_before(self._until)
        except Error:raise
        except (ValueError,OSError) as error:raise Error('source owner validation failed: '+str(error)) from error

    def _fd_budget(self,overhead):
        soft,_=resource.getrlimit(resource.RLIMIT_NOFILE)
        need(soft==resource.RLIM_INFINITY or len(os.listdir('/proc/self/fd'))+overhead+self._reserve<=soft,
             'actual FD limit cannot cover pair/control overhead and requested reserve')

    def _invalidate_remote_transfer(self,pair):
        """Latch an uncertain remote-descriptor lifetime; never admit another pair.

        The source-channel owner calls this before local cleanup after an
        incomplete transferred loan. Original source bytes remain unchanged.
        """
        self._identity()
        need(type(pair) is _Pair and pair._owner is self and self._active is pair,
             'only the active transferred pair can invalidate its owner')
        self._failed=True

    def report(self):self._check();return self._report

    def verification_observation(self):self._check();return self._verification_observation

    def proof(self):
        self._check()
        return dict(schema_version='cpu-prefetch-stage18-demo-live-source-owner/1' if self._demo else 'cpu-prefetch-stage18-live-source-owner/1',declaration_sha256=self._declaration_sha,
            source_bank_report_sha256=self._report_sha,source_count=len(self._rows),owner_pid=self._pid,boot_id=self._boot_id,
            valid_until_monotonic_ns=self._until,maximum_sealed_pair_bytes=self._pair_bytes,
            maximum_vector_bytes=self._vector,maximum_pair_loading_ns=self._loading,requested_descriptor_reserve=self._reserve,
            active_pair=self._active is not None,maximum_retained_pair_descriptors=2,
            pair_pinning_descriptor_allowance=4,native_control_descriptor_allowance=12,whole_bank_sealed=False,
            whole_process_memory_qualified=False,namespace_freshness_verified=False,resource_admission_performed=False,
            operational_window_started=False,source_generation_performed=False,measurement_authority=False,
            execution_authority=False,phase18_authority=False)

    def _cleanup(self):
        active=self._active
        if isinstance(active,_Pair):active._closed=True
        held,self._held=tuple(self._held),[]
        try:
            try:sealed._release(held)
            finally:_no_aliases([identity for _,identity in held])
        except (ValueError,OSError) as error:
            self._failed=True;raise Error('source pair cleanup incomplete; owner poisoned: '+str(error)) from error
        finally:self._active=None

    @contextlib.contextmanager
    def pair(self,warmup_source_ordinal,*,deadline_ns):
        self._identity();need(self._active is None,'only one source pair may be active')
        self._active=object()  # Reserve before any I/O, including reentrant calls.
        try:
            try:
                self._check()
                ordinal=inputs._u(warmup_source_ordinal,'warmup source ordinal',maximum=len(self._rows)-2)
                need(ordinal%2==0,'a source pair must start with its warmup')
                deadline=inputs._u(deadline_ns,'source pair deadline',minimum=1);now=time.monotonic_ns()
                need(now<deadline<=self._until and deadline-now<=self._loading,'pair deadline exceeds lifetime/loading budget')
                self._fd_budget(4)
                rows=self._rows[ordinal:ordinal+2]
                for row in rows:
                    fd=sealed._pin(row['binary'],deadline=deadline)
                    # _pin transfers a fresh, still-unpublished descriptor. If
                    # identity capture/registration fails, release that transfer
                    # here; later cleanup only sees fully registered identities.
                    try:self._held.append((fd,sealed._fd_identity(fd)))
                    except BaseException:
                        os.close(fd)
                        raise
                self._check();_before(deadline)
                pair=_Pair(_TOKEN,self,rows,deadline);self._active=pair
                pair._check()
            except Error:raise
            except (ValueError,OSError,RuntimeError) as error:
                raise Error("source pair acquisition failed: "+str(error)) from error
            yield pair
        finally:self._cleanup()

    @contextlib.contextmanager
    def pair_for_capture(self,execution_ordinal,*,deadline_ns):
        self._check();ordinal=inputs._u(execution_ordinal,'capture ordinal',maximum=len(self._captures)-1)
        phases=self._captures[ordinal];need(phases[1]==phases[0]+1,'capture sources do not form a pair')
        with self.pair(phases[0],deadline_ns=deadline_ns) as pair:yield pair

    def _close(self):
        self._closed=True;self._cleanup()


def _create_owner(*,declaration,records,maximum_source_bytes,maximum_metadata_bytes,
                  maximum_sealed_pair_bytes,maximum_vector_bytes,maximum_pair_loading_ns,
                  descriptor_reserve,verification_deadline_ns,valid_until_ns,verification_resources=None):
    owner=None
    try:
        verified=inputs.verify(declaration,deadline_ns=verification_deadline_ns)
        records=layouts._metadata(dict(records=records),verification_deadline_ns)['records']
        indexed,_,_=provenance._preflight(provenance._expected(verified),records,maximum_source_bytes,maximum_metadata_bytes)
        until=inputs._u(valid_until_ns,'source owner lifetime',minimum=1)
        pair_bytes=inputs._u(maximum_sealed_pair_bytes,'sealed pair byte budget',minimum=1,maximum=inputs.MAX_BYTES)
        vector=inputs._u(maximum_vector_bytes,'native vector byte budget',minimum=1,maximum=inputs.MAX_BYTES)
        loading=inputs._u(maximum_pair_loading_ns,'pair loading duration',minimum=1)
        reserve=inputs._u(descriptor_reserve,'requested descriptor reserve',minimum=1)
        need(verification_deadline_ns<=until and until-time.monotonic_ns()<=verified['operational_cap_ns'],
             'finite source lifetime must fit the prospective cap; no operational window is started')
        for ordinal in range(0,len(indexed),2):
            w=indexed[ordinal]['offered_count'];m=indexed[ordinal+1]['offered_count']
            need(8*(w+m)<=pair_bytes and max(16*w,8*w+16*m)<=vector,'declared pair/vector ceilings exceed requested budgets')
        originals=_originals(records)  # Anchor BEFORE accepted-generation verification.
        observation=None
        if verification_resources is None:
            report=provenance.verify_source_bank(declaration=verified,records=records,maximum_source_bytes=maximum_source_bytes,
                maximum_metadata_bytes=maximum_metadata_bytes,deadline_ns=verification_deadline_ns)
        else:
            import stage18_pilot_sources_v2 as parallel
            need(type(verification_resources) is parallel.Resources,'actual fixed source verification resources required')
            report,observation=parallel.verify_source_bank(declaration=verified,records=records,maximum_source_bytes=maximum_source_bytes,
                maximum_metadata_bytes=maximum_metadata_bytes,deadline_ns=verification_deadline_ns,resources=verification_resources)
        sealed._check_originals(originals);_before(verification_deadline_ns)
        owner=_Owner(_TOKEN,verified,report,originals,(until,pair_bytes,vector,loading,reserve),observation)
        owner._check();return owner
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,ArithmeticError) as error:
        raise Error('Stage18 source ownership: '+str(error)) from error


@contextlib.contextmanager
def verified_bank(**kwargs):
    owner=_create_owner(**kwargs)
    try:yield owner
    finally:owner._close()


def _run(image,raw,deadline,source_descriptors):
    """Pinned image/input and bounded pipes under one absolute deadline."""
    need(type(image) is runtime.ImageBinding and type(image.size_bytes) is int
         and 0<image.size_bytes<=MAX_IMAGE,'bounded explicit native image binding required')
    process=None
    with contextlib.ExitStack() as stack:
        executable=runtime._pin_image(image,deadline,stack)
        control=runtime._sealed_input(raw,'stage18-owned-source-pair')
        stack.callback(os.close,control)
        try:
            inputs.policy._before(deadline)
            process=subprocess.Popen([f'/proc/self/fd/{executable}',f'/proc/self/fd/{control}'],
                pass_fds=(executable,control,*source_descriptors),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                shell=False,close_fds=True,env={'PATH':'/usr/bin:/bin','LC_ALL':'C','TZ':'UTC',
                    'ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1'})
            output=[bytearray(),bytearray()];bounds=(METADATA_LIMIT,STDERR_LIMIT)
            with selectors.DefaultSelector() as selector:
                for i,stream in enumerate((process.stdout,process.stderr)):
                    os.set_blocking(stream.fileno(),False);selector.register(stream,selectors.EVENT_READ,i)
                while selector.get_map():
                    inputs.policy._before(deadline)
                    for key,_ in selector.select(min(.05,max(0,(deadline-time.monotonic_ns())/1e9))):
                        i=key.data
                        chunk=os.read(key.fd,min(65536,bounds[i]-len(output[i])+1))
                        if not chunk:selector.unregister(key.fileobj)
                        else:
                            output[i].extend(chunk)
                            need(len(output[i])<=bounds[i],'native console byte bound exceeded')
            inputs.policy._before(deadline)
            process.wait(timeout=max(.001,(deadline-time.monotonic_ns())/1e9))
            need(process.returncode==0,'native description failed: '+output[1][:1024].decode(errors='replace'))
            inputs.policy._before(deadline)
            return archive.parse_json(bytes(output[0]).strip())
        finally:
            if process is not None:
                if process.poll() is None:process.kill()
                process.wait()
                process.stdout.close();process.stderr.close()
