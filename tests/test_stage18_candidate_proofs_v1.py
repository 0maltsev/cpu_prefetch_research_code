"""Actual native readback proofs retain final full-byte verification and ownership."""
import argparse
import array
import base64
import copy
import hashlib
import os
from pathlib import Path
import sys
import threading
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_candidate_proofs_v1 as proofs
import stage18_reconcile_native_v1 as native
import test_stage17_s180_raw_join_v1 as fixtures


class ProofTests(unittest.TestCase):
    image=None

    @classmethod
    def setUpClass(cls):
        raw=cls.image.read_bytes();cls.raw=base64.b85encode(raw);cls.size=len(raw);cls.sha=hashlib.sha256(raw).hexdigest()

    def setUp(self):
        self.f=fixtures.JoinTests('test_all_arrivals_full_repeating_index_drain_and_exact_joined_rows');self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.backend=native.NativeReconciler(self.raw,self.size,self.sha,maximum_array_bytes=64*1024**2)
        self.deadline=time.monotonic_ns()+30*10**9

    def candidate(self):
        self.f.candidate();return self.f.output

    def reconcile(self,guard):
        file=self.candidate();before=proofs._stamp(file)
        audit,latencies=self.backend.derive(self.f.root,self.f.contract,self.f.order,self.f.payload,self.f.schedule,file,self.deadline)
        return file,audit,before,latencies

    def test_internal_handoffs_reuse_exact_bytes_but_close_reads_both_complete_files(self):
        with proofs.CandidateGuard(self.backend,self.deadline) as guard:
            pairs=[]
            for i in range(2):
                file,audit,original,lat=self.reconcile(guard);position=file.tell()
                for j in range(6):
                    # No candidate read is permitted at the intermediate handoff.
                    with patch.object(file,'read',side_effect=AssertionError('repeated handoff read')):
                        epoch=guard.verify(file,audit,original,self.deadline)
                    self.assertEqual(epoch,proofs._stamp(file));self.assertEqual(file.tell(),position)
                pairs.append((file,file.tell()))
            self.assertEqual(guard.final_readbacks,0)
        self.assertEqual(guard.final_readbacks,2);self.assertIsNone(self.backend._candidate_guard)
        for file,position in pairs:self.assertEqual(file.tell(),position)
        with self.assertRaises(proofs.Error):guard.verify(pairs[0][0],audit,original,self.deadline)

    def test_missing_phase_and_guard_reuse_cannot_complete(self):
        guard=proofs.CandidateGuard(self.backend,self.deadline)
        with self.assertRaisesRegex(proofs.Error,'complete warmup'):
            with guard:self.reconcile(guard)
        with self.assertRaises(proofs.Error):guard.__enter__()
        self.assertIsNone(self.backend._candidate_guard)

    def test_actual_late_byte_mutation_is_rejected_at_exit(self):
        with self.assertRaises(proofs.Error):
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                file,audit,original,_=self.reconcile(guard);self.reconcile(guard)
                file.seek(0);first=file.read(1);file.seek(0);file.write(bytes([first[0]^1]));file.flush()
        self.assertEqual(guard.final_readbacks,0);self.assertIsNone(self.backend._candidate_guard)

    def test_final_full_hash_is_required_even_if_stat_projection_is_held_constant(self):
        with self.assertRaisesRegex(proofs.Error,'complete joined bytes'):
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                file,audit,original,_=self.reconcile(guard);self.reconcile(guard);epoch=proofs._stamp(file)
                file.seek(0);first=file.read(1);file.seek(0);file.write(bytes([first[0]^1]));file.flush()
                original_stamp=proofs._stamp
                def stamp(candidate):return epoch if candidate is file else original_stamp(candidate)
                # Simulate a compromised epoch observation; the mandatory full
                # final hash still catches the actual changed candidate bytes.
                with patch.object(proofs,'_stamp',side_effect=stamp):guard._finish(guard.proofs[0])

    def test_changed_audit_or_foreign_candidate_poisons_even_if_error_is_caught(self):
        for kind in ('audit','candidate','deadline'):
            with self.subTest(kind=kind),self.assertRaises(proofs.Error):
                with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                    file,audit,original,_=self.reconcile(guard);self.reconcile(guard)
                    if kind=='audit':audit=copy.deepcopy(audit);audit['accepted_count']+=1
                    if kind=='candidate':file=self.candidate()
                    with self.assertRaises(proofs.Error):guard.verify(file,audit,original,self.deadline+(kind=='deadline'))

    def test_reentry_poisons_original_even_when_inner_exception_is_caught(self):
        with self.assertRaises(proofs.Error):
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                self.reconcile(guard);self.reconcile(guard)
                with self.assertRaises(proofs.Error):
                    with proofs.CandidateGuard(self.backend,self.deadline):pass
        self.assertIsNone(self.backend._candidate_guard)

    def test_clock_regression_and_expiry_cannot_finish(self):
        for clock in ('regress','expire'):
            with self.subTest(clock=clock),self.assertRaises(proofs.Error):
                with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                    file,audit,original,_=self.reconcile(guard);self.reconcile(guard)
                    value=guard.last-1 if clock=='regress' else self.deadline
                    with patch.object(proofs.time,'monotonic_ns',return_value=value):guard.verify(file,audit,original,self.deadline)

    def test_wrong_owner_rejected_and_caught_failure_stays_failed(self):
        with self.assertRaises(proofs.Error):
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                file,audit,original,_=self.reconcile(guard);self.reconcile(guard);errors=[]
                def wrong():
                    try:guard.verify(file,audit,original,self.deadline)
                    except BaseException as e:errors.append(e)
                thread=threading.Thread(target=wrong);thread.start();thread.join()
                self.assertEqual(len(errors),1);self.assertIsInstance(errors[0],proofs.Error)

    def test_third_candidate_and_native_mutation_before_remember_are_rejected(self):
        with self.assertRaisesRegex(ValueError,'two distinct'):
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                self.reconcile(guard);self.reconcile(guard);self.reconcile(guard)
        with self.assertRaisesRegex(ValueError,'changed after actual'):
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                remember=guard.remember
                def changed(file,audit,epoch,deadline):
                    file.write(b'x');file.flush();remember(file,audit,epoch,deadline)
                with patch.object(guard,'remember',side_effect=changed):self.reconcile(guard)

    def test_primary_readback_failure_survives_position_restoration_failure(self):
        with self.assertRaises(proofs.Error) as raised:
            with proofs.CandidateGuard(self.backend,self.deadline) as guard:
                file,audit,original,_=self.reconcile(guard);self.reconcile(guard)
                original_seek=file.seek;calls=[]
                def seek(*args):
                    calls.append(args)
                    if len(calls)>1:raise OSError('restore position failed')
                    return original_seek(*args)
                with patch.object(file,'read',return_value=b''),patch.object(file,'seek',side_effect=seek):
                    guard._finish(guard.proofs[0])
        self.assertIn('short final joined readback',str(raised.exception))
        self.assertTrue(any('restore position failed' in note for note in raised.exception.__notes__))
        self.assertIsNone(self.backend._candidate_guard)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',type=Path,required=True);args,rest=p.parse_known_args();ProofTests.image=args.library.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*rest])
