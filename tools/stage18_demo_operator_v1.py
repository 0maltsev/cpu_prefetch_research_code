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
import copy
from dataclasses import asdict,dataclass
import hashlib
import os
from pathlib import Path
import threading
import time
from weakref import WeakKeyDictionary

import stage18_demo_campaign_budget_v1 as campaign
import stage18_demo_input_v1 as inputs
import stage18_demo_isolation_v1 as isolation
import stage18_demo_retained_compaction_v1 as compaction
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
                 namespace_admission_sha256,retained_bank=None):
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
        if retained_bank is not None:
            from stage18_demo_retained_sources_v1 import RetainedBank
            need(type(retained_bank) is RetainedBank,'actual verified retained source bank required')
            retained_bank.check(start_deadline)
        self.retained_bank=retained_bank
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
            root_identity=list(self._root_identity),retained_owner=id(self.retained_bank),author_end=self._author_end,verify_end=self._verify_end,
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
            if self.retained_bank is None:
                result=pool.execute('AUTHOR_SCHEDULES',self._jobs,cpus=self.author_resources.cpus,
                    limits=self.author_resources.limits,directory=self.bank)
            else:
                result=self.retained_bank.copy_into(self.bank,deadline_ns=self._author_end)
            result=pool.parse(pool.canonical(result))
            self._check('source_author');records=self._original_records(result)
            self._save('author-complete.json',dict(schema_version=SCHEMA,authored=records,actual_process_observation=result,
                source_generation_performed_here=self.retained_bank is None,
                completed_monotonic_ns=time.monotonic_ns(),**FLAGS),stage='source_author')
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


_REQUEST_ROOT=Path(__file__).resolve().parents[1]
_REQUEST_ANCESTRY=(
    ('config/stage17/d310-s180-blueprint-v1.json',228428,
     'e95183365023a06b9da0d6cdff042bce556b9eb60c701dfb0f9e6df6ca22685c'),
    ('config/stage17/d386-s180-retained-sizing-v1.json',3099778,
     'd31e18b66a111e6b36677bea5bd9f7fbd3c287a9c86872d97b3f838b844b1777'),
)
_OLD_REQUEST_CGROUP='/sys/fs/cgroup/cpu-prefetch-recovery-s180-12.service/reserved'
_REQUEST_CPUSET_FILES=('cpuset.cpus','cpuset.cpus.effective','cpuset.cpus.exclusive',
                       'cpuset.cpus.partition','cpuset.mems.effective')


def _request_original(binding,deadline):
    relative,size,digest=binding;path=_REQUEST_ROOT/relative
    inputs.prior.policy._before(deadline)
    with archive.open_regular(path) as stream:
        before=campaign._stamp(os.fstat(stream.fileno()))
        need(before[6]==size,'request ancestry file extent differs')
        raw=stream.read(size+1)
        need(campaign._stamp(os.fstat(stream.fileno()))==before
             ==campaign._stamp(path.stat(follow_symlinks=False)), 'request ancestry file epoch changed')
    need(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'request ancestry physical hash differs')
    result=archive.parse_json(raw);inputs.prior.policy._before(deadline)
    return result


def _request_monitoring(original):
    monitoring=copy.deepcopy(original);seen=set();monitors=0
    paths={_OLD_REQUEST_CGROUP+'/'+name:str(isolation.CG/name) for name in _REQUEST_CPUSET_FILES}
    for source in monitoring['environment_sources']:
        path=source['path']
        need(type(path) is str,'request environment path must be text')
        if path.startswith('/sys/fs/cgroup'):
            need(path in paths and path not in seen,'unknown or repeated historical request scope path')
            seen.add(path);source['path']=paths[path]
        if path==compaction.PATH:
            need(archive.canonical(source)==archive.canonical(compaction.PLAN),
                 'request ancestry D482 monitor differs')
            source.clear();source.update(copy.deepcopy(compaction.PLAN));monitors+=1
    need(seen==set(paths),'all five inherited cpuset monitor paths required')
    need(monitors==1,'exactly one accepted D482 monitor required')
    return monitoring


