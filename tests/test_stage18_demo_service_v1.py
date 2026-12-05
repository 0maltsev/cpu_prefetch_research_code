"""SOFTWARE orchestration: real Window/files, explicit source/physical doubles.

No schedules are generated, native production grant is sent, or OS controls
changed. Native IPC/qualification/custody components have their separate tests;
these cases check the fixed outer's ordering and ownership across their APIs.
Q15 construction, dispatch and proof are SOFTWARE doubles; completed() is the
real public method and distinguishes its live result from the terminal receipt.
"""
from contextlib import contextmanager, ExitStack
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
from unittest.mock import Mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_demo_service_v1 as service
import stage17_formal_archive_v1 as archive
import stage18_demo_campaign_budget_v1 as campaign
import stage18_demo_q15_session_v1 as physical

DIGEST='a'*64
NSHA='b'*64


def sha(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


class Fixture:
    def __init__(self,root,*,failure=None,cleanup_failure=False):
        self.root=root;self.events=[];self.failure=failure;self.cleanup_failure=cleanup_failure
        self.error=ValueError('SOFTWARE first '+str(failure));self.seen_source_error=None
        events=self.events;fixture=self
        self.declaration=dict(captures=[dict(execution_ordinal=ordinal) for ordinal in range(360)],block_inputs=[{},{}])
        allowances={key:600*10**9 for key in campaign.STAGES}
        allowances.update(clock_near=100*10**9,clock_far=100*10**9,q15=200*10**9,
                          collection=60_000*10**9,finalization=10_000*10**9)
        self.plan=dict(allowances_ns=allowances,source_pool=dict(cpus=[3],worker_address_space_bytes=512*1024**2,
            worker_cpu_seconds=30,descriptor_limit=128,broker_address_space_bytes=512*1024**2,cleanup_reserve_ns=5*10**9),
            source_limits=dict(maximum_source_bytes=8192,maximum_metadata_bytes=1024**2,maximum_sealed_pair_bytes=2048,
                maximum_vector_bytes=4096,maximum_pair_loading_ns=30*10**9,descriptor_reserve=16),
            declared_prestate=[dict(cpu=ordinal,value=0) for ordinal in (0,1,8)],capacity_policy='TIGHT_EXACT_COUNTS_V1',
            native_budgets=dict(setup_ns=10**9,source_loading_ns=10**9,worker_ns=10**9,checkpoint_ns=10**9,
                               feedback_ns=10**9,finalization_ns=10**9),sink_limits={},store_limits={},
            reader_limits=dict(resident_nodes=32_000_000),workspace_limits=dict(maximum_metadata_bytes=1024**2,
                maximum_metadata_nodes=10000,metadata_quota_bytes=2*1024**2,reserve_bytes=0),final_limits={},
            retention_limits=dict(maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=10000,
                metadata_quota_bytes=4*1024**3,reserve_bytes=0),
            analysis=dict(maximum_checkpoint_bytes=1024,maximum_original_bytes=8192,maximum_metadata_bytes=4096,
                maximum_metadata_nodes=10000,maximum_record_count=4096,maximum_schedule_payload_bytes=8192),
            finalization=dict(per_capture_ns=2*10**9,setup_ns=10**9,finish_ns=10**9,
                maximum_frame_bytes=4096,maximum_total_frame_bytes=4096*360),
            runtime=dict(plot_control_ns=10**9,native_exit_ns=2*10**9,external_exit_ns=30*10**9),
            startup_ns=100*10**9,identity=dict(session_id='SOFTWARE_SERVICE',family_id='SOFTWARE_FAMILY',namespace_id='SOFTWARE_NAMESPACE'),
            authorization=dict(issued_at_epoch_seconds=int(time.time())-1,expires_at_epoch_seconds=int(time.time())+604800))
        bindings=dict(profile_sha256=DIGEST,declaration_sha256=sha(self.declaration),source_revision_sha256='c'*64,
                      original_seven_sha256='d'*64,measured_budget_sha256='e'*64)
        budget=campaign.prepare(bindings=bindings,allowances_ns=allowances)
        import stage18_demo_clock_policy_v3 as clock_policy
        self.plan.update(clock_policy=clock_policy.contract(),clock_policy_sha256=clock_policy.CONTRACT_SHA256)
        self.profile={'_plan':self.plan,'clock_policy':clock_policy.contract(),'clock_policy_sha256':clock_policy.CONTRACT_SHA256,
            'source_mode':'FRESH_BANK_D532','declaration_sha256':sha(self.declaration)}
        class Backend:pass
        class Phase:
            def __init__(self,*args,**kwargs):
                self.closed=False
                events.append('source.prepare');assert kwargs['namespace_admission_sha256']==NSHA
                assert kwargs['retained_bank'] is None
                assert kwargs['retained_bank'] is fixture.admitted.retained_bank
            @contextmanager
            def open(self):
                events.append('source.open')
                try:
                    events.append('source.author')
                    if fixture.failure=='source-author':raise fixture.error
                    events.append('source.verify')
                    if fixture.failure=='source-verify':raise fixture.error
                    yield NS()
                except BaseException as error:
                    fixture.seen_source_error=error;events.append('source.failure');raise
                else:events.append('source.bank_closed')
                finally:self.close()
            def close(self):
                if not self.closed:
                    self.closed=True;events.append('source.close')
                    if fixture.cleanup_failure:raise OSError('SOFTWARE source cleanup')
        class Preparation:
            def __init__(self,**kwargs):
                assert kwargs['source_revision']=='c'*40
                fixture.native_source_revision=kwargs['source_revision']
                events.append('native.prepare');self._root=kwargs['output_root'];self._until=kwargs['deadline_ns'];self._output_fd=17
                self.scope=dict(scope='SOFTWARE');fixture.preparation=self
            def spawn_waiting(self,**kwargs):
                events.append('native.spawn');assert kwargs['execution_admission_sha256']=='f'*64
                fixture.waiting=Waiting();return fixture.waiting
            def close(self):events.append('native.preparation.close')
        class Waiting:
            def __init__(self):self._worker=object();self._channels=[('source',None),('checkpoint',None)];self._closed=False
            def close(self):
                if not self._closed:events.append('native.close');self._closed=True
        class Store:
            @classmethod
            def initialize(cls,root,**kwargs):events.append('store.initialize');root.mkdir();return '1'*64
            def __init__(self,*args,**kwargs):events.append('store.construct')
            def __enter__(self):
                events.append('store.open')
                if fixture.failure=='store-open':raise fixture.error
                return self
            def close(self):events.append('store.close')
        class Environment:
            def place_waiting(self,worker):events.append('native.place')
            def restore(self):events.append('environment.restore')
        class Platform:
            closed=False
            def register_worker(self,worker,**kwargs):events.append('native.register')
            def restore(self):
                events.append('platform.restore');self.closed=True
                if fixture.cleanup_failure:raise OSError('SOFTWARE restore cleanup')
        class Parent:
            def __init__(self,*args,**kwargs):
                self.role='checkpoint' if 'store' in kwargs else 'source';events.append(self.role+'.parent')
                if self.role=='checkpoint':
                    assert kwargs['maximum_retention_ns']==sum(fixture.plan['native_budgets'][key]
                        for key in ('source_loading_ns','worker_ns','checkpoint_ns','feedback_ns'))
                self.armed=False;self.lifetime=None
            def bind_platform(self,value):self.armed=True;events.append(self.role+'.arm')
            def bind_lifetime(self,value):self.lifetime=value;events.append(self.role+'.lifetime')
            def close(self):events.append(self.role+'.channel.close')
        class Session:
            def __init__(self,token,**kwargs):
                events.append('session.prepare');self.kwargs=kwargs;self.ran=False;fixture.session=self
                assert kwargs['raw_backend'] is fixture.admitted.raw_backend
                assert {key:kwargs[key] for key in fixture.plan['retention_limits']}==fixture.plan['retention_limits']
                assert len(kwargs['analysis_by_capture'])==360
                assert all(kwargs[key].armed and kwargs[key].lifetime is fixture.waiting for key in ('source_parent','checkpoint_parent'))
            def run(self):
                events.append('session.run')
                if fixture.failure=='body':raise fixture.error
                self.ran=True;fixture.waiting.close();fixture.platform.restore();return {'status':'RETAINED_PENDING_FINAL_CUSTODY'}
        class Final:
            def __init__(self,**kwargs):
                events.append('final.prepare');assert not kwargs['session'].ran;assert len(kwargs['controls_by_capture'])==360
        class Exit:
            def __init__(self,**kwargs):events.append('exit.prepare')
            def execute(self):
                events.append('exit.execute');assert fixture.session.ran and fixture.platform.closed and fixture.waiting._closed
                return dict(status='STOPPED',final_family_complete=False,controller_process_exit_verified=False)
        def q15_prepare(**kwargs):
            assert kwargs['source_revision']=='d'*40
            fixture.q15_source_revision=kwargs['source_revision']
            events.append('q15.prepare')
            completed=object.__new__(physical.CompletedQ15)
            def proof():
                events.append('q15.proof')
                if fixture.failure=='q15-proof':raise fixture.error
                return dict(q15_verified=True)
            completed.proof=proof
            prepared=object.__new__(physical.PreparedQ15)
            prepared._completion=None
            def execute(**options):
                receipt=q15_execute(**options)
                if fixture.failure!='q15-missing-completion':prepared._completion=completed
                return receipt
            prepared.execute=execute
            fixture.q15_completion=completed
            return prepared
        def q15_execute(**kwargs):
            events.append('q15.complete')
            assert kwargs['signer']==fixture.admitted.sign
            if fixture.failure=='q15':raise fixture.error
            return dict(document=dict(status='Q15_RW_VERIFIED'),execution_authority=False)
        def admit(preparation,store,q15):
            events.append('execution.admit');assert 'q15.complete' in events and 'native.spawn' not in events
            assert q15 is fixture.q15_completion and type(q15) is physical.CompletedQ15
            assert 'q15.proof' in events
            return 'f'*64
        def close_admitted():
            events.append('admission.close')
            if fixture.cleanup_failure:raise OSError('SOFTWARE admission cleanup')
        self.admitted=NS(profile=self.profile,plan=self.plan,base=NS(view=lambda:NS()),declaration=self.declaration,
            images={key:object() for key in ('cpu_prefetch_stage18_worker','cpu_prefetch_stage18_pilot_exact_tool',
                                        'cpu_prefetch_q15_clock_qualification_tool','cpu_prefetch_runner')},
            codec=object(),reference_joiner=object(),codec_owners=(object(),),budget=budget,
            namespace_admission_sha256=NSHA,profile_sha256=DIGEST,operator_revision='a'*40,native_revision='b'*40,worker_revision='c'*40,runner_revision='d'*40,
            source_revision_sha256=bindings['source_revision_sha256'],original_seven_sha256=bindings['original_seven_sha256'],
            raw_backend=Backend(),close=close_admitted,admit_execution=admit,sign=lambda path:path,q15_deadline_ns=None,retained_bank=None,
            observed_resources=dict(page_bytes=4096))
        contexts=[dict(shared_context_ordinal=ordinal,requested_geometry=dict(capacity=4,cache_line_bytes=64,base_page_bytes=4096)) for ordinal in range(12)]
        captures=[dict(execution_ordinal=ordinal,phases=[dict(producer_attempt_limit=8,consumer_poll_limit=20,drain_duration_ticks=1000)]*2) for ordinal in range(360)]
        def resources():
            return dict(controller_stack=dict(requested_base_page_bytes=4096),workers={
                key:dict(requested_base_page_bytes=4096) for key in ('producer_stack','consumer_stack')})
        family=dict(ceiling_request=dict(captures=[dict(execution_ordinal=ordinal,shared_context_ordinal=ordinal%12,
            resources=resources(),monitoring={},hardware=dict(declared_prestate=self.plan['declared_prestate'])) for ordinal in range(360)]))
        def platform_prepare(**kwargs):events.append('platform.prepare');fixture.platform=Platform();return fixture.platform
        def environment_prepare(**kwargs):events.append('environment.prepare');return Environment()
        def qualify(**kwargs):events.append('clocks');fixture.clock_args=kwargs;assert fixture.admitted.q15_deadline_ns==kwargs['deadline_ns'];return NS()
        self.components=NS(campaign=campaign,operator=NS(_TOKEN=object(),_SourcePhase=Phase,SourceLimits=lambda **options:NS(**options),
            parallel=NS(Resources=lambda cpus,limits:NS(cpus=cpus,limits=limits)),pool=NS(Limits=lambda **options:NS(**options)),
            compile_requests=lambda *arguments,**options:(contexts,captures),inputs=NS(verify=lambda declaration,**options:declaration),archive=archive),
            exact=NS(prepare=lambda **options:family,describe=lambda **options:dict(report=dict(captures=[dict(producer_attempt_limits=[3,3],
                phase_capacity=[dict(producer_primary_rows=3,consumer_primary_rows=3)]*2,expected_layout={})]*360))),
            arena=NS(compile_context=lambda *arguments,**options:NS(require_node_pattern=lambda:None)),tail=NS(compile_population=lambda *arguments,**options:NS()),
            native=NS(Preparation=Preparation,sha=sha),store=NS(Store=Store,prior=NS(base=NS(Limits=lambda **options:NS(**options)))),
            isolation=NS(EVIDENCE=root/'campaign'/'isolation',prepare=environment_prepare),
            platform=NS(monitored_family=lambda value:value,RECOVERY_SCRIPT=root/'stop.py',stop_post_script=lambda:b'SOFTWARE',
                runtime=NS(ImageBinding=lambda *arguments:NS()),hashlib=hashlib,verify_supervision=lambda **options:NS(),prepare=platform_prepare),
            clocks=NS(QUALIFICATION_NS=1800*10**9,CLEANUP_NS=60*10**9,qualify_clocks=qualify),q15=NS(prepare=q15_prepare),
            channels=NS(SourceParent=Parent,CheckpointParent=Parent),
            driver=NS(RECOVERY_NS=60*10**9,EXIT_RESERVE_NS=600*10**9,_TOKEN=object(),Session=Session,
                cycle=NS(joined=NS(Limits=lambda **options:NS(**options),encoded=NS(live=NS(reader=NS(Limits=lambda **options:NS(**options))))))),
            final=NS(Preparation=Final,capture=NS(Limits=lambda **options:NS(**options))),exit=NS(Preparation=Exit),reconcile=NS(NativeReconciler=Backend))
        def authenticate(digest,action):events.append('authenticate');assert digest==DIGEST;return self.profile
        def preflight(profile,deadline_ns):events.append('preflight');return self.admitted
        self.admission=NS(authenticate=authenticate,preflight=preflight)

    @contextmanager
    def patched(self):
        with patch.object(service,'_load_admission',return_value=self.admission),patch.object(service,'_activate_source'),patch.object(service,'_components',return_value=self.components):yield


class ServiceTests(unittest.TestCase):
    def setUp(self):
        actual=campaign._ancestor_info
        def ancestor(path):
            info=actual(path)
            if str(path) in ('/','/tmp','/home') and info.st_uid==65534:
                return NS(st_uid=0,st_mode=info.st_mode)
            return info
        guard=patch.object(campaign,'_ancestor_info',side_effect=ancestor)
        guard.start();self.addCleanup(guard.stop)

    def fixture(self,**kwargs):
        temporary=tempfile.TemporaryDirectory(prefix='stage18-service-SOFTWARE-');self.addCleanup(temporary.cleanup)
        return Fixture(Path(temporary.name),**kwargs)

    @contextmanager
    def actual_store_admission(self,fixture,*,before_admission=None):
        """Real custody/open/lease and execution admission; physical/codec doubles.

        No native child or hardware action occurs. Only codec profile identity,
        admission's separately tested outer trust guard, signer and physical
        owners are doubled. Store construction, opening, scope verification,
        inventory, locking, closing and admission publication remain real.
        """
        import stage18_demo_service_admission_v1 as admission
        import stage18_demo_native_process_v1 as native
        import stage18_demo_store_v1 as custody
        base=custody.prior.base
        fixture.components.store=custody
        fixture.plan['store_limits']=dict(quota_bytes=32*1024**2,reserve_bytes=0,
            max_object_bytes=8*1024**2,max_original_bytes=16*1024**2,
            max_files=256,max_metadata_bytes=256*1024,max_metadata_nodes=50000)
        # Match the native/public scope grammar, with the actual Window values.
        original=fixture.components.native.Preparation
        class Preparation(original):
            def __init__(self,**kwargs):
                super().__init__(**kwargs)
                window=kwargs['window']
                self.scope=dict(session_id='SOFTWARE_SERVICE',declaration_sha256='1'*64,
                    exact_request_sha256='2'*64,program_scope_sha256='3'*64,source_bank_report_sha256='4'*64,
                    window_start_monotonic_ns=window['start_monotonic_ns'],
                    window_end_monotonic_ns=window['end_monotonic_ns'])
                self._program={'SOFTWARE_PROGRAM_DOUBLE':True}
        fixture.components.native.Preparation=Preparation
        original_q15=fixture.components.q15.prepare
        def q15_prepare(**kwargs):
            prepared=original_q15(**kwargs)
            completed=fixture.q15_completion
            completed.prepared=NS(owner=NS(owner={'binding_scope':fixture.preparation.scope}))
            def proof():
                fixture.events.append('q15.proof')
                return dict(q15_verified=True,clock_proof=dict(clock_policy=fixture.profile['clock_policy']))
            completed.proof=proof
            return prepared
        fixture.components.q15.prepare=q15_prepare
        owner=object.__new__(admission.Prepared);owner.__dict__.update(vars(fixture.admitted))
        owner._guard=Mock();owner.execution_used=False;owner.trust={'SOFTWARE_TRUST_DOUBLE':True}
        fixture.admitted=owner
        def admit(preparation,store,q15):
            fixture.actual_store=store;fixture.events.append('execution.admit')
            if before_admission is not None:before_admission(store)
            return admission.Prepared.admit_execution(owner,preparation,store,q15)
        owner.admit_execution=admit
        # The waiting-child double accepts the actual digest, without launching.
        def spawn(**kwargs):
            self.assertEqual(kwargs['execution_admission_sha256'],
                hashlib.sha256((fixture.root/'campaign/execution-admission.json').read_bytes()).hexdigest())
            fixture.events.append('native.spawn')
            fixture.waiting=NS(_worker=object(),_channels=[('source',None),('checkpoint',None)],_closed=False)
            def close():fixture.waiting._closed=True
            fixture.waiting.close=close
            return fixture.waiting
        Preparation.spawn_waiting=lambda self,**kwargs:spawn(**kwargs)
        with ExitStack() as patches:
            patches.enter_context(patch.object(base,'_profile',return_value={'SOFTWARE_CODEC_PROFILE_DOUBLE':True}))
            patches.enter_context(patch.object(native,'Preparation',Preparation))
            patches.enter_context(patch.object(admission,'CAMPAIGN',fixture.root/'campaign'))
            signer=patches.enter_context(patch.object(admission,'_signed'))
            yield owner,signer

    def test_real_store_opens_before_actual_execution_admission_and_closes_after_completion(self):
        fixture=self.fixture()
        with self.actual_store_admission(fixture) as (owner,signer),fixture.patched():
            result=service.execute('run',DIGEST)
        self.assertEqual(result['status'],'STOPPED')
        record=json.loads((fixture.root/'campaign/execution-admission.json').read_bytes())
        self.assertEqual(record['binding_scope'],fixture.preparation.scope)
        self.assertEqual(record['store_scope_sha256'],fixture.actual_store.scope_sha256)
        self.assertFalse(record['automatic_retry_allowed']);self.assertTrue(owner.execution_used)
        self.assertIsNone(fixture.actual_store.fd);self.assertIsNone(fixture.actual_store._lock)
        self.assertFalse(fixture.actual_store.failed);signer.assert_called_once()
        self.assertLess(fixture.events.index('execution.admit'),fixture.events.index('native.spawn'))

    def test_actual_admission_rejects_closed_store_without_publication_or_spawn(self):
        import stage18_pilot_store_v1 as base
        fixture=self.fixture()
        with self.actual_store_admission(fixture,before_admission=lambda store:store.close()) as (owner,signer),\
             fixture.patched(),self.assertRaisesRegex(base.Error,'closed/failed store'):
            service.execute('run',DIGEST)
        self.assertTrue(owner.execution_used);signer.assert_not_called()
        self.assertFalse((fixture.root/'campaign/execution-admission.json').exists())
        self.assertNotIn('native.spawn',fixture.events);self.assertIn('platform.restore',fixture.events)

    def test_failed_frozen_context_stops_before_hardware_or_collection(self):
        fixture = self.fixture()
        checked = []
        def compile_context(declaration, *, shared_context_ordinal, **kwargs):
            def require_node_pattern():
                checked.append(shared_context_ordinal)
                if shared_context_ordinal == 3:
                    raise ValueError('frozen context 3')
            return NS(require_node_pattern=require_node_pattern)
        fixture.components.arena.compile_context = compile_context
        with fixture.patched(), self.assertRaisesRegex(ValueError, 'frozen context 3'):
            service.execute('run', DIGEST)
        self.assertEqual(checked, [0, 1, 2, 3])
        self.assertIn('source.close', fixture.events)
        for event in ('store.construct', 'environment.prepare', 'clocks', 'q15.prepare', 'native.spawn'):
            self.assertNotIn(event, fixture.events)

    def test_store_open_failure_closes_before_any_platform_qualification_or_spawn(self):
        fixture=self.fixture(failure='store-open')
        with fixture.patched(),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error);self.assertIn('store.close',fixture.events)
        for event in ('environment.prepare','platform.prepare','clocks','q15.prepare','execution.admit','native.spawn'):
            self.assertNotIn(event,fixture.events)

    def test_complete_order_uses_original_window_real_native_backend_and_final_preparations_before_run(self):
        fixture=self.fixture()
        with fixture.patched():result=service.execute('run',DIGEST)
        self.assertEqual(result['status'],'STOPPED');events=fixture.events
        for earlier,later in (('authenticate','preflight'),('q15.complete','execution.admit'),('execution.admit','native.spawn'),
                              ('store.construct','store.open'),('store.open','environment.prepare'),
                              ('native.register','source.arm'),('checkpoint.lifetime','session.prepare'),
                              ('session.prepare','final.prepare'),('final.prepare','exit.prepare'),('exit.prepare','session.run'),
                              ('session.run','exit.execute'),('exit.execute','store.close'),('exit.execute','source.close'),('source.close','admission.close')):
            self.assertLess(events.index(earlier),events.index(later),(earlier,later,events))
        start=json.loads((fixture.root/'campaign/start.json').read_bytes())
        self.assertEqual(start['end_monotonic_ns']-start['started_monotonic_ns'],campaign.CAP_NS)
        self.assertEqual(events.count('execution.admit'),1);self.assertEqual(events.count('native.spawn'),1)

    def test_successor14_authors_and_verifies_fresh_sources_once_before_native_preparation(self):
        fixture=self.fixture()
        with fixture.patched():result=service.execute('run',DIGEST)
        self.assertEqual(service.PACKAGE,'/opt/cpu-prefetch-stage18-demo-14')
        self.assertIsNone(fixture.admitted.retained_bank)
        self.assertEqual(result['status'],'STOPPED')
        for event in ('source.prepare','source.author','source.verify','source.close','admission.close'):
            self.assertEqual(fixture.events.count(event),1,event)
        for earlier,later in (('preflight','source.prepare'),('source.author','source.verify'),
                              ('source.verify','native.prepare')):
            self.assertLess(fixture.events.index(earlier),fixture.events.index(later))

    def test_fresh_source_author_failure_closes_without_verify_native_or_retry(self):
        fixture=self.fixture(failure='source-author')
        with fixture.patched(),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error)
        self.assertIs(fixture.seen_source_error,fixture.error)
        self.assertEqual(fixture.events.count('source.author'),1)
        self.assertEqual(fixture.events.count('source.close'),1)
        self.assertEqual(fixture.events[-1],'admission.close')
        for event in ('source.verify','native.prepare','store.construct','environment.prepare',
                      'clocks','q15.prepare','execution.admit','native.spawn'):
            self.assertNotIn(event,fixture.events)

    def test_fresh_source_verification_failure_closes_without_native_or_retry(self):
        fixture=self.fixture(failure='source-verify')
        with fixture.patched(),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error)
        self.assertIs(fixture.seen_source_error,fixture.error)
        for event in ('source.author','source.verify','source.close','admission.close'):
            self.assertEqual(fixture.events.count(event),1,event)
        for event in ('native.prepare','store.construct','environment.prepare','clocks',
                      'q15.prepare','execution.admit','native.spawn','source.bank_closed'):
            self.assertNotIn(event,fixture.events)

    def test_fresh_source_profile_or_retained_bank_mismatch_rejects_before_window(self):
        for action in ('check','run'):
            for change in ('mode-missing','mode-retained','declaration-missing','declaration-mismatch',
                           'retained-bank'):
                with self.subTest(action=action,change=change):
                    fixture=self.fixture()
                    if change=='mode-missing':del fixture.profile['source_mode']
                    elif change=='mode-retained':fixture.profile['source_mode']='RETAINED_BANK_D507'
                    elif change=='declaration-missing':del fixture.profile['declaration_sha256']
                    elif change=='declaration-mismatch':fixture.profile['declaration_sha256']='f'*64
                    else:fixture.admitted.retained_bank=object()
                    with fixture.patched(),self.assertRaises(service.Error):
                        service.execute(action,DIGEST)
                    self.assertFalse((fixture.root/'campaign').exists())
                    self.assertEqual(fixture.events,['authenticate','preflight','admission.close'])

    def test_checkpoint_retention_composes_source_worker_checkpoint_feedback_540_seconds(self):
        fixture=self.fixture()
        fixture.plan['native_budgets'].update(source_loading_ns=20*10**9,worker_ns=100*10**9,
            checkpoint_ns=400*10**9,feedback_ns=20*10**9)
        fixture.plan['allowances_ns']['collection']=200000*10**9
        fixture.plan['source_limits']['maximum_pair_loading_ns']=540*10**9
        fixture.admitted.budget=campaign.prepare(bindings=fixture.admitted.budget.snapshot()['bindings'],
            allowances_ns=fixture.plan['allowances_ns'])
        captured=[]
        original=fixture.components.channels.CheckpointParent
        def checkpoint_parent(*args,**kwargs):
            captured.append(dict(kwargs))
            parent=object.__new__(original)
            parent.role='checkpoint';parent.armed=False;parent.lifetime=None
            fixture.events.append('checkpoint.parent')
            return parent
        fixture.components.channels.CheckpointParent=checkpoint_parent
        with fixture.patched():result=service.execute('run',DIGEST)
        self.assertEqual(result['status'],'STOPPED')
        self.assertEqual(len(captured),1)
        self.assertEqual(captured[0]['maximum_retention_ns'],540*10**9)
        self.assertEqual(fixture.plan['native_budgets']['source_loading_ns'],20*10**9)
        self.assertEqual(fixture.events.count('native.spawn'),1)

    def test_q15_uses_qualified_runner_while_native_preparation_uses_publication_worker(self):
        fixture=self.fixture()
        with fixture.patched():service.execute('run',DIGEST)
        self.assertEqual(fixture.q15_source_revision,fixture.admitted.runner_revision)
        self.assertEqual(fixture.native_source_revision,fixture.admitted.worker_revision)
        self.assertEqual(len({fixture.q15_source_revision,fixture.native_source_revision,
                              fixture.admitted.native_revision}),3)

    def test_missing_runner_revision_rejects_before_window_or_source_permission(self):
        fixture=self.fixture();del fixture.admitted.runner_revision
        with fixture.patched(),self.assertRaisesRegex(service.Error,'complete actual admission'):
            service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists())
        for event in ('source.prepare','native.prepare','q15.prepare'):
            self.assertNotIn(event,fixture.events)
        self.assertEqual(fixture.events[-1],'admission.close')

    def test_shared_q15_end_is_not_the_near_cutoff_and_preserves_original_remaining_allowances(self):
        fixture=self.fixture()
        with fixture.patched():service.execute('run',DIGEST)
        args=fixture.clock_args;plan=fixture.plan
        self.assertLess(args['near_deadline_ns'],args['far_deadline_ns']);self.assertLess(args['far_deadline_ns'],args['deadline_ns'])
        self.assertGreaterEqual(args['deadline_ns']-args['far_deadline_ns'],plan['allowances_ns']['q15'])
        self.assertEqual(fixture.admitted.q15_deadline_ns,args['deadline_ns'])

    def test_qualification_failure_restores_without_fork_or_execution_admission(self):
        fixture=self.fixture(failure='q15')
        with fixture.patched(),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error);self.assertNotIn('native.spawn',fixture.events)
        self.assertNotIn('execution.admit',fixture.events);self.assertIn('platform.restore',fixture.events)
        self.assertIs(fixture.seen_source_error,fixture.error);self.assertNotIn('source.bank_closed',fixture.events)

    def test_completion_proof_failure_restores_without_admission_or_spawn(self):
        fixture=self.fixture(failure='q15-proof')
        with fixture.patched(),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error)
        self.assertIn('q15.complete',fixture.events);self.assertIn('q15.proof',fixture.events)
        self.assertNotIn('execution.admit',fixture.events);self.assertNotIn('native.spawn',fixture.events)
        self.assertIn('platform.restore',fixture.events)

    def test_receipt_without_live_completion_never_admits_or_spawns(self):
        fixture=self.fixture(failure='q15-missing-completion')
        with fixture.patched(),self.assertRaisesRegex(physical.SessionError,'actual successful owned Q15 required'):
            service.execute('run',DIGEST)
        self.assertIn('q15.complete',fixture.events)
        self.assertNotIn('execution.admit',fixture.events);self.assertNotIn('native.spawn',fixture.events)
        self.assertIn('platform.restore',fixture.events)

    def test_first_body_failure_survives_restoration_source_and_admission_cleanup_failures(self):
        fixture=self.fixture(failure='body',cleanup_failure=True)
        with fixture.patched(),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error);self.assertTrue(fixture.waiting._closed)
        self.assertIs(fixture.seen_source_error,fixture.error);self.assertIn('admission.close',fixture.events)
        self.assertNotIn('exit.execute',fixture.events);self.assertNotIn('source.bank_closed',fixture.events)
        self.assertTrue(any('restore cleanup' in note for note in fixture.error.__notes__))
        self.assertTrue(any('source cleanup' in note for note in fixture.error.__notes__))
        self.assertTrue(any('admission cleanup' in note for note in fixture.error.__notes__))

    def test_repeated_cleanup_signal_cannot_skip_native_restore_or_replace_body_failure(self):
        fixture=self.fixture(failure='body');original=signal.getsignal(signal.SIGTERM)
        original_close=fixture.components.store.Store.close
        def store_close(self):os.kill(os.getpid(),signal.SIGTERM);original_close(self)
        with fixture.patched(),patch.object(fixture.components.store.Store,'close',store_close),self.assertRaises(ValueError) as caught:service.execute('run',DIGEST)
        self.assertIs(caught.exception,fixture.error);self.assertTrue(fixture.waiting._closed);self.assertTrue(fixture.platform.closed)
        self.assertIs(signal.getsignal(signal.SIGTERM),original)

    def test_first_signal_remains_primary_when_repeated_during_body_unwind(self):
        fixture=self.fixture();original=signal.getsignal(signal.SIGTERM)
        def interrupted_run(self):
            try:os.kill(os.getpid(),signal.SIGTERM)
            finally:os.kill(os.getpid(),signal.SIGHUP)
        with fixture.patched(),patch.object(fixture.components.driver.Session,'run',interrupted_run),self.assertRaises(service.Error) as caught:
            service.execute('run',DIGEST)
        self.assertIn('signal '+str(signal.SIGTERM),str(caught.exception))
        self.assertTrue(any(str(signal.SIGHUP) in note for note in caught.exception.__notes__))
        self.assertTrue(fixture.waiting._closed);self.assertTrue(fixture.platform.closed)
        self.assertIs(fixture.seen_source_error,caught.exception)
        self.assertIs(signal.getsignal(signal.SIGTERM),original)

    def test_unauthenticated_or_incomplete_admission_never_constructs_window(self):
        fixture=self.fixture();fixture.admission.authenticate=lambda *arguments:(unused for unused in ()).throw(ValueError('SOFTWARE unauthenticated'))
        with fixture.patched(),self.assertRaisesRegex(ValueError,'unauthenticated'):service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists());self.assertNotIn('preflight',fixture.events)
        fixture=self.fixture();fixture.admitted.retained_bank=object()
        with fixture.patched(),self.assertRaisesRegex(service.Error,'fresh source generation'):
            service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists());self.assertNotIn('source.prepare',fixture.events)
        fixture=self.fixture();fixture.admitted.raw_backend=None
        with fixture.patched(),self.assertRaisesRegex(service.Error,'native reconciler'):service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists());self.assertEqual(fixture.events[-1],'admission.close')
        fixture=self.fixture();del fixture.admitted.close
        with fixture.patched(),self.assertRaisesRegex(service.Error,'complete actual admission') as caught:
            service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists())
        self.assertTrue(any('admission owner close' in note for note in caught.exception.__notes__))
        fixture=self.fixture();fixture.plan['source_limits']['maximum_pair_loading_ns']=2*10**9
        with fixture.patched(),self.assertRaisesRegex(service.Error,'source-pair lifetime'):
            service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists())

    def test_check_authenticates_and_closes_without_window_or_source_permission_consumption(self):
        fixture=self.fixture()
        with fixture.patched():result=service.execute('check',DIGEST)
        self.assertFalse(result['operational_window_started']);self.assertFalse((fixture.root/'campaign').exists())
        self.assertEqual(fixture.events,['authenticate','preflight','admission.close'])

    def test_complete_component_imports_precede_supervised_preflight(self):
        fixture=self.fixture()
        def components():
            fixture.events.append('complete.components')
            return fixture.components
        with fixture.patched(),patch.object(service,'_components',side_effect=components):
            service.execute('check',DIGEST)
        self.assertEqual(fixture.events,['authenticate','complete.components','preflight','admission.close'])

    def test_cold_reference_join_is_in_the_original_recovery_import_closure(self):
        code="import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]+'/tools');import stage18_demo_service_v1 as service;service.SOURCE=sys.argv[1];components=service._components();assert components.reference_join is sys.modules['stage18_reference_join_v1'];before=set(components.platform._dependency_sources());from stage18_reference_join_v1 import ReferenceJoiner;assert set(components.platform._dependency_sources())==before"
        result=subprocess.run([sys.executable,'-B','-c',code,str(ROOT)],capture_output=True,timeout=10)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_expired_epoch_authority_stops_before_window_and_sources(self):
        fixture=self.fixture();fixture.plan['authorization']['expires_at_epoch_seconds']=int(time.time())+323120
        with fixture.patched(),self.assertRaisesRegex(ValueError,'original four-day window'):
            service.execute('run',DIGEST)
        self.assertFalse((fixture.root/'campaign').exists())
        self.assertNotIn('source.author',fixture.events)

    def test_exit_authenticates_but_does_not_replay_preflight_or_start_any_window(self):
        fixture=self.fixture();fixture.components.exit.observe=lambda **options:dict(status='EXIT_CHECKED',**options)
        with fixture.patched():result=service.execute('exit',DIGEST)
        self.assertEqual(result['operator_profile_sha256'],DIGEST);self.assertEqual(fixture.events,['authenticate'])

    def test_working_directory_and_pythonpath_cannot_shadow_cli_stdlib(self):
        with tempfile.TemporaryDirectory(prefix='service-shadow-SOFTWARE-') as name:
            for module in ('json','argparse'):(Path(name)/(module+'.py')).write_text("raise RuntimeError('SOFTWARE SHADOW EXECUTED')\n")
            result=subprocess.run([sys.executable,'-B',str(ROOT/'tools/stage18_demo_service_v1.py'),'--help'],cwd=name,
                env=dict(os.environ,PYTHONPATH=name,PYTHONDONTWRITEBYTECODE='1'),capture_output=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr);self.assertNotIn(b'SHADOW EXECUTED',result.stderr)

    def test_real_compiled_requests_project_exact_capacities_without_changing_family(self):
        import copy
        import time
        import stage18_demo_operator_v1 as operator
        from test_stage18_demo_input_v1 import fixture
        until=time.monotonic_ns()+60*10**9
        declaration=operator.inputs.build(**fixture(),deadline_ns=until)
        contexts,captures=operator.compile_requests(declaration,declared_prestate=[dict(cpu=ordinal,value=0) for ordinal in (0,1,8)],deadline_ns=until)
        row=captures[0];saved=copy.deepcopy(row)
        exact=dict(phase_capacity=[dict(producer_primary_rows=row_capacity,consumer_primary_rows=row_capacity)
                                  for row_capacity in (3,7)],expected_layout={})
        geometry=contexts[declaration['captures'][0]['shared_context_ordinal']]['requested_geometry']
        result=service._control_request(row,exact,geometry,4096)
        self.assertEqual(row,saved)
        self.assertEqual(result['resources']['phase_capacity'],exact['phase_capacity'])
        for stack in (result['resources']['controller_stack'],*result['resources']['workers'].values()):
            self.assertIn('verified_base_page_bytes',stack);self.assertNotIn('requested_base_page_bytes',stack)
        self.assertEqual(result['hardware_control']['prestate'],saved['hardware']['declared_prestate'])
        self.assertEqual(result['expected_hardware_cpus'],[0,1,8])
        with self.assertRaisesRegex(service.Error,'actual OS readback'):service._control_request(row,exact,geometry,8192)
        with self.assertRaisesRegex(service.Error,'readback required'):service._control_request(row,exact,geometry,None)


if __name__=='__main__':unittest.main()
