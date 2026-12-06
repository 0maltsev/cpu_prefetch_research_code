"""D476 real scratch retirement/archive/IPC on newly owned SOFTWARE fixtures.

The admission constructor is private/test-only. No production issuer, physical
measurement, stand command, scientific namespace or execution authority exists.
"""
import argparse
from contextlib import contextmanager
import hashlib
import json
import mmap
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_joined_workspace_v1 as joined
import test_stage18_demo_capture_v1 as old
from stage18_demo_capture_fixtures import case,deadline


class WorkspaceTests(unittest.TestCase):
    options=None;peer=None
    pending=old.DemoCaptureTests.pending

    @classmethod
    def setUpClass(cls):old.DemoCaptureTests.setUpClass.__func__(cls)

    @contextmanager
    def prepared(self,*,full=False,expect_failure=False,retain=True,maximum_candidate_bytes=16*1024**2):
        with case(full=full) as c,c.owner.pair_for_capture(0,deadline_ns=deadline()) as pair:
            with self.pending(c,pair) as (store,parent,worker,process,scope):
                root=c.base/'joined';root.mkdir(mode=0o700);feedback=c.base/'feedback';feedback.mkdir(mode=0o700)
                limits=joined.Limits(maximum_candidate_bytes,1024**2,500000,4*1024**2,0,4096,1024**2,pair.deadline_ns)
                args=dict(declaration=c.declaration,population=c.population,owner=c.owner,pair=pair,execution_ordinal=0,replay=c.replay,
                    checkpoint_artifact=c.checkpoint_ref,phase_bounds=c.f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',
                    reader_limits=old.live.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=c.scratch,
                    maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,
                    maximum_record_count=4096,maximum_schedule_payload_bytes=1024**2,deadline_ns=pair.deadline_ns)
                with joined.Workspace(root,limits=limits) as workspace:
                    retain_args=dict(store=store,feedback_root=feedback,scope=scope,analysis_arguments=args,
                        maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=1000000,metadata_quota_bytes=32*1024**2,reserve_bytes=0)
                    f=SimpleNamespace(c=c,store=store,parent=parent,worker=worker,process=process,workspace=workspace,
                        retain_args=retain_args,pair=pair,completed=None,admission=None,probe=None)
                    try:
                        with store.bounded_operation(pair.deadline_ns):
                            if retain:
                                f.capture=workspace.retain(c.root,**retain_args);facts=f.capture.snapshot()
                                f.probe=old.release.aliases.RetirementProbe(f.capture,worker=worker,
                                    limits=old.release.aliases.Limits(4096,1024**2,pair.deadline_ns))
                                f.admission=old.release.ExactReleaseAdmission(old.release._TOKEN,store=store,worker=worker,
                                    binding=facts['checkpoint_binding'],original_root=c.root,original_root_identity=facts['original_root_identity'],
                                    execution_admission_sha256=old.ADMISSION,deadline_ns=pair.deadline_ns)
                            yield f
                    except (ValueError,OSError):
                        if not expect_failure or not store.failed:raise
                    if f.completed is not None:
                        self.assertTrue(workspace._retired)
                        self.assertIsNone(store._operation_limits)
                        self.assertTrue(workspace.snapshot(admission=f.admission,probe=f.probe)['joined_scratch_retired'])
                        parent.acknowledge(f.completed,deadline_ns=pair.deadline_ns)
                        out,error=process.communicate(timeout=10);self.assertEqual(process.returncode,0,error.decode())
                        f.ack=json.loads(out);self.assertEqual(f.ack['stopped'],full)
                    else:self.assertEqual(parent.ordinal,0)

    def retire(self,f):return f.workspace.retire(admission=f.admission,probe=f.probe)

    def preserved(self,f,*,objects=8):
        self.assertEqual(len(list(f.c.root.iterdir())),7)
        self.assertEqual(len(list((f.store.root/'objects').iterdir())),objects)
        self.assertEqual(f.parent.ordinal,0)
        self.assertFalse((f.workspace.root/'retirement-receipt.json').exists())

    def test_complete_real_archive_scratch_raw_release_and_authenticated_ack(self):
        with self.prepared() as f:
            before={p.name:p.read_bytes() for p in f.c.root.iterdir()}
            manifest=f.capture._retained.snapshot()['manifest']
            for i,phase in enumerate(joined.PHASES):
                data=(f.workspace.root/(phase+'.joined')).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(),manifest['joined'][i]['sha256'])
            result=self.retire(f)
            self.assertTrue(result['joined_scratch_retired'])
            self.assertTrue(joined._validator().is_valid(result))
            self.assertFalse(joined._validator().is_valid(dict(result,execution_authority=True)))
            for name in joined.FLAGS:self.assertFalse(result[name])
            self.assertEqual(set(os.listdir(f.workspace.root)),{'retirement-intent.json','retirement-receipt.json'})
            self.assertEqual(before,{p.name:p.read_bytes() for p in f.c.root.iterdir()})
            for p in f.workspace.root.iterdir():self.assertEqual(p.stat().st_mode&0o777,0o400)
            self.assertTrue(f.workspace.snapshot(admission=f.admission,probe=f.probe)['joined_scratch_retired'])
            f.completed=old.release.release_capture(f.capture,admission=f.admission,probe=f.probe)

    def test_measurement_full_retains_archive_and_stops_after_cleanup_and_ack(self):
        with self.prepared(full=True) as f:
            self.retire(f)
            self.assertEqual(f.capture.snapshot()['outcome']['measurement_full'],1)
            f.completed=old.release.release_capture(f.capture,admission=f.admission,probe=f.probe)

    def test_saved_json_is_not_an_exact_admission(self):
        with self.prepared(expect_failure=True) as f:
            with self.assertRaisesRegex(joined.Error,'actual exact admission'):
                f.workspace.retire(admission={},probe={})
            self.preserved(f)
            self.assertTrue(all((f.workspace.root/(p+'.joined')).exists() for p in joined.PHASES))

    def test_surviving_descriptor_alias_blocks_deletion(self):
        with self.prepared(expect_failure=True) as f:
            alias=os.dup(f.workspace._files[0].fileno())
            try:
                with self.assertRaisesRegex(joined.Error,'descriptor alias'):self.retire(f)
                self.preserved(f)
                self.assertTrue((f.workspace.root/'warmup.joined').exists())
            finally:os.close(alias)

    def test_surviving_mapping_alias_blocks_deletion(self):
        with self.prepared(expect_failure=True) as f:
            with mmap.mmap(f.workspace._files[0].fileno(),0,access=mmap.ACCESS_READ,trackfd=False):
                with self.assertRaisesRegex(joined.Error,'mapping alias'):self.retire(f)
                self.preserved(f)

    def test_changed_candidate_bytes_or_epoch_blocks_deletion(self):
        with self.prepared(expect_failure=True) as f:
            file=f.workspace._files[0];file.seek(0);first=file.read(1);file.seek(0);file.write(bytes([first[0]^1]))
            with self.assertRaisesRegex(joined.Error,'identity/epoch'):self.retire(f)
            self.preserved(f)

    def test_replaced_candidate_inode_blocks_deletion(self):
        with self.prepared(expect_failure=True) as f:
            replacement=f.c.base/'replacement';replacement.write_bytes(b'changed')
            os.replace(replacement,f.workspace.root/'warmup.joined')
            with self.assertRaisesRegex(joined.Error,'identity/epoch'):self.retire(f)
            self.preserved(f)

    def test_extra_hardlink_blocks_deletion(self):
        with self.prepared(expect_failure=True) as f:
            os.link(f.workspace.root/'warmup.joined',f.c.base/'alias')
            with self.assertRaisesRegex(joined.Error,'identity/epoch'):self.retire(f)
            self.preserved(f)

    def test_unknown_workspace_file_is_preserved_and_stops_retirement(self):
        with self.prepared(expect_failure=True) as f:
            extra=f.workspace.root/'keep';extra.write_bytes(b'preserve')
            with self.assertRaisesRegex(joined.Error,'unexpected scratch'):self.retire(f)
            self.assertEqual(extra.read_bytes(),b'preserve');self.preserved(f)

    def test_partial_quarantine_failure_keeps_durable_intent_and_remaining_data(self):
        with self.prepared(expect_failure=True) as f:
            move=joined.release._move;calls=[]
            def fail_second(*args):
                calls.append(args)
                if len(calls)==2:raise OSError('injected second quarantine failure')
                return move(*args)
            with patch.object(joined.release,'_move',side_effect=fail_second),self.assertRaisesRegex(joined.Error,'second quarantine'):
                self.retire(f)
            self.preserved(f);self.assertTrue((f.workspace.root/'retirement-intent.json').is_file())
            self.assertFalse((f.workspace.root/'warmup.joined').exists())
            self.assertTrue((f.workspace.root/'measurement.joined').exists())

    def test_directory_fsync_failure_withholds_completion_and_keeps_archives(self):
        with self.prepared(expect_failure=True) as f:
            fsync=joined.os.fsync
            def fail_after_unlinks(fd):
                if fd==f.workspace._fd and set(os.listdir(fd))=={'retirement-intent.json'}:
                    raise OSError('injected final directory fsync failure')
                return fsync(fd)
            with patch.object(joined.os,'fsync',side_effect=fail_after_unlinks),self.assertRaisesRegex(joined.Error,'directory fsync failure'):
                self.retire(f)
            self.preserved(f);self.assertTrue((f.workspace.root/'retirement-intent.json').is_file())

    def test_receipt_failure_never_permits_raw_release_or_ack(self):
        with self.prepared(expect_failure=True) as f:
            write=f.workspace._write
            def fail_receipt(name,value):
                if name=='retirement-receipt.json':raise OSError('injected receipt failure')
                return write(name,value)
            with patch.object(f.workspace,'_write',side_effect=fail_receipt),self.assertRaisesRegex(joined.Error,'receipt failure'):
                self.retire(f)
            self.preserved(f);self.assertTrue((f.workspace.root/'retirement-intent.json').is_file())
            with self.assertRaises(ValueError):old.release.release_capture(f.capture,admission=f.admission,probe=f.probe)

    def test_guard_exit_mutation_cannot_become_a_live_workspace_lease(self):
        with self.prepared(retain=False,expect_failure=True) as f:
            original=joined.encoded.live.validated_capture
            @contextmanager
            def corrupt_after_exit(*args,**kwargs):
                with original(*args,**kwargs) as result:yield result
                file=kwargs['candidates'][0];file.seek(0);first=file.read(1);file.seek(0);file.write(bytes([first[0]^1]))
            with patch.object(joined.encoded.live,'validated_capture',side_effect=corrupt_after_exit),self.assertRaisesRegex(joined.Error,'across final guard retirement'):
                f.workspace.retain(f.c.root,**f.retain_args)
            self.preserved(f)
            self.assertTrue(all((f.workspace.root/(phase+'.joined')).exists() for phase in joined.PHASES))

    def test_changed_completion_metadata_poisoning_prevents_later_raw_release(self):
        with self.prepared(expect_failure=True) as f:
            self.retire(f)
            (f.workspace.root/'retirement-receipt.json').chmod(0o600)
            with self.assertRaisesRegex(joined.Error,'record identity'):
                f.workspace.snapshot(admission=f.admission,probe=f.probe)
            self.assertTrue(f.workspace._failed);self.assertTrue(f.store.failed);self.assertTrue(f.admission._failed)
            with self.assertRaises(ValueError):old.release.release_capture(f.capture,admission=f.admission,probe=f.probe)
            self.assertEqual(len(list(f.c.root.iterdir())),7)
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)

    def test_scratch_budget_covers_both_complete_offered_populations(self):
        with self.prepared(retain=False,expect_failure=True,maximum_candidate_bytes=1) as f:
            with self.assertRaisesRegex(joined.Error,'exceed scratch budget'):
                f.workspace.retain(f.c.root,**f.retain_args)
            self.preserved(f,objects=0)
            self.assertTrue(all(p.stat().st_size==0 for p in f.workspace.root.iterdir()))

    def test_failed_original_analysis_never_deletes_candidates(self):
        with self.prepared(retain=False,expect_failure=True) as f:
            p=f.c.root/'s18-e0-warmup-producer.bin';p.chmod(0o600);data=p.read_bytes();p.write_bytes(data[:-1]+bytes([data[-1]^1]));p.chmod(0o400)
            with self.assertRaises(ValueError):f.workspace.retain(f.c.root,**f.retain_args)
            self.assertEqual(len(list(f.c.root.iterdir())),7)
            self.assertTrue(all((f.workspace.root/(phase+'.joined')).exists() for phase in joined.PHASES))
            self.assertFalse((f.workspace.root/'retirement-intent.json').exists())

    def test_unfinished_workspace_cannot_be_reopened_or_silently_removed(self):
        with self.prepared(retain=False) as f:
            with self.assertRaisesRegex(joined.Error,'fresh empty'):
                joined.Workspace(f.workspace.root,limits=f.workspace.limits)
            self.assertEqual(set(os.listdir(f.workspace.root)),{'warmup.joined','measurement.joined'})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();WorkspaceTests.options=options;WorkspaceTests.peer=options.native_peer.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
