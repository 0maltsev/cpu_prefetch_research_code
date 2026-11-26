"""Actual source/store composition; explicit qualification/platform boundary doubles.

Real tiny SOFTWARE generation, independent verification/sealing, namespace lease,
reserved FAMILY and metadata checks execute. No real hardware qualification or
operational resolution is created. Prior producer/crypto/native suites cover
their own unchanged boundaries independently.
"""
import copy
import json
import os
from pathlib import Path
import sys
import subprocess
import time
from types import SimpleNamespace
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_plan_admission_v1 as gate
import test_stage17_s180_source_author_v1 as source_tests


class PlanAdmissionTests(unittest.TestCase):
    # Optional stand-only software timing probe. Never a production backend or
    # a source of scientific performance/qualification evidence.
    replay_probe=None
    def setUp(self):
        self.fixture=source_tests.AuthorTests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.stack=gate.author.contextlib.ExitStack();self.addCleanup(self.stack.close)
        self.program=self.fixture.root/'program'
        scope=gate.resources.custody.ProgramStore.initialize(self.program,
            program_id=self.fixture.sizing['storage']['program_id'],storage_domain_id='SOFTWARE-STORAGE',
            prospective_admission_sha256='c'*64)
        self.fixture.sizing['storage']['program_scope_sha256']=scope
        self.stack.enter_context(mock.patch.object(gate.author,'SIZING_SHA',gate.author.planning.sha(self.fixture.sizing)))
        self.authored=self.stack.enter_context(self.fixture.prepare());self.plan=self.authored.plan
        self.family=gate.author.planning.sha(self.plan);self.base=self.fixture.base;self.profile='b'*64
        self.limits=gate.resources.custody.CustodyLimits(131072,500000,500000,2*1024**2,time.monotonic_ns()+gate.journal.METADATA_NS)
        with gate.resources.stores.ProgramStore(self.program,scope_sha256=scope,family_id=self.family,
                limits=self.limits,ext009_resolution_sha256=None) as store:store.reserve_family()
        self.working=self.program/'working'/self.family
        self.programme=self.stack.enter_context(gate.resources.admission_custody.own_programme(plan=self.plan,
            window_binding=self.fixture.window,program_root=self.program,custody_limits=self.limits,
            deadline_ns=self.limits.deadline_ns,preparation_deadline_ns=self.limits.deadline_ns))
        self.root=self.fixture.root/'plan-admission';self.stack.enter_context(mock.patch.object(gate,'ROOT',self.root))
        # These producers have their own real-process and real-artifact tests.
        # Here their typed live proof boundary is explicit software fixture data.
        self.environment=object.__new__(gate.resources.environment._PreparedEnvironment)
        self.environment._qualification_failed=False
        self.qualified=object.__new__(gate.qualification._VerifiedEvidence)
        self.qualified.owner=SimpleNamespace(prepared=SimpleNamespace(owner=self.environment))
        self.software=object.__new__(gate.compatibility._VerifiedCompatibility)
        self.platform=object.__new__(gate.platform._VerifiedPlatform)
        self.platform.environment=self.environment;self.platform.qualification=self.qualified;self.platform.compatibility=self.software
        original=gate._original(self.base,self.plan['blueprint']);window=self.fixture.window
        self.software_proof=dict(plan_sha256=self.family,base_resolutions=original,software_compatibility_verified=True,
            inspection_mirror=False,current_source_revision=gate.resources.environment.NATIVE_REVISION)
        self.qualified_proof=dict(plan_sha256=self.family,base_resolutions=original,window_binding=window,
            measurement_runtime_binding=dict(role=gate.qualification.q15.authority.ROLE,profile=gate.qualification.q15.authority.PROFILE,
                sha256=gate.resources.NATIVE_SHA,size_bytes=gate.resources.NATIVE_SIZE),
            qualification_sha256='a'*64,qualification_profile_sha256=self.profile,dynamic_qualification_verified=True,envelope_count=10)
        raw=gate.archive.canonical(dict(schema_version='SOFTWARE-PLATFORM',plan_sha256=self.family))
        self.platform_proof=dict(plan_sha256=self.family,base_resolutions=original,window_binding=window,
            qualification_sha256='a'*64,software_compatibility_sha256=gate._sha(self.software_proof),
            platform_evidence_sha256=gate.author.hashlib.sha256(raw).hexdigest(),current_geometry_and_regime_verified=True)
        self.stack.enter_context(mock.patch.object(gate.qualification._VerifiedEvidence,'proof',
            side_effect=lambda **kwargs:copy.deepcopy(self.qualified_proof)))
        self.stack.enter_context(mock.patch.object(gate.compatibility._VerifiedCompatibility,'proof',
            side_effect=lambda **kwargs:copy.deepcopy(self.software_proof)))
        self.stack.enter_context(mock.patch.object(gate.platform._VerifiedPlatform,'proof',
            side_effect=lambda **kwargs:copy.deepcopy(self.platform_proof)))
        self.stack.enter_context(mock.patch.object(gate.platform._VerifiedPlatform,'report',return_value=raw))
        self.stack.enter_context(mock.patch.object(gate.blueprint,'verify',return_value={'SOFTWARE_BLUEPRINT':True}))
        self.view=gate.journal.JournalView(copy.deepcopy(self.base.resolutions),'c'*64,0,False)

    def verify(self,**changes):
        args=dict(authored_sources=self.authored,qualification_owner=self.qualified,platform_owner=self.platform,
            compatibility_owner=self.software,base_validation=self.base,program_root=self.program,custody_limits=self.limits,
            operator_profile_sha256=self.profile,deadline_ns=time.monotonic_ns()+60*10**9,programme_owner=self.programme)
        args.update(changes);return gate.verify_plan(**args)

    def replay(self,owner,**changes):
        args=dict(input_id='S17-EXT-008',payload=owner.payload,view=self.view,for_execution=True)
        args.update(changes);return owner(**args)

    def test_owned_source_and_real_reserved_family_derive_exact_narrow_ext008(self):
        before={p.name:p.read_bytes() for p in (self.program/'ledger').iterdir()}
        owner=self.verify();context=self.replay(owner)
        self.assertEqual(context['scope_id'],gate.authority.PLAN_SCOPE);self.assertEqual(context['plan_sha256'],self.family)
        self.assertEqual(context['evidence_root_binding']['inode'],self.working.stat().st_ino)
        self.assertEqual(context['qualification_sha256'],'a'*64)
        self.assertEqual(context['runtime_profile_sha256'],self.profile);self.assertFalse(context['phase18_authority'])
        compatibility=json.loads(owner.compatibility_report())
        self.assertFalse(compatibility['legacy_statistical_freeze_satisfied'])
        self.assertFalse(compatibility['calibration_strata_homogeneous_claim'])
        self.assertFalse(compatibility['generic_pilot_readiness'])
        report=json.loads(owner.report());self.assertTrue(report['scoped_ext008_semantics_verified'])
        self.assertFalse(report['runtime_profile_qualification_performed_here'])
        self.assertEqual(self.replay(owner,for_execution=False),context)
        self.assertEqual(before,{p.name:p.read_bytes() for p in (self.program/'ledger').iterdir()})
        self.assertFalse(any(self.working.iterdir()));self.assertEqual(len(list(self.root.iterdir())),4)

    def test_actual_retained_qualification_carrier_is_bridged_without_relabeling(self):
        path=Path(__file__).resolve().parents[1]/'docs/evidence/stage17/PILOT-D378-STOP-20261126-01/failure-restoration.json'
        original=json.loads(path.read_bytes())['reports']['qualification-evidence/index.json']['document']
        binding=copy.deepcopy(original['measurement_runtime_binding'])
        self.qualified_proof['measurement_runtime_binding']=binding
        before=copy.deepcopy(binding);owner=self.verify();context=self.replay(owner)
        self.assertEqual(binding,before)
        self.assertEqual(context['runtime_binding'],dict(role=gate.authority.ROLE,profile=gate.authority.PROFILE,
            sha256=binding['sha256'],size_bytes=binding['size_bytes']))
        bridge=json.loads(owner.report())['runtime_identity_bridge']
        self.assertEqual(bridge['qualification_runtime_binding'],before)
        self.assertEqual(bridge['pilot_runtime_binding'],context['runtime_binding'])
        self.assertFalse(bridge['execution_authority'])
        self.assertEqual(json.loads(owner.compatibility_report())['runtime_identity_bridge'],bridge)

    def test_exact_carrier_image_revision_and_no_extra_fields_required(self):
        original=copy.deepcopy(self.qualified_proof['measurement_runtime_binding'])
        cases=[dict(original,role=gate.authority.ROLE),dict(original,profile=gate.authority.PROFILE),
            dict(original,sha256='f'*64),dict(original,size_bytes=original['size_bytes']+1),dict(original,extra=True)]
        for binding in cases:
            self.qualified_proof['measurement_runtime_binding']=binding
            with self.subTest(binding=binding),self.assertRaises(gate.PlanAdmissionError):self.verify()
            self.assertFalse(self.root.exists())
        self.qualified_proof['measurement_runtime_binding']=original
        self.software_proof['current_source_revision']='f'*40
        self.platform_proof['software_compatibility_sha256']=gate._sha(self.software_proof)
        with self.assertRaises(gate.PlanAdmissionError):self.verify()
        self.assertFalse(self.root.exists())

    def test_reports_different_owners_and_inspection_mirrors_cannot_substitute(self):
        with self.assertRaisesRegex(gate.PlanAdmissionError,'actual live'):
            self.verify(authored_sources=self.authored.proof())
        self.software_proof['inspection_mirror']=True
        with self.assertRaisesRegex(gate.PlanAdmissionError,'prerequisites are incomplete'):self.verify()
        self.assertTrue(self.environment._qualification_failed);self.assertFalse(self.root.exists())

    def test_cross_environment_qualification_rejects_before_publication(self):
        self.qualified.owner.prepared.owner=object()
        with self.assertRaisesRegex(gate.PlanAdmissionError,'different owners'):self.verify()
        self.assertFalse(self.root.exists())

    def test_wrong_profile_window_ancestry_or_qualification_binding_rejects(self):
        original=copy.deepcopy(self.qualified_proof)
        for key,value in [('qualification_profile_sha256','e'*64),('envelope_count',8),('plan_sha256','f'*64),
                ('base_resolutions',[]),('window_binding',dict(self.fixture.window,end_monotonic_ns=self.fixture.window['end_monotonic_ns']+1))]:
            self.qualified_proof.clear();self.qualified_proof.update(copy.deepcopy(original));self.qualified_proof[key]=value
            with self.subTest(field=key),self.assertRaises(gate.PlanAdmissionError):self.verify()
            self.assertFalse(self.root.exists())

    def test_nonempty_original_family_and_different_programme_cannot_admit(self):
        path=self.working/'partial';path.write_bytes(b'keep')
        with self.assertRaisesRegex(gate.resources.admission_custody.ProgrammeError,'inventory or file stamp changed'):self.verify()
        self.assertEqual(path.read_bytes(),b'keep');self.assertFalse(self.root.exists())

    def test_live_expiry_stops_and_historical_inspection_cannot_revalidate(self):
        owner=self.verify();context=self.replay(owner)
        owner.deadline=time.monotonic_ns()-1
        with self.assertRaisesRegex(gate.PlanAdmissionError,'deadline expired'):self.replay(owner)
        self.assertTrue(owner.failed);self.assertTrue(self.environment._qualification_failed)
        self.assertEqual(self.replay(owner,for_execution=False),context)
        owner.deadline=time.monotonic_ns()+60*10**9
        with self.assertRaisesRegex(gate.PlanAdmissionError,'owner failed'):self.replay(owner)

    def test_changed_typed_platform_compatibility_evidence_latches_live_failure(self):
        owner=self.verify();path=self.root/'compatibility.json';raw=path.read_bytes();path.write_bytes(raw+b' ')
        with self.assertRaisesRegex(gate.author.namespaces.NamespaceError,'bound metadata changed'):self.replay(owner)
        path.write_bytes(raw)
        with self.assertRaisesRegex(gate.PlanAdmissionError,'owner failed'):self.replay(owner)

    def test_changed_current_source_bank_cannot_reuse_previously_valid_ext008(self):
        owner=self.verify();(self.fixture.root/'namespace'/'sources'/'unexpected').write_bytes(b'keep')
        with self.assertRaisesRegex(gate.author.namespaces.NamespaceError,'inventory changed'):self.replay(owner)
        self.assertTrue(owner.failed);self.assertTrue(self.environment._qualification_failed)

    def test_unknown_payload_changed_original_or_synthetic_view_never_derive(self):
        owner=self.verify()
        with self.assertRaisesRegex(gate.PlanAdmissionError,'signed scoped plan'):self.replay(owner,payload={'plan_proof_sha256':'0'*64})
        with self.assertRaisesRegex(gate.PlanAdmissionError,'original-seven view'):
            self.replay(owner,view=gate.journal.JournalView(self.view.resolutions,'c'*64,0,True))
        changed=self.view.resolutions;changed['S17-EXT-001'].sha256='f'*64
        with self.assertRaisesRegex(gate.PlanAdmissionError,'bindings changed'):
            self.replay(owner,view=gate.journal.JournalView(changed,'c'*64,0,False))

    def test_scoped_evidence_replacement_and_completed_reuse_are_rejected(self):
        owner=self.verify();self.root.rename(self.root.with_name('retained-plan-evidence'));self.root.mkdir(mode=0o700)
        (self.root/'unrelated').write_bytes(b'keep')
        with self.assertRaisesRegex(gate.PlanAdmissionError,'directory identity'):self.replay(owner)
        self.assertEqual({p.name for p in self.root.iterdir()},{'unrelated'})
        with self.assertRaises(FileExistsError):self.verify()
        self.assertEqual({p.name for p in self.root.iterdir()},{'unrelated'})

    def test_context_and_payload_returned_copies_cannot_mutate_owner(self):
        owner=self.verify();context=self.replay(owner);context['runtime_profile_sha256']='f'*64
        payload=owner.payload;payload['plan_proof_sha256']='f'*64
        self.assertEqual(self.replay(owner)['runtime_profile_sha256'],self.profile)
        self.assertNotEqual(owner.payload,payload)

    def test_final_handoff_cannot_release_programme_after_resource_deadline(self):
        release=mock.Mock();router=object.__new__(gate.ScopedSemantics)
        router.plan=SimpleNamespace(deadline=time.monotonic_ns()+gate.journal.METADATA_NS,
            programme=SimpleNamespace(release_for_launch=release))
        router.resources=SimpleNamespace(_deadline=time.monotonic_ns()-1)
        with self.assertRaisesRegex(gate.PlanAdmissionError,'metadata deadline expired'):
            router.release_for_launch(view=None,verified=None)
        release.assert_not_called()

    def test_fixed_router_delegates_only_owned_plan_resource_and_leaves_ext010_to_journal(self):
        plan=self.verify();resource=object.__new__(gate.resources._VerifiedResources)
        resource._environment=self.environment;resource._sources=self.authored.source_owner;resource._family=self.family
        resource._programme=self.programme
        router=gate.ScopedSemantics(plan_owner=plan,resource_owner=resource)
        self.assertEqual(router.policy_sha256,gate.POLICY_SHA)
        self.assertEqual(router('S17-EXT-008',plan.payload,self.view,for_execution=True),self.replay(plan))
        with mock.patch.object(gate.resources._VerifiedResources,'__call__',return_value={'SOFTWARE_RESOURCE_CONTEXT':True}) as called:
            self.assertEqual(router('S17-EXT-009',{},self.view,for_execution=False),{'SOFTWARE_RESOURCE_CONTEXT':True})
            called.assert_called_once()
        with self.assertRaisesRegex(gate.PlanAdmissionError,'original signed'):router('S17-EXT-010',{},self.view,for_execution=True)
        resource._sources=object()
        with self.assertRaisesRegex(gate.PlanAdmissionError,'different live owners'):
            gate.ScopedSemantics(plan_owner=plan,resource_owner=resource)

    def test_actual_signed_ext008_journal_uses_owned_callback_and_preserves_original_seven(self):
        key=self.fixture.root/'software-owner'
        subprocess.run(['/usr/bin/ssh-keygen','-q','-t','ed25519','-N','','-f',str(key)],
            check=True,capture_output=True,timeout=10)
        allowed=self.fixture.root/'allowed-signers';allowed.write_text('software-owner namespaces="cpu-prefetch-stage17" '+key.with_suffix('.pub').read_text())
        self.base.resolutions['S17-EXT-003'].semantic_context=dict(trust=dict(measurements=dict(principal='software-owner',
            sshsig_namespace='cpu-prefetch-stage17',allowed_signers_path=str(allowed),allowed_signers_size_bytes=allowed.stat().st_size,
            allowed_signers_sha256=gate.authority.sha(allowed.read_bytes()))))
        self.base.latest_journal_sha256='c'*64;plan=self.verify()
        with mock.patch.object(gate.journal,'BLUEPRINT_SHA256',gate._sha(self.plan['blueprint'])):
            journal=gate.journal.ScopedJournal(self.fixture.root/'scoped-journal',base_validation=self.base,
                plan=self.plan,semantic_policy_sha256=gate.POLICY_SHA,semantic_replay=plan,synthetic_test_only=False)
            journal.initialize()
            with journal:
                raw=journal.prepare_record(input_id='S17-EXT-008',resolution_id='SOFTWARE-OWNED-EXT008',payload=plan.payload)
                path=self.fixture.root/'signed-ext008.json';path.write_bytes(raw)
                subprocess.run(['/usr/bin/ssh-keygen','-Y','sign','-f',str(key),'-n','cpu-prefetch-stage17',str(path)],
                    check=True,capture_output=True,timeout=10)
                def binding(p):
                    b=p.read_bytes();return dict(path=str(p),size_bytes=len(b),sha256=gate.authority.sha(b))
                view=journal.append(record_binding=binding(path),signature_binding=binding(Path(str(path)+'.sig')))
                self.assertEqual(view.generation,1);self.assertEqual(journal.inspect(for_execution=True).generation,1)
                self.assertFalse(view.pilot_ready);self.assertFalse(view.execution_authority);self.assertFalse(view.phase18_authority)
                for name,original in self.base.resolutions.items():
                    self.assertEqual(vars(view.resolutions[name]),vars(original))

    def test_bridged_carrier_reaches_signed_ext008_ext009_ext010_without_dispatch(self):
        import stage17_s180_execution_v1 as execution
        retained=Path(__file__).resolve().parents[1]/'docs/evidence/stage17/PILOT-D378-STOP-20261126-01/failure-restoration.json'
        report=json.loads(retained.read_bytes())['reports']['qualification-evidence/index.json']['document']
        self.qualified_proof['measurement_runtime_binding']=copy.deepcopy(report['measurement_runtime_binding'])
        key=self.fixture.root/'chain-owner'
        subprocess.run(['/usr/bin/ssh-keygen','-q','-t','ed25519','-N','','-f',str(key)],check=True,capture_output=True,timeout=10)
        allowed=self.fixture.root/'chain-signers';allowed.write_text('software-owner namespaces="cpu-prefetch-stage17" '+key.with_suffix('.pub').read_text())
        self.base.resolutions['S17-EXT-003'].semantic_context=dict(trust=dict(measurements=dict(principal='software-owner',
            sshsig_namespace='cpu-prefetch-stage17',allowed_signers_path=str(allowed),allowed_signers_size_bytes=allowed.stat().st_size,
            allowed_signers_sha256=gate.authority.sha(allowed.read_bytes()))))
        probe=type(self).replay_probe
        deadline=min(self.limits.deadline_ns,time.monotonic_ns()+int(os.environ.get('STAGE17_TEST_ADMISSION_NS',gate.journal.METADATA_NS)))
        if probe is not None:probe('PREPARE')
        self.base.latest_journal_sha256='c'*64;plan=self.verify(deadline_ns=deadline);context=self.replay(plan)
        resource=object.__new__(gate.resources._VerifiedResources)
        resource._environment=self.environment;resource._sources=self.authored.source_owner;resource._family=self.family
        resource._programme=self.programme;resource._worker=gate.resources.runtime.ImageBinding(Path('/SOFTWARE/qualified-native'),gate.resources.NATIVE_SIZE,gate.resources.NATIVE_SHA)
        resource._pid=os.getpid();resource._failed=False;resource._context=None;resource._prior=None
        resource._deadline=deadline
        resource._report=gate.archive.canonical(dict(software_resource_observation=True,plan_sha256=self.family))
        observed=dict(hardware=dict(window_binding=self.fixture.window),storage=dict(evidence_root_binding=context['evidence_root_binding']))
        facts=plan._facts
        def checked_facts():
            if probe is not None:probe('PLAN')
            return facts()
        def checked_observation():
            gate.resources._before(resource._deadline)
            if probe is not None:probe('RESOURCE')
            gate.resources._before(resource._deadline)
            return copy.deepcopy(observed)
        router=gate.ScopedSemantics(plan_owner=plan,resource_owner=resource)
        def sign(path):
            subprocess.run(['/usr/bin/ssh-keygen','-Y','sign','-f',str(key),'-n','cpu-prefetch-stage17',str(path)],check=True,capture_output=True,timeout=10)
            return Path(str(path)+'.sig')
        def binding(path):
            raw=path.read_bytes();return dict(path=str(path),size_bytes=len(raw),sha256=gate.authority.sha(raw))
        def append(book,name,payload):
            path=self.fixture.root/(name+'-signed.json');path.write_bytes(book.prepare_record(input_id=name,resolution_id='SOFTWARE-'+name,payload=payload))
            return book.append(record_binding=binding(path),signature_binding=binding(sign(path)))
        with mock.patch.object(gate.journal,'BLUEPRINT_SHA256',gate._sha(self.plan['blueprint'])), \
                mock.patch.object(gate.authority,'BLUEPRINT_SHA256',gate._sha(self.plan['blueprint'])), \
                mock.patch.object(plan,'_facts',side_effect=checked_facts), \
                mock.patch.object(gate.resources._VerifiedResources,'_observe',side_effect=checked_observation), \
                mock.patch.object(execution,'PRINCIPAL','software-owner'):
            book=gate.journal.ScopedJournal(self.fixture.root/'complete-scoped-chain',base_validation=self.base,plan=self.plan,
                semantic_policy_sha256=gate.POLICY_SHA,semantic_replay=router,synthetic_test_only=False)
            book.initialize()
            with book:
                append(book,'S17-EXT-008',plan.payload)
                view=append(book,'S17-EXT-009',dict(resource_proof_sha256=gate.authority.sha(resource.report())))
                self.programme.bind_resource_admission(view=view)
                auth=execution._authorize(self.plan,view,self.fixture.window,context['evidence_root_binding'])
                raw=gate.archive.canonical(auth);path=self.fixture.root/'pilot-auth.json';path.write_bytes(raw);signature=sign(path)
                gate.authority.verify_authorization(authorization_bytes=raw,signature_path=signature,plan=self.plan,validation=view)
                view=append(book,'S17-EXT-010',dict(authorization=binding(path),signature=binding(signature)))
                verified=gate.authority.verify_admitted_authorization(authorization_bytes=raw,signature_path=signature,plan=self.plan,validation=view)
                self.assertEqual(view.generation,3)
                self.assertEqual(json.loads(verified.request_bytes)['runtime_binding'],context['runtime_binding'])
                self.assertEqual(book.inspect(for_execution=True).generation,3)
                # The actual launcher begins with one more live full replay.
                launch_view=book.inspect(for_execution=True)
                gate.authority.verify_admitted_authorization(authorization_bytes=raw,signature_path=signature,
                    plan=self.plan,validation=launch_view)
                self.programme.release_for_launch(view=launch_view,verified=verified)
                self.assertTrue(self.programme.released)
                self.assertEqual(plan.deadline,deadline);self.assertEqual(resource._deadline,deadline)
        self.assertFalse(any(self.working.iterdir()))
        self.assertEqual(self.qualified_proof['measurement_runtime_binding']['role'],'STAGE17_FIXED_ACTION_WORKER')

    def test_launcher_checks_actual_frozen_identity_then_releases_programme_before_relocking(self):
        launch=gate.resources.launcher;plan=self.verify();context=self.replay(plan)
        resource=object.__new__(gate.resources._VerifiedResources)
        resource._environment=self.environment;resource._sources=self.authored.source_owner
        resource._family=self.family;resource._programme=self.programme;resource._deadline=self.programme.deadline
        router=gate.ScopedSemantics(plan_owner=plan,resource_owner=resource)
        rows=self.view.resolutions
        rows['S17-EXT-008']=SimpleNamespace(input_id='S17-EXT-008',resolution_id='SOFTWARE-EXT008',sha256='8'*64,semantic_context=context)
        resource_context={k:context[k] for k in ('plan_sha256','window_binding','evidence_root_binding','phase18_authority')}
        resource_context.update(scope_id=gate.authority.RESOURCE_SCOPE,resource_admission_status='ADMITTED')
        rows['S17-EXT-009']=SimpleNamespace(input_id='S17-EXT-009',resolution_id='SOFTWARE-EXT009',sha256='9'*64,semantic_context=resource_context)
        self.programme.bind_resource_admission(view=gate.journal.JournalView(rows,'c'*64,2,False))
        common=dict(session_id='SOFTWARE-SESSION',request_id='SOFTWARE-REQUEST',attempt_id='SOFTWARE-ATTEMPT',
            authorization_id='SOFTWARE-AUTHORIZATION',stand_id=self.plan['blueprint']['stand_id'],
            runtime_binding=context['runtime_binding'],release_binding=context['release_binding'],
            synthetic_test_only=False,phase18_authority=False)
        authorization=dict(common,schema_version=gate.authority.SCHEMA,plan_sha256=self.family,
            window_binding=self.fixture.window,evidence_root_binding=context['evidence_root_binding'],
            issued_at_epoch_seconds=time.time_ns()//10**9-1,expires_at_epoch_seconds=time.time_ns()//10**9+86410,
            prerequisite_bindings=dict(ext009_resolution_sha256='9'*64))
        raw=gate.archive.canonical(authorization)
        request=dict(common,schema_version=gate.authority.REQUEST_SCHEMA,plan=self.plan,
            prerequisite_bindings=dict(authorization['prerequisite_bindings'],ext010_authorization_sha256=gate.authority.sha(raw)))
        verified=gate.authority.VerifiedRequest(raw,gate.archive.canonical(request))
        rows['S17-EXT-010']=SimpleNamespace(semantic_context=dict(authorization_sha256=verified.authorization_sha256))
        view=gate.journal.JournalView(rows,'c'*64,3,False)
        journal=SimpleNamespace(plan=self.plan,semantic_replay=router,inspect=lambda **kwargs:view)
        @gate.author.contextlib.contextmanager
        def native_entry(**kwargs):
            self.assertTrue(self.programme.released);yield {'SOFTWARE-PARTITION':True}
        restorer=SimpleNamespace(native_entry=native_entry,compaction_guard=lambda:None)
        def dispatch(**kwargs):
            self.assertTrue(self.programme.released)
            with gate.resources.stores.ProgramStore(self.program,scope_sha256=self.plan['storage']['program_scope_sha256'],
                    family_id=self.family,limits=self.limits,ext009_resolution_sha256='9'*64) as store:
                store.inspect_reservation();store._family_scope_fields();self.assertEqual(store._sequence,1)
            return {'SOFTWARE-STOP-BEFORE-NATIVE-EXECUTION':True}
        limits=launch.LaunchLimits(self.plan['budget']['memory_bytes'],self.plan['budget']['memory_bytes'],
            self.plan['budget']['max_output_bytes'],1024,16384,10*10**9,7200*10**9)
        # Only upstream signature result and final hardware/dispatch boundaries
        # are explicit doubles. The actual frozen sealed image's identity query
        # and the owned lock release/reacquisition execute unchanged.
        with mock.patch.object(gate.authority,'verify_admitted_authorization',return_value=verified):
            with mock.patch.object(launch,'_execute_verified',side_effect=dispatch):
                result=launch._launch_in_environment(journal=journal,authorization_bytes=raw,signature_path=Path('/SOFTWARE-SIGNATURE'),
                    source_owner=self.authored.source_owner,native_image=self.fixture.image,archive_profile=None,
                    program_root=self.program,broker_limits=None,custody_limits=self.limits,decoder_limits=None,
                    limits=limits,restore_environment=restorer)
        self.assertTrue(result['SOFTWARE-STOP-BEFORE-NATIVE-EXECUTION'])


if __name__=='__main__':unittest.main()