def compile_requests(declaration,*,declared_prestate,deadline_ns):
    """Compile requested controls from pinned D310/D386 and one demo declaration.

    Pure metadata/file verification only: inherited geometry, page sizes and
    caller-supplied H0 MSR words are REQUESTED, never observed hardware facts.
    No source generation, namespace reservation, launch or admission is issued.
    Returned JSON copies share no mutable inputs or ancestry objects.
    """
    try:
        verified=inputs.verify(declaration,deadline_ns=deadline_ns)
        need(type(declared_prestate) is list and len(declared_prestate)==3,
             'explicit CPU0/1/8 declared H0 prestate required')
        prestate=[]
        for expected,row in zip((0,1,8),declared_prestate,strict=True):
            need(type(row) is dict and set(row)=={'cpu','value'},'exact declared prestate fields required')
            cpu=archive.uint(row['cpu'],'declared prestate CPU');value=archive.uint(row['value'],'declared MSR word')
            need(cpu==expected and value&15==0,'ordered CPU0/1/8 prestate with H0 bits required')
            prestate.append(dict(cpu=cpu,value=value))
        blueprint,sizing=(_request_original(binding,deadline_ns) for binding in _REQUEST_ANCESTRY)
        need(archive.canonical(sizing['blueprint'])==archive.canonical(blueprint),
             'D386 embedded blueprint differs from pinned D310')
        rows=blueprint['captures'];entries=sizing['captures']
        need(len(rows)==len(entries)==180,'complete inherited180-cell request controls required')
        by_cell={};contexts={}
        for row in rows:
            cell=row['cell_ordinal'];ordinal=row['execution_ordinal']
            need(cell not in by_cell and type(ordinal) is int and 0<=ordinal<180,
                 'unique inherited cell/order required')
            entry=entries[ordinal]
            need(entry['cell_ordinal']==cell and entry['execution_ordinal']==ordinal,
                 'D386 controls and inherited cell differ')
            by_cell[cell]=entry
            key=(row['placement'],row['working_set_class'])
            context=dict(requested_geometry=row['requested_geometry'],r2_distance=dict(
                cache_lines=row['distance']['d2_cache_lines'],calibration_sha256=blueprint['calibration_freeze']['sha256']))
            need(key not in contexts or contexts[key]==context,'inherited context geometry/distance differs')
            contexts[key]=context
        need(set(by_cell)==set(range(180)) and len(contexts)==6,'exact inherited cells/six contexts required')
        context_requests=[];capture_requests=[]
        for row in verified['shared_contexts']:
            context_requests.append(dict(shared_context_ordinal=row['shared_context_ordinal'],
                **copy.deepcopy(contexts[row['placement'],row['working_set_class']])))
        for row in verified['captures']:
            inputs.prior.policy._before(deadline_ns)
            original=by_cell[row['cell_ordinal']];resources=copy.deepcopy(original['resources'])
            stacks=[resources['controller_stack'],*resources['workers'].values()]
            for stack in stacks:
                need(set(stack)=={'bytes','owner_cpu','requested_node','verified_base_page_bytes'},
                     'exact inherited requested stack fields required')
                stack['requested_base_page_bytes']=stack.pop('verified_base_page_bytes')
            phases=[];capacities=[]
            for window,phase in zip(row['native_phase_windows'],original['phases'],strict=True):
                ceiling=window['count_ceiling']
                phases.append(dict(producer_attempt_limit=ceiling,consumer_poll_limit=phase['consumer_poll_limit'],
                                   drain_duration_ticks=phase['drain_duration_ticks']))
                capacities.append(dict(producer_primary_rows=ceiling,consumer_primary_rows=ceiling))
            resources['phase_capacity']=capacities
            hardware=dict(identity=copy.deepcopy(sizing['hardware']['identity']),declared_prestate=copy.deepcopy(prestate),
                          software_prefetch_mapping_id=sizing['hardware']['software_prefetch_mapping_id'])
            capture_requests.append(dict(execution_ordinal=row['execution_ordinal'],resources=resources,
                monitoring=_request_monitoring(original['monitoring']),hardware=hardware,phases=phases,
                barrier_poll_limit=original['execution_budget']['barrier_poll_limit']))
        frozen=owned.layouts._metadata(dict(contexts=context_requests,captures=capture_requests),deadline_ns)
        inputs.prior.policy._before(deadline_ns)
        return frozen['contexts'],frozen['captures']
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:
        raise Error('Stage18 demo request compilation: '+str(error)) from error
