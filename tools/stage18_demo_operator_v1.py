"""Source preparation portion of the fixed D463/D464 demo operator.

Internal composition only: the qualified outer must authenticate the clean
release, original seven, namespace reservation, source permission and COMPLETE
measured time/resource admission before constructing _SourcePhase. Window's
evidence hashes are locators, not those verifications. No CLI, admission issuer,
namespace-history claim or production timing/resource default exists here.

Author the same frozen 72 sources, replay them once through the accepted live
bank factory, and retain that actual owner through downstream work. This code
never selects seeds, ceilings, rates, observations, retries or replacements.
"""
from contextlib import contextmanager
from dataclasses import asdict,dataclass
import hashlib
import os
import threading
import time
from weakref import WeakKeyDictionary

import stage18_demo_campaign_budget_v1 as campaign
import stage18_demo_input_v1 as inputs
import stage18_pilot_owned_sources_v1 as owned
import stage18_pilot_sources_v2 as parallel

pool=parallel.pool
archive=owned.archive
SCHEMA='cpu-prefetch-stage18-demo-source-preparation/1'
MAX_RECORD=32*1024**2
FLAGS=dict(execution_authority=False,measurement_authority=False,physical_qualification_verified=False,
           namespace_freshness_verified=False,whole_campaign_admission_verified_here=False,automatic_retry_allowed=False)
_TOKEN=object()
_PHASES=WeakKeyDictionary()
_BANKS=WeakKeyDictionary()
_ORIGINS=WeakKeyDictionary()
_RECORDS=WeakKeyDictionary()


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo operator: '+message)


def _raw(value):
    data=archive.canonical(value);need(0<len(data)<=MAX_RECORD,'bounded operator metadata required');return data


def _sha(value):return hashlib.sha256(_raw(value)).hexdigest()


@dataclass(frozen=True)
class SourceLimits:
    maximum_source_bytes:int
    maximum_metadata_bytes:int
    maximum_sealed_pair_bytes:int
    maximum_vector_bytes:int
    maximum_pair_loading_ns:int
    descriptor_reserve:int

    def check(self):
        for key,value in asdict(self).items():inputs.prior._u(value,key,minimum=1)
        need(self.maximum_pair_loading_ns<=campaign.CAP_NS and self.descriptor_reserve<=1024,
             'bounded original pair lifetime/descriptor reserve required')


def _resources(value,deadline):
    need(type(value) is parallel.Resources and type(value.limits) is pool.Limits
         and type(value.cpus) is tuple and 1<=len(value.cpus)<=16
         and all(type(cpu) is int and cpu>=0 for cpu in value.cpus)
         and len(set(value.cpus))==len(value.cpus),'explicit fixed source-process resources required')
    value.limits.check()
    need(value.limits.deadline_ns==deadline,'source process deadline must equal its original cumulative cutoff')
    return dict(cpus=list(value.cpus),limits=asdict(value.limits))


def _jobs(declaration,deadline):
    expected=owned.provenance.expected_sources(declaration,deadline_ns=deadline)
    need(len(expected)==72 and [e['source_ordinal'] for e in expected]==list(range(72)),
         'all72 original chronological source specifications required')
    jobs=[]
    for e in expected:
        n=e['source_ordinal'];rate=e['nominal_offered_rate']
        # The canonical mapper supplies RELATIVE horizon_ticks and reduced
        # events-per-picosecond rates. Declaration horizon_ticks is an absolute
        # endpoint and must never be copied into ScheduleSpec's duration.
        spec=dict(schedule_id=e['schedule_id'],schedule_kind=e['schedule_kind'],namespace_id=e['namespace_id'],
            parent_namespace_id=e['parent_namespace_id'],seed_id=e['seed_id'],
            derivation_record_id='D18-DEMO-DERIVE-'+hashlib.sha256(e['namespace_id'].encode()).hexdigest(),
            master_seed_hex=e['master_seed_hex'],origin_ticks=e['origin_ticks'],horizon_ticks=e['horizon_ticks'],
            numerator_events=rate['numerator_events'],denominator_ticks=rate['denominator_ticks'],
            artifact_id=e['binary_artifact_id'],artifact_uri=f'source-{n:03d}.u64be')
        pool._spec(spec)
        jobs.append(dict(source_ordinal=n,spec=spec,maximum_count=e['maximum_offered_count']))
    return expected,jobs


