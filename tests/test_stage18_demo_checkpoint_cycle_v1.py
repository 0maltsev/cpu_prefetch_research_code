"""D477 actual cold checkpoint composition on newly owned SOFTWARE fixtures."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import select
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_checkpoint_cycle_v1 as cycle
import test_stage18_demo_capture_v1 as old
from stage18_demo_capture_fixtures import case,deadline


class CycleTests(unittest.TestCase):
    options=None;peer=None
    pending=old.DemoCaptureTests.pending

    @classmethod
    def setUpClass(cls):old.DemoCaptureTests.setUpClass.__func__(cls)

    @contextmanager
    def prepared(self,*,full=False,dense=False,admission_changes=None,compaction_samples=(b'0\n',)*6):
        with case(full=full,dense_measurement=dense,compaction_samples=compaction_samples) as c:
            # This placeholder supplies only a prospective SOFTWARE timeout to
            # the old peer helper. The real cycle owns its actual live pair.
            until=SimpleNamespace(deadline_ns=deadline())
            with self.pending(c,until) as (store,parent,worker,process,scope):
                workspace=c.base/'cycle-joined';workspace.mkdir(mode=0o700)
                feedback=c.base/'feedback';feedback.mkdir(mode=0o700)
                pending=parent.pending
                binding=dict(pending.binding);binding.update(admission_changes or {})
                admission=old.release.ExactReleaseAdmission(old.release._TOKEN,store=store,worker=worker,binding=binding,
                    original_root=parent._original_root,original_root_identity=parent._root_identity,
                    execution_admission_sha256=old.ADMISSION,deadline_ns=pending.deadline_ns)
                args=dict(population=c.population,replay=c.replay,phase_bounds=c.f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',
                    reader_limits=old.live.reader.Limits(4*1024**2,8*1024**2,108,4096,pending.deadline_ns),scratch_parent=c.scratch,
                    maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,
                    maximum_record_count=4096,maximum_schedule_payload_bytes=1024**2)
                arguments=dict(owner=c.owner,admission=admission,workspace_root=workspace,
                    workspace_limits=cycle.joined.Limits(16*1024**2,1024**2,500000,4*1024**2,0,4096,1024**2,pending.deadline_ns),
                    feedback_root=feedback,analysis_arguments=args,maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=1000000,
                    metadata_quota_bytes=32*1024**2,reserve_bytes=0)
                yield SimpleNamespace(c=c,store=store,parent=parent,worker=worker,process=process,arguments=arguments,workspace=workspace)

    def call(self,f):return cycle.finish_pending(f.parent,**f.arguments)

    def assert_no_ack(self,f,*,originals=7,objects=0):
        self.assertEqual(f.parent.ordinal,0);self.assertTrue(f.parent.failed)
        self.assertTrue(f.store.failed);self.assertIsNone(f.c.owner._active)
        self.assertEqual(len(list(f.c.root.iterdir())),originals)
        self.assertEqual(len(list((f.store.root/'objects').iterdir())),objects)

    def test_real_complete_cycle_retires_pair_and_operation_before_ack(self):
        with self.prepared() as f:
            original=f.parent.acknowledge_after_workspace;observed=[]
            def check(*args,**kwargs):
                self.assertIsNone(f.c.owner._active);self.assertIsNone(f.store._operation_limits)
                self.assertEqual(f.store._unreleased,set());self.assertEqual(list(f.c.root.iterdir()),[])
                self.assertTrue(kwargs['workspace']._retired);self.assertFalse(kwargs['workspace']._closed)
                observed.append(True);return original(*args,**kwargs)
            with patch.object(f.parent,'acknowledge_after_workspace',side_effect=check):result=self.call(f)
            self.assertEqual(observed,[True]);self.assertEqual(result['ack']['primary_gate'],'UNRESOLVED')
            self.assertEqual(f.parent.ordinal,1);self.assertFalse(f.parent.failed);self.assertFalse(f.parent.stopped)
            out,error=f.process.communicate(timeout=10);self.assertEqual(f.process.returncode,0,error.decode())
            self.assertEqual(json.loads(out)['analyzed_capture']['measurement_full'],0)
            self.assertEqual(set(os.listdir(f.workspace)),{'retirement-intent.json','retirement-receipt.json'})
            for k in cycle.FLAGS:self.assertFalse(result[k])

    def test_genuine_low_effective_fail_remains_fail_and_continues(self):
        with self.prepared(dense=True) as f:
            result=self.call(f)
            self.assertEqual(result['ack']['primary_gate'],'FAIL');self.assertFalse(f.parent.stopped)
            self.assertEqual(result['ack']['analyzed_capture']['measurement_offered'],1932)
            self.assertEqual(result['ack']['analyzed_capture']['measurement_full'],0)

    def test_measurement_full_is_archived_cleaned_and_stops(self):
        with self.prepared(full=True) as f:
            result=self.call(f);self.assertTrue(f.parent.stopped);self.assertFalse(f.parent.failed)
            self.assertEqual(result['ack']['analyzed_capture']['measurement_full'],1)
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)

    def test_scratch_failure_never_releases_originals_or_acknowledges(self):
        with self.prepared() as f:
            with patch.object(cycle.joined.Workspace,'retire',side_effect=OSError('injected scratch failure')):
                with self.assertRaisesRegex(cycle.Error,'scratch failure'):self.call(f)
            self.assert_no_ack(f,objects=8)
            self.assertTrue(all((f.workspace/(p+'.joined')).exists() for p in cycle.joined.PHASES))

    def test_completion_changed_at_last_send_guard_prevents_ack(self):
        with self.prepared() as f:
            wait=f.parent._wait;mutated=[]
            def change(event,until):
                if event==select.POLLOUT:
                    (f.workspace/'retirement-receipt.json').chmod(0o600);mutated.append(True)
                return wait(event,until)
            with patch.object(f.parent,'_wait',side_effect=change),self.assertRaisesRegex(cycle.Error,'record identity'):
                self.call(f)
            self.assertEqual(mutated,[True]);self.assert_no_ack(f,originals=0,objects=8)

    def test_saved_admission_and_controlled_argument_override_fail_before_analysis(self):
        for kind in ('saved','override'):
            with self.subTest(kind=kind),self.prepared() as f:
                if kind=='saved':f.arguments['admission']={}
                else:f.arguments['analysis_arguments']['execution_ordinal']=1
                with self.assertRaises(cycle.Error):self.call(f)
                self.assert_no_ack(f);self.assertEqual(list(f.workspace.iterdir()),[])

    def test_saved_workspace_and_release_cannot_answer_native_checkpoint(self):
        with self.prepared() as f:
            with self.assertRaises(ValueError):
                f.parent.acknowledge_after_workspace({},workspace=dict(joined_scratch_retired=True),deadline_ns=f.parent.pending.deadline_ns)
            self.assertTrue(f.parent.failed);self.assertEqual(f.parent.ordinal,0)
            self.assertEqual(len(list(f.c.root.iterdir())),7)
            self.assertEqual(list((f.store.root/'objects').iterdir()),[])

    def test_admission_for_another_run_cannot_consume_pending_checkpoint(self):
        with self.prepared(admission_changes=dict(run_id='SOFTWARE_OTHER')) as f:
            with self.assertRaisesRegex(cycle.Error,'binding differs'):self.call(f)
            self.assert_no_ack(f)

    def test_caller_active_pair_cannot_be_reused_as_cycle_ownership(self):
        with self.prepared() as f:
            with f.c.owner.pair_for_capture(0,deadline_ns=f.parent.pending.deadline_ns):
                with self.assertRaisesRegex(cycle.Error,'idle source owner'):self.call(f)
            self.assert_no_ack(f)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();CycleTests.options=options;CycleTests.peer=options.native_peer.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
