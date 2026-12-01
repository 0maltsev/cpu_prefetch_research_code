"""Real fixed source children, byte oracles, resource readbacks and cleanup."""
from dataclasses import asdict
import hashlib
import json
import os
import stat
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_source_pool_v1 as pool
import test_schedule_generator as fixtures


class SourcePoolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:os.readlink('/proc/1/ns/pid')
        except PermissionError:raise unittest.SkipTest('required PID namespace observation denied; run real process checks on the root stand')

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-source-pool-software-');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);os.chmod(self.root,0o700)
        self.cpus=tuple(sorted(os.sched_getaffinity(0))[:2]);self.jobs=[];self.specs=[]
        for n in range(2):
            spec=fixtures.make_spec(schedule_id=f'SOFTWARE-POOL-{n}',schedule_kind='PILOT',namespace_id=f'SOFTWARE-POOL/{n}',derivation_record_id=f'SOFTWARE-DERIVATION-{n}')
            self.specs.append(spec);value=asdict(spec);value['master_seed_hex']=value.pop('master_seed').hex()
            self.jobs.append(dict(source_ordinal=n,spec=value,maximum_count=1000))

    def limits(self,**changes):
        values=dict(worker_address_space_bytes=512*1024**2,broker_address_space_bytes=512*1024**2,worker_cpu_seconds=30,descriptor_limit=128,cleanup_reserve_ns=10*10**9,deadline_ns=time.monotonic_ns()+90*10**9)
        values.update(changes);return pool.Limits(**values)

    def author(self,**changes):
        values=dict(cpus=self.cpus,limits=self.limits(),directory=self.root);values.update(changes)
        return pool.execute('AUTHOR_SCHEDULES',self.jobs,**values)

    def verify_jobs(self,authored):
        jobs=[]
        for row,spec in zip(authored['results'],self.specs,strict=True):
            expected=dict(schedule_id=spec.schedule_id,schedule_kind=spec.schedule_kind,namespace_id=spec.namespace_id,parent_namespace_id=spec.parent_namespace_id,seed_id=spec.seed_id,
                origin_ticks=spec.origin_ticks,horizon_ticks=spec.horizon_ticks,offered_count=row['offered_count'],master_seed_hex=spec.master_seed.hex(),
                nominal_offered_rate=dict(numerator_events=spec.numerator_events,denominator_ticks=spec.denominator_ticks),source_artifact={k:row['binary'][k] for k in ('artifact_id','sha256')})
            jobs.append(dict(source_ordinal=row['source_ordinal'],expected=expected,record=row))
        return jobs

    def cleanup_ok(self,result):
        self.assertTrue(result['actual_workers_reaped']);audit=result['observed_cleanup']
        self.assertEqual(audit['returncode'],0);self.assertTrue(audit['leader_reaped']);self.assertTrue(audit['process_group_gone']);self.assertFalse(audit['descendants_detected_after_leader_exit'])
        self.assertFalse(result['scientific_execution_authority'])

    def test_single_worker_same_accepted_bytes_and_exact_actual_resources(self):
        result=self.author(cpus=self.cpus[:1]);self.cleanup_ok(result)
        self.assertEqual(len(result['workers']),1)
        for row,spec in zip(result['results'],self.specs,strict=True):
            generated=pool.stream.generator.generate_schedule(spec)
            self.assertEqual(Path(row['binary']['path']).read_bytes(),generated.artifact_bytes)
            self.assertEqual(Path(row['envelope']['path']).read_bytes(),generated.envelope_bytes)
            self.assertEqual(Path(row['derivation']['path']).read_bytes(),generated.derivation_record_bytes)
            self.assertEqual(row['offered_count'],len(generated.deadlines))
            for key in ('binary','envelope','derivation'):self.assertEqual(Path(row[key]['path']).stat().st_mode&0o777,0o400)

    def test_parallel_author_then_unchanged_accepted_verifier_and_full_cleanup(self):
        if len(self.cpus)<2:self.skipTest('two available CPUs required')
        authored=self.author();self.cleanup_ok(authored)
        result=pool.execute('VERIFY_SCHEDULES',self.verify_jobs(authored),cpus=self.cpus,limits=self.limits())
        self.cleanup_ok(result);self.assertEqual(len(result['results']),2)
        for row in result['results']:self.assertTrue(row['report']['accepted_generation_verified'])
        self.assertEqual({w['cpu'] for w in result['workers']},set(self.cpus))
        if target:=os.environ.get('D460_EVIDENCE_DIRECTORY'):
            directory=Path(target);directory.mkdir(mode=0o700,parents=True,exist_ok=False)
            (directory/'actual-pool-results.json').write_bytes(pool.canonical(dict(author=authored,verification=result,software_only=True,scientific_measurements=0)))

    def test_wrong_original_hash_stops_and_keeps_all_published_sources(self):
        authored=self.author();jobs=self.verify_jobs(authored);jobs[0]['record']['binary']['sha256']='0'*64
        before={p.name:p.read_bytes() for p in self.root.iterdir()}
        with self.assertRaises(pool.Error) as raised:pool.execute('VERIFY_SCHEDULES',jobs,cpus=self.cpus,limits=self.limits())
        self.assertTrue(raised.exception.audit['leader_reaped']);self.assertTrue(raised.exception.audit['process_group_gone'])
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.root.iterdir()})

    def test_exceeded_count_stops_and_preserves_partial_candidate_without_retry(self):
        self.jobs[0]['maximum_count']=0
        with self.assertRaises(pool.Error) as raised:self.author(cpus=self.cpus[:1])
        self.assertTrue(raised.exception.audit['leader_reaped']);self.assertTrue(raised.exception.audit['process_group_gone'])
        self.assertTrue((self.root/'source-000.u64be').exists());self.assertFalse((self.root/'source-000-schedule.json').exists())

    def test_unavailable_duplicate_cpu_or_duplicate_job_rejects_before_sources(self):
        for cpus in ((max(os.sched_getaffinity(0))+1000,),self.cpus[:1]*2):
            with self.subTest(cpus=cpus),self.assertRaises(pool.Error):self.author(cpus=cpus)
        self.jobs[1]['source_ordinal']=0
        with self.assertRaises(pool.Error):self.author()
        self.assertFalse(list(self.root.iterdir()))

    def test_nonempty_or_symlink_directory_cannot_be_reused(self):
        marker=self.root/'retained';marker.write_bytes(b'failed source evidence')
        with self.assertRaises(pool.Error):self.author()
        link=self.root.parent/(self.root.name+'-alias');link.symlink_to(self.root);self.addCleanup(link.unlink)
        with self.assertRaises(pool.Error):self.author(directory=link)
        self.assertEqual(marker.read_bytes(),b'failed source evidence')

    def test_original_deadline_stops_and_external_cleanup_reaps_every_process(self):
        self.jobs[0]['spec']['horizon_ticks']=10**12;self.jobs[0]['maximum_count']=10**10
        limits=self.limits(deadline_ns=time.monotonic_ns()+4*10**9,cleanup_reserve_ns=2*10**9)
        with self.assertRaises(pool.Error) as raised:self.author(cpus=self.cpus[:1],limits=limits)
        self.assertTrue(raised.exception.audit['leader_reaped']);self.assertTrue(raised.exception.audit['process_group_gone'])

    def test_failure_in_other_worker_stops_long_first_shard_promptly(self):
        if len(self.cpus)<2:self.skipTest('two available CPUs required')
        self.jobs[0]['spec']['horizon_ticks']=10**12;self.jobs[0]['maximum_count']=10**10
        self.jobs[1]['maximum_count']=0;start=time.monotonic()
        with self.assertRaises(pool.Error) as raised:self.author()
        self.assertLess(time.monotonic()-start,5)
        self.assertTrue(raised.exception.audit['leader_reaped']);self.assertTrue(raised.exception.audit['process_group_gone'])


