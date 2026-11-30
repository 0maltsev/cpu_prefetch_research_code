"""Owned read-only custody child, actual wait/fsync/faults; no native capture."""
import argparse
import copy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_custody_handoff_v1 as handoff
import test_stage18_pilot_checkpoint_v1 as previous


def sha(raw):return hashlib.sha256(raw).hexdigest()


class HandoffTests(unittest.TestCase):
    proofs={}

    @classmethod
    def setUpClass(cls):
        previous.CheckpointTests.setUpClass();cls.codec=previous.CheckpointTests.codec
        cls.case=previous.CheckpointTests('test_original_checkpoint_derives_final_and_all_seven_bindings');cls.case.setUp()
        with cls.case.pair() as pair:
            settings=cls.case.store(pair)
            cls.template=handoff.checkpoint.archive_capture(cls.case.root,**settings,**cls.case.args(pair))
            cls.payloads={}
            with handoff.store.Store(settings['store_root'],scope_sha256=cls.template['scope_sha256'],codec=cls.codec,limits=settings['store_limits']) as store:
                for ref in [*cls.template['originals'].values(),cls.template['validation']]:
                    cls.payloads[ref['identity']['artifact_id']]=b''.join(store.read_archive(ref,backend='native'))
        checkpoint=cls.case.checkpoint;v=json.loads(cls.payloads[cls.template['validation']['identity']['artifact_id']])
        row=checkpoint['prospective_capture'];cls.binding=dict(declaration_sha256=checkpoint['declaration_sha256'],execution_ordinal=0,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],
            prospective_capture_sha256=handoff.checkpoint.family.sha(row),checkpoint_sha256=cls.case.checkpoint_ref['sha256'],
            checkpoint_validation_sha256=cls.template['checkpoint_validation_sha256'],source_bank_report_sha256=v['capture_report']['controls_report']['source_bank_report_sha256'])
        # A separately constructed FULL software capture, never a repeated run.
        cls.full_case=previous.CheckpointTests('test_original_checkpoint_derives_final_and_all_seven_bindings');cls.full_case.setUp()
        full=cls.full_case;full.root=full.base/'full';full.root.mkdir();full.case.root=full.root
        full.f=previous.previous.fixture(full.root,full.case.declaration,full.case.records,full.case.replay,full=True)
        full.case.f=full.f;full.install()
        with full.pair() as pair:
            settings=full.store(pair);cls.full_template=handoff.checkpoint.archive_capture(full.root,**settings,**full.args(pair));cls.full_payloads={}
            with handoff.store.Store(settings['store_root'],scope_sha256=cls.full_template['scope_sha256'],codec=cls.codec,limits=settings['store_limits']) as store:
                for ref in [*cls.full_template['originals'].values(),cls.full_template['validation']]:cls.full_payloads[ref['identity']['artifact_id']]=b''.join(store.read_archive(ref,backend='native'))
        cls.full_binding=dict(cls.binding,checkpoint_sha256=full.checkpoint_ref['sha256'],checkpoint_validation_sha256=cls.full_template['checkpoint_validation_sha256'])

    @classmethod
    def tearDownClass(cls):
        cls.case.doCleanups();cls.full_case.doCleanups();previous.CheckpointTests.tearDownClass()

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-d430-',dir=ROOT/'build');self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.root=self.base/'handoff';self.store_root=self.base/'store'
        self.limits=handoff.store.Limits(32*1024**2,0,8*1024**2,256,time.monotonic_ns()+90*10**9)
        scope=handoff.store.Store.initialize(self.store_root,store_id='SOFTWARE-D430',codec=self.codec,limits=self.limits)
        self.seed(self.template,self.payloads,scope)

    def seed(self,template,payloads,scope):
        self.report=copy.deepcopy(template);self.report['scope_sha256']=scope
        with handoff.store.Store(self.store_root,scope_sha256=scope,codec=self.codec,limits=self.limits) as store:
            for key,ref in template['originals'].items():self.report['originals'][key]=store.publish_archive(iter([payloads[ref['identity']['artifact_id']]]),ref['identity'])
            ref=template['validation'];self.report['validation']=store.publish_archive(iter([payloads[ref['identity']['artifact_id']]]),ref['identity'])
            for kind,ref in template['joined'].items():
                target=ref['identity'];selected={r['identity']['worker']:r for r in self.report['originals'].values() if r['identity'].get('phase')==kind}
                self.report['joined'][kind]=store.publish_recipe(**target,producer=selected['producer'],consumer=selected['consumer'],
                    prior_validation=dict(record_id=self.report['validation']['identity']['artifact_id'],size_bytes=self.report['validation']['identity']['size_bytes'],sha256=self.report['validation']['identity']['sha256']))
            self.report['store_allocated_charge_bytes'],self.report['store_entry_count']=store._usage()

    def args(self,**changes):
        args=dict(handoff_root=self.root,protected_roots=[self.case.root,self.case.case.bank_root],custody_report=self.report,binding=copy.deepcopy(self.binding),
            codec=self.codec,store_root=self.store_root,store_limits=self.limits,child_cpu=min(os.sched_getaffinity(0)),child_address_space_bytes=2*1024**3,
            child_cpu_seconds=30,maximum_metadata_bytes=1024**2,maximum_metadata_nodes=100000,metadata_quota_bytes=4*1024**2,reserve_bytes=0)
        args.update(changes);return args

    def inspect(self,result,**changes):
        args=dict(parent_completion=result['parent_completion'],binding=self.binding,custody_report_sha256=sha(handoff.archive.canonical(self.report)),
            maximum_metadata_bytes=1024**2,maximum_metadata_nodes=100000,deadline_ns=self.limits.deadline_ns);args.update(changes)
        return handoff.inspect_handoff(self.root,**args)

    def reaped(self,error):
        pid=error.audit['owned_worker_pid'];self.assertIsNotNone(pid);self.assertFalse(error.audit['owned_worker_unreaped'])
        with self.assertRaises(ChildProcessError):os.waitpid(pid,os.WNOHANG)

    def test_real_owned_child_durable_completion_and_read_only_inspection(self):
        result=handoff.complete_custody(**self.args());self.assertTrue(result['owned_custody_worker_exit_observed'])
        with self.assertRaises(ChildProcessError):os.waitpid(result['owned_worker_pid'],os.WNOHANG)
        self.assertEqual(set(p.name for p in self.root.iterdir()),{'scope.json','worker-receipt.json','parent-completion.json'})
        for p in self.root.iterdir():self.assertEqual(p.stat().st_mode&0o777,0o400)
        inspected=self.inspect(result);self.assertTrue(inspected['recorded_handoff_consistency_verified']);self.assertFalse(inspected['live_worker_exit_observed'])
        worker=json.loads((self.root/'worker-receipt.json').read_bytes());parent=json.loads((self.root/'parent-completion.json').read_bytes());scope=json.loads((self.root/'scope.json').read_bytes())
        self.assertEqual(len(worker['readbacks']),20);self.assertFalse(worker['worker_exit_verified']);self.assertEqual(parent['observed_child_exit_code'],0)
        for k in handoff.FALSE_FLAGS:self.assertIs(result[k],False);self.assertIs(inspected[k],False)
        self.proofs['successful']=dict(result=result,inspection=inspected,scope=scope,worker=worker,parent=parent)
        for kind,record,field in [('scope',scope,'execution_authority'),('worker',worker,'worker_exit_verified'),('completion',parent,'parent_worker_exit_verified'),('live',result,'native_capture_worker_exit_verified'),('inspection',inspected,'live_worker_exit_observed')]:
            mutant=copy.deepcopy(record);mutant[field]=True
            self.assertIsNotNone(next(handoff._validator(kind).iter_errors(mutant),None))

    def test_full_capture_gate_is_retained_and_never_promoted_to_research_success(self):
        self.store_root=self.base/'full-store';scope=handoff.store.Store.initialize(self.store_root,store_id='SOFTWARE-D430-FULL',codec=self.codec,limits=self.limits)
        self.seed(self.full_template,self.full_payloads,scope)
        result=handoff.complete_custody(**self.args(binding=self.full_binding));self.assertEqual(result['measurement_estimability_gate'],'FAIL')
        self.assertTrue(result['owned_custody_worker_exit_observed']);self.assertFalse(result['scientific_family_qualified'])
        self.proofs['full']=dict(result=result,worker=json.loads((self.root/'worker-receipt.json').read_bytes()))

    def test_bad_identity_authority_budget_and_cpu_reject_before_creating_root(self):
        for change in ('binding','authority','cpu','as','quota'):
            args=self.args()
            if change=='binding':args['binding']['checkpoint_validation_sha256']='0'*64
            if change=='authority':args['custody_report']=dict(self.report,execution_authority=True)
            if change=='cpu':args['child_cpu']=max(os.sched_getaffinity(0))+1
            if change=='as':args['child_address_space_bytes']=1
            if change=='quota':args['metadata_quota_bytes']=1
            with self.subTest(change=change),self.assertRaises(handoff.Error):handoff.complete_custody(**args)
            self.assertFalse(self.root.exists())

    def test_existing_or_protected_handoff_namespace_cannot_be_reused(self):
        for root in (self.store_root,self.case.root,self.case.root/'forbidden'):
            with self.assertRaises(handoff.Error):handoff.complete_custody(**self.args(handoff_root=root))
        self.assertFalse((self.case.root/'forbidden').exists())

    def test_threads_or_ignored_sigchld_and_expired_deadline_reject_cold(self):
        with patch.object(threading,'active_count',return_value=2),self.assertRaises(handoff.Error):handoff.complete_custody(**self.args())
        old=signal.signal(signal.SIGCHLD,signal.SIG_IGN)
        try:
            with self.assertRaises(handoff.Error):handoff.complete_custody(**self.args())
        finally:signal.signal(signal.SIGCHLD,old)
        with self.assertRaises(handoff.Error):handoff.complete_custody(**self.args(store_limits=replace(self.limits,deadline_ns=1)))
        self.assertFalse(self.root.exists())

    def test_child_failure_after_durable_receipt_never_gets_parent_completion(self):
        send=handoff.pool._send
        def fail(fd,value):
            if value['kind']=='DONE':os._exit(23)
            return send(fd,value)
        with patch.object(handoff.pool,'_send',side_effect=fail),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertTrue((self.root/'worker-receipt.json').exists());self.assertFalse((self.root/'parent-completion.json').exists())
        self.proofs['nonzero_after_receipt']=dict(audit=caught.exception.audit,worker_receipt_retained=True,parent_completion_absent=True)

    def test_false_ready_is_rejected_and_owned_child_is_reaped(self):
        send=handoff.pool._send
        def corrupt(fd,value):
            if value['kind']=='READY':value=dict(value,verified_cpus=[])
            return send(fd,value)
        with patch.object(handoff.pool,'_send',side_effect=corrupt),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertFalse((self.root/'parent-completion.json').exists())

    def test_parent_independently_checks_actual_child_resource_state(self):
        send=handoff.pool._send
        def change(fd,value):
            if value['kind']=='READY':resource.setrlimit(resource.RLIMIT_FSIZE,(1,1))
            return send(fd,value)
        with patch.object(handoff.pool,'_send',side_effect=change),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertFalse((self.root/'parent-completion.json').exists())

    def test_wrong_pid_duplicate_done_and_truncated_frames_fail_closed(self):
        send=handoff.pool._send
        for mode in ('pid','duplicate','truncated'):
            root=self.base/mode
            def corrupt(fd,value):
                if mode=='truncated' and value['kind']=='READY':os.write(fd,b'{"kind":');os._exit(0)
                if value['kind']=='DONE':
                    if mode=='pid':return send(fd,dict(value,pid=value['pid']+1))
                    send(fd,value)
                return send(fd,value)
            with self.subTest(mode=mode),patch.object(handoff.pool,'_send',side_effect=corrupt),self.assertRaises(handoff.Error) as caught:
                handoff.complete_custody(**self.args(handoff_root=root))
            self.reaped(caught.exception);self.assertFalse((root/'parent-completion.json').exists())

    def test_source_binding_mismatch_in_archived_metadata_withholds_receipt(self):
        binding=dict(self.binding,source_bank_report_sha256='0'*64)
        with self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args(binding=binding))
        self.reaped(caught.exception);self.assertFalse((self.root/'worker-receipt.json').exists())

    def test_archive_changes_after_parent_preflight_cannot_publish_completion(self):
        worker=handoff._worker
        def corrupt(*args):
            ref=next(r for r in self.report['originals'].values() if r['identity'].get('worker')=='producer')
            path=self.store_root/'objects'/ref['file_name'];os.chmod(path,0o600);path.write_bytes(path.read_bytes()+b'\0');os.chmod(path,0o400)
            return worker(*args)
        with patch.object(handoff,'_worker',side_effect=corrupt),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertFalse((self.root/'parent-completion.json').exists());self.assertEqual(len(list((self.store_root/'commits').iterdir())),10)

    def test_worker_entry_exception_never_unwinds_into_parent_cleanup(self):
        before={p.name:p.read_bytes() for p in (self.store_root/'commits').iterdir()}
        self.assertEqual(len(before),10)
        with patch.object(handoff,'_worker',side_effect=RuntimeError('injected before worker handler')),self.assertRaises(handoff.Error) as caught:
            handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertFalse((self.root/'worker-receipt.json').exists())
        self.assertEqual({p.name:p.read_bytes() for p in (self.store_root/'commits').iterdir()},before)
        self.proofs['entry_exception']=caught.exception.audit

    def test_incomplete_checkpoint_metadata_cannot_complete_custody(self):
        validation=json.loads(self.payloads[self.template['validation']['identity']['artifact_id']])
        ref=next(r for r in self.template['originals'].values() if r['identity'].get('canonical_format')==handoff.checkpoint.CHECKPOINT)
        original=json.loads(self.payloads[ref['identity']['artifact_id']]);original['native_complete']=False
        self.assertIsNone(next(handoff.checkpoint._validator().iter_errors(original),None))
        with self.assertRaisesRegex(handoff.Error,'incomplete/uncertain original checkpoint'):
            handoff._metadata(validation,original,self.report,self.binding)

    def test_deadline_kills_and_reaps_blocked_owned_worker(self):
        def blocked(*args):
            while True:signal.pause()
        with patch.object(handoff,'_worker',side_effect=blocked),self.assertRaises(handoff.Error) as caught:
            handoff.complete_custody(**self.args(store_limits=replace(self.limits,deadline_ns=time.monotonic_ns()+2_000_000_000)))
        self.reaped(caught.exception);self.assertFalse((self.root/'parent-completion.json').exists())

    def test_unrelated_child_is_never_reaped_by_handoff(self):
        other=os.fork()
        if other==0:os._exit(0)
        try:
            result=handoff.complete_custody(**self.args());self.assertTrue(result['owned_custody_worker_exit_observed'])
            self.assertEqual(os.waitpid(other,0),(other,0));other=None
        finally:
            if other is not None:os.waitpid(other,0)

    def test_parent_publication_failure_retains_complete_looking_files_without_live_success(self):
        publish=handoff._publish
        def fail(*args):
            ref=publish(*args)
            if args[1]=='parent-completion.json':raise OSError('injected final durability/exit failure')
            return ref
        with patch.object(handoff,'_publish',side_effect=fail),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertTrue((self.root/'parent-completion.json').exists())
        raw=(self.root/'parent-completion.json').read_bytes();ref=dict(file_name='parent-completion.json',size_bytes=len(raw),sha256=sha(raw))
        result=self.inspect(dict(parent_completion=ref));self.assertFalse(result['live_worker_exit_observed'])

    def test_active_free_space_reserve_failure_withholds_parent_publication(self):
        publish=handoff._publish
        class NoSpace:
            f_bavail=0;f_frsize=4096
        def fail(*args):
            if args[1]=='parent-completion.json':
                with patch.object(os,'fstatvfs',return_value=NoSpace()):return publish(*args)
            return publish(*args)
        with patch.object(handoff,'_publish',side_effect=fail),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertFalse((self.root/'parent-completion.json').exists());self.assertTrue((self.root/'worker-receipt.json').exists())

    def test_inspection_requires_all_pinned_immutable_records_and_never_promotes_exit(self):
        result=handoff.complete_custody(**self.args())
        for name in ('scope.json','worker-receipt.json','parent-completion.json'):
            path=self.root/name;old=path.read_bytes();mode=path.stat().st_mode&0o777
            os.chmod(path,0o600);path.write_bytes(old+b' ');os.chmod(path,mode)
            with self.subTest(name=name),self.assertRaises(handoff.Error):self.inspect(result)
            os.chmod(path,0o600);path.write_bytes(old);os.chmod(path,mode)
        self.assertFalse(self.inspect(result)['live_worker_exit_observed'])

    def test_store_mutation_after_successful_child_exit_withholds_parent_ack(self):
        records=handoff._records
        def mutate(*args):
            result=records(*args)
            ref=next(r for r in self.report['originals'].values() if r['identity'].get('worker')=='producer')
            path=self.store_root/'objects'/ref['file_name'];os.chmod(path,0o600);path.write_bytes(path.read_bytes()+b'\0');os.chmod(path,0o400)
            return result
        with patch.object(handoff,'_records',side_effect=mutate),self.assertRaises(handoff.Error) as caught:handoff.complete_custody(**self.args())
        self.reaped(caught.exception);self.assertFalse((self.root/'parent-completion.json').exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--proof',type=Path);args,remaining=parser.parse_known_args()
    for name,value in vars(args).items():
        if name!='proof':setattr(previous.cold.NativeJoinColdTests,name,value)
    program=unittest.main(argv=[sys.argv[0],*remaining],exit=False)
    if args.proof is not None and program.result.wasSuccessful():
        args.proof.write_text(json.dumps(dict(data_kind='CONSTRUCTED_CAPTURE_WITH_REAL_OWNED_CUSTODY_WORKERS_AND_DURABLE_RECORDS',
            cases=program.result.testsRun,proofs=HandoffTests.proofs,native_observations_constructed=True,expected_rates_substituted_for_software_only=True,
            native_capture_executed=False,source_generation_in_custody_workers=False,research_measurements=0,stand_commands=0,
            operational_window_started=False,execution_authority=False,phase18_authority=False),indent=2,sort_keys=True)+'\n')
    raise SystemExit(0 if program.result.wasSuccessful() else 1)