class _SourcePhase:
    """One qualified-outer-owned source phase; saved records cannot create one."""
    def __init__(self,token,*,window,declaration,author_resources,verification_resources,source_limits,
                 namespace_admission_sha256):
        need(token is _TOKEN,'qualified outer source admission required; no public issuer')
        need(type(window) is campaign.Window,'same actual original campaign Window required')
        start_deadline=window.deadline('preflight');snapshot=window.snapshot()
        need(type(source_limits) is SourceLimits,'explicit bounded source-owner limits required');source_limits.check()
        archive.sha(namespace_admission_sha256,'separate qualified namespace admission')
        declaration=inputs.verify(declaration,deadline_ns=start_deadline)
        need(_sha(declaration)==snapshot['budget']['bindings']['declaration_sha256'],
             'same whole-budget frozen demo declaration required')
        author_end=window.deadline('source_author');verify_end=window.deadline('source_verify')
        author=_resources(author_resources,author_end);verify=_resources(verification_resources,verify_end)
        expected,jobs=_jobs(declaration,start_deadline)
        need(8*sum(e['maximum_offered_count'] for e in expected)<=source_limits.maximum_source_bytes,
             'whole-bank source payload ceiling exceeds frozen byte admission')
        for w,m in zip(expected[::2],expected[1::2],strict=True):
            W=w['maximum_offered_count'];M=m['maximum_offered_count']
            need(w['phase']=='warmup' and m['phase']=='measurement'
                 and all(w[k]==m[k] for k in ('block_id','context_id'))
                 and 8*(W+M)<=source_limits.maximum_sealed_pair_bytes
                 and max(16*W,8*W+16*M)<=source_limits.maximum_vector_bytes,
                 'original paired source/vector ceilings exceed explicit admission')
        self.window=window;self.declaration=declaration;self.author_resources=author_resources
        self.verification_resources=verification_resources;self.limits=source_limits
        self._expected=expected;self._jobs=jobs;self._decl_raw=_raw(declaration);self._jobs_raw=_raw(jobs)
        self._namespace=namespace_admission_sha256;self._window_raw=_raw(snapshot)
        self._window_start_raw=window._identity().raw
        self._author_end=author_end;self._verify_end=verify_end
        self._until=snapshot['campaign_deadline_monotonic_ns']
        self._pid=os.getpid();self._thread=threading.get_ident();self.used=False;self.failed=False;self.closed=False
        _ORIGINS[self]=(self._pid,self._thread)
        self._records={};self._owner=None;self._fd=None
        self.root=window.root/'sources';self.bank=self.root/'bank'
        # No source exists until the complete frozen context is durable.
        self.root.mkdir(mode=0o700)
        try:
            self._root_identity=campaign._directory(self.root.stat(follow_symlinks=False))
            self._fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            os.fsync(window._identity().fd)
            self._state_raw=_raw(self._state())
            _PHASES[self]=self._state_raw
            _RECORDS[self]=()
            self._save('preparation.json',dict(schema_version=SCHEMA,window_budget_sha256=window.budget.sha256,
                window_start_record_sha256=hashlib.sha256(self._window_start_raw).hexdigest(),
                declaration_sha256=_sha(declaration),namespace_admission_sha256=self._namespace,
                jobs_sha256=hashlib.sha256(self._jobs_raw).hexdigest(),source_count=72,
                author_resources=author,verification_resources=verify,source_limits=asdict(source_limits),**FLAGS),stage='preflight')
            self._save('declaration.json',self.declaration,stage='preflight')
            self._save('author-jobs.json',self._jobs,stage='preflight')
        except BaseException as error:
            self.failed=True
            try:self.close()
            except BaseException as cleanup:error.add_note('source preparation descriptor cleanup also failed: '+str(cleanup))
            raise

    def _state(self):
        return dict(window=id(self.window),window_sha256=hashlib.sha256(self._window_raw).hexdigest(),
            window_start_record_sha256=hashlib.sha256(self._window_start_raw).hexdigest(),
            declaration_sha256=_sha(self.declaration),jobs_sha256=_sha(self._jobs),expected_sha256=_sha(self._expected),
            author=dict(cpus=list(self.author_resources.cpus),limits=asdict(self.author_resources.limits)),
            verification=dict(cpus=list(self.verification_resources.cpus),limits=asdict(self.verification_resources.limits)),
            limits=asdict(self.limits),namespace=self._namespace,root=str(self.root),bank=str(self.bank),
            root_identity=list(self._root_identity),author_end=self._author_end,verify_end=self._verify_end,
            valid_until=self._until,pid=self._pid,thread=self._thread)

    def _identity(self):
        need(_ORIGINS.get(self)==(os.getpid(),threading.get_ident())==(self._pid,self._thread),
             'original source-phase PID/thread required')

    def _record_snapshot(self):
        return tuple((name,raw,epoch) for name,(raw,epoch) in sorted(self._records.items()))

    def _check(self,stage=None):
        self._identity();need(not self.closed and not self.failed,'original live source phase required')
        need(_PHASES.get(self)==self._state_raw==_raw(self._state()),'frozen source preparation changed')
        need(_RECORDS.get(self)==self._record_snapshot(),'original source publication inventory changed')
        end=self.window.deadline(stage) if stage else self.window.check()
        need(_raw(self.window.snapshot())==self._window_raw,'original campaign binding changed')
        need(self.window._identity().raw==self._window_start_raw,'original campaign start record changed')
        need(campaign._directory(self.root.stat(follow_symlinks=False))==self._root_identity
             ==campaign._directory(os.fstat(self._fd)),'original source preparation namespace changed')
        if self in _BANKS:
            need(campaign._directory(self.bank.stat(follow_symlinks=False))==_BANKS[self],
                 'original authored-bank directory changed')
            if 'author-complete.json' in self._records:self._bank_census()
        need(set(os.listdir(self.root))==set(self._records)|({'bank'} if self in _BANKS else set()),
             'source preparation contains an unowned publication')
        for name,(raw,epoch) in self._records.items():
            with archive.open_regular(self.root/name) as stream:
                s=os.fstat(stream.fileno())
                need(campaign._stamp(s)==epoch and stream.read(len(raw)+1)==raw
                     and campaign._stamp(os.fstat(stream.fileno()))==epoch
                     ==campaign._stamp((self.root/name).stat(follow_symlinks=False)),
                     'durable original source-phase record changed')
        if stage:self.window.deadline(stage)
        else:self.window.check()
        return end

    def _save(self,name,value,*,stage=None):
        self._check(stage);raw=_raw(value);prior=_RECORDS[self]
        fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o400,dir_fd=self._fd)
        primary=None
        try:
            data=memoryview(raw)
            while data:
                self.window.deadline(stage) if stage else self.window.check()
                n=os.write(fd,data);need(n>0,'short source-phase publication');data=data[n:]
            os.fchmod(fd,0o400);os.fsync(fd)
        except BaseException as error:primary=error;raise
        finally:campaign._close(fd,primary)
        os.fsync(self._fd)
        with archive.open_regular(self.root/name) as stream:
            epoch=campaign._stamp(os.fstat(stream.fileno()))
            need(stream.read(len(raw)+1)==raw and campaign._stamp(os.fstat(stream.fileno()))==epoch,
                 'source-phase publication readback failed')
        need(_RECORDS.get(self)==prior==self._record_snapshot(),'original source inventory changed during publication')
        self._records[name]=(raw,epoch);_RECORDS[self]=self._record_snapshot();self._check(stage)

    def _original_records(self,result):
        rows=result['results']
        need(type(rows) is list and len(rows)==72
             and [row['source_ordinal'] for row in rows]==list(range(72)),'complete unique chronological authored bank required')
        records=[]
        for e,row in zip(self._expected,rows,strict=True):
            need(set(row)=={'source_ordinal','offered_count','binary','envelope','derivation'},'exact authored source row required')
            n=e['source_ordinal']
            for kind,suffix in [('binary','.u64be'),('envelope','-schedule.json'),('derivation','-derivation.json')]:
                need(row[kind]['path']==str(self.bank/f'source-{n:03d}{suffix}'),'original authored file escaped frozen bank')
            records.append(dict(row,**{k:e[k] for k in ('block_id','context_id','phase')}))
        self._bank_census()
        return records

    def _bank_census(self):
        expected={f'source-{n:03d}{suffix}' for n in range(72)
                  for suffix in ('.u64be','-schedule.json','-derivation.json')}
        actual=set()
        with os.scandir(self.bank) as entries:
            for entry in entries:
                need(entry.name in expected and entry.name not in actual,'unowned original-bank entry')
                actual.add(entry.name)
        need(actual==expected,'complete216-file original bank required')

    @contextmanager
    def open(self):
        self._identity();need(not self.used,'source preparation consumed; no retry or adoption');self.used=True
        bank_context=None;entered=False;primary=None;stage='source_author'
        try:
            self._check('source_author');self.bank.mkdir(mode=0o700)
            _BANKS[self]=campaign._directory(self.bank.stat(follow_symlinks=False));os.fsync(self._fd)
            self._save('author-attempt.json',dict(schema_version=SCHEMA,jobs_sha256=_sha(self._jobs),
                author_deadline_monotonic_ns=self._author_end,verification_deadline_monotonic_ns=self._verify_end,
                started_monotonic_ns=time.monotonic_ns(),**FLAGS),stage='source_author')
            result=pool.execute('AUTHOR_SCHEDULES',self._jobs,cpus=self.author_resources.cpus,
                limits=self.author_resources.limits,directory=self.bank)
            result=pool.parse(pool.canonical(result))
            self._check('source_author');records=self._original_records(result)
            self._save('author-complete.json',dict(schema_version=SCHEMA,authored=records,actual_process_observation=result,
                source_generation_performed_here=True,completed_monotonic_ns=time.monotonic_ns(),**FLAGS),stage='source_author')
            # The actual factory anchors all 216 originals BEFORE its single
            # accepted replay and owns them through the downstream context.
            stage='source_verify';self._check(stage)
            bank_context=owned.verified_bank(declaration=self.declaration,records=records,**asdict(self.limits),
                verification_deadline_ns=self._verify_end,valid_until_ns=self._until,
                verification_resources=self.verification_resources)
            self._owner=bank_context.__enter__();entered=True
            self._owner._check();proof=self._owner.proof()
            need(proof['declaration_sha256']==_sha(self.declaration) and proof['source_count']==72
                 and proof['valid_until_monotonic_ns']==self._until,'actual live bank differs from original programme')
            self._save('verified-bank.json',dict(schema_version=SCHEMA,proof=proof,
                report=archive.parse_json(self._owner.report()),
                actual_verification_process_observation=archive.parse_json(self._owner.verification_observation()),
                completed_monotonic_ns=time.monotonic_ns(),**FLAGS),stage='source_verify')
            self._check('source_verify');stage=None;yield self._owner
            self._owner._check();self._check()
        except BaseException as error:
            try:
                self._save('failure.json',dict(schema_version=SCHEMA,failure=str(error)[:4096],
                    observed_cleanup=pool.parse(pool.canonical(getattr(error,'audit',None))),**FLAGS),stage=stage)
            except BaseException as publication:error.add_note('source failure record also failed: '+str(publication))
            self.failed=True;primary=error;raise
        finally:
            cleanup_error=None
            if entered:
                try:bank_context.__exit__(None,None,None)
                except BaseException as cleanup:
                    self.failed=True
                    if primary is None:cleanup_error=cleanup
                    else:primary.add_note('original source bank cleanup also failed: '+str(cleanup))
            if entered and primary is None and cleanup_error is None:
                try:
                    need(self._owner._closed and not self._owner._held and self._owner._active is None,
                         'actual original source owner did not close completely')
                    owned.sealed._check_originals(self._owner._originals)
                    self._save('bank-closed.json',dict(schema_version=SCHEMA,source_bank_report_sha256=self._owner._report_sha,
                        source_count=72,actual_source_owner_closed=True,completed_monotonic_ns=time.monotonic_ns(),**FLAGS))
                except BaseException as cleanup:self.failed=True;cleanup_error=cleanup
            try:self.close()
            except BaseException as cleanup:
                self.failed=True
                if primary is None and cleanup_error is None:cleanup_error=cleanup
                elif primary is None:cleanup_error.add_note('source-phase descriptor cleanup also failed: '+str(cleanup))
                else:primary.add_note('source-phase descriptor cleanup also failed: '+str(cleanup))
            if cleanup_error is not None:raise cleanup_error

    def close(self):
        self._identity()
        if self.closed:return
        self.closed=True
        if self._fd is not None:
            fd=self._fd;self._fd=None;os.close(fd)
