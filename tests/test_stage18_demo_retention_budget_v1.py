"""SOFTWARE retention composition on actual seqpacket/Store/archive/release APIs.

The service test independently covers the actual 20/100/400/20 -> 540 s plan.
Wire cases substitute 30/10/10/10 -> 60 s, below the existing fixture's 90 s
source-pair bound. No waits emulate these durations and no measurement runs.
"""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_checkpoint_cycle_v1 as cycle
import test_stage18_demo_capture_v1 as old
from stage18_demo_capture_fixtures import case

SECOND=10**9
SOURCE_NS=30*SECOND
COUNTED_TAIL_NS=30*SECOND
COMPOSED_NS=60*SECOND


class RetentionBudgetTests(unittest.TestCase):
    options=None;peer=None

    @classmethod
    def setUpClass(cls):old.DemoCaptureTests.setUpClass.__func__(cls)

    @contextmanager
    def resources(self,*,request_ns=COMPOSED_NS):
        with case() as c:
            mark=time.monotonic_ns();end=mark+request_ns;start=mark-SECOND
            scope=dict(session_id='SOFTWARE_RETENTION_BUDGET',declaration_sha256=c.owner._declaration_sha,
                exact_request_sha256='1'*64,program_scope_sha256='2'*64,source_bank_report_sha256=c.owner._report_sha,
                window_start_monotonic_ns=start,window_end_monotonic_ns=start+345600000000000)
            limits=old.release.base.Limits(128*1024**2,0,8*1024**2,64*1024**2,512,8*1024**2,1000000,end+SECOND)
            sha=old.channels.custody.Store.initialize(c.base/'encoded',store_id='SOFTWARE_RETENTION',binding_scope=scope,
                codec=self.codec,reference_joiner=self.reference,limits=limits)
            with old.channels.custody.Store(c.base/'encoded',scope_sha256=sha,codec=self.codec,
                    reference_joiner=self.reference,limits=limits) as store:
                a,b=old.channels.checkpoints.prior.create_channel()
                process=worker=parent=None;directory=None
                row=c.declaration['captures'][0]
                producer=c.checkpoint['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][1]['producer']
                packet=dict(data_kind='SOFTWARE_STAGE18_CHECKPOINT_PEER',scope=scope,
                    identity=dict(execution_ordinal=0,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],
                        prospective_capture_sha256=old.live.checkpoint.family.sha(row)),
                    checkpoint=c.checkpoint_ref,native_outcome=dict(native_complete=True,
                        measurement_offered=producer['attempted'],measurement_accepted=producer['accepted'],measurement_full=producer['full']),
                    deadline_monotonic_ns=end,store_scope_sha256=sha,execution_admission_sha256=old.ADMISSION)
                path=c.base/'peer.json';path.write_bytes(old.retention.archive.canonical(packet))
                originals={p.name:p.read_bytes() for p in c.root.iterdir()}
                try:
                    process=subprocess.Popen([str(self.peer),str(b.fileno()),str(os.getpid()),str(path)],
                        pass_fds=(b.fileno(),),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                    b.close();worker=old.channels.checkpoints.prior.PinnedWorker(process.pid)
                    directory=os.open(c.root,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
                    parent=old.channels.CheckpointParent(a,store=store,execution_admission_sha256=old.ADMISSION,
                        worker=worker,original_root=c.root,directory_fd=directory,scope=scope,declaration=c.declaration,
                        maximum_checkpoint_bytes=1024**2,maximum_retention_ns=COMPOSED_NS)
                    a.close()
                    yield NS(c=c,store=store,parent=parent,worker=worker,process=process,scope=scope,
                        end=end,mark=mark,source_end=mark+SOURCE_NS,originals=originals)
                finally:
                    if parent is not None:parent.close()
                    a.close();b.close()
                    if directory is not None:os.close(directory)
                    if worker is not None:worker.close()
                    if process is not None:
                        try:process.communicate(timeout=5)
                        except subprocess.TimeoutExpired:process.kill();process.communicate(timeout=5)

    def receive(self,f):
        f.parent.receive(deadline_ns=f.end)
        pending=f.parent.pending
        self.assertEqual(pending.deadline_ns,f.end)
        self.assertEqual(pending.binding['window_end_monotonic_ns'],f.scope['window_end_monotonic_ns'])
        return pending

    def finish(self,f,pending):
        workspace=f.c.base/'cycle-joined';workspace.mkdir(mode=0o700)
        feedback=f.c.base/'feedback';feedback.mkdir(mode=0o700)
        admission=old.release.ExactReleaseAdmission(old.release._TOKEN,store=f.store,worker=f.worker,
            binding=dict(pending.binding),original_root=f.parent._original_root,original_root_identity=f.parent._root_identity,
            execution_admission_sha256=old.ADMISSION,deadline_ns=f.end)
        args=dict(population=f.c.population,replay=f.c.replay,phase_bounds=f.c.f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',
            reader_limits=old.live.reader.Limits(4*1024**2,8*1024**2,108,4096,f.end),scratch_parent=f.c.scratch,
            maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,maximum_metadata_bytes=4*1024**2,
            maximum_metadata_nodes=500000,maximum_record_count=4096,maximum_schedule_payload_bytes=1024**2)
        return cycle.finish_pending(f.parent,owner=f.c.owner,admission=admission,workspace_root=workspace,
            workspace_limits=cycle.joined.Limits(16*1024**2,1024**2,500000,4*1024**2,0,4096,1024**2,f.end),
            feedback_root=feedback,analysis_arguments=args,maximum_metadata_bytes=8*1024**2,
            maximum_metadata_nodes=1000000,metadata_quota_bytes=32*1024**2,reserve_bytes=0)

    def assert_no_ack_and_originals_preserved(self,f):
        self.assertTrue(f.parent.failed);self.assertTrue(f.parent.stopped);self.assertEqual(f.parent.ordinal,0)
        self.assertEqual({p.name:p.read_bytes() for p in f.c.root.iterdir()},f.originals)
        self.assertEqual(list((f.store.root/'objects').iterdir()),[])
        out,error=f.process.communicate(timeout=10)
        self.assertNotEqual(f.process.returncode,0,error.decode(errors='replace'))
        self.assertEqual(out,b'')

    def test_early_checkpoint_archives_releases_and_acks_same_original_deadline(self):
        with self.resources() as f:
            pending=self.receive(f)
            now=time.monotonic_ns()
            self.assertLess(now,f.source_end)
            self.assertGreater(f.end-now,COUNTED_TAIL_NS)
            self.assertLessEqual(f.end-now,COMPOSED_NS)
            original_ack=f.parent.acknowledge_after_workspace;observed=[]
            def acknowledge(*args,**kwargs):
                observed.append(kwargs['deadline_ns'])
                self.assertEqual(kwargs['deadline_ns'],f.end)
                self.assertEqual(list(f.c.root.iterdir()),[])
                self.assertIsNone(f.c.owner._active)
                self.assertIsNone(f.store._operation_limits)
                return original_ack(*args,**kwargs)
            with patch.object(f.parent,'acknowledge_after_workspace',side_effect=acknowledge):
                result=self.finish(f,pending)
            self.assertEqual(observed,[f.end]);self.assertEqual(result['ack']['deadline_monotonic_ns'],f.end)
            self.assertEqual(result['ack']['primary_gate'],'UNRESOLVED')
            self.assertEqual(f.parent.ordinal,1);self.assertFalse(f.parent.failed)
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)
            out,error=f.process.communicate(timeout=10)
            self.assertEqual(f.process.returncode,0,error.decode(errors='replace'))
            self.assertEqual(json.loads(out)['next_ordinal'],1)
            self.assertFalse(json.loads(out)['native_capture_executed'])
            for flag in cycle.FLAGS:self.assertFalse(result[flag])

    def test_request_beyond_finite_composed_bound_rejects_without_ack(self):
        with self.resources(request_ns=2*COMPOSED_NS) as f:
            with self.assertRaisesRegex(ValueError,'retention budget exceeds parent limit'):
                self.receive(f)
            self.assert_no_ack_and_originals_preserved(f)

    def test_request_beyond_caller_deadline_rejects_without_ack(self):
        with self.resources() as f:
            with self.assertRaisesRegex(ValueError,'retention budget exceeds parent limit'):
                f.parent.receive(deadline_ns=f.end-1)
            self.assert_no_ack_and_originals_preserved(f)

    def test_expired_scope_rejects_without_ack_or_original_release(self):
        with self.resources() as f:
            with patch.object(old.channels.checkpoints.prior.time,'monotonic_ns',return_value=f.scope['window_end_monotonic_ns']+1):
                with self.assertRaisesRegex(ValueError,'window/deadline unavailable or expired'):
                    self.receive(f)
            self.assert_no_ack_and_originals_preserved(f)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();RetentionBudgetTests.options=options
    RetentionBudgetTests.peer=options.native_peer.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*remaining])
