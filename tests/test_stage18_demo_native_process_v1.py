"""Actual clean production worker, sealed inputs and no start grant: SOFTWARE only."""
import argparse
import copy
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_native_process_v1 as native
import stage18_demo_input_v1 as inputs
import stage18_demo_execution_v1 as driver
import stage18_demo_service_v1 as service
import test_stage18_demo_store_v1 as fixtures
from test_stage18_demo_input_v1 import fixture as declared
from test_stage18_native_source_channel_v1 import fixture as source_family


class ProcessTests(unittest.TestCase):
    options=None;revision=None

    @classmethod
    def setUpClass(cls):
        fixtures.DemoStoreTests.setUpClass.__func__(cls)
        cls.declaration=inputs.build(**declared(),deadline_ns=time.monotonic_ns()+90*10**9)
        cls.family=source_family(True)
        plan_path=getattr(cls.options,'prospective_plan',None)
        cls.prospective_plan=json.loads(plan_path.read_bytes()) if plan_path else None
        cls.prospective_runtime_ns=service._runtime(SimpleNamespace(driver=driver),cls.prospective_plan) if cls.prospective_plan is not None else None
        path=cls.options.native.resolve(strict=True);raw=path.read_bytes()
        cls.image=native.layouts.runtime.ImageBinding(path,len(raw),hashlib.sha256(raw).hexdigest())

    @contextmanager
    def prepared(self,*,change=None,revision=None,numeric_plan=False):
        with tempfile.TemporaryDirectory(prefix='stage18-prestart-SOFTWARE-') as name:
            base=Path(name);root=base/'output';root.mkdir(mode=0o700)
            start=time.monotonic_ns()-10**9;end=start+native.contract.CAP_NS;until=time.monotonic_ns()+90*10**9
            mib=1024**2
            budgets=dict(maximum_input_bytes=64*mib,maximum_input_nodes=2000000,maximum_shared_mapping_bytes=64*mib,maximum_vector_bytes=mib,
                total_output_bytes=256*1024**3,attempt_bytes=16384,capture_record_bytes=mib,ledger_bytes=16*mib,
                worker_output_bytes=68*mib,checkpoint_bytes=4*mib,feedback_receipt_bytes=4096,
                setup_ns=120*10**9,source_loading_ns=30*10**9,worker_ns=206*10**9,checkpoint_ns=10*10**9,feedback_ns=30*10**9,
                finalization_ns=120*10**9,publication=dict(total_output_bytes=64*mib,encoded_control_bytes=4*mib,input_items=4*mib,input_text_bytes=4*mib))
            args=dict(image=self.image,source_revision=revision or self.revision,declaration=self.declaration,family_input=self.family,
                window=dict(session_id='SOFTWARE-PRESTART',declaration_sha256=native.sha(self.declaration),exact_request_sha256=native.sha(self.family),
                    start_monotonic_ns=start,end_monotonic_ns=end,prospective_runtime_ns=150000*10**9),budgets=budgets,
                sink_limits=dict(maximum_artifact_bytes=68*mib,total_bytes=256*1024**3+65536,maximum_files=3242,reserve_bytes=0,deadline_monotonic_ns=end),
                family_id='SOFTWARE-PRESTART',namespace_id='SOFTWARE_NO_SOURCE_DRAW',output_root=root,
                library_path=os.environ.get('LD_LIBRARY_PATH',''),deadline_ns=until)
            if numeric_plan and self.prospective_plan is not None:
                args['budgets']=copy.deepcopy(self.prospective_plan['native_budgets'])
                args['sink_limits']=dict(copy.deepcopy(self.prospective_plan['sink_limits']),deadline_monotonic_ns=end)
                args['window']['prospective_runtime_ns']=self.prospective_runtime_ns
            if change:change(args)
            with native.Preparation(**args) as prepared:
                limits=native.base.Limits(32*mib,0,8*mib,16*mib,256,256*1024,50000,until)
                scope=native.custody.Store.initialize(base/'store',store_id='SOFTWARE_PRESTART',binding_scope=prepared.scope,
                    codec=self.codec,reference_joiner=self.reference,limits=limits)
                with native.custody.Store(base/'store',scope_sha256=scope,codec=self.codec,reference_joiner=self.reference,limits=limits) as store:
                    yield prepared,store,root

    def spawn(self,p,store,**kwargs):
        values=dict(execution_admission_sha256='c'*64,issued_at_epoch_seconds=int(time.time())-10,
                    expires_at_epoch_seconds=int(time.time())+345800)
        values.update(kwargs);return p.spawn_waiting(store=store,**values)

    def test_actual_production_worker_waits_and_eof_exits_without_measurements(self):
        with self.prepared() as (p,store,root):
            with self.spawn(p,store) as worker:
                report=worker.observe_waiting();entry=report['entry']
                self.assertEqual(entry['observed_native_pid'],worker.process.pid)
                self.assertEqual(entry['observed_controller_pid'],os.getpid())
                self.assertFalse(entry['synthetic_test_only']);self.assertTrue(entry['waiting_for_parent_start_grant'])
                self.assertEqual(entry['source_revision'],self.revision)
                self.assertEqual(set(os.listdir(root)),{'s18-native-worker-entry.json'})
                for key in native.FLAGS:self.assertFalse(report[key])
                self.assertFalse(report['native_start_grant_sent']);self.assertFalse(hasattr(worker,'start'))
                self.assertEqual(p.scope['program_scope_sha256'],entry['program_scope_sha256'])
            self.assertEqual(worker.process.returncode,1)
            self.assertFalse(worker.output['native_start_grant_sent'])
            self.assertEqual(set(os.listdir(root)),{'s18-native-worker-entry.json'})
            with self.assertRaises(native.Error):self.spawn(p,store)

    def assert_native_sink_rejected(self,change):
        with self.prepared(change=change,numeric_plan=True) as (p,store,root):
            descriptors=len(os.listdir('/proc/self/fd'))
            children=Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip()
            with self.assertRaisesRegex(native.Error,'rejected before waiting') as caught:
                self.spawn(p,store)
            detail='\n'.join([str(caught.exception),*getattr(caught.exception,'__notes__',())])
            self.assertIn('Stage18 complete native sink budget differs',detail)
            self.assertEqual(list(root.iterdir()),[])
            self.assertEqual(len(os.listdir('/proc/self/fd')),descriptors)
            self.assertEqual(Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip(),children)

    def test_actual_native_sink_headroom_rejects_32k_and_one_byte_short(self):
        for headroom in (32768,65535):
            with self.subTest(headroom=headroom):
                def change(args):
                    args['sink_limits']['total_bytes']=args['budgets']['total_output_bytes']+headroom
                self.assert_native_sink_rejected(change)

    def test_actual_native_sink_exact_64k_reaches_waiting_without_grant(self):
        with self.prepared(numeric_plan=True) as (p,store,root):
            request=p._request
            self.assertEqual(request['sink_limits']['total_bytes']-request['session']['budgets']['total_output_bytes'],65536)
            if self.prospective_plan is not None:
                self.assertEqual(request['session']['budgets'],self.prospective_plan['native_budgets'])
                self.assertEqual({k:v for k,v in request['sink_limits'].items() if k!='deadline_monotonic_ns'},self.prospective_plan['sink_limits'])
                self.assertEqual(request['session']['window']['prospective_runtime_ns'],self.prospective_runtime_ns)
            descriptors=len(os.listdir('/proc/self/fd'))
            children=Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip()
            with self.spawn(p,store) as worker:
                report=worker.observe_waiting();entry=report['entry']
                self.assertFalse(entry['synthetic_test_only'])
                self.assertEqual(entry['observed_worker_sha256'],self.image.sha256)
                self.assertEqual(entry['source_revision'],self.revision)
                self.assertTrue(entry['waiting_for_parent_start_grant'])
                self.assertFalse(report['native_start_grant_sent'])
                self.assertFalse(hasattr(worker,'start'))
                for flag in native.FLAGS:self.assertFalse(report[flag])
                self.assertEqual(set(os.listdir(root)),{'s18-native-worker-entry.json'})
            self.assertEqual(worker.process.returncode,1)
            self.assertTrue(worker.output['cleanup']['leader_reaped'])
            self.assertTrue(worker.output['supervisor_released'])
            self.assertFalse(worker.output['native_start_grant_sent'])
            self.assertEqual(set(os.listdir(root)),{'s18-native-worker-entry.json'})
            self.assertEqual(len(os.listdir('/proc/self/fd')),descriptors)
            self.assertEqual(Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip(),children)

    def assert_parent_sink_file_count_rejected(self):
        roots=[]
        def change(args):
            args['sink_limits']['total_bytes']=args['budgets']['total_output_bytes']+65536
            args['sink_limits']['maximum_files']=360*9+1
            roots.append(args['output_root'])
        descriptors=len(os.listdir('/proc/self/fd'))
        children=Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip()
        with patch.object(native.subprocess,'Popen',side_effect=AssertionError('file-count schema rejection must not spawn a worker')) as spawn:
            with self.assertRaisesRegex(native.Error,r'strict request grammar differs at \$\.sink_limits\.maximum_files'):
                with self.prepared(change=change,numeric_plan=True):
                    self.fail('file-count schema admitted an undersized sink')
            spawn.assert_not_called()
        self.assertTrue(roots)
        self.assertFalse(any(root.exists() for root in roots))
        self.assertEqual(len(os.listdir('/proc/self/fd')),descriptors)
        self.assertEqual(Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip(),children)

    def test_actual_native_sink_file_and_deadline_guards_remain_enforced(self):
        self.assert_parent_sink_file_count_rejected()
        def change(args):
            sink=args['sink_limits']
            sink['total_bytes']=args['budgets']['total_output_bytes']+65536
            sink['deadline_monotonic_ns']=args['window']['end_monotonic_ns']-1
        self.assert_native_sink_rejected(change)

    def test_changed_waiting_entry_is_rejected_and_its_prefix_is_preserved(self):
        with self.prepared() as (p,store,root):
            with self.spawn(p,store) as worker:
                file=root/'s18-native-worker-entry.json';file.chmod(0o600);file.write_bytes(b'changed');file.chmod(0o400)
                with self.assertRaises(native.Error):worker.observe_waiting()
            self.assertEqual(file.read_bytes(),b'changed')

    def test_ambient_loader_injection_is_not_inherited_by_native_child(self):
        with self.prepared() as (p,store,root):
            with patch.dict(os.environ,{'LD_PRELOAD':'/SOFTWARE_FORBIDDEN_INJECTION'}):
                with self.spawn(p,store) as worker:
                    report=worker.observe_waiting();env=Path(f'/proc/{worker.process.pid}/environ').read_bytes().split(b'\0')
                    self.assertFalse(any(v.startswith(b'LD_PRELOAD=') for v in env))
                    self.assertEqual(report['observed_launch_environment_sha256'],native.base.digest(p._environment_raw))

    def test_wrong_compiled_revision_rejects_before_waiting_or_hardware(self):
        with self.prepared(revision='0'*40) as (p,store,root):
            with self.assertRaisesRegex(native.Error,'rejected before waiting'):self.spawn(p,store)
            self.assertEqual(list(root.iterdir()),[])
            with self.assertRaisesRegex(native.Error,'consumed'):self.spawn(p,store)

    def test_rejected_native_closes_process_and_pidfd_without_leaks(self):
        with self.prepared(revision='0'*40) as (p,store,root):
            before=len(os.listdir('/proc/self/fd'))
            with self.assertRaises(native.Error):self.spawn(p,store)
            self.assertEqual(len(os.listdir('/proc/self/fd')),before)
            self.assertEqual(Path(f'/proc/self/task/{os.getpid()}/children').read_text().strip(),'')

    def test_expired_epoch_context_rejects_before_waiting(self):
        with self.prepared() as (p,store,root):
            with self.assertRaises(native.Error):self.spawn(p,store,expires_at_epoch_seconds=int(time.time())-1)
            self.assertEqual(list(root.iterdir()),[])

    def test_output_added_after_preparation_is_preserved_and_refused(self):
        with self.prepared() as (p,store,root):
            (root/'keep').write_bytes(b'preserve')
            with self.assertRaisesRegex(native.Error,'empty'):self.spawn(p,store)
            self.assertEqual((root/'keep').read_bytes(),b'preserve')

    def test_full_profile_and_wrong_window_refuse_before_native_launch(self):
        for kind in ('profile','window'):
            def change(args):
                if kind=='profile':
                    args['family_input']=copy.deepcopy(args['family_input']);args['family_input']['schema_version']='cpu-prefetch-stage18-exact-pilot-family-input/1'
                else:args['window']['end_monotonic_ns']+=10**9
            with self.subTest(kind=kind),self.assertRaises(native.Error):
                with self.prepared(change=change):pass

    def test_owned_request_mutation_is_rejected_before_spawn(self):
        with self.prepared() as (p,store,root):
            p._request['session']['budgets']['worker_ns']=1
            with self.assertRaisesRegex(native.Error,'metadata changed'):self.spawn(p,store)
            self.assertEqual(list(root.iterdir()),[])

    def test_foreign_thread_close_cannot_send_eof_or_drop_owned_pin(self):
        with self.prepared() as (p,store,root):
            with self.spawn(p,store) as worker:
                errors=[]
                def close():
                    try:worker.close()
                    except native.supervision.Error as error:errors.append(str(error))
                t=threading.Thread(target=close);t.start();t.join(3)
                self.assertEqual(len(errors),1);self.assertFalse(worker._closed)
                self.assertIsNotNone(worker._worker.descriptor);worker.observe_waiting()
            self.assertTrue(worker.output['cleanup']['leader_reaped'])
            self.assertTrue(worker.output['supervisor_released'])

    def test_parent_descriptor_close_failure_still_reaps_child_and_preserves_first_error(self):
        with self.prepared() as (p,store,root):
            sealed=native._sealed;real_close=os.close;captured=[];injected=[];owned=[];ctor=native.supervision.Lifetime
            def input_fd(raw):
                fd=sealed(raw);captured.append(fd);return fd
            def close(fd):
                if captured and fd==captured[0] and not injected:
                    injected.append(fd);real_close(fd);raise OSError('SOFTWARE input descriptor close failure')
                return real_close(fd)
            def lifetime():
                value=ctor();owned.append(value);return value
            with patch.object(native,'_sealed',side_effect=input_fd),patch.object(os,'close',side_effect=close), \
                 patch.object(native.supervision,'Lifetime',side_effect=lifetime):
                with self.assertRaisesRegex(OSError,'SOFTWARE input descriptor close failure'):self.spawn(p,store)
            self.assertEqual(len(owned),1);self.assertTrue(owned[0]._closed)
            self.assertTrue(owned[0]._result['cleanup']['leader_reaped'])
            self.assertFalse(native.supervision.processes.ProcfsIdentityModel().direct_children())

    def test_body_failure_is_not_replaced_by_secondary_cleanup_error(self):
        with self.prepared() as (p,store,root):
            worker=self.spawn(p,store);real=worker.close
            def close():real();raise OSError('SOFTWARE secondary close failure')
            with patch.object(worker,'close',side_effect=close),self.assertRaisesRegex(ValueError,'SOFTWARE original body') as caught:
                with worker:raise ValueError('SOFTWARE original body')
            self.assertTrue(worker._closed);self.assertTrue(any('secondary close failure' in x for x in caught.exception.__notes__))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);parser.add_argument('--revision',required=True);parser.add_argument('--prospective-plan',type=Path)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();ProcessTests.options=options;ProcessTests.revision=options.revision
    unittest.main(argv=[sys.argv[0],*remaining])
