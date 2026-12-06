"""Real isolated cold workers, aggregate refusal, death and deadline cleanup."""
import argparse
from dataclasses import replace
import os
from pathlib import Path
import resource
import signal
import sys
import time
import unittest
from unittest.mock import patch

import test_stage18_capture_cold_lifecycle_v1 as fixture
import stage18_cold_qualification_pool_v1 as pool


class PoolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.LifecycleTests.setUpClass();cls.codec=fixture.LifecycleTests.codec
        resource.setrlimit(resource.RLIMIT_AS,(1024**3,)*2)

    setUp=fixture.LifecycleTests.setUp
    factory=fixture.LifecycleTests.factory

    def job(self,label):
        return dict(root=Path(self.temp.name)/label,capture_id=label,codec=self.codec,limits=self.limits,
            artifacts=self.artifacts,source_identities=self.sources,joined=self.joined,prior_validation=self.prior,
            block_factories={r:self.factory(r) for r in pool.capture.ROLES})

    def run_pool(self,jobs,**changes):
        cpus=sorted(os.sched_getaffinity(0))[:len(jobs)]
        if len(cpus)<len(jobs):self.skipTest('two available CPUs required')
        args=dict(cpus=cpus,child_address_space_bytes=512*1024**2,child_cpu_seconds=20,
            parent_address_space_cap_bytes=1024**3,aggregate_quota_bytes=64*1024**2,
            reserve_bytes=0,deadline_ns=self.limits.deadline_ns)
        args.update(changes)
        return pool.qualify(jobs,**args)

    def test_serial_and_two_workers_keep_all_original_and_joined_identities(self):
        one=self.run_pool([self.job('serial')]);two=self.run_pool([self.job('first'),self.job('second')])
        self.assertEqual(len(one['workers']),1);self.assertEqual(len(two['workers']),2)
        for r in (one,two):
            self.assertEqual(r['status'],'PASSED');self.assertFalse(r['production_pool_admitted'])
            self.assertEqual(r['sum_parent_and_worker_address_space_caps_bytes'],1024**3+len(r['workers'])*512*1024**2)
            for w in r['workers']:
                self.assertEqual(w['exit_code'],0)
                self.assertEqual(w['ready']['session'],w['ready']['pid'])
                self.assertEqual(w['ready']['parent_death_signal'],9)
                with self.assertRaises(ChildProcessError):os.waitpid(w['ready']['pid'],os.WNOHANG)
                raw=(Path(w['completion']['root'])/'capture-bytes.json').read_bytes()
                manifest=pool.archive.parse(raw)
                self.assertEqual(len(manifest['reopened_readbacks']),20)
                for role,ref in manifest['originals'].items():self.assertEqual(ref['identity']['sha256'],fixture.sha(self.data[role]))
        self.assertFalse(self.calls)  # Source callbacks executed in isolated children.

    def test_aggregate_quota_refuses_before_children_or_directories(self):
        with self.assertRaisesRegex(pool.archive.Error,'aggregate shard quota'):
            self.run_pool([self.job('first'),self.job('second')],aggregate_quota_bytes=16*1024**2)
        self.assertFalse((Path(self.temp.name)/'first').exists());self.assertFalse((Path(self.temp.name)/'second').exists())

    def test_first_failure_stops_and_reaps_other_worker(self):
        first=self.job('failed');second=self.job('blocked')
        def broken():
            yield self.data['warmup_consumer']
            raise RuntimeError('original source failure')
        def blocked():time.sleep(30);yield b'never'
        first['block_factories']['warmup_consumer']=broken
        second['block_factories']['warmup_consumer']=blocked
        start=time.monotonic()
        with self.assertRaises(pool.Failure) as caught:self.run_pool([first,second])
        self.assertLess(time.monotonic()-start,5)
        self.assertFalse(caught.exception.unreaped)
        for w in caught.exception.workers:
            with self.assertRaises(ChildProcessError):os.waitpid(w['pid'],os.WNOHANG)
        self.assertFalse((Path(self.temp.name)/'failed/capture-bytes.json').exists())
        self.assertFalse((Path(self.temp.name)/'blocked/capture-bytes.json').exists())
        self.assertTrue((Path(self.temp.name)/'failed/store/pending/data').exists())

    def test_missing_worker_report_is_failure_even_with_zero_exit(self):
        job=self.job('missing')
        def absent():os._exit(0)
        job['block_factories']['warmup_consumer']=absent
        with self.assertRaises(pool.Failure) as caught:self.run_pool([job])
        self.assertFalse(caught.exception.unreaped)
        self.assertFalse((Path(self.temp.name)/'missing/capture-bytes.json').exists())

    def test_deadline_stops_and_reaps_stuck_source(self):
        deadline=time.monotonic_ns()+500_000_000;job=self.job('expired')
        job['limits']=replace(self.limits,deadline_ns=deadline)
        def blocked():time.sleep(30);yield b'never'
        job['block_factories']['warmup_consumer']=blocked
        with self.assertRaises(pool.Failure) as caught:self.run_pool([job],deadline_ns=deadline)
        self.assertFalse(caught.exception.unreaped)
        self.assertFalse((Path(self.temp.name)/'expired/capture-bytes.json').exists())

    def test_descriptor_setup_failure_reaps_registered_child(self):
        with patch.object(os,'set_blocking',side_effect=OSError('injected descriptor setup failure')):
            with self.assertRaises(pool.Failure) as caught:self.run_pool([self.job('setup-failed')])
        self.assertEqual(len(caught.exception.workers),1);self.assertFalse(caught.exception.unreaped)
        with self.assertRaises(ChildProcessError):os.waitpid(caught.exception.workers[0]['pid'],os.WNOHANG)
        self.assertFalse((Path(self.temp.name)/'setup-failed').exists())

    def test_individual_deadline_is_enforced_before_later_pool_deadline(self):
        deadline=time.monotonic_ns()+200_000_000;job=self.job('short-job')
        job['limits']=replace(self.limits,deadline_ns=deadline)
        def blocked():time.sleep(30);yield b'never'
        job['block_factories']['warmup_consumer']=blocked
        start=time.monotonic()
        with self.assertRaises(pool.Failure) as caught:self.run_pool([job],deadline_ns=time.monotonic_ns()+3*10**9)
        self.assertLess(time.monotonic()-start,1)
        self.assertFalse(caught.exception.unreaped)

    def test_finished_worker_deadline_does_not_cancel_later_valid_worker(self):
        early=self.job('early');later=self.job('later');now=time.monotonic_ns()
        early['limits']=replace(self.limits,deadline_ns=now+10**9)
        later['limits']=replace(self.limits,deadline_ns=now+4*10**9)
        def slow_source():
            time.sleep(1.3)
            yield self.data['warmup_consumer']
        later['block_factories']['warmup_consumer']=slow_source
        result=self.run_pool([early,later],deadline_ns=now+5*10**9)
        self.assertEqual(result['status'],'PASSED')
        self.assertEqual(len(result['workers']),2)

    def test_large_valid_manifest_uses_its_four_mib_bound(self):
        for role in self.artifacts:self.artifacts[role]['artifact_id']='i'*2048+role
        for role in self.sources:
            self.sources[role]['artifact_id']='s'*2048+role
            self.artifacts[role]['artifact_id']=self.sources[role]['artifact_id']+'/payload'
        for phase in self.joined:self.joined[phase]['artifact_id']='j'*2048+phase
        r=self.run_pool([self.job('large-manifest')])
        self.assertGreater(r['workers'][0]['completion']['manifest']['size_bytes'],65536)
        self.assertEqual(r['status'],'PASSED')

    def test_final_report_drain_after_all_children_exit(self):
        real=pool.select.select
        def delayed_read(*args,**kwargs):
            ready=real(*args,**kwargs)
            if ready[0]:time.sleep(.05)  # The child exits before parent drains DONE.
            return ready
        with patch.object(pool.select,'select',side_effect=delayed_read):
            result=self.run_pool([self.job('final-drain')])
        self.assertEqual(result['status'],'PASSED')

    def test_automatic_child_reaping_is_rejected_before_fork(self):
        old=signal.signal(signal.SIGCHLD,signal.SIG_IGN)
        try:
            with self.assertRaisesRegex(pool.archive.Error,'SIGCHLD'):self.run_pool([self.job('ignored-child')])
        finally:signal.signal(signal.SIGCHLD,old)
        self.assertFalse((Path(self.temp.name)/'ignored-child').exists())

    def test_duplicate_root_cpu_or_unverified_caps_fail_before_fork(self):
        for jobs,changes in (([self.job('same'),self.job('same')],{}),([self.job('new')],dict(parent_address_space_cap_bytes=512*1024**2)),([self.job('new')],dict(cpus=[-1]))):
            with self.assertRaises(pool.archive.Error):self.run_pool(jobs,**changes)
        self.assertFalse((Path(self.temp.name)/'new').exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    args,remaining=parser.parse_known_args()
    for name,value in vars(args).items():setattr(fixture.fixture.NativeJoinColdTests,name,value)
    unittest.main(argv=[sys.argv[0],*remaining])
