"""Bounded pre-Window admission tests; original trust/signer are explicit doubles."""
import fcntl
import copy
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from unittest.mock import Mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_demo_service_admission_v1 as admission
import stage18_demo_clock_policy_v3 as clock_policy


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup)
        self.root=Path(self.temporary.name);self.deadline=time.monotonic_ns()+10*10**9

    def permission(self,action):
        declaration=json.loads((ROOT/admission.DECLARATION).read_bytes())
        declaration_sha=admission.sha(admission.canonical(declaration))
        budget=SimpleNamespace(sha256='b'*64,snapshot=lambda:{'bindings':{'declaration_sha256':declaration_sha}})
        return SimpleNamespace(declaration=declaration,budget=budget,profile={'_action':action,'source_mode':admission.SOURCE_MODE,
            'declaration_sha256':admission.DECLARATION_SHA256,
            'clock_policy':clock_policy.contract(),'clock_policy_sha256':clock_policy.CONTRACT_SHA256},
            profile_sha256='a'*64,original_seven_sha256='c'*64,observed_resources={'SOFTWARE_BOUNDARY_DOUBLE':True},
            trust={'SOFTWARE_BOUNDARY_DOUBLE':True},permit_epoch=None)

    def test_only_exact_clean_clock_worker_and_runner_successors_replace_legacy_images(self):
        legacy=json.loads((ROOT/admission.QUALIFIED/'package-images.json').read_bytes())
        supplement=json.loads((ROOT/'docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/reconciler-image.json').read_bytes())
        components={admission.CLOCK_IMAGE:admission.CLOCK_REVISION,
                    admission.WORKER_IMAGE:admission.WORKER_REVISION,admission.RUNNER_IMAGE:'1'*40}
        successors={name:{name:dict(legacy[name],qualification_source_revision=revision,
            sha256=character*64,size_bytes=12345+index)}
            for index,((name,revision),character) in enumerate(zip(components.items(),'efb'))}
        def verify(changes=None):
            candidates=dict(successors)
            if changes is not None:candidates.update(changes)
            documents=[legacy,supplement,*[candidates[name] for name in components]]
            with patch.object(admission,'RUNNER_REVISION','1'*40),\
                 patch.object(admission,'read',side_effect=[admission.canonical(doc) for doc in documents]):
                return admission._qualified_images(self.deadline)
        result=verify();self.assertEqual(len(result),14)
        for name,row in result.items():
            self.assertEqual(row,successors[name][name] if name in successors else (legacy|supplement)[name])
        for name in components:
            for change in ({'qualification_source_revision':admission.NATIVE_REVISION},
                           {'source_clean':False},{'sha256':'invalid'},{'size_bytes':0}):
                with self.subTest(component=name,change=change),self.assertRaises(admission.Error):
                    verify({name:{name:dict(successors[name][name],**change)}})
            other=next(item for item in components if item!=name)
            for candidate in ({},{other:successors[other][other]},dict(successors[name],unexpected=legacy[name])):
                with self.subTest(component=name,candidate=list(candidate)),self.assertRaises(admission.Error):
                    verify({name:candidate})

    def test_unsealed_runner_revision_cannot_qualify_even_if_manifest_matches_sentinel(self):
        legacy=json.loads((ROOT/admission.QUALIFIED/'package-images.json').read_bytes())
        supplement=json.loads((ROOT/'docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/reconciler-image.json').read_bytes())
        documents=[legacy,supplement]
        for name,revision in ((admission.CLOCK_IMAGE,admission.CLOCK_REVISION),
                              (admission.WORKER_IMAGE,admission.WORKER_REVISION),
                              (admission.RUNNER_IMAGE,'RUNNER_REVISION_PENDING_D529')):
            documents.append({name:dict(legacy[name],qualification_source_revision=revision)})
        with patch.object(admission,'RUNNER_REVISION','RUNNER_REVISION_PENDING_D529'),\
             patch.object(admission,'read',side_effect=[admission.canonical(doc) for doc in documents]),\
             self.assertRaisesRegex(admission.Error,'sealed runner revision'):
            admission._qualified_images(self.deadline)

    def test_profile_requires_exact_sealed_runner_lineage_before_manifest_admission(self):
        profile=dict(schema_version='cpu-prefetch-stage18-demo-service-profile/6',operator_revision='a'*40,
            source_mode=admission.SOURCE_MODE,declaration_sha256=admission.DECLARATION_SHA256,
            native_revision=admission.NATIVE_REVISION,worker_revision=admission.WORKER_REVISION,runner_revision='1'*40,
            files=[],interpreter={},plan_sha256='b'*64,clock_policy=clock_policy.contract(),
            clock_policy_sha256=clock_policy.CONTRACT_SHA256)
        # Stop at the next gate, so no installed package, imports, or Window is admitted.
        cases=[(profile,'bounded complete package manifest'),
               ({key:value for key,value in profile.items() if key!='runner_revision'},'exact installed profile fields'),
               (dict(profile,runner_revision=admission.NATIVE_REVISION),'clean operator/native component'),
               (dict(profile,runner_revision='RUNNER_REVISION_PENDING_D529'),'clean operator/native component'),
               (dict(profile,schema_version='cpu-prefetch-stage18-demo-service-profile/4'),'clean operator/native component'),
               (dict(profile,schema_version='cpu-prefetch-stage18-demo-service-profile/5'),'clean operator/native component'),
               ({k:v for k,v in profile.items() if k!='source_mode'},'exact installed profile fields'),
               ({k:v for k,v in profile.items() if k!='declaration_sha256'},'exact installed profile fields'),
               (dict(profile,source_mode='RETAINED_BANK'),'clean operator/native component')]
        for candidate,message in cases:
            raw=admission.canonical(candidate)
            with self.subTest(candidate=candidate),patch.object(admission,'SOURCE',ROOT),\
                 patch.object(admission,'RUNNER_REVISION','1'*40),\
                 patch.object(admission.os,'getresuid',return_value=(0,0,0)),\
                 patch.object(admission,'read',return_value=raw),self.assertRaisesRegex(admission.Error,message):
                admission.authenticate(admission.sha(raw),'check')
        raw=admission.canonical(dict(profile,runner_revision='RUNNER_REVISION_PENDING_D529'))
        with patch.object(admission,'SOURCE',ROOT),patch.object(admission,'RUNNER_REVISION','RUNNER_REVISION_PENDING_D529'),\
             patch.object(admission.os,'getresuid',return_value=(0,0,0)),patch.object(admission,'read',return_value=raw),\
             self.assertRaisesRegex(admission.Error,'clean operator/native component'):
            admission.authenticate(admission.sha(raw),'check')

    def test_preflight_retains_separate_runner_worker_and_native_revisions(self):
        profile=dict(_profile_sha256='a'*64,_plan={},operator_revision='b'*40,runner_revision='1'*40)
        with patch.object(admission.os,'getresuid',return_value=(0,0,0)),\
             patch.object(admission,'RUNNER_REVISION','1'*40),patch.object(admission,'_preflight'):
            owner=admission.preflight(profile,self.deadline)
        self.assertEqual(owner.runner_revision,'1'*40)
        self.assertEqual(owner.worker_revision,admission.WORKER_REVISION)
        self.assertEqual(owner.native_revision,admission.NATIVE_REVISION)
        owner.close()

    def test_execution_admission_v5_records_the_distinct_runner_revision(self):
        import stage18_demo_native_process_v1 as native
        import stage18_demo_store_v1 as custody
        import stage18_demo_q15_session_v1 as physical
        scope={'window_end_monotonic_ns':self.deadline}
        preparation=object.__new__(native.Preparation)
        preparation._scope=scope;preparation._guard=Mock()
        preparation._program={'SOFTWARE_PROGRAM_DOUBLE':True};preparation._until=self.deadline
        store=object.__new__(custody.Store);store._guard=Mock();store.scope={'binding_scope':scope};store.scope_sha256='e'*64
        q15=object.__new__(physical.CompletedQ15);q15.prepared=SimpleNamespace(owner=SimpleNamespace(owner={'binding_scope':scope}))
        q15.proof=Mock(return_value=dict(q15_verified=True,clock_proof=dict(clock_policy=clock_policy.contract())))
        owner=object.__new__(admission.Prepared);owner._guard=Mock();owner.execution_used=False
        owner.profile=dict(clock_policy=clock_policy.contract(),clock_policy_sha256=clock_policy.CONTRACT_SHA256)
        owner.profile_sha256='a'*64;owner.native_revision=admission.NATIVE_REVISION;owner.worker_revision=admission.WORKER_REVISION
        owner.runner_revision='1'*40;owner.namespace_admission_sha256='c'*64;owner.trust={'SOFTWARE_SIGNER_DOUBLE':True}
        with patch.object(admission,'CAMPAIGN',self.root),patch.object(admission,'_signed') as signer:
            digest=owner.admit_execution(preparation,store,q15)
            with self.assertRaisesRegex(admission.Error,'consumed; no retry'):owner.admit_execution(preparation,store,q15)
        record=json.loads((self.root/'execution-admission.json').read_bytes())
        self.assertEqual(record['schema_version'],'cpu-prefetch-stage18-demo-exact-execution-admission/5')
        self.assertEqual(record['runner_revision'],'1'*40)
        self.assertEqual(record['native_revision'],admission.NATIVE_REVISION)
        self.assertEqual(record['worker_revision'],admission.WORKER_REVISION)
        self.assertEqual(digest,admission.sha((self.root/'execution-admission.json').read_bytes()))
        self.assertFalse(record['automatic_retry_allowed']);store._guard.assert_called_once();signer.assert_called_once()

    def test_profile_v2_requires_exact_protected_policy_and_plan_binding(self):
        value=dict(clock_policy=clock_policy.contract(),clock_policy_sha256=clock_policy.CONTRACT_SHA256,
            _plan=dict(clock_policy=clock_policy.contract(),clock_policy_sha256=clock_policy.CONTRACT_SHA256))
        with patch.object(admission,'SOURCE',ROOT),patch.object(admission,'protected',side_effect=lambda path:path.stat()):
            admission._profile_policy(value,self.deadline)
        for field in ('clock_policy','clock_policy_sha256','plan_policy','plan_sha'):
            altered=copy.deepcopy(value)
            if field=='clock_policy':altered['clock_policy']['accepted_offset_bound_picoseconds']+=1
            elif field=='clock_policy_sha256':altered[field]='0'*64
            elif field=='plan_policy':altered['_plan']['clock_policy']['exploratory_only']=False
            else:altered['_plan']['clock_policy_sha256']='0'*64
            with self.subTest(field=field),patch.object(admission,'SOURCE',ROOT),\
                 patch.object(admission,'protected',side_effect=lambda path:path.stat()),self.assertRaises(admission.Error):
                admission._profile_policy(altered,self.deadline)

    def test_profile_rejects_changed_config_even_with_unchanged_policy_field(self):
        value=dict(clock_policy=clock_policy.contract(),clock_policy_sha256=clock_policy.CONTRACT_SHA256,
            _plan=dict(clock_policy=clock_policy.contract(),clock_policy_sha256=clock_policy.CONTRACT_SHA256))
        altered=clock_policy.contract();altered['policy_limits']['interval_width_picoseconds']+=1
        with patch.object(admission,'SOURCE',ROOT),patch.object(admission,'read',return_value=admission.canonical(altered)),self.assertRaises(admission.Error):
            admission._profile_policy(value,self.deadline)

    def test_check_does_not_reserve_or_sign_and_uses_actual_parent_identity(self):
        owner=self.permission('check')
        with patch.object(admission,'DATA',self.root),patch.object(admission,'_signed') as signer:
            admission._source_permission(owner,self.root.stat(),self.deadline)
        self.assertEqual(list(self.root.iterdir()),[]);signer.assert_not_called()
        self.assertIsNone(owner.permit_epoch)
        self.assertRegex(owner.namespace_admission_sha256,'^[0-9a-f]{64}$')

    def test_run_durably_reserves_all_101_namespaces_once_before_window(self):
        owner=self.permission('run');info=self.root.stat()
        with patch.object(admission,'DATA',self.root),patch.object(admission,'_signed') as signer:
            admission._source_permission(owner,info,self.deadline)
            file=self.root/'source-admission-14.json';raw=file.read_bytes();record=json.loads(raw)
            self.assertEqual(record['data_parent_identity'],[info.st_dev,info.st_ino])
            self.assertEqual(len(record['prospective_namespace_ids']),101)
            self.assertEqual(len(set(record['prospective_namespace_ids'])),101)
            self.assertFalse(record['automatic_retry_allowed'])
            self.assertEqual(record['schema_version'],'cpu-prefetch-stage18-demo-prospective-source-admission/14')
            self.assertEqual(record['history_scope'],'D532_SEPARATE_EXPLORATORY_FRESH_BANK_OLD_CAPTURES_EXCLUDED')
            self.assertEqual(record['source_mode'],'FRESH_BANK_D532')
            self.assertEqual(record['declaration_id'],'DEMO360-D532-20261205-01')
            self.assertEqual(record['build_id'],'DEMO-D532-01')
            self.assertEqual(record['clock_policy'],clock_policy.contract())
            self.assertEqual(record['clock_policy_sha256'],clock_policy.CONTRACT_SHA256)
            self.assertEqual(hashlib.sha256(raw).hexdigest(),owner.namespace_admission_sha256)
            self.assertEqual(file.stat().st_mode&0o777,0o400)
            self.assertEqual(admission.epoch(file.stat()),owner.permit_epoch)
            signer.assert_called_once_with(file,owner.trust,self.deadline)
            with self.assertRaises(FileExistsError):admission._source_permission(owner,info,self.deadline)
            self.assertEqual(file.read_bytes(),raw)

    def test_signing_failure_retains_the_attempt_and_does_not_return_admission(self):
        owner=self.permission('run')
        with patch.object(admission,'DATA',self.root),patch.object(admission,'_signed',side_effect=ValueError('SOFTWARE signer failed')):
            with self.assertRaisesRegex(ValueError,'signer failed'):
                admission._source_permission(owner,self.root.stat(),self.deadline)
        self.assertTrue((self.root/'source-admission-14.json').exists())
        self.assertIsNone(owner.permit_epoch)

    def test_duplicate_namespace_wrong_declaration_and_expired_scope_do_not_reserve(self):
        for failure in ('namespace','declaration','deadline'):
            with self.subTest(failure=failure):
                owner=self.permission('run');deadline=self.deadline
                if failure=='namespace':
                    owner.declaration['schedules'][1]['namespace_id']=owner.declaration['schedules'][0]['namespace_id']
                    owner.budget.snapshot=lambda:{'bindings':{'declaration_sha256':admission.sha(admission.canonical(owner.declaration))}}
                elif failure=='declaration':owner.budget.snapshot=lambda:{'bindings':{'declaration_sha256':'d'*64}}
                else:deadline=1
                with patch.object(admission,'DATA',self.root),self.assertRaises(admission.Error):
                    admission._source_permission(owner,self.root.stat(),deadline)
                self.assertEqual(list(self.root.iterdir()),[])

    def test_exclusive_save_never_replaces_existing_evidence(self):
        file=self.root/'evidence.json';digest=admission._save(file,{'status':'SOFTWARE'})
        self.assertEqual(digest,hashlib.sha256(file.read_bytes()).hexdigest())
        with self.assertRaises(FileExistsError):admission._save(file,{'status':'changed'})
        self.assertEqual(json.loads(file.read_bytes()),{'status':'SOFTWARE'})

    def test_json_duplicate_keys_nonfinite_and_escape_paths_reject(self):
        for raw in (b'{"a":1,"a":2}',b'{"value":NaN}'):
            with self.subTest(raw=raw),self.assertRaises(admission.Error):admission.parse(raw)
        for name in ('../escape','/absolute','parent/../escape','./relative'):
            with self.subTest(name=name),self.assertRaises(admission.Error):admission._leaf(name)

    def test_namespace_lease_owner_rejects_replaced_profile_and_changed_permission(self):
        package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
        lock=self.root/'admission.lock';descriptor=os.open(lock,os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
        self.addCleanup(os.close,descriptor);fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
        owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
        owner.retained_bank=None;owner.prior_epochs={}
        owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor));owner.permit_epoch=None
        owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))};owner.base=SimpleNamespace(view=lambda:None)
        owner.plan={'SOFTWARE_LIMIT':123};owner.trust={'SOFTWARE_TRUST':'original'};owner._state_raw=owner._state()
        with patch.object(admission,'DATA',self.root),patch.object(admission,'PACKAGE',package):
            owner._guard()
            owner.plan['SOFTWARE_LIMIT']=124
            with self.assertRaisesRegex(admission.Error,'binding changed'):owner._guard()
            owner.plan['SOFTWARE_LIMIT']=123;owner.trust['SOFTWARE_TRUST']='changed'
            with self.assertRaisesRegex(admission.Error,'binding changed'):owner._guard()
            owner.trust['SOFTWARE_TRUST']='original'
            owner.thread=-1
            with self.assertRaises(admission.Error):owner._guard()
            owner.thread=threading.get_ident()
            permit=self.root/'source-admission-14.json';permit.write_bytes(b'permission');owner.permit_epoch=admission.epoch(permit.stat())
            owner._guard();permit.write_bytes(b'changed')
            with self.assertRaisesRegex(admission.Error,'permission changed'):owner._guard()
            owner.permit_epoch=None;profile.write_bytes(b'changed')
            with self.assertRaisesRegex(admission.Error,'profile changed'):owner._guard()

    def test_authorization_covers_original_window_not_only_allocated_work(self):
        now=1_000_000*admission.NS
        plan={'authorization':{'issued_at_epoch_seconds':999_999,'expires_at_epoch_seconds':1_346_203}}
        admission._window_coverage(plan,now,600*admission.NS)
        for field,value in (('issued_at_epoch_seconds',1_000_001),('expires_at_epoch_seconds',1_346_202),
                            ('expires_at_epoch_seconds',1_323_120)):
            with self.subTest(field=field,value=value):
                changed={'authorization':dict(plan['authorization'],**{field:value})}
                with self.assertRaisesRegex(admission.Error,'original four-day window'):
                    admission._window_coverage(changed,now,600*admission.NS)

    def test_retained_owner_guard_distinguishes_prior04_from_current14_reservation(self):
        package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
        previous=self.root/'source-admission-04.json';previous.write_bytes(b'previous')
        current=self.root/'source-admission-14.json';current.write_bytes(b'current')
        descriptor=os.open(self.root/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
        self.addCleanup(os.close,descriptor)
        owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
        owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor))
        owner.permit_epoch=admission.epoch(current.stat());owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))}
        owner.plan={};owner.trust={};owner.base=SimpleNamespace(view=Mock())
        owner.retained_bank=SimpleNamespace(check=Mock());owner.prior_epochs={'original-source-admission':list(admission.epoch(previous.stat()))}
        owner._state_raw=owner._state()
        with patch.object(admission,'DATA',self.root),patch.object(admission,'PACKAGE',package),\
             patch.object(admission,'protected',side_effect=lambda path:path.stat()):
            owner._guard();owner.retained_bank.check.assert_called_once();owner.base.view.assert_called_once()
            previous.write_bytes(b'changed retained reservation')
            with self.assertRaisesRegex(admission.Error,'preserved predecessor metadata changed'):owner._guard()

    def predecessor(self):
        prior=self.root/'prior';prior.mkdir();(prior/'native').mkdir()
        evidence=json.loads((ROOT/'docs/evidence/stage18/RESTART-CLOCK-STOP-20261203-04/stopped-status.json').read_bytes())
        documents={name:row['record'] for name,row in evidence['records'].items() if name in admission.PRIOR_FILES}
        documents['start.json']={'SOFTWARE_BOUNDARY_DOUBLE':True}
        documents['sources/author-complete.json']={'SOFTWARE_BOUNDARY_DOUBLE':True}
        for name in admission.PRIOR_FILES:
            if name.endswith('clock-raw.json'):documents[name]={'SOFTWARE_BOUNDARY_DOUBLE':True}
        bindings={}
        for name,record in documents.items():
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(admission.canonical(record));bindings[name]=admission.sha(path.read_bytes())
        declaration={'SOFTWARE_BOUNDARY_DOUBLE':True}
        reservation=self.root/'source-admission-04.json'
        reservation.write_bytes(admission.canonical(dict(declaration_sha256=admission.sha(admission.canonical(declaration)))))
        fields=dict(ActiveState='failed',MainPID='0',ControlPID='0',
            InvocationID='24e8c0dc63a14b4695ddfef4d9edf325',ExecMainStatus='1')
        result=SimpleNamespace(declaration=declaration,prior_epochs={})
        return prior,bindings,reservation,fields,result

    def predecessor_checks(self,bindings,reservation,fields):
        import stage18_demo_platform_v1 as platform
        import stage18_demo_retained_sources_v1 as retained
        held=ExitStack()
        held.enter_context(patch.object(admission,'DATA',self.root))
        held.enter_context(patch.object(admission,'PREDECESSOR',self.root/'prior'))
        held.enter_context(patch.object(admission,'SOURCE',ROOT))
        held.enter_context(patch.object(admission,'PRIOR_FILES',bindings))
        held.enter_context(patch.object(admission,'PRIOR_SOURCE_ADMISSION_SHA',admission.sha(reservation.read_bytes())))
        held.enter_context(patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()))
        held.enter_context(patch.object(platform,'_systemctl',return_value='\n'.join(key+'='+value for key,value in fields.items())))
        factory=held.enter_context(patch.object(retained,'RetainedBank',Mock(return_value=object())))
        return held,factory

    def test_exact_stopped_predecessor_is_bound_without_editing_it(self):
        prior,bindings,reservation,fields,result=self.predecessor()
        before={str(path):path.read_bytes() for path in prior.rglob('*') if path.is_file()}
        held,factory=self.predecessor_checks(bindings,reservation,fields)
        with held:admission._retained_predecessor(result,self.deadline)
        factory.assert_called_once()
        self.assertIs(result.retained_bank,factory.return_value)
        self.assertEqual(len(result.prior_epochs),len(bindings)+1)
        self.assertEqual(before,{str(path):path.read_bytes() for path in prior.rglob('*') if path.is_file()})

    def test_changed_predecessor_rejects_before_retained_owner(self):
        prior,bindings,reservation,fields,result=self.predecessor()
        (prior/'sources/failure.json').write_bytes(b'changed')
        held,factory=self.predecessor_checks(bindings,reservation,fields)
        with held,self.assertRaisesRegex(admission.Error,'predecessor bytes differ'):
            admission._retained_predecessor(result,self.deadline)
        factory.assert_not_called()

    def test_prior_execution_admission_or_native_data_forbids_replacement(self):
        prior,bindings,reservation,fields,result=self.predecessor()
        for name in ('execution-admission.json','native/unexpected'):
            path=prior/name;path.write_bytes(b'evidence')
            held,factory=self.predecessor_checks(bindings,reservation,fields)
            with held,self.assertRaises(admission.Error):admission._retained_predecessor(result,self.deadline)
            factory.assert_not_called();path.unlink()

    def test_wrong_predecessor_invocation_forbids_replacement(self):
        prior,bindings,reservation,fields,result=self.predecessor()
        fields['InvocationID']='different'
        held,factory=self.predecessor_checks(bindings,reservation,fields)
        with held,self.assertRaisesRegex(admission.Error,'stopped original invocation'):
            admission._retained_predecessor(result,self.deadline)
        factory.assert_not_called()

    @contextmanager
    def stopped_attempt(self,*,change=None,fields=None):
        prior=self.root/'stopped05';prior.mkdir();(prior/'native').mkdir()
        evidence=json.loads((ROOT/'docs/evidence/stage18/RESTART-ADMISSION-STOP-20261204-05/stopped-status.json').read_bytes())
        bindings={}
        for name in admission.STOPPED_FILES:
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(admission.canonical(evidence['records'][name]['record']))
            bindings[name]=admission.sha(path.read_bytes())
        declaration={'SOFTWARE_DECLARATION_DOUBLE':True}
        reservation=self.root/'source-admission-05.json'
        reservation.write_bytes(admission.canonical(dict(declaration_sha256=admission.sha(admission.canonical(declaration)))))
        owner=SimpleNamespace(declaration=declaration,prior_epochs={})
        if change is not None:change(prior)
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',
            InvocationID='d8465fe54c6a4849be305ce384a5e048',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'STOPPED_ATTEMPT',prior),\
             patch.object(admission,'STOPPED_FILES',bindings),\
             patch.object(admission,'STOPPED_SOURCE_ADMISSION_SHA',admission.sha(reservation.read_bytes())),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())):
            yield owner,prior

    def test_runtime05_saved_successes_are_only_stopped_history(self):
        with self.stopped_attempt() as (owner,prior):
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            admission._stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),len(admission.STOPPED_FILES)+1)
            self.assertFalse(hasattr(owner,'retained_bank'));self.assertFalse(hasattr(owner,'q15'))
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})

    def test_changed_runtime05_history_forbids_new_attempt(self):
        def changed(prior):(prior/'sources/failure.json').write_bytes(b'changed')
        with self.stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'runtime05 bytes differ'):
            admission._stopped_attempt(owner,self.deadline)

    def test_runtime05_native_entry_forbids_new_attempt(self):
        def changed(prior):(prior/'native/unexpected').write_bytes(b'evidence')
        with self.stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'native namespace is not empty'):
            admission._stopped_attempt(owner,self.deadline)

    def test_wrong_runtime05_invocation_forbids_new_attempt(self):
        with self.stopped_attempt(fields={'InvocationID':'different'}) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'stopped original invocation'):
            admission._stopped_attempt(owner,self.deadline)

    @contextmanager
    def last_stopped_attempt(self,*,change=None,fields=None):
        prior=self.root/'stopped06';prior.mkdir();(prior/'native').mkdir()
        evidence=json.loads((ROOT/'docs/evidence/stage18/RESTART-CLOCK-STOP-20261204-06/stopped-status.json').read_bytes())
        bindings={}
        for name in admission.LAST_STOPPED_FILES:
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True)
            record=evidence['records'][name]['record'] if name in evidence['records'] else {'SOFTWARE_RAW_DOUBLE':True}
            path.write_bytes(admission.canonical(record));bindings[name]=admission.sha(path.read_bytes())
        diagnostics={}
        for name in admission.DIAGNOSTIC_FILES:
            path=self.root/'diagnostics-d521'/name;path.parent.mkdir(parents=True,exist_ok=True)
            value=dict(verified=True,errors=[],partition_absent=True,maintenance_restoration_verified=True)
            if '/compaction/' in name:value=dict(verified=True,requested_value=1,observed_value=1)
            path.write_bytes(admission.canonical(value));diagnostics[name]=admission.sha(path.read_bytes())
        declaration={'SOFTWARE_DECLARATION_DOUBLE':True};reservation=self.root/'source-admission-06.json'
        reservation.write_bytes(admission.canonical(dict(declaration_sha256=admission.sha(admission.canonical(declaration)))))
        owner=SimpleNamespace(declaration=declaration,prior_epochs={})
        if change is not None:change(prior,self.root/'diagnostics-d521')
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='509a7293fa2946f28037928b2ef1ae2d',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'LAST_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'LAST_STOPPED_FILES',bindings),patch.object(admission,'DIAGNOSTIC_FILES',diagnostics),\
             patch.object(admission,'LAST_STOPPED_SOURCE_ADMISSION_SHA',admission.sha(reservation.read_bytes())),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())):
            yield owner,prior

    def test_runtime06_and_d521_restorations_bind_history_without_recreating_owners(self):
        with self.last_stopped_attempt() as (owner,prior):
            admission._last_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),len(admission.LAST_STOPPED_FILES)+len(admission.DIAGNOSTIC_FILES)+1)
            self.assertFalse(hasattr(owner,'retained_bank'));self.assertFalse(hasattr(owner,'q15'))

    def test_changed_d521_restoration_forbids_new_attempt(self):
        def changed(prior,diagnostics):
            (diagnostics/'condition-0/compaction/restoration.json').write_bytes(b'changed')
        with self.last_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'D521 restoration bytes differ'):
            admission._last_stopped_attempt(owner,self.deadline)

    def test_runtime06_admitted_native_namespace_forbids_new_attempt(self):
        def changed(prior,diagnostics):(prior/'execution-admission.json').write_bytes(b'evidence')
        with self.last_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'continued beyond failed near clock'):
            admission._last_stopped_attempt(owner,self.deadline)

    def test_wrong_runtime06_invocation_forbids_new_attempt(self):
        with self.last_stopped_attempt(fields={'InvocationID':'different'}) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'runtime06 is not the stopped original invocation'):
            admission._last_stopped_attempt(owner,self.deadline)

    @contextmanager
    def prestart_stopped_attempt(self,*,change=None,fields=None):
        prior=self.root/'stopped07';prior.mkdir();(prior/'native').mkdir()
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            (prior/'store'/name).mkdir(parents=True,exist_ok=True)
        evidence=json.loads((ROOT/'docs/evidence/stage18/RESTART-PRESTART-STOP-20261204-07/stopped-status.json').read_bytes())
        launch=json.loads((ROOT/'docs/evidence/stage18/RESTART-LAUNCH-20261204-07/launch-observation-v2.json').read_bytes())
        bindings={}
        for name in admission.PRESTART_STOPPED_FILES:
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True)
            value=evidence['records'][name]['record'] if name in evidence['records'] else launch['publications']['stage18-demo-07/'+name]['record']
            path.write_bytes(admission.canonical(value));bindings[name]=admission.sha(path.read_bytes())
        declaration={'SOFTWARE_DECLARATION_DOUBLE':True};reservation=self.root/'source-admission-07.json'
        reservation.write_bytes(admission.canonical(dict(declaration_sha256=admission.sha(admission.canonical(declaration)))))
        owner=SimpleNamespace(declaration=declaration,prior_epochs={})
        if change is not None:change(prior)
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='e8a4814b2cf8492cb02ec1e11511d34a',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'PRESTART_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'PRESTART_STOPPED_FILES',bindings),\
             patch.object(admission,'PRESTART_STOPPED_SOURCE_ADMISSION_SHA',admission.sha(reservation.read_bytes())),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())):
            yield owner,prior

    def test_runtime07_qualified_results_remain_only_stopped_history(self):
        with self.prestart_stopped_attempt() as (owner,prior):
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            admission._prestart_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),len(admission.PRESTART_STOPPED_FILES)+1)
            self.assertFalse(hasattr(owner,'retained_bank'));self.assertFalse(hasattr(owner,'q15'))
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})

    def test_changed_runtime07_history_forbids_new_attempt(self):
        def changed(prior):(prior/'sources/failure.json').write_bytes(b'changed')
        with self.prestart_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'runtime07 bytes differ'):
            admission._prestart_stopped_attempt(owner,self.deadline)

    def test_runtime07_native_entry_forbids_new_attempt(self):
        def changed(prior):(prior/'native/unexpected').write_bytes(b'evidence')
        with self.prestart_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'native namespace is not empty'):
            admission._prestart_stopped_attempt(owner,self.deadline)

    def test_runtime07_store_transaction_forbids_new_attempt(self):
        def changed(prior):(prior/'store/intents/unexpected').write_bytes(b'evidence')
        with self.prestart_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'Store transactions exist'):
            admission._prestart_stopped_attempt(owner,self.deadline)

    def test_wrong_runtime07_invocation_forbids_new_attempt(self):
        with self.prestart_stopped_attempt(fields={'InvocationID':'different'}) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'runtime07 is not the stopped original invocation'):
            admission._prestart_stopped_attempt(owner,self.deadline)

    @contextmanager
    def collection_stopped_attempt(self,*,change=None,fields=None,rehash=False):
        prior=self.root/'stopped08';prior.mkdir();(prior/'native').mkdir();(prior/'final').mkdir()
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            (prior/'store'/name).mkdir(parents=True,exist_ok=True)
        evidence=json.loads((ROOT/'docs/evidence/stage18/RESTART-COLLECTION-STOP-20261204-08/stopped-status.json').read_bytes())
        native=json.loads((ROOT/'docs/evidence/stage18/RESTART-COLLECTION-STOP-20261204-08/native-metadata.json').read_bytes())
        launch=json.loads((ROOT/'docs/evidence/stage18/RESTART-LAUNCH-20261204-08/launch-observation-v2.json').read_bytes())
        bindings={}
        for name in admission.COLLECTION_STOPPED_FILES:
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True)
            value=(evidence['records'][name] if name in evidence['records'] else native[name]
                   if name in native else launch['publications']['stage18-demo-08/'+name])['record']
            path.write_bytes(admission.canonical(value));bindings[name]=admission.sha(path.read_bytes())
        declaration={'SOFTWARE_DECLARATION_DOUBLE':True};reservation=self.root/'source-admission-08.json'
        reservation.write_bytes(admission.canonical(dict(declaration_sha256=admission.sha(admission.canonical(declaration)))))
        owner=SimpleNamespace(declaration=declaration,prior_epochs={})
        if change is not None:change(prior)
        if rehash:bindings={name:admission.sha((prior/name).read_bytes()) for name in bindings}
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='138e3e09454a455ca91498803a82ade1',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'COLLECTION_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'COLLECTION_STOPPED_FILES',bindings),\
             patch.object(admission,'COLLECTION_STOPPED_SOURCE_ADMISSION_SHA',admission.sha(reservation.read_bytes())),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())):
            yield owner,prior

    def test_runtime08_granted_failure_remains_only_stopped_history(self):
        with self.collection_stopped_attempt() as (owner,prior):
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            admission._collection_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),len(admission.COLLECTION_STOPPED_FILES)+1)
            self.assertFalse(hasattr(owner,'retained_bank'));self.assertFalse(hasattr(owner,'q15'))
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})

    def test_changed_runtime08_history_forbids_new_attempt(self):
        def changed(prior):(prior/'controller/terminal.json').write_bytes(b'changed')
        with self.collection_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'runtime08 bytes differ'):
            admission._collection_stopped_attempt(owner,self.deadline)

    def test_runtime08_unknown_native_prefix_forbids_new_attempt_without_deletion(self):
        def changed(prior):(prior/'native/unexpected').write_bytes(b'failed prefix')
        with self.collection_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'native inventory differs'):
            admission._collection_stopped_attempt(owner,self.deadline)
        self.assertEqual((prior/'native/unexpected').read_bytes(),b'failed prefix')

    def test_runtime08_store_transaction_forbids_new_attempt(self):
        def changed(prior):(prior/'store/intents/unexpected').write_bytes(b'evidence')
        with self.collection_stopped_attempt(change=changed) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'Store transactions exist'):
            admission._collection_stopped_attempt(owner,self.deadline)

    def test_wrong_runtime08_invocation_forbids_new_attempt(self):
        with self.collection_stopped_attempt(fields={'InvocationID':'different'}) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'runtime08 is not the stopped original invocation'):
            admission._collection_stopped_attempt(owner,self.deadline)

    def test_runtime08_grant_or_cleanup_contradiction_rejects_even_with_matching_hash(self):
        def changed(prior):
            path=prior/'controller/grant-sent.json';value=json.loads(path.read_bytes())
            value['native_start_grant_sent']=False;path.write_bytes(admission.canonical(value))
        with self.collection_stopped_attempt(change=changed,rehash=True) as (owner,prior),\
             self.assertRaisesRegex(admission.Error,'grant/failure/native cleanup differs'):
            admission._collection_stopped_attempt(owner,self.deadline)

    @contextmanager
    def q15_stopped_attempt(self,*,change=None,fields=None,rehash=False):
        prior=Path(tempfile.mkdtemp(prefix='stopped09-',dir=self.root));(prior/'native').mkdir()
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            (prior/'store'/name).mkdir(parents=True,exist_ok=True)
        for name in ('scope.json','owner.lock'):(prior/'store'/name).write_bytes(b'SOFTWARE OLD STORE METADATA')
        evidence=json.loads((ROOT/'docs/evidence/stage18/STATUS-20261204-2242-09/observed-status.json').read_bytes())
        launch=json.loads((ROOT/'docs/evidence/stage18/RESTART-LAUNCH-20261204-09/launch-observation-v2.json').read_bytes())
        bindings={}
        for name in admission.Q15_STOPPED_FILES:
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True)
            value=(evidence['records'][name] if name in evidence['records'] else launch['publications']['stage18-demo-09/'+name])['record']
            path.write_bytes(admission.canonical(value));bindings[name]=admission.sha(path.read_bytes())
        declaration=json.loads((ROOT/admission.LEGACY_DECLARATION).read_bytes());reservation=self.root/'source-admission-09.json'
        reservation.write_bytes(admission.canonical(dict(declaration_sha256=admission.sha(admission.canonical(declaration)))))
        reservation_digest=admission.sha(reservation.read_bytes())
        owner=SimpleNamespace(declaration=declaration,prior_epochs={})
        if change is not None:change(prior)
        if rehash:bindings={name:admission.sha((prior/name).read_bytes()) for name in bindings}
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='dfa043625ff440cfa1c514e9583aa275',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'Q15_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'Q15_STOPPED_FILES',bindings),\
             patch.object(admission,'Q15_STOPPED_SOURCE_ADMISSION_SHA',reservation_digest),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())) as manager:
            yield owner,prior,manager

    def test_runtime09_pins_match_recorded_evidence_without_reencoding_history(self):
        evidence=json.loads((ROOT/'docs/evidence/stage18/STATUS-20261204-2242-09/observed-status.json').read_bytes())
        launch=json.loads((ROOT/'docs/evidence/stage18/RESTART-LAUNCH-20261204-09/launch-observation-v2.json').read_bytes())
        self.assertEqual(len(admission.Q15_STOPPED_FILES),9)
        for name,digest in admission.Q15_STOPPED_FILES.items():
            recorded=(evidence['records'][name] if name in evidence['records'] else launch['publications']['stage18-demo-09/'+name])
            self.assertEqual(digest,recorded['sha256'],name)
        self.assertEqual(admission.Q15_STOPPED_SOURCE_ADMISSION_SHA,launch['publications']['source-admission-09.json']['sha256'])

    def test_runtime10_guard_checks_each_old09_epoch_and_current14_reservation(self):
        with self.q15_stopped_attempt() as (probe,prior,_):
            admission._q15_stopped_attempt(probe,self.deadline)
            package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
            current=self.root/'source-admission-14.json';current.write_bytes(b'current10')
            original=self.root/'source-admission-04.json';original.write_bytes(b'original04')
            descriptor=os.open(self.root/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
            self.addCleanup(os.close,descriptor);fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
            owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
            owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor))
            owner.permit_epoch=admission.epoch(current.stat());owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))}
            owner.plan={};owner.trust={};owner.base=SimpleNamespace(view=Mock());owner.retained_bank=SimpleNamespace(check=Mock())
            owner.prior_epochs=probe.prior_epochs|{'original-source-admission':list(admission.epoch(original.stat()))}
            with patch.object(admission,'PACKAGE',package):
                owner._state_raw=owner._state();owner._guard()
                mutations=[prior/name for name in admission.Q15_STOPPED_FILES]+[self.root/'source-admission-09.json',original,current]
                for path in mutations:
                    with self.subTest(path=path):
                        raw=path.read_bytes();path.write_bytes(raw+b'CHANGED')
                        message='prospective source permission changed' if path==current else 'preserved predecessor metadata changed'
                        with self.assertRaisesRegex(admission.Error,message):owner._guard()
                        path.write_bytes(raw)
                        # Rebaseline only the SOFTWARE fixture between independent mutations.
                        if path==current:owner.permit_epoch=admission.epoch(path.stat())
                        else:
                            label=('original-source-admission' if path==original else 'q15stopped09-reservation'
                                   if path.name=='source-admission-09.json' else 'q15stopped09/'+str(path.relative_to(prior)))
                            owner.prior_epochs[label]=list(admission.epoch(path.stat()))
                        owner._state_raw=owner._state();owner._guard()

    def test_runtime09_q15_failure_adds_ten_cold_epochs_without_editing_history(self):
        with self.q15_stopped_attempt() as (owner,prior,manager):
            # Independently enumerate the old namespaces, including diagnostic epochs.
            groups=[('',admission.PRIOR_FILES),('stopped05/',admission.STOPPED_FILES),
                    ('stopped06/',admission.LAST_STOPPED_FILES),('d521/',admission.DIAGNOSTIC_FILES),
                    ('prestart07/',admission.PRESTART_STOPPED_FILES),('collection08/',admission.COLLECTION_STOPPED_FILES)]
            cold={prefix+name:['SOFTWARE OLD EPOCH',name] for prefix,files in groups for name in files}
            cold.update({name:['SOFTWARE OLD RESERVATION'] for name in ('original-source-admission',
                'stopped05-reservation','stopped06-reservation','prestart07-reservation','collection08-reservation')})
            self.assertEqual(len(cold),60);owner.prior_epochs=copy.deepcopy(cold)
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            admission._q15_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),70)
            self.assertEqual({name:owner.prior_epochs[name] for name in cold},cold)
            self.assertEqual(set(owner.prior_epochs)-set(cold),
                {'q15stopped09/'+name for name in admission.Q15_STOPPED_FILES}|{'q15stopped09-reservation'})
            self.assertFalse(hasattr(owner,'retained_bank'));self.assertFalse(hasattr(owner,'q15'))
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})
            self.assertEqual(manager.call_args.args[1],'cpu-prefetch-stage18-demo-operator-09.service')

    def test_runtime09_changed_history_or_reservation_never_admits_replacement(self):
        for name in ('sources/failure.json','reservation'):
            def changed(prior):
                path=self.root/'source-admission-09.json' if name=='reservation' else prior/name
                path.write_bytes(b'changed original bytes')
            with self.subTest(name=name),self.q15_stopped_attempt(change=changed) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime09 (bytes|reservation) differ'):
                admission._q15_stopped_attempt(owner,self.deadline)

    def test_runtime09_wrong_invocation_or_live_process_forbids_replacement(self):
        for fields in ({'InvocationID':'different'},{'ActiveState':'active'},{'MainPID':'17'},
                       {'ControlPID':'19'},{'ExecMainStatus':'0'}):
            with self.subTest(fields=fields),self.q15_stopped_attempt(fields=fields) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime09 is not the stopped original invocation'):
                admission._q15_stopped_attempt(owner,self.deadline)

    def test_runtime09_execution_artifacts_forbid_replacement_without_deleting_them(self):
        for name in ('native/unexpected','controller','execution-admission.json','final','store/unexpected'):
            def changed(prior):(prior/name).write_bytes(b'preserved attempt evidence')
            with self.subTest(name=name),self.q15_stopped_attempt(change=changed) as (owner,prior,_):
                with self.assertRaisesRegex(admission.Error,'runtime09 (native namespace|already admitted|Store inventory)'):
                    admission._q15_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/name).read_bytes(),b'preserved attempt evidence')

    def test_runtime09_any_store_transaction_forbids_replacement_without_deletion(self):
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            def changed(prior):(prior/'store'/name/'unexpected').write_bytes(b'old transaction')
            with self.subTest(name=name),self.q15_stopped_attempt(change=changed) as (owner,prior,_):
                with self.assertRaisesRegex(admission.Error,'runtime09 Store transactions exist'):
                    admission._q15_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/'store'/name/'unexpected').read_bytes(),b'old transaction')

    def test_runtime09_q15_fault_or_success_contradiction_rejects_even_with_matching_hash(self):
        for field,value in (('status','Q15_RW_VERIFIED'),('failure','different'),('clock_and_q15_evidence_complete',True),
                            ('console_hex',''),('regular','minor_faults=0'),('pointer','minor_faults=1')):
            def changed(prior):
                path=prior/'q15-qualification/terminal.json';record=json.loads(path.read_bytes())
                if field in ('regular','pointer'):
                    console=bytes.fromhex(record['console_hex']).decode()
                    old=('regular_stream minor_faults=1' if field=='regular' else 'pointer_dependent minor_faults=0')
                    console=console.replace(old,('regular_stream ' if field=='regular' else 'pointer_dependent ')+value)
                    record['console_hex']=console.encode().hex()
                else:record[field]=value
                path.write_bytes(admission.canonical(record))
            with self.subTest(field=field),self.q15_stopped_attempt(change=changed,rehash=True) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime09 Q15'):
                admission._q15_stopped_attempt(owner,self.deadline)

    def test_runtime09_source_clock_cleanup_or_restoration_contradictions_reject_with_matching_hash(self):
        mutations=[('sources/verified-bank.json',('actual_verification_process_observation','source_count'),71),
            ('sources/verified-bank.json',('actual_verification_process_observation','actual_workers_reaped'),False),
            ('clock-qualification/near/result.json',('outcomes','selected_pair_passed'),False),
            ('clock-qualification/far/result.json',('cleanup','returncode'),1),
            ('q15-qualification/terminal.json',('cleanup','leader_reaped'),False),
            ('q15-qualification/terminal.json',('cleanup','process_group_gone'),False),
            ('q15-qualification/terminal.json',('cleanup','cleanup_deadline_overrun'),True),
            ('platform/normal-restoration.json',('compaction_restoration_verified',),False),
            ('platform/normal-restoration.json',('isolation','controller_affinity_restoration_verified'),False),
            ('platform/normal-restoration.json',('isolation','maintenance_restoration_verified'),False)]
        for name,keys,value in mutations:
            def changed(prior):
                path=prior/name;record=json.loads(path.read_bytes());target=record
                for key in keys[:-1]:target=target[key]
                target[keys[-1]]=value;path.write_bytes(admission.canonical(record))
            with self.subTest(name=name,keys=keys),self.q15_stopped_attempt(change=changed,rehash=True) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime09'):
                admission._q15_stopped_attempt(owner,self.deadline)

    @contextmanager
    def handoff_stopped_attempt(self,*,change=None,fields=None,rehash=False,raw_change=None):
        """Actual metadata capsules; only stand-only raw streaming and systemd are doubles."""
        prior=Path(tempfile.mkdtemp(prefix='handoff10-',dir=self.root));(prior/'native').mkdir();(prior/'final').mkdir()
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            (prior/'store'/name).mkdir(parents=True,exist_ok=True)
        for name in ('scope.json','owner.lock'):(prior/'store'/name).write_bytes(b'SOFTWARE STORE METADATA')
        documents=json.loads((ROOT/'docs/evidence/stage18/RETENTION-D528-20261205-01/stopped-runtime10-metadata.json').read_bytes())
        bindings=dict(admission.HANDOFF_STOPPED_FILES)
        for name,digest in bindings.items():
            row=documents[name];raw=admission.canonical(row['record'])
            self.assertEqual(admission.sha(raw),digest,name);self.assertEqual(len(raw),row['size_bytes'],name)
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(0o400)
        reservation=self.root/'source-admission-10.json'
        if reservation.exists():reservation.chmod(0o600)  # Reset only the local SOFTWARE fixture between subtests.
        reservation.write_bytes(admission.canonical(documents[reservation.name]['record']));reservation.chmod(0o400)
        self.assertEqual(admission.sha(reservation.read_bytes()),admission.HANDOFF_STOPPED_SOURCE_ADMISSION_SHA)
        for name in admission.HANDOFF_STOPPED_RAW:
            path=prior/'native'/name;path.write_bytes(b'SOFTWARE RAW IO BOUNDARY ONLY');path.chmod(0o400)
        owner=SimpleNamespace(declaration=json.loads((ROOT/admission.LEGACY_DECLARATION).read_bytes()),prior_epochs={})
        if change is not None:change(prior)
        if rehash:bindings={name:admission.sha((prior/name).read_bytes()) for name in bindings}
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='38b55c5737ea42e989a9a5caee40daec',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        def stream(path,maximum,deadline):
            self.assertEqual(path.parent,prior/'native');self.assertEqual(deadline,self.deadline)
            row=dict(admission.HANDOFF_STOPPED_RAW[path.name]);self.assertEqual(maximum,row['size_bytes'])
            if raw_change is not None:row=raw_change(path,row)
            return row
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'HANDOFF_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'HANDOFF_STOPPED_FILES',bindings),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(admission,'_hash_file',side_effect=stream) as hashes,\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())) as manager:
            yield owner,prior,hashes,manager

    def test_runtime10_handoff_preserves_seventy_epochs_adds_twenty_six_and_hashes_six_once(self):
        with self.handoff_stopped_attempt() as (owner,prior,hashes,manager):
            groups=[('',admission.PRIOR_FILES),('stopped05/',admission.STOPPED_FILES),
                ('stopped06/',admission.LAST_STOPPED_FILES),('d521/',admission.DIAGNOSTIC_FILES),
                ('prestart07/',admission.PRESTART_STOPPED_FILES),('collection08/',admission.COLLECTION_STOPPED_FILES),
                ('q15stopped09/',admission.Q15_STOPPED_FILES)]
            cold={prefix+name:['SOFTWARE COLD EPOCH',name] for prefix,files in groups for name in files}
            cold.update({name:['SOFTWARE COLD RESERVATION'] for name in ('original-source-admission',
                'stopped05-reservation','stopped06-reservation','prestart07-reservation','collection08-reservation',
                'q15stopped09-reservation')})
            self.assertEqual(len(cold),70);owner.prior_epochs=copy.deepcopy(cold)
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            admission._handoff_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),96)
            self.assertEqual({name:owner.prior_epochs[name] for name in cold},cold)
            self.assertEqual(set(owner.prior_epochs)-set(cold),{'handoff10/'+name for name in admission.HANDOFF_STOPPED_FILES}|
                {'handoff10-reservation'}|{'handoff10-raw/'+name for name in admission.HANDOFF_STOPPED_RAW})
            self.assertEqual(hashes.call_count,6)
            self.assertEqual({call.args[0].name for call in hashes.call_args_list},set(admission.HANDOFF_STOPPED_RAW))
            self.assertEqual(sum(call.args[1] for call in hashes.call_args_list),758324765)
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})
            self.assertEqual(set(vars(owner)),{'declaration','prior_epochs'})
            self.assertEqual(manager.call_args.args[1],'cpu-prefetch-stage18-demo-operator-10.service')
            # The actual global grant is true while the isolation component's grant flag is false.
            self.assertTrue(json.loads((prior/'controller/grant-sent.json').read_bytes())['native_start_grant_sent'])
            self.assertFalse(json.loads((prior/'platform/normal-restoration.json').read_bytes())['isolation']['native_start_grant_sent'])

    def test_runtime10_changed_metadata_or_reservation_rejects_without_raw_hashing(self):
        for name in ('controller/terminal.json','reservation'):
            def changed(prior):
                path=self.root/'source-admission-10.json' if name=='reservation' else prior/name
                path.chmod(0o600);path.write_bytes(b'changed original metadata')
            with self.subTest(name=name),self.handoff_stopped_attempt(change=changed) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime10 (bytes|reservation) differ'):
                    admission._handoff_stopped_attempt(owner,self.deadline)
                hashes.assert_not_called()

    def test_runtime10_unknown_raw_or_native_ledger_is_retained_and_rejected(self):
        for name in ('unexpected.bin','s18-native-session-ledger.json'):
            def changed(prior):(prior/'native'/name).write_bytes(b'preserved failed artifact')
            with self.subTest(name=name),self.handoff_stopped_attempt(change=changed) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime10 native inventory differs'):
                    admission._handoff_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/'native'/name).read_bytes(),b'preserved failed artifact');hashes.assert_not_called()

    def test_runtime10_changed_raw_hash_size_or_permission_rejects(self):
        for field in ('sha256','size_bytes','permission'):
            def stream(path,row):
                if field=='sha256':row['sha256']='0'*64
                elif field=='size_bytes':row['size_bytes']-=1
                return row
            def changed(prior):
                if field=='permission':(prior/'native'/next(iter(admission.HANDOFF_STOPPED_RAW))).chmod(0o600)
            with self.subTest(field=field),self.handoff_stopped_attempt(change=changed,raw_change=stream) as (owner,prior,_,_):
                with self.assertRaisesRegex(admission.Error,'runtime10 raw (bytes|protected mode) differ'):
                    admission._handoff_stopped_attempt(owner,self.deadline)

    def test_runtime10_publication_custody_and_global_grant_contradictions_reject_with_matching_pins(self):
        mutations=[('native/s18-e0-checkpoint.json',('archive_custody_verified',),True),
            ('native/s18-e0-checkpoint.json',('callback_succeeded',),False),
            ('native/s18-e0-checkpoint.json',('native_returned',),False),
            ('native/s18-e0-checkpoint.json',('native_complete',),False),
            ('native/s18-e0-checkpoint.json',('unconfirmed_capture_write_may_exist',),True),
            ('native/s18-e0-checkpoint.json',('publication_write_attempts',),5),
            ('native/s18-e0-checkpoint.json',('verified_capture_artifacts',),[]),
            ('controller/grant-sent.json',('native_start_grant_sent',),False),
            ('controller/terminal.json',('native_process','native_start_grant_sent'),False),
            ('controller/terminal.json',('captures_acknowledged',),1),
            ('controller/terminal.json',('final_custody_verified',),True)]
        for name,keys,value in mutations:
            def changed(prior):
                path=prior/name;record=json.loads(path.read_bytes());target=record
                for key in keys[:-1]:target=target[key]
                target[keys[-1]]=value;path.chmod(0o600);path.write_bytes(admission.canonical(record));path.chmod(0o400)
            with self.subTest(name=name,keys=keys),self.handoff_stopped_attempt(change=changed,rehash=True) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime10'):
                    admission._handoff_stopped_attempt(owner,self.deadline)
                hashes.assert_not_called()

    def test_runtime10_final_exit_and_store_publications_forbid_replacement_without_deletion(self):
        names=['final/terminal.json','exit/completion.json']+['store/'+name+'/old' for name in
            ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts')]
        for name in names:
            def changed(prior):(prior/name).write_bytes(b'preserved publication')
            with self.subTest(name=name),self.handoff_stopped_attempt(change=changed) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime10 (final|exit|Store)'):
                    admission._handoff_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/name).read_bytes(),b'preserved publication');hashes.assert_not_called()

    def test_runtime10_wrong_original_invocation_or_live_process_forbids_replacement(self):
        for fields in ({'InvocationID':'different'},{'MainPID':'17'},{'ControlPID':'19'},
                       {'ActiveState':'active'},{'ExecMainStatus':'0'}):
            with self.subTest(fields=fields),self.handoff_stopped_attempt(fields=fields) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime10 is not the stopped original invocation'):
                    admission._handoff_stopped_attempt(owner,self.deadline)
                hashes.assert_not_called()

    def test_runtime10_history_cannot_reconstitute_qualification_or_admit_a_success_receipt(self):
        for name,keys,value in [('q15-qualification/terminal.json',('status',),'STOPPED'),
            ('q15-qualification/terminal.json',('read_result',),None),('q15-qualification/terminal.json',('write_result',),None),
            ('q15-qualification/terminal.json',('cleanup','process_group_gone'),False),
            ('clock-qualification/near/result.json',('outcomes','selected_pair_passed'),False),
            ('clock-qualification/far/result.json',('cleanup','returncode'),1),
            ('controller/terminal.json',('status',),'COMPLETE'),
            ('controller/terminal.json',('native_process','supervisor_released'),False),
            ('platform/normal-restoration.json',('isolation','maintenance_restoration_verified'),False),
            ('platform/normal-restoration.json',('isolation','controller_affinity_restoration_verified'),False),
            ('sources/verified-bank.json',('actual_verification_process_observation','source_count'),71)]:
            def changed(prior):
                path=prior/name;record=json.loads(path.read_bytes());target=record
                for key in keys[:-1]:target=target[key]
                target[keys[-1]]=value;path.chmod(0o600);path.write_bytes(admission.canonical(record));path.chmod(0o400)
            with self.subTest(name=name,keys=keys),self.handoff_stopped_attempt(change=changed,rehash=True) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime10'):
                    admission._handoff_stopped_attempt(owner,self.deadline)
                self.assertEqual(set(vars(owner)),{'declaration','prior_epochs'});hashes.assert_not_called()

    def test_runtime11_guard_checks_handoff_raw_epochs_without_rehashing_each_checkpoint(self):
        with self.handoff_stopped_attempt() as (probe,prior,hashes,_):
            admission._handoff_stopped_attempt(probe,self.deadline)
            package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
            current=self.root/'source-admission-14.json';current.write_bytes(b'current11')
            descriptor=os.open(self.root/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
            self.addCleanup(os.close,descriptor);fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
            owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
            owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor))
            owner.permit_epoch=admission.epoch(current.stat());owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))}
            owner.plan={};owner.trust={};owner.base=SimpleNamespace(view=Mock());owner.retained_bank=SimpleNamespace(check=Mock())
            owner.prior_epochs=probe.prior_epochs
            with patch.object(admission,'PACKAGE',package):
                owner._state_raw=owner._state();owner._guard();owner._guard()
                for name in admission.HANDOFF_STOPPED_RAW:
                    path=prior/'native'/name;raw=path.read_bytes();path.chmod(0o600);path.write_bytes(raw+b'CHANGED');path.chmod(0o400)
                    with self.subTest(name=name),self.assertRaisesRegex(admission.Error,'preserved predecessor metadata changed'):
                        owner._guard()
                    path.chmod(0o600);path.write_bytes(raw);path.chmod(0o400)
                    owner.prior_epochs['handoff10-raw/'+name]=list(admission.epoch(path.stat()))
                    owner._state_raw=owner._state();owner._guard()
            self.assertEqual(hashes.call_count,6)

    @contextmanager
    def next_q15_stopped_attempt(self,*,change=None,fields=None,rehash=False):
        """Use actual runtime11 capsules; only systemd/protected ancestry are SOFTWARE doubles."""
        prior=Path(tempfile.mkdtemp(prefix='q15stopped11-',dir=self.root));(prior/'native').mkdir()
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            (prior/'store'/name).mkdir(parents=True,exist_ok=True)
        for name in ('scope.json','owner.lock'):(prior/'store'/name).write_bytes(b'SOFTWARE STORE METADATA')
        evidence=json.loads((ROOT/'docs/evidence/stage18/STATUS-20261205-1112-11/observed-status.json').read_bytes())
        launch=json.loads((ROOT/'docs/evidence/stage18/RESTART-LAUNCH-20261205-11/launch-observation-v2.json').read_bytes())
        bindings=dict(admission.NEXT_Q15_STOPPED_FILES)
        for name,digest in bindings.items():
            record=(evidence['records'][name] if name in evidence['records'] else launch['publications']['stage18-demo-11/'+name])
            raw=admission.canonical(record['record']);self.assertEqual(admission.sha(raw),digest,name)
            self.assertEqual(len(raw),record['size_bytes'],name)
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        reservation=self.root/'source-admission-11.json'
        reservation.write_bytes(admission.canonical(launch['publications'][reservation.name]['record']))
        self.assertEqual(admission.sha(reservation.read_bytes()),admission.NEXT_Q15_STOPPED_SOURCE_ADMISSION_SHA)
        owner=SimpleNamespace(declaration=json.loads((ROOT/admission.LEGACY_DECLARATION).read_bytes()),prior_epochs={})
        if change is not None:change(prior)
        if rehash:bindings={name:admission.sha((prior/name).read_bytes()) for name in bindings}
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='61ef33ece33f48899d8cc17b22374b17',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'NEXT_Q15_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'NEXT_Q15_STOPPED_FILES',bindings),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())) as manager:
            yield owner,prior,manager

    def test_runtime11_q15_stop_preserves_ninety_six_epochs_adds_ten_without_reusing_owners(self):
        with self.next_q15_stopped_attempt() as (owner,prior,manager):
            groups=[('',admission.PRIOR_FILES),('stopped05/',admission.STOPPED_FILES),
                ('stopped06/',admission.LAST_STOPPED_FILES),('d521/',admission.DIAGNOSTIC_FILES),
                ('prestart07/',admission.PRESTART_STOPPED_FILES),('collection08/',admission.COLLECTION_STOPPED_FILES),
                ('q15stopped09/',admission.Q15_STOPPED_FILES),('handoff10/',admission.HANDOFF_STOPPED_FILES),
                ('handoff10-raw/',admission.HANDOFF_STOPPED_RAW)]
            cold={prefix+name:['SOFTWARE COLD EPOCH',name] for prefix,files in groups for name in files}
            cold.update({name:['SOFTWARE COLD RESERVATION'] for name in ('original-source-admission',
                'stopped05-reservation','stopped06-reservation','prestart07-reservation','collection08-reservation',
                'q15stopped09-reservation','handoff10-reservation')})
            self.assertEqual(len(cold),96);owner.prior_epochs=copy.deepcopy(cold)
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            with patch.object(admission,'_hash_file',side_effect=AssertionError('no historical raw rehash')):
                admission._next_q15_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),106)
            self.assertEqual({name:owner.prior_epochs[name] for name in cold},cold)
            self.assertEqual(set(owner.prior_epochs)-set(cold),
                {'q15stopped11/'+name for name in admission.NEXT_Q15_STOPPED_FILES}|{'q15stopped11-reservation'})
            self.assertEqual(set(vars(owner)),{'declaration','prior_epochs'})
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})
            self.assertEqual(manager.call_args.args[1],'cpu-prefetch-stage18-demo-operator-11.service')

    def test_runtime11_changed_metadata_or_reservation_never_admits_replacement(self):
        for name in ('sources/failure.json','reservation'):
            def changed(prior):
                path=self.root/'source-admission-11.json' if name=='reservation' else prior/name
                path.write_bytes(b'changed original bytes')
            with self.subTest(name=name),self.next_q15_stopped_attempt(change=changed) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime11 (bytes|reservation) differ'):
                admission._next_q15_stopped_attempt(owner,self.deadline)

    def test_runtime11_wrong_invocation_or_live_process_forbids_replacement(self):
        for fields in ({'InvocationID':'different'},{'ActiveState':'active'},{'MainPID':'17'},
                       {'ControlPID':'19'},{'ExecMainStatus':'0'}):
            with self.subTest(fields=fields),self.next_q15_stopped_attempt(fields=fields) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime11 is not the stopped original invocation'):
                admission._next_q15_stopped_attempt(owner,self.deadline)

    def test_runtime11_execution_artifacts_forbid_replacement_without_deleting_them(self):
        for name in ('native/unexpected','controller','execution-admission.json','final','exit','store/unexpected'):
            def changed(prior):(prior/name).write_bytes(b'preserved attempt evidence')
            with self.subTest(name=name),self.next_q15_stopped_attempt(change=changed) as (owner,prior,_):
                with self.assertRaisesRegex(admission.Error,'runtime11 (native namespace|already admitted|Store inventory)'):
                    admission._next_q15_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/name).read_bytes(),b'preserved attempt evidence')

    def test_runtime11_store_transaction_forbids_replacement_without_deletion(self):
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            def changed(prior):(prior/'store'/name/'unexpected').write_bytes(b'old transaction')
            with self.subTest(name=name),self.next_q15_stopped_attempt(change=changed) as (owner,prior,_):
                with self.assertRaisesRegex(admission.Error,'runtime11 Store transactions exist'):
                    admission._next_q15_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/'store'/name/'unexpected').read_bytes(),b'old transaction')

    def test_runtime11_fault_or_closed_success_contradiction_rejects_with_matching_hashes(self):
        for field,value in (('status','Q15_RW_VERIFIED'),('failure','different'),('clock_and_q15_evidence_complete',True),
                            ('console_hex',''),('regular','minor_faults=0'),('pointer','minor_faults=1')):
            def changed(prior):
                path=prior/'q15-qualification/terminal.json';record=json.loads(path.read_bytes())
                if field in ('regular','pointer'):
                    console=bytes.fromhex(record['console_hex']).decode()
                    old=('regular_stream minor_faults=1' if field=='regular' else 'pointer_dependent minor_faults=0')
                    console=console.replace(old,('regular_stream ' if field=='regular' else 'pointer_dependent ')+value)
                    record['console_hex']=console.encode().hex()
                else:record[field]=value
                path.write_bytes(admission.canonical(record))
            with self.subTest(field=field),self.next_q15_stopped_attempt(change=changed,rehash=True) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime11 Q15'):
                admission._next_q15_stopped_attempt(owner,self.deadline)

    def test_runtime11_replay_clock_cleanup_restoration_contradictions_reject_with_matching_hashes(self):
        mutations=[('sources/verified-bank.json',('actual_verification_process_observation','source_count'),71),
            ('sources/verified-bank.json',('actual_verification_process_observation','actual_workers_reaped'),False),
            ('clock-qualification/near/result.json',('outcomes','selected_pair_passed'),False),
            ('clock-qualification/far/result.json',('cleanup','returncode'),1),
            ('q15-qualification/terminal.json',('cleanup','leader_reaped'),False),
            ('q15-qualification/terminal.json',('cleanup','process_group_gone'),False),
            ('q15-qualification/terminal.json',('cleanup','cleanup_deadline_overrun'),True),
            ('platform/normal-restoration.json',('compaction_restoration_verified',),False),
            ('platform/normal-restoration.json',('isolation','controller_affinity_restoration_verified'),False),
            ('platform/normal-restoration.json',('isolation','maintenance_restoration_verified'),False)]
        for name,keys,value in mutations:
            def changed(prior):
                path=prior/name;record=json.loads(path.read_bytes());target=record
                for key in keys[:-1]:target=target[key]
                target[keys[-1]]=value;path.write_bytes(admission.canonical(record))
            with self.subTest(name=name,keys=keys),self.next_q15_stopped_attempt(change=changed,rehash=True) as (owner,prior,_),\
                 self.assertRaisesRegex(admission.Error,'runtime11'):
                admission._next_q15_stopped_attempt(owner,self.deadline)

    def test_runtime12_guard_checks_old11_epochs_and_current14_reservation(self):
        with self.next_q15_stopped_attempt() as (probe,prior,_):
            admission._next_q15_stopped_attempt(probe,self.deadline)
            package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
            current=self.root/'source-admission-14.json';current.write_bytes(b'current12')
            descriptor=os.open(self.root/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
            self.addCleanup(os.close,descriptor);fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
            owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
            owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor))
            owner.permit_epoch=admission.epoch(current.stat());owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))}
            owner.plan={};owner.trust={};owner.base=SimpleNamespace(view=Mock());owner.retained_bank=SimpleNamespace(check=Mock())
            owner.prior_epochs=probe.prior_epochs
            with patch.object(admission,'PACKAGE',package),patch.object(admission,'_hash_file',side_effect=AssertionError('epoch guards never hash raw')):
                owner._state_raw=owner._state();owner._guard()
                mutations=[prior/name for name in admission.NEXT_Q15_STOPPED_FILES]+[self.root/'source-admission-11.json',current]
                for path in mutations:
                    with self.subTest(path=path):
                        raw=path.read_bytes();path.write_bytes(raw+b'CHANGED')
                        message='prospective source permission changed' if path==current else 'preserved predecessor metadata changed'
                        with self.assertRaisesRegex(admission.Error,message):owner._guard()
                        path.write_bytes(raw)
                        if path==current:owner.permit_epoch=admission.epoch(path.stat())
                        else:
                            label=('q15stopped11-reservation' if path.name=='source-admission-11.json'
                                   else 'q15stopped11/'+str(path.relative_to(prior)))
                            owner.prior_epochs[label]=list(admission.epoch(path.stat()))
                        owner._state_raw=owner._state();owner._guard()

    @contextmanager
    def retention_stopped_attempt(self,*,change=None,fields=None,rehash=False,raw_change=None):
        """Actual metadata capsules; only stand-only raw streaming and systemd are doubles."""
        prior=Path(tempfile.mkdtemp(prefix='retention12-',dir=self.root));(prior/'native').mkdir();(prior/'final').mkdir()
        for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
            (prior/'store'/name).mkdir(parents=True,exist_ok=True)
        for name in ('scope.json','owner.lock'):(prior/'store'/name).write_bytes(b'SOFTWARE STORE METADATA')
        documents=json.loads((ROOT/'docs/evidence/stage18/RETENTION-D531-20261205-01/stopped-runtime12-metadata.json').read_bytes())
        bindings=dict(admission.RETENTION_STOPPED_FILES)
        for name,digest in bindings.items():
            row=documents[name];raw=admission.canonical(row['record'])
            self.assertEqual(admission.sha(raw),digest,name);self.assertEqual(len(raw),row['size_bytes'],name)
            path=prior/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(0o400)
        reservation=self.root/'source-admission-12.json'
        if reservation.exists():reservation.chmod(0o600)  # Reset only the local SOFTWARE fixture between subtests.
        reservation.write_bytes(admission.canonical(documents[reservation.name]['record']));reservation.chmod(0o400)
        self.assertEqual(admission.sha(reservation.read_bytes()),admission.RETENTION_STOPPED_SOURCE_ADMISSION_SHA)
        for name in admission.RETENTION_STOPPED_RAW:
            path=prior/'native'/name;path.write_bytes(b'SOFTWARE RAW IO BOUNDARY ONLY');path.chmod(0o400)
        owner=SimpleNamespace(declaration=json.loads((ROOT/admission.LEGACY_DECLARATION).read_bytes()),prior_epochs={})
        if change is not None:change(prior)
        if rehash:bindings={name:admission.sha((prior/name).read_bytes()) for name in bindings}
        status=dict(ActiveState='failed',MainPID='0',ControlPID='0',InvocationID='1bf088adddde4a46b369cc3661d576fe',ExecMainStatus='1')
        if fields is not None:status.update(fields)
        def stream(path,maximum,deadline):
            self.assertEqual(path.parent,prior/'native');self.assertEqual(deadline,self.deadline)
            row=dict(admission.RETENTION_STOPPED_RAW[path.name]);self.assertEqual(maximum,row['size_bytes'])
            if raw_change is not None:row=raw_change(path,row)
            return row
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'DATA',self.root),patch.object(admission,'RETENTION_STOPPED_ATTEMPT',prior),\
             patch.object(admission,'RETENTION_STOPPED_FILES',bindings),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(admission,'_hash_file',side_effect=stream) as hashes,\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in status.items())) as manager:
            yield owner,prior,hashes,manager

    def test_runtime12_handoff_preserves_one_hundred_six_epochs_adds_twenty_six_and_hashes_six_once(self):
        with self.retention_stopped_attempt() as (owner,prior,hashes,manager):
            groups=[('',admission.PRIOR_FILES),('stopped05/',admission.STOPPED_FILES),
                ('stopped06/',admission.LAST_STOPPED_FILES),('d521/',admission.DIAGNOSTIC_FILES),
                ('prestart07/',admission.PRESTART_STOPPED_FILES),('collection08/',admission.COLLECTION_STOPPED_FILES),
                ('q15stopped09/',admission.Q15_STOPPED_FILES),('handoff10/',admission.HANDOFF_STOPPED_FILES),
                ('handoff10-raw/',admission.HANDOFF_STOPPED_RAW),('q15stopped11/',admission.NEXT_Q15_STOPPED_FILES)]
            cold={prefix+name:['SOFTWARE COLD EPOCH',name] for prefix,files in groups for name in files}
            cold.update({name:['SOFTWARE COLD RESERVATION'] for name in ('original-source-admission',
                'stopped05-reservation','stopped06-reservation','prestart07-reservation','collection08-reservation',
                'q15stopped09-reservation','handoff10-reservation','q15stopped11-reservation')})
            self.assertEqual(len(cold),106);owner.prior_epochs=copy.deepcopy(cold)
            before={str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()}
            admission._retention_stopped_attempt(owner,self.deadline)
            self.assertEqual(len(owner.prior_epochs),132)
            self.assertEqual({name:owner.prior_epochs[name] for name in cold},cold)
            self.assertEqual(set(owner.prior_epochs)-set(cold),{'retention12/'+name for name in admission.RETENTION_STOPPED_FILES}|
                {'retention12-reservation'}|{'retention12-raw/'+name for name in admission.RETENTION_STOPPED_RAW})
            self.assertEqual(hashes.call_count,6)
            self.assertEqual({call.args[0].name for call in hashes.call_args_list},set(admission.RETENTION_STOPPED_RAW))
            self.assertEqual(sum(call.args[1] for call in hashes.call_args_list),758324577)
            self.assertEqual(before,{str(p):p.read_bytes() for p in prior.rglob('*') if p.is_file()})
            self.assertEqual(set(vars(owner)),{'declaration','prior_epochs'})
            self.assertEqual(manager.call_args.args[1],'cpu-prefetch-stage18-demo-operator-12.service')
            # The actual global grant is true while the isolation component's grant flag is false.
            self.assertTrue(json.loads((prior/'controller/grant-sent.json').read_bytes())['native_start_grant_sent'])
            self.assertFalse(json.loads((prior/'platform/normal-restoration.json').read_bytes())['isolation']['native_start_grant_sent'])

    def test_runtime12_changed_metadata_or_reservation_rejects_without_raw_hashing(self):
        for name in ('controller/terminal.json','reservation'):
            def changed(prior):
                path=self.root/'source-admission-12.json' if name=='reservation' else prior/name
                path.chmod(0o600);path.write_bytes(b'changed original metadata')
            with self.subTest(name=name),self.retention_stopped_attempt(change=changed) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime12 (bytes|reservation) differ'):
                    admission._retention_stopped_attempt(owner,self.deadline)
                hashes.assert_not_called()

    def test_runtime12_unknown_raw_or_native_ledger_is_retained_and_rejected(self):
        for name in ('unexpected.bin','s18-native-session-ledger.json'):
            def changed(prior):(prior/'native'/name).write_bytes(b'preserved failed artifact')
            with self.subTest(name=name),self.retention_stopped_attempt(change=changed) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime12 native inventory differs'):
                    admission._retention_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/'native'/name).read_bytes(),b'preserved failed artifact');hashes.assert_not_called()

    def test_runtime12_changed_raw_hash_size_or_permission_rejects(self):
        for field in ('sha256','size_bytes','permission'):
            def stream(path,row):
                if field=='sha256':row['sha256']='0'*64
                elif field=='size_bytes':row['size_bytes']-=1
                return row
            def changed(prior):
                if field=='permission':(prior/'native'/next(iter(admission.RETENTION_STOPPED_RAW))).chmod(0o600)
            with self.subTest(field=field),self.retention_stopped_attempt(change=changed,raw_change=stream) as (owner,prior,_,_):
                with self.assertRaisesRegex(admission.Error,'runtime12 raw (bytes|protected mode) differ'):
                    admission._retention_stopped_attempt(owner,self.deadline)

    def test_runtime12_publication_custody_and_global_grant_contradictions_reject_with_matching_pins(self):
        mutations=[('native/s18-e0-checkpoint.json',('archive_custody_verified',),True),
            ('native/s18-e0-checkpoint.json',('callback_succeeded',),False),
            ('native/s18-e0-checkpoint.json',('native_returned',),False),
            ('native/s18-e0-checkpoint.json',('native_complete',),False),
            ('native/s18-e0-checkpoint.json',('unconfirmed_capture_write_may_exist',),True),
            ('native/s18-e0-checkpoint.json',('publication_write_attempts',),5),
            ('native/s18-e0-checkpoint.json',('verified_capture_artifacts',),[]),
            ('controller/grant-sent.json',('native_start_grant_sent',),False),
            ('controller/terminal.json',('native_process','native_start_grant_sent'),False),
            ('controller/terminal.json',('captures_acknowledged',),1),
            ('controller/terminal.json',('final_custody_verified',),True)]
        for name,keys,value in mutations:
            def changed(prior):
                path=prior/name;record=json.loads(path.read_bytes());target=record
                for key in keys[:-1]:target=target[key]
                target[keys[-1]]=value;path.chmod(0o600);path.write_bytes(admission.canonical(record));path.chmod(0o400)
            with self.subTest(name=name,keys=keys),self.retention_stopped_attempt(change=changed,rehash=True) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime12'):
                    admission._retention_stopped_attempt(owner,self.deadline)
                hashes.assert_not_called()

    def test_runtime12_final_exit_and_store_publications_forbid_replacement_without_deletion(self):
        names=['final/terminal.json','exit/completion.json']+['store/'+name+'/old' for name in
            ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts')]
        for name in names:
            def changed(prior):(prior/name).write_bytes(b'preserved publication')
            with self.subTest(name=name),self.retention_stopped_attempt(change=changed) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime12 (final|exit|Store)'):
                    admission._retention_stopped_attempt(owner,self.deadline)
                self.assertEqual((prior/name).read_bytes(),b'preserved publication');hashes.assert_not_called()

    def test_runtime12_wrong_original_invocation_or_live_process_forbids_replacement(self):
        for fields in ({'InvocationID':'different'},{'MainPID':'17'},{'ControlPID':'19'},
                       {'ActiveState':'active'},{'ExecMainStatus':'0'}):
            with self.subTest(fields=fields),self.retention_stopped_attempt(fields=fields) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime12 is not the stopped original invocation'):
                    admission._retention_stopped_attempt(owner,self.deadline)
                hashes.assert_not_called()

    def test_runtime12_history_cannot_reconstitute_qualification_or_admit_a_success_receipt(self):
        for name,keys,value in [('q15-qualification/terminal.json',('status',),'STOPPED'),
            ('q15-qualification/terminal.json',('read_result',),None),('q15-qualification/terminal.json',('write_result',),None),
            ('q15-qualification/terminal.json',('cleanup','process_group_gone'),False),
            ('clock-qualification/near/result.json',('outcomes','selected_pair_passed'),False),
            ('clock-qualification/far/result.json',('cleanup','returncode'),1),
            ('controller/terminal.json',('status',),'COMPLETE'),
            ('controller/terminal.json',('native_process','supervisor_released'),False),
            ('platform/normal-restoration.json',('isolation','maintenance_restoration_verified'),False),
            ('platform/normal-restoration.json',('isolation','controller_affinity_restoration_verified'),False),
            ('sources/verified-bank.json',('actual_verification_process_observation','source_count'),71)]:
            def changed(prior):
                path=prior/name;record=json.loads(path.read_bytes());target=record
                for key in keys[:-1]:target=target[key]
                target[keys[-1]]=value;path.chmod(0o600);path.write_bytes(admission.canonical(record));path.chmod(0o400)
            with self.subTest(name=name,keys=keys),self.retention_stopped_attempt(change=changed,rehash=True) as (owner,prior,hashes,_):
                with self.assertRaisesRegex(admission.Error,'runtime12'):
                    admission._retention_stopped_attempt(owner,self.deadline)
                self.assertEqual(set(vars(owner)),{'declaration','prior_epochs'});hashes.assert_not_called()

    def test_runtime13_guard_checks_retention_raw_epochs_without_rehashing_each_checkpoint(self):
        with self.retention_stopped_attempt() as (probe,prior,hashes,_):
            admission._retention_stopped_attempt(probe,self.deadline)
            package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
            current=self.root/'source-admission-14.json';current.write_bytes(b'current11')
            descriptor=os.open(self.root/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
            self.addCleanup(os.close,descriptor);fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
            owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
            owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor))
            owner.permit_epoch=admission.epoch(current.stat());owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))}
            owner.plan={};owner.trust={};owner.base=SimpleNamespace(view=Mock());owner.retained_bank=SimpleNamespace(check=Mock())
            owner.prior_epochs=probe.prior_epochs
            with patch.object(admission,'PACKAGE',package):
                owner._state_raw=owner._state();owner._guard();owner._guard()
                for name in admission.RETENTION_STOPPED_RAW:
                    path=prior/'native'/name;raw=path.read_bytes();path.chmod(0o600);path.write_bytes(raw+b'CHANGED');path.chmod(0o400)
                    with self.subTest(name=name),self.assertRaisesRegex(admission.Error,'preserved predecessor metadata changed'):
                        owner._guard()
                    path.chmod(0o600);path.write_bytes(raw);path.chmod(0o400)
                    owner.prior_epochs['retention12-raw/'+name]=list(admission.epoch(path.stat()))
                    owner._state_raw=owner._state();owner._guard()
            self.assertEqual(hashes.call_count,6)

    def fresh_profile(self):
        return dict(source_mode=admission.SOURCE_MODE,declaration_sha256=admission.DECLARATION_SHA256,
            _plan=json.loads((ROOT/admission.PLAN).read_bytes()))

    def test_fresh_frozen_declaration_is_verified_without_selecting_seeds_or_authoring_sources(self):
        import stage18_source_pool_v1 as pool
        with patch.object(admission,'SOURCE',ROOT),patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(pool,'execute',side_effect=AssertionError('no source generation in admission')):
            value=admission._fresh_declaration(self.fresh_profile(),self.deadline)
        self.assertEqual(value['declaration_id'],'DEMO360-D532-20261205-01')
        self.assertEqual(value['build_id'],'DEMO-D532-01');self.assertFalse(value['physical_sources_generated'])
        old=json.loads((ROOT/admission.LEGACY_DECLARATION).read_bytes())
        self.assertTrue(set(value['randomization']['namespaces']).isdisjoint(old['randomization']['namespaces']))
        self.assertNotEqual(value['block_inputs'],old['block_inputs'])

    def test_fresh_profile_rejects_retained_mode_old_hash_and_wrong_successor_identity(self):
        for change in ({'source_mode':'RETAINED_BANK'},{'declaration_sha256':'0'*64}):
            with self.subTest(change=change),self.assertRaisesRegex(admission.Error,'fresh-bank profile'),\
                 patch.object(admission,'read',side_effect=AssertionError('reject mode before IO')):
                admission._fresh_declaration(dict(self.fresh_profile(),**change),self.deadline)
        profile=self.fresh_profile();profile['_plan']['identity']['session_id']='OLD_RESTART'
        with patch.object(admission,'SOURCE',ROOT),patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             self.assertRaisesRegex(admission.Error,'successor plan identity differs'):
            admission._fresh_declaration(profile,self.deadline)

    def test_changed_frozen_successor_evidence_rejects_without_generation(self):
        actual=admission.read
        def changed(path,maximum,deadline):
            raw=actual(path,maximum,deadline)
            return raw+b'CHANGED' if path==ROOT/admission.SUCCESSOR/'freeze.json' else raw
        with patch.object(admission,'SOURCE',ROOT),patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(admission,'read',side_effect=changed),self.assertRaisesRegex(admission.Error,'exact D532 freeze'):
            admission._fresh_declaration(self.fresh_profile(),self.deadline)

    @contextmanager
    def fresh_history(self,*,change=None,hash_change=None,fields=None):
        original_catalog=(ROOT/admission.HISTORY_CATALOG).read_bytes()
        self.assertEqual(admission.sha(original_catalog),admission.HISTORY_CATALOG_SHA256)
        catalog=json.loads(original_catalog)
        # Synthetic files have the test process's owner, on both root and unprivileged hosts.
        for diagnostic in catalog['diagnostics'].values():
            diagnostic['uid']=os.geteuid()
        fixture_catalog=admission.canonical(catalog)
        real_read=admission.read
        def read_fixture(path,maximum,deadline):
            if path==ROOT/admission.HISTORY_CATALOG:
                return fixture_catalog
            return real_read(path,maximum,deadline)
        documents=json.loads((ROOT/admission.SUCCESSOR/'predecessor13-catalog.json').read_bytes())['records']
        bypath={row['path']:row for row in catalog['files'].values()}
        for name in catalog['directories']:(self.root/name).mkdir(parents=True,exist_ok=True)
        for row in catalog['files'].values():
            path=self.root/row['path'];path.parent.mkdir(parents=True,exist_ok=True)
            prefix='stage18-demo-13/'
            record=documents.get(row['path'][len(prefix):]) if row['path'].startswith(prefix) else None
            path.write_bytes(admission.canonical(record['record']) if record else b'SOFTWARE HISTORICAL IO DOUBLE')
            path.chmod(row.get('mode',0o400))
        for name,row in catalog['diagnostics'].items():
            path=self.root/name;path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(b'X'*row['size_bytes']);path.chmod(row['mode'])
        owner=SimpleNamespace(declaration=json.loads((ROOT/admission.DECLARATION).read_bytes()),retained_bank=None,prior_epochs={})
        if change is not None:change(catalog)
        state=dict(catalog['unit'])
        if fields is not None:state.update(fields)
        def stream(path,maximum,deadline):
            row=bypath[str(path.relative_to(self.root))];self.assertEqual(maximum,row['maximum_bytes'])
            result=dict(sha256=row['sha256'],size_bytes=row.get('size_bytes',path.stat().st_size))
            return hash_change(path,result) if hash_change is not None else result
        import stage18_demo_platform_v1 as platform
        with patch.object(admission,'read',side_effect=read_fixture),patch.object(admission,'HISTORY_CATALOG_SHA256',admission.sha(fixture_catalog)),\
             patch.object(admission,'SOURCE',ROOT),patch.object(admission,'DATA',self.root),\
             patch.object(admission,'PREDECESSOR',self.root/'stage18-demo-04'),\
             patch.object(admission,'STOPPED_ATTEMPT',self.root/'stage18-demo-05'),\
             patch.object(admission,'LAST_STOPPED_ATTEMPT',self.root/'stage18-demo-06'),\
             patch.object(admission,'PRESTART_STOPPED_ATTEMPT',self.root/'stage18-demo-07'),\
             patch.object(admission,'COLLECTION_STOPPED_ATTEMPT',self.root/'stage18-demo-08'),\
             patch.object(admission,'Q15_STOPPED_ATTEMPT',self.root/'stage18-demo-09'),\
             patch.object(admission,'HANDOFF_STOPPED_ATTEMPT',self.root/'stage18-demo-10'),\
             patch.object(admission,'NEXT_Q15_STOPPED_ATTEMPT',self.root/'stage18-demo-11'),\
             patch.object(admission,'RETENTION_STOPPED_ATTEMPT',self.root/'stage18-demo-12'),\
             patch.object(admission,'protected',side_effect=lambda path,**options:path.stat()),\
             patch.object(admission,'_hash_file',side_effect=stream) as hashes,\
             patch.object(platform,'_systemctl',return_value='\n'.join(k+'='+v for k,v in state.items())):
            yield owner,catalog,hashes

    def test_fresh_history_preserves_706_files_30_directories_and_all_four_archives_without_retained_owner(self):
        import stage18_demo_retained_sources_v1 as retained
        with self.fresh_history() as (owner,catalog,hashes),\
             patch.object(retained,'RetainedBank',side_effect=AssertionError('no retained source owner')):
            admission._fresh_predecessors(owner,self.deadline)
        self.assertIsNone(owner.retained_bank)
        self.assertEqual(set(owner.prior_epochs),set(catalog['files']))
        self.assertEqual(set(owner.prior_directories),set(catalog['directories']))
        self.assertEqual(set(owner.prior_diagnostics),set(catalog['diagnostics']))
        self.assertEqual((len(owner.prior_epochs),len(owner.prior_directories),len(owner.prior_diagnostics)),(706,30,7))
        objects=[call for call in hashes.call_args_list if '/store/objects/' in str(call.args[0])]
        self.assertEqual(len(objects),32);self.assertEqual(len({str(call.args[0]) for call in objects}),32)
        self.assertFalse(hasattr(owner,'q15'));self.assertFalse(hasattr(owner,'source_bank'))

    def test_fresh_history_rejects_retained_owner_without_reading_or_adopting_it(self):
        owner=SimpleNamespace(retained_bank=object())
        with patch.object(admission,'read',side_effect=AssertionError('reject adoption before IO')),\
             self.assertRaisesRegex(admission.Error,'cannot adopt'):
            admission._fresh_predecessors(owner,self.deadline)

    def test_changed_archived_object_hash_rejects_incomplete_history(self):
        def changed(path,row):
            if '/store/objects/' in str(path):row['sha256']='0'*64
            return row
        with self.fresh_history(hash_change=changed) as (owner,catalog,_),self.assertRaisesRegex(admission.Error,'historical bytes differ'):
            admission._fresh_predecessors(owner,self.deadline)
        self.assertIsNone(owner.retained_bank)

    def test_missing_fourth_archive_object_rejects_without_adopting_partial_custody(self):
        def changed(catalog):
            last=list(catalog['archives'].values())[-1]['objects'][-1]
            (self.root/'stage18-demo-13'/last).unlink()
        with self.fresh_history(change=changed) as (owner,catalog,_),self.assertRaises(FileNotFoundError):
            admission._fresh_predecessors(owner,self.deadline)
        self.assertIsNone(owner.retained_bank)

    def test_unrecorded_archive_object_or_wrong_stopped_invocation_rejects(self):
        def changed(catalog):(self.root/'stage18-demo-13/store/objects/unexpected').write_bytes(b'preserved evidence')
        with self.fresh_history(change=changed) as (owner,catalog,_),self.assertRaisesRegex(admission.Error,'directory inventory differs'):
            admission._fresh_predecessors(owner,self.deadline)
        self.assertEqual((self.root/'stage18-demo-13/store/objects/unexpected').read_bytes(),b'preserved evidence')
        # A separate isolated fixture prevents any accidental adoption of the first invalid inventory.
        with tempfile.TemporaryDirectory() as name:
            previous=self.root;self.root=Path(name)
            try:
                with self.fresh_history(fields={'InvocationID':'different'}) as (owner,catalog,_),\
                     self.assertRaisesRegex(admission.Error,'stopped original invocation'):
                    admission._fresh_predecessors(owner,self.deadline)
            finally:self.root=previous

    def test_fresh_guard_checks_history_when_retained_bank_is_none_without_rehash(self):
        with self.fresh_history() as (probe,catalog,hashes):
            admission._fresh_predecessors(probe,self.deadline)
            package=self.root/'package';package.mkdir();profile=package/'profile.json';profile.write_bytes(b'profile')
            current=self.root/'source-admission-14.json';current.write_bytes(b'fresh14')
            descriptor=os.open(self.root/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
            self.addCleanup(os.close,descriptor);fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
            owner=admission.Prepared();owner.pid=os.getpid();owner.thread=threading.get_ident();owner.closed=False
            owner.lock=descriptor;owner.lock_epoch=admission.epoch(os.fstat(descriptor))
            owner.permit_epoch=admission.epoch(current.stat());owner.profile={'_profile_epoch':list(admission.epoch(profile.stat()))}
            owner.plan={};owner.trust={};owner.base=SimpleNamespace(view=Mock());owner.retained_bank=None
            owner.prior_epochs=probe.prior_epochs;owner.prior_directories=probe.prior_directories;owner.prior_diagnostics=probe.prior_diagnostics
            with patch.object(admission,'PACKAGE',package):
                owner._state_raw=owner._state();owner._guard();owner._guard()
                path=self.root/next(row['path'] for row in catalog['files'].values() if '/store/objects/' in row['path'])
                path.chmod(0o600);path.write_bytes(b'changed original archive object');path.chmod(0o400)
                with self.assertRaisesRegex(admission.Error,'preserved predecessor metadata changed'):owner._guard()
                path.chmod(0o600);path.write_bytes(b'SOFTWARE HISTORICAL IO DOUBLE');path.chmod(0o400)
                key=next(k for k,r in catalog['files'].items() if r['path']==str(path.relative_to(self.root)))
                owner.prior_epochs[key]=list(admission.epoch(path.stat()));owner._state_raw=owner._state();owner._guard()
                extra=self.root/'stage18-demo-13/store/objects/unrecorded';extra.write_bytes(b'unexpected')
                with self.assertRaisesRegex(admission.Error,'preserved predecessor directory changed'):owner._guard()
                extra.unlink()
                name='stage18-demo-13/store/objects';owner.prior_directories[name]['epoch']=list(admission.epoch((self.root/name).stat()))
                owner._state_raw=owner._state();owner._guard()
                diagnostic=self.root/next(iter(catalog['diagnostics']));diagnostic.chmod(0o600);diagnostic.write_bytes(b'changed legacy diagnostic');diagnostic.chmod(0o400)
                with self.assertRaisesRegex(admission.Error,'preserved legacy diagnostic changed'):owner._guard()
            self.assertEqual(hashes.call_count,706)

    def test_legacy_isolation_diagnostic_is_not_an_authority_input(self):
        prior,bindings,reservation,fields,result=self.predecessor()
        legacy=prior/'isolation/demo-isolation-restoration.json'
        legacy.parent.mkdir();legacy.write_bytes(b'LEGACY SOFTWARE DIAGNOSTIC, NOT AUTHORITY')
        legacy.chmod(0o400)
        held,factory=self.predecessor_checks(bindings,reservation,fields)
        with held:admission._retained_predecessor(result,self.deadline)
        factory.assert_called_once()
        self.assertNotIn('isolation/demo-isolation-restoration.json',result.prior_epochs)
        self.assertEqual(legacy.read_bytes(),b'LEGACY SOFTWARE DIAGNOSTIC, NOT AUTHORITY')

    def test_fixed_signer_uses_original_verifier_and_rejects_saved_signature(self):
        import stage17_s180_q15_authority_v1 as authority
        file=self.root/'permission.json';file.write_bytes(b'permission');signature=Path(str(file)+'.sig')
        result=SimpleNamespace(returncode=0,stdout=b'',stderr=b'')
        def signed(*arguments,**keywords):
            signature.write_bytes(b'SOFTWARE signature, not cryptographic authority')
            return result
        trust={'measurements':{'principal':'maltsev.oiu@phystech.edu','sshsig_namespace':'stage17-owner-acceptance'}}
        with patch.object(admission.subprocess,'run',side_effect=signed) as process,\
             patch.object(admission,'read',return_value=b'permission'),\
             patch.object(authority.pilot.signatures,'_verify_signature') as verify:
            self.assertEqual(admission._signed(file,trust,self.deadline),signature)
            verify.assert_called_once_with(b'permission',signature,trust)
            self.assertEqual(signature.stat().st_mode&0o777,0o400)
            self.assertEqual(process.call_args.args[0][:4],['/usr/bin/ssh-keygen','-Y','sign','-f'])
            self.assertEqual(process.call_args.args[0][6],'stage17-owner-acceptance')
            self.assertLessEqual(process.call_args.kwargs['timeout'],30)
            with self.assertRaisesRegex(admission.Error,'existing signature'):admission._signed(file,trust,self.deadline)
            self.assertEqual(process.call_count,1)

    def test_real_signer_uses_the_original_namespace_and_rejects_another_trust_role(self):
        import stage17_s180_q15_authority_v1 as authority
        key=self.root/'software-key'
        subprocess.run(['/usr/bin/ssh-keygen','-q','-t','ed25519','-N','','-f',str(key)],check=True,timeout=10)
        allowed=self.root/'allowed-signers'
        allowed.write_text('maltsev.oiu@phystech.edu '+Path(str(key)+'.pub').read_text())
        file=self.root/'challenge';file.write_bytes(b'SOFTWARE SIGNER TEST ONLY; NO AUTHORIZATION\n');file.chmod(0o600)
        trust={'measurements':{'principal':'maltsev.oiu@phystech.edu','sshsig_namespace':'stage17-owner-acceptance'}}
        def verify(payload,signature,original):
            self.assertEqual(original,trust)
            result=subprocess.run(['/usr/bin/ssh-keygen','-Y','verify','-f',str(allowed),'-I','maltsev.oiu@phystech.edu',
                '-n','stage17-owner-acceptance','-s',str(signature)],input=payload,capture_output=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr)
        def fixture_read(path,maximum,deadline):
            self.assertLess(time.monotonic_ns(),deadline)
            self.assertTrue(path.is_relative_to(self.root))
            raw=path.read_bytes();self.assertLessEqual(len(raw),maximum)
            return raw
        with patch.object(admission,'KEY',key),patch.object(admission,'read',side_effect=fixture_read),\
             patch.object(authority.pilot.signatures,'_verify_signature',side_effect=verify) as verifier:
            signature=admission._signed(file,trust,self.deadline)
            self.assertTrue(signature.exists());verifier.assert_called_once()
            wrong=self.root/'wrong';wrong.write_bytes(b'SOFTWARE WRONG ROLE')
            with self.assertRaisesRegex(admission.Error,'principal/namespace differs'):
                admission._signed(wrong,{'measurements':dict(trust['measurements'],sshsig_namespace='cpu-prefetch-stage17')},self.deadline)
            self.assertFalse(Path(str(wrong)+'.sig').exists())

    def test_hard_preflight_deadline_exits_without_proceeding_or_starting_window(self):
        code="import sys,time;sys.path.insert(0,sys.argv[1]);import stage18_demo_service_admission_v1 as admission\nwith admission._hard_preflight_deadline(time.monotonic_ns()+50_000_000):time.sleep(10)\nprint('SHOULD_NOT_PROCEED')"
        result=subprocess.run([sys.executable,'-B','-c',code,str(ROOT/'tools')],capture_output=True,timeout=5)
        self.assertEqual(result.returncode,124)
        self.assertIn(b'no Window/source/qualification admitted',result.stderr)
        self.assertNotIn(b'SHOULD_NOT_PROCEED',result.stdout)

    def test_successful_preflight_alarm_is_restored_and_existing_alarm_rejects(self):
        with admission._hard_preflight_deadline(self.deadline):pass
        self.assertEqual(signal.getsignal(signal.SIGALRM),signal.SIG_DFL)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL),(0.0,0.0))
        previous=signal.signal(signal.SIGALRM,lambda number,frame:None)
        try:
            with self.assertRaisesRegex(admission.Error,'unowned alarm'):
                with admission._hard_preflight_deadline(self.deadline):pass
        finally:signal.signal(signal.SIGALRM,previous)

    def test_dependency_versions_and_loaded_modules_must_use_private_qualified_package(self):
        import importlib
        import importlib.metadata
        versions={'jsonschema':'4.26.0','attrs':'26.1.0','rpds-py':'2026.5.1',
                  'referencing':'0.37.0','jsonschema-specifications':'2025.9.1'}
        directory=self.root/'python';directory.mkdir();module_file=directory/'SOFTWARE.py';module_file.write_bytes(b'')
        with patch.object(admission,'PACKAGE',self.root),patch.object(importlib.metadata,'version',side_effect=versions.__getitem__),\
             patch.object(importlib,'import_module',return_value=SimpleNamespace(__file__=str(module_file))):
            result=admission._python_dependencies()
            self.assertEqual(result['versions'],versions);self.assertEqual(len(result['module_paths']),7)
            self.assertFalse(result['system_packages_modified'])
            versions['rpds-py']='0.27.1'
            with self.assertRaisesRegex(admission.Error,'version differs'):admission._python_dependencies()
            versions['rpds-py']='2026.5.1'
            with patch.object(importlib,'import_module',return_value=SimpleNamespace(__file__=__file__)),\
                 self.assertRaisesRegex(admission.Error,'escaped qualified private'):admission._python_dependencies()


if __name__=='__main__':unittest.main()
