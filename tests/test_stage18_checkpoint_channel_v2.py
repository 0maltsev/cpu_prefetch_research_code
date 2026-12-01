"""D449 actual C++ IPC, analysis/archive/release on constructed SOFTWARE data."""
import argparse
from contextlib import contextmanager
from functools import partial
import json
import os
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_checkpoint_channel_v2 as wire
import test_stage18_store_deadlines_v1 as budgets
import test_stage18_checkpoint_channel_v1 as previous
release=wire.release
ADMISSION='d'*64


class EncodedChannelTests(unittest.TestCase):
    options=None
    setUpClass=classmethod(budgets.DeadlineTests.setUpClass.__func__)
    setUp=budgets.DeadlineTests.setUp
    owned=budgets.DeadlineTests.owned
    fixture=previous.ChannelTests.fixture
    running=previous.ChannelTests.running
    def scope(self):return self.case.scope

    @contextmanager
    def pending(self,*,admission_sha256=ADMISSION):
        with self.owned() as (store,pair,campaign):
            f=self.fixture(pair)
            f.update(store_scope_sha256=store.scope_sha256,execution_admission_sha256=ADMISSION)
            parent_type=partial(wire.CheckpointParent,store=store,execution_admission_sha256=admission_sha256)
            with self.running(f,parent_type=parent_type) as (parent,process):
                parent.receive(deadline_ns=pair.deadline_ns)
                yield store,pair,parent,process

    def complete_release(self,store,pair,parent,*,worker=None):
        capture=self.case.retain(pair,store);facts=capture.snapshot()
        worker=parent._worker if worker is None else worker
        probe=release.aliases.RetirementProbe(capture,worker=worker,
            limits=release.aliases.Limits(4096,1024**2,pair.deadline_ns))
        admission=release.ExactReleaseAdmission(release._TOKEN,store=store,worker=worker,
            binding=facts['checkpoint_binding'],original_root=self.case.root,
            original_root_identity=facts['original_root_identity'],execution_admission_sha256=ADMISSION,
            deadline_ns=pair.deadline_ns)
        return release.release_capture(capture,admission=admission,probe=probe)

    def success(self,full=False):
        if full:self.case.load_capture(full=True)
        with self.pending() as (store,pair,parent,process):
            with store.bounded_operation(pair.deadline_ns):
                completed=self.complete_release(store,pair,parent)
            facts=completed.snapshot()
            ack=parent.acknowledge(completed,deadline_ns=pair.deadline_ns)
            output,error=process.communicate(timeout=10)
            self.assertEqual(process.returncode,0,error.decode())
            result=json.loads(output);self.assertEqual(result['receipt'],facts['release_receipt'])
            stored=store._record('release-receipts',result['receipt']['file_name'],result['receipt'])
            self.assertEqual(result['receipt_schema_identity'],stored['schema_version'])
            self.assertEqual(result['receipt_role'],'STAGE18_PILOT_RELEASE')
            self.assertEqual(result['primary_gate'],'UNRESOLVED')
            self.assertEqual(result['analyzed_capture']['measurement_full'],int(full))
            self.assertEqual(parent.stopped,full);self.assertEqual(result['stopped'],full)
            self.assertFalse(parent.failed);self.assertEqual(parent.ordinal,1)
            self.assertTrue(ack['working_copy_release_completed']);self.assertTrue(ack['workspace_credit_committed'])
            self.assertFalse(ack['execution_authority']);self.assertFalse(ack['final_custody_verified'])
            self.assertFalse(ack['raw_release_authority']);self.assertEqual(list(self.case.root.iterdir()),[])
            self.assertEqual(len(list((self.case.store_root/'objects').iterdir())),8)
            with self.assertRaises(ValueError):completed.snapshot()

    def test_cpp_peer_accepts_only_live_release_and_original_unresolved_gate(self):self.success()
    def test_cpp_peer_retains_full_and_stops(self):self.success(full=True)

    def test_saved_json_is_not_a_live_release_completion(self):
        with self.pending() as (store,pair,parent,process):
            with self.assertRaisesRegex(wire.Error,'actual owned release'):
                parent.acknowledge({},deadline_ns=pair.deadline_ns)
            self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
            self.assertEqual(len(list(self.case.root.iterdir())),7)
            self.assertFalse(list((self.case.store_root/'objects').iterdir()))

    def test_ack_inside_operation_stops_without_sending(self):
        with self.pending() as (store,pair,parent,process):
            with store.bounded_operation(pair.deadline_ns):
                completed=self.complete_release(store,pair,parent)
                with self.assertRaisesRegex(wire.Error,'finish bounded Store operation'):
                    parent.acknowledge(completed,deadline_ns=pair.deadline_ns)
            self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
            self.assertEqual(store.accounting()['unreleased_original_files'],1)
            self.assertEqual(len(list((self.case.store_root/'release-receipts').iterdir())),1)

    def test_separately_pinned_same_pid_is_not_the_pending_owner(self):
        with self.pending() as (store,pair,parent,process):
            worker=previous.wire.PinnedWorker(process.pid)
            try:
                with store.bounded_operation(pair.deadline_ns):
                    completed=self.complete_release(store,pair,parent,worker=worker)
                with self.assertRaisesRegex(wire.Error,'pinned native owner'):
                    parent.acknowledge(completed,deadline_ns=pair.deadline_ns)
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
            finally:worker.close()

    def test_wrong_admission_digest_withholds_ack_after_valid_release(self):
        with self.pending(admission_sha256='e'*64) as (store,pair,parent,process):
            with store.bounded_operation(pair.deadline_ns):completed=self.complete_release(store,pair,parent)
            with self.assertRaisesRegex(wire.Error,'Store/admission binding'):
                parent.acknowledge(completed,deadline_ns=pair.deadline_ns)
            self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)

    def test_mutated_durable_receipt_withholds_ack(self):
        with self.pending() as (store,pair,parent,process):
            with store.bounded_operation(pair.deadline_ns):completed=self.complete_release(store,pair,parent)
            ref=completed.snapshot()['release_receipt'];path=self.case.store_root/'release-receipts'/ref['file_name']
            os.chmod(path,0o600);path.write_bytes(path.read_bytes()+b' ');os.chmod(path,0o400)
            with self.assertRaises(ValueError):parent.acknowledge(completed,deadline_ns=pair.deadline_ns)
            self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
            self.assertEqual(len(list((self.case.store_root/'objects').iterdir())),8)

    def test_changed_deadline_withholds_ack(self):
        with self.pending() as (store,pair,parent,process):
            with store.bounded_operation(pair.deadline_ns):completed=self.complete_release(store,pair,parent)
            with self.assertRaisesRegex(wire.Error,'deadline cannot change'):
                parent.acknowledge(completed,deadline_ns=pair.deadline_ns+1)
            self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();EncodedChannelTests.options=options
    EncodedChannelTests.peer=options.native_peer.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*remaining])