class SourceAuthorFailureTests(unittest.TestCase):
    def test_metadata_write_and_close_failure_preserve_primary_and_sources(self):
        fixture=SourcePoolTests('test_single_worker_same_accepted_bytes_and_exact_actual_resources')
        fixture.setUp();self.addCleanup(fixture.doCleanups)
        info=fixture.root.stat();request=dict(directory=str(fixture.root),directory_identity=[info.st_dev,info.st_ino],work_deadline_ns=time.monotonic_ns()+30*10**9)
        write=pool.write_all;close=pool.os.close;metadata=[];primary=OSError('metadata publication failure')
        def fail(fd,data):metadata.append(fd);write(fd,data);raise primary
        def fail_close(fd):
            close(fd)
            if metadata and fd==metadata[0]:raise OSError('metadata close failure')
        with patch.object(pool,'write_all',side_effect=fail),patch.object(pool.os,'close',side_effect=fail_close),self.assertRaises(OSError) as raised:
            pool._author(fixture.jobs[0],request)
        self.assertIs(raised.exception,primary)
        self.assertTrue(any('metadata close failure' in note for note in primary.__notes__))
        self.assertTrue((fixture.root/'source-000.u64be').exists());self.assertTrue((fixture.root/'source-000-schedule.json').exists())

    def test_directory_fsync_and_close_failure_preserve_primary(self):
        fixture=SourcePoolTests('test_single_worker_same_accepted_bytes_and_exact_actual_resources')
        fixture.setUp();self.addCleanup(fixture.doCleanups)
        info=fixture.root.stat();request=dict(directory=str(fixture.root),directory_identity=[info.st_dev,info.st_ino],work_deadline_ns=time.monotonic_ns()+30*10**9)
        sync=pool.os.fsync;close=pool.os.close;directory=[];primary=OSError('directory fsync failure')
        def fail(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):directory.append(fd);raise primary
            return sync(fd)
        def fail_close(fd):
            close(fd)
            if fd in directory:raise OSError('directory close failure')
        with patch.object(pool.os,'fsync',side_effect=fail),patch.object(pool.os,'close',side_effect=fail_close),self.assertRaises(OSError) as raised:
            pool._author(fixture.jobs[0],request)
        self.assertIs(raised.exception,primary);self.assertTrue(any('directory close failure' in note for note in primary.__notes__))

    def test_generation_and_file_close_failure_preserve_primary(self):
        fixture=SourcePoolTests('test_single_worker_same_accepted_bytes_and_exact_actual_resources')
        fixture.setUp();self.addCleanup(fixture.doCleanups)
        info=fixture.root.stat();request=dict(directory=str(fixture.root),directory_identity=[info.st_dev,info.st_ino],work_deadline_ns=time.monotonic_ns()+30*10**9)
        opened=pool.os.fdopen;primary=pool.stream.Error('source generation failure')
        class CloseFailure:
            def __init__(self,file):self.file=file
            def __getattr__(self,name):return getattr(self.file,name)
            def close(self):self.file.close();raise OSError('source file close failure')
        with patch.object(pool.os,'fdopen',side_effect=lambda *a,**kw:CloseFailure(opened(*a,**kw))),patch.object(pool.stream,'generate',side_effect=primary),self.assertRaises(pool.stream.Error) as raised:
            pool._author(fixture.jobs[0],request)
        self.assertIs(raised.exception,primary);self.assertTrue(any('source file close failure' in note for note in primary.__notes__))


if __name__=='__main__':unittest.main()
