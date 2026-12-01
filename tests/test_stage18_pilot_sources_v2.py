"""Whole-bank process ownership using tiny SOFTWARE rates only.

Only the expectation mapper is patched. Actual file guards, accepted Philox/
Decimal80 replay, process resources/cleanup and sealed pair ownership remain real.
The unpatched approved-rate boundary must reject this software bank.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_sources_v2 as parallel
import stage18_pilot_owned_sources_v1 as owned
import test_stage18_pilot_sources_v1 as previous


class ParallelBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:os.readlink('/proc/1/ns/pid')
        except PermissionError:raise unittest.SkipTest('required PID namespace observation denied; use root stand')
        previous.SourceTests.setUpClass();cls.addClassCleanup(previous.SourceTests.tearDownClass)

    def setUp(self):
        self.f=previous.SourceTests('test_all288_low_rate_originals_replay_and_remain_byte_identical');self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.cpus=tuple(sorted(os.sched_getaffinity(0))[:2]);self.deadline=time.monotonic_ns()+90*10**9
        self.resources=parallel.Resources(self.cpus,parallel.pool.Limits(512*1024**2,30,128,512*1024**2,10*10**9,self.deadline))

    def arguments(self):return dict(declaration=self.f.declaration,records=self.f.records,maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,deadline_ns=self.deadline,resources=self.resources)

    def verify(self,**changes):
        args=self.arguments();args.update(changes)
        with patch.object(parallel.prior,'_expected',return_value=copy.deepcopy(self.f.expected)):
            return parallel.verify_source_bank(**args)

    def owner(self):
        return owned.verified_bank(declaration=self.f.declaration,records=self.f.records,maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,
            maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,maximum_pair_loading_ns=30*10**9,descriptor_reserve=4,
            verification_deadline_ns=self.deadline,valid_until_ns=self.deadline+120*10**9,verification_resources=self.resources)

    def test_exact_v1_report_bytes_and_all_originals_unchanged_after_actual_process_replay(self):
        before={p.name:p.read_bytes() for p in self.f.root.iterdir()}
        with patch.object(parallel.prior,'_expected',return_value=copy.deepcopy(self.f.expected)):
            args=self.arguments();args.pop('resources');expected=parallel.prior.verify_source_bank(**args)
        actual,observation=self.verify(records=list(reversed(self.f.records)))
        self.assertEqual(parallel.prior.original.archive.canonical(actual),parallel.prior.original.archive.canonical(expected))
        self.assertEqual(observation['source_bank_report_sha256'],parallel.prior.layouts.sha(actual))
        self.assertTrue(observation['actual_workers_reaped']);self.assertTrue(observation['observed_cleanup']['process_group_gone'])
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.f.root.iterdir()})

    def test_live_owner_seals_pairs_and_preserves_owned_resource_observation(self):
        with patch.object(parallel.prior,'_expected',return_value=copy.deepcopy(self.f.expected)):
            with self.owner() as owner:
                report=json.loads(owner.report());observation=json.loads(owner.verification_observation())
                self.assertEqual(observation['source_bank_report_sha256'],owner._report_sha)
                self.assertEqual(report['source_count'],288);self.assertEqual(observation['source_count'],288)
                for ordinal in range(0,288,2):
                    with owner.pair(ordinal,deadline_ns=time.monotonic_ns()+20*10**9) as pair:
                        request,fds=pair.native_input(deadline_ns=pair.deadline_ns)
                        self.assertEqual(request['sources'][0]['source_ordinal'],ordinal)
                        self.assertEqual(len(fds),2)
                self.assertFalse(owner.proof()['whole_process_memory_qualified']);self.assertFalse(owner.proof()['execution_authority'])
            with self.assertRaises(owned.Error):owner.verification_observation()

    def test_whole_bank_epoch_change_after_actual_children_finish_is_rejected(self):
        execute=parallel.pool.execute
        def changed(*args,**kw):
            result=execute(*args,**kw);p=Path(self.f.records[0]['binary']['path']);p.write_bytes(p.read_bytes());return result
        with patch.object(parallel.pool,'execute',side_effect=changed),self.assertRaises(parallel.Error):self.verify()

    def test_changed_process_report_binding_cannot_form_provenance_or_owner(self):
        execute=parallel.pool.execute
        def changed(*args,**kw):
            result=execute(*args,**kw);result['results'][0]['report']['master_seed_hex']='f'*64;return result
        with patch.object(parallel.pool,'execute',side_effect=changed),self.assertRaises(parallel.Error):self.verify()

    def test_untyped_resources_or_shifted_deadline_cannot_fork(self):
        with patch.object(parallel.pool,'execute',side_effect=AssertionError('fork forbidden')):
            for changes in (dict(resources={}),dict(deadline_ns=self.deadline+1)):
                with self.subTest(changes=changes),self.assertRaises(parallel.Error):self.verify(**changes)
        with patch.object(parallel.prior,'_expected',return_value=copy.deepcopy(self.f.expected)),self.assertRaises(owned.Error):
            args=dict(declaration=self.f.declaration,records=self.f.records,maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,
                maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,maximum_pair_loading_ns=30*10**9,descriptor_reserve=4,
                verification_deadline_ns=self.deadline,valid_until_ns=self.deadline+120*10**9,verification_resources={'receipt':'not a live execution'})
            with owned.verified_bank(**args):pass

    def test_unpatched_real_rate_boundary_rejects_the_low_rate_software_bank(self):
        with self.assertRaises(parallel.Error):parallel.verify_source_bank(**self.arguments())


if __name__=='__main__':unittest.main()
