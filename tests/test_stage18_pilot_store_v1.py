"""D443 real codec/filesystem custody; constructed SOFTWARE bytes only."""
import argparse
import base64
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_store_v1 as pilot
import stage18_cold_store_v1 as software
import stage18_cold_archive_v1 as archive
import stage18_join_reconstruction_v1 as oracle
import stage18_reference_join_v1 as reference
import test_stage18_cold_store_v4 as fixtures


def sha(raw):return hashlib.sha256(raw).hexdigest()


class PilotStoreTests(unittest.TestCase):
    options=None

    @classmethod
    def setUpClass(cls):
        if cls.options is None:raise unittest.SkipTest('explicit codec library paths required')
        for key in ('library','zigzag_library','reference_library','join_library','zstd'):
            setattr(fixtures.NativeJoinColdTests,key,getattr(cls.options,key))
        fixtures.NativeJoinColdTests.setUpClass();cls.codec=fixtures.NativeJoinColdTests.codec
        raw=cls.options.reference_join_library.read_bytes()
        cls.reference=reference.ReferenceJoiner(base64.b85encode(raw),len(raw),sha(raw))
        cls.addClassCleanup(cls.reference.close)

    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='d443-software-');self.addCleanup(temp.cleanup)
        self.base=Path(temp.name);self.root=self.base/'store';self.originals=self.base/'originals';self.originals.mkdir(mode=0o700)
        self.limits=pilot.Limits(32*1024**2,0,8*1024**2,16*1024**2,256,256*1024,50000,time.monotonic_ns()+90*10**9)
        self.capture_scope={k:v for k,v in self.binding().items() if k in pilot.SCOPE_FIELDS}
        self.scope=pilot.Store.initialize(self.root,store_id='SOFTWARE_D443',binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)

    def store(self,**changes):
        return pilot.Store(self.root,scope_sha256=self.scope,codec=self.codec,reference_joiner=self.reference,limits=replace(self.limits,**changes))

    def binding(self,ordinal=0):
        start=time.monotonic_ns()-10**9
        scope=getattr(self,'capture_scope',dict(session_id='SOFTWARE_D443',declaration_sha256='1'*64,exact_request_sha256='2'*64,
            program_scope_sha256='3'*64,source_bank_report_sha256='4'*64,
            window_start_monotonic_ns=start,window_end_monotonic_ns=start+604800000000000))
        return dict(scope,
            execution_ordinal=ordinal,run_id='r',warmup_run_id='w',prospective_capture_sha256='5'*64,checkpoint_sha256='6'*64)

    def original(self,data,aid,**kwargs):
        path=self.originals/aid;path.write_bytes(data)
        return dict(path=str(path),identity=archive.identity(artifact_id=aid,size_bytes=len(data),sha256=sha(data),**kwargs))

    def validate_records(self):
        schema=json.loads((ROOT/'config/schemas/stage18-pilot-store-v1.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
        paths=[self.root/'scope.json']
        paths.extend(path for kind in ('intents','manifests','receipts') for path in (self.root/kind).iterdir())
        self.assertEqual(len(paths),4)
        for path in paths:
            value=json.loads(path.read_bytes());validator.validate(value)
            for flag in pilot.FLAGS:
                changed=dict(value,**{flag:True})
                self.assertTrue(list(validator.iter_errors(changed)),(path.name,flag))
            self.assertTrue(list(validator.iter_errors(dict(value,unplanned_field=True))))

    def capture(self,*,empty=False,full=False):
        originals=[];joins=[]
        for run,phase in (('w','warmup'),('r','measurement')):
            prefix=struct.pack('<I',1)+run.encode()+bytes(3)
            p=[0,11,5,100,10,101,12,102,14,103,16,104,18,0,15]
            q=[0,11,200,15,201,20,202,22,203,25]
            if full:p[9]=p[10]=p[13]=0;p[14]=oracle.FULL_FLAGS
            producer=b'' if empty else prefix+struct.pack('<15Q',*p)
            consumer=b'' if empty or full else prefix+struct.pack('<10Q',*q)
            joined=b''.join(oracle.reconstruct(iter([producer]) if producer else iter([]),
                iter([consumer]) if consumer else iter([]),run_id=run,offered_count=int(not empty),
                accepted_count=int(not empty and not full),deadline_ns=self.limits.deadline_ns))
            for worker,data in (('producer',producer),('consumer',consumer)):
                originals.append(self.original(data,run+'-'+worker,worker=worker,phase=phase,run_id=run))
            joins.append(dict(artifact_id=run+'-joined',run_id=run,phase=phase,size_bytes=len(joined),sha256=sha(joined),
                producer_artifact_id=run+'-producer',consumer_artifact_id=run+'-consumer'))
        originals.append(self.original(b'{"software":true}','control'))
        return dict(binding=self.binding(),originals=originals,joined=joins)

    def test_exact_two_post_durable_fused_sweeps_and_live_handle(self):
        args=self.capture();before={p.name:p.read_bytes() for p in self.originals.iterdir()}
        calls=[];read=self.codec.read
        with self.store() as store:
            transaction=store.publish(**args)
            self.assertFalse(list((self.root/'receipts').iterdir()))
            self.assertEqual(transaction._manifest['verification_state'],'DURABLE_UNVERIFIED')
            for row in transaction._manifest['objects']:
                self.assertEqual((self.root/'objects'/row['file_name']).read_bytes()[:8],b'CP18AR03')
            def observed(*params,**kwargs):
                self.assertTrue(list((self.root/'manifests').iterdir()))
                self.assertFalse(list((self.root/'receipts').iterdir()))
                calls.append((params[2]['artifact_id'],kwargs['backend']))
                yield from read(*params,**kwargs)
            with patch.object(self.codec,'read',side_effect=observed):verified=store.verify(transaction)
            snapshot=verified.snapshot()
            self.assertEqual(len(calls),2*len(args['originals']))
            self.assertEqual(len(set(calls)),len(calls))
            self.assertEqual(snapshot['verification']['sweeps'],['native','reference'])
            for flag in pilot.FLAGS:self.assertIs(snapshot[flag],False)
            snapshot['manifest']['objects'].clear()
            self.assertEqual(len(verified.snapshot()['manifest']['objects']),len(args['originals']))
            self.validate_records()
        with self.assertRaises(pilot.Error):verified.snapshot()
        with self.store() as reopened:
            self.assertIsNone(reopened._pending)
            with self.assertRaises(pilot.Error):reopened.verify(transaction._manifest)
        self.assertEqual({p.name:p.read_bytes() for p in self.originals.iterdir()},before)

    def test_empty_and_all_full_joined_still_exhaust_both_primary_footers(self):
        for mode in ('empty','full'):
            with self.subTest(mode=mode):
                root=self.base/mode;scope=pilot.Store.initialize(root,store_id=mode,binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)
                args=self.capture(**{mode:True});ends=[];read=self.codec.read
                def complete(*params,**kwargs):
                    yield from read(*params,**kwargs)
                    ends.append((params[2]['artifact_id'],kwargs['backend']))
                with pilot.Store(root,scope_sha256=scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits) as store:
                    tx=store.publish(**args)
                    with patch.object(self.codec,'read',side_effect=complete):handle=store.verify(tx)
                    self.assertEqual(len(ends),2*len(args['originals']))
                    self.assertTrue(all(r['size_bytes']==0 for r in handle.snapshot()['manifest']['joined']))

    def test_empty_join_cannot_hide_unread_corrupt_primary_tail(self):
        args=self.capture(empty=True);read=self.codec.read
        with self.store() as store:
            tx=store.publish(**args)
            def bad_footer(*params,**kwargs):
                yield from read(*params,**kwargs)
                if params[2]['worker']=='consumer':raise pilot.Error('corrupt empty footer')
            with patch.object(self.codec,'read',side_effect=bad_footer),self.assertRaisesRegex(pilot.Error,'footer'):store.verify(tx)
            self.assertTrue(store.failed)
        self.assertFalse(list((self.root/'receipts').iterdir()))
        with self.assertRaises(pilot.Error):
            with self.store():pass

    def test_failed_partial_primary_opaque_fallback_is_retained_without_validity(self):
        row=self.original(b'partial\xff\0','failed-primary',worker='producer',run_id='r',phase='measurement',byte_fallback_reason='interrupted row')
        with self.store() as store:
            handle=store.verify(store.publish(binding=self.binding(),originals=[row],joined=[]))
            snapshot=handle.snapshot();self.assertEqual(snapshot['manifest']['objects'][0]['identity']['encoding'],'bytes')
            self.assertFalse(snapshot['capture_validity_verified'])
            self.validate_records()
        self.assertEqual(Path(row['path']).read_bytes(),b'partial\xff\0')

    def test_actual_be_dependency_remains_pinned_and_original(self):
        raw=struct.pack('>3Q',1,17,100);path=self.base/'original-source.be';path.write_bytes(raw)
        dep=dict(path=str(path),artifact_id='bank-source',canonical_format='SCHEDULE-ABS-U64BE-v1',size_bytes=len(raw),sha256=sha(raw))
        args=self.capture();args['source_dependencies']=[dep]
        before=len(os.listdir('/proc/self/fd'))
        with self.store() as store:
            handle=store.verify(store.publish(**args))
            self.assertEqual(handle.snapshot()['manifest']['source_dependencies'][0]['canonical_format'],'SCHEDULE-ABS-U64BE-v1')
            retained=handle.snapshot()['manifest']['source_dependencies'][0]
            self.assertEqual(retained['retention_kind'],'ORIGINAL_BE_PINNED_NO_RELEASE')
            self.assertTrue(retained['original_file_fsync_completed']);self.assertTrue(retained['original_parent_fsync_completed'])
            self.assertIs(retained['source_provenance_verified'],False)
            self.validate_records()
            fd=store._deps[str(path)][0];os.fstat(fd)
            path.write_bytes(raw+b'\0')
            with self.assertRaisesRegex(pilot.Error,'dependency changed'):handle.snapshot()
        with self.assertRaises(OSError):os.fstat(fd)
        self.assertEqual(len(os.listdir('/proc/self/fd')),before)

    def test_software_scope_cannot_be_adopted_or_reinitialized(self):
        root=self.base/'software'
        limits=software.Limits(32*1024**2,0,8*1024**2,256,self.limits.deadline_ns)
        scope=software.Store.initialize(root,store_id='software',codec=self.codec,limits=limits)
        before={str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()}
        with self.assertRaises((pilot.Error,FileNotFoundError)):
            with pilot.Store(root,scope_sha256=scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits):pass
        with self.assertRaises(FileExistsError):pilot.Store.initialize(root,store_id='no-adoption',binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)
        self.assertEqual({str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()},before)

    def test_owner_lock_thread_pid_and_close_do_not_leak(self):
        before=len(os.listdir('/proc/self/fd'))
        with self.store() as store:
            with self.assertRaises(BlockingIOError):
                with self.store():pass
            errors=[]
            def foreign():
                try:store._guard()
                except pilot.Error:errors.append(True)
            thread=threading.Thread(target=foreign);thread.start();thread.join();self.assertEqual(errors,[True])
            with patch.object(pilot.os,'getpid',return_value=store._pid+1),self.assertRaises(pilot.Error):store._guard()
        store.close();self.assertEqual(len(os.listdir('/proc/self/fd')),before)

    def test_quota_free_space_and_frozen_limits_fail_before_writing_payload(self):
        args=self.capture()
        with self.store() as store:
            store.limits=replace(self.limits,quota_bytes=5_000_000_000_000)
            with self.assertRaisesRegex(pilot.Error,'limits changed'):store.publish(**args)
        with self.assertRaises(pilot.Error):self.store(quota_bytes=5_000_000_000_001).__enter__()
        with self.store() as store:
            actual=os.fstatvfs(store.fd)
            values=list(actual);values[4]=0 # f_bavail
            with patch.object(pilot.os,'fstatvfs',return_value=os.statvfs_result(values)),self.assertRaisesRegex(pilot.Error,'free space'):store.publish(**args)
        self.assertFalse(list((self.root/'objects').iterdir()))

    def test_interrupted_publication_preserves_prefix_and_blocks_reopening(self):
        args=self.capture();write=self.codec.write;calls=[]
        def partial(*params,**kwargs):
            if calls:
                params[0].write(b'failed prefix');raise RuntimeError('injected encode failure')
            calls.append(True);return write(*params,**kwargs)
        with self.store() as store,patch.object(self.codec,'write',side_effect=partial):
            with self.assertRaisesRegex(RuntimeError,'encode failure'):store.publish(**args)
            self.assertTrue(store.failed)
        self.assertEqual(len(list((self.root/'objects').iterdir())),2)
        self.assertFalse(list((self.root/'receipts').iterdir()))
        with self.assertRaises(pilot.Error):
            with self.store():pass

    def test_corruption_after_verification_invalidates_owned_handle(self):
        with self.store() as store:
            handle=store.verify(store.publish(**self.capture()))
            row=handle.snapshot()['manifest']['objects'][0];path=self.root/'objects'/row['file_name']
            os.chmod(path,0o600);data=bytearray(path.read_bytes());data[-1]^=1;path.write_bytes(data)
            with self.assertRaisesRegex(pilot.Error,'inventory changed'):handle.snapshot()

    def test_reference_join_failure_never_commits_or_falls_back(self):
        with self.store() as store:
            tx=store.publish(**self.capture())
            with patch.object(self.reference,'reconstruct',return_value=iter([b'wrong'])),self.assertRaisesRegex(pilot.Error,'joined'):store.verify(tx)
        self.assertFalse(list((self.root/'receipts').iterdir()))

    def test_repeated_forged_and_foreign_handles_are_rejected(self):
        args=self.capture()
        with self.assertRaises(pilot.Error):pilot.VerifiedTransaction(object(),None,None,None,None)
        with self.store() as store:
            tx=store.publish(**args);store.verify(tx)
            with self.assertRaisesRegex(pilot.Error,'actual fresh'):store.verify(tx)
        with self.store() as store:
            with self.assertRaisesRegex(pilot.Error,'repeats'):store.publish(**args)

    def test_fsync_failure_retains_all_bytes_without_receipt(self):
        with self.store() as store:
            tx=store.publish(**self.capture());sync=os.fsync
            def fail(fd):
                if os.readlink(f'/proc/self/fd/{fd}').endswith(tx._manifest['transaction_id']+'.json'):
                    raise OSError('verification fsync failed')
                sync(fd)
            with patch.object(pilot.os,'fsync',side_effect=fail),self.assertRaisesRegex(OSError,'fsync failed'):store.verify(tx)
            self.assertTrue(store.failed)

    def test_profile_and_binding_drift_and_missing_join_are_rejected(self):
        args=self.capture();args['joined'].pop()
        with self.store() as store,self.assertRaisesRegex(pilot.Error,'every primary'):store.publish(**args)
        with self.assertRaises(pilot.Error):
            with pilot.Store(self.root,scope_sha256='0'*64,codec=self.codec,reference_joiner=self.reference,limits=self.limits):pass
        with self.store() as store:
            previous=self.reference.image_sha256
            try:
                self.reference.image_sha256='0'*64
                with self.assertRaisesRegex(pilot.Error,'profile changed'):store._guard()
            finally:self.reference.image_sha256=previous

    def test_real_corrupt_empty_archive_footer_is_rejected_after_durable_publication(self):
        args=self.capture(empty=True);write=self.codec.write
        def corrupt(stream,*params,**kwargs):
            result=write(stream,*params,**kwargs)
            stream.seek(-1,os.SEEK_END);last=stream.read(1);stream.seek(-1,os.SEEK_END)
            stream.write(bytes([last[0]^1]));return result
        with self.store() as store:
            with patch.object(self.codec,'write',side_effect=corrupt):tx=store.publish(**args)
            self.assertTrue(list((self.root/'manifests').iterdir()))
            with self.assertRaises((pilot.Error,archive.Error)):store.verify(tx)
        self.assertFalse(list((self.root/'receipts').iterdir()))

    def test_deadline_after_publication_stops_without_retry(self):
        with self.store() as store:
            tx=store.publish(**self.capture())
            with patch.object(pilot.archive,'before',side_effect=archive.Error('original deadline expired')):
                with self.assertRaisesRegex(archive.Error,'deadline expired'):store.verify(tx)
            self.assertTrue(store.failed)
            with self.assertRaises(pilot.Error):store.verify(tx)

    def test_aggregate_dependency_budget_is_checked_before_source_reads(self):
        args=self.capture();path=self.base/'bank';path.write_bytes(b'bank')
        args['source_dependencies']=[dict(path=str(path),artifact_id='bank',canonical_format='SCHEDULE-ABS-U64BE-v1',
            size_bytes=self.limits.max_original_bytes+1,sha256='0'*64)]
        with self.store() as store,patch.object(store,'_pin_dependency',side_effect=AssertionError('no source reads')):
            with self.assertRaisesRegex(pilot.Error,'aggregate exceeded'):store.publish(**args)
        self.assertFalse(list((self.root/'intents').iterdir()))

    def test_real_quota_limit_and_initial_reserve_are_enforced(self):
        root=self.base/'tiny'
        with self.assertRaisesRegex(pilot.Error,'initial metadata'):
            pilot.Store.initialize(root,store_id='tiny',binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,
                limits=replace(self.limits,quota_bytes=1))
        with self.store() as store:
            with self.assertRaisesRegex(pilot.Error,'quota exceeded'):store._reserve(self.limits.quota_bytes)

    def test_reentrant_verification_poison_cannot_be_cleared_by_outer_success(self):
        with self.store() as store:
            tx=store.publish(**self.capture());join=self.codec.joiner.reconstruct
            def reentered(*args,**kwargs):
                with self.assertRaises(pilot.Error):store.verify(tx)
                yield from join(*args,**kwargs)
            with patch.object(self.codec.joiner,'reconstruct',side_effect=reentered),self.assertRaises(pilot.Error):store.verify(tx)
            self.assertTrue(store.failed)
        self.assertFalse(list((self.root/'receipts').iterdir()))

    def test_mutated_live_manifest_and_reopened_object_corruption_refuse(self):
        with self.store() as store:
            tx=store.publish(**self.capture());handle=store.verify(tx)
            leaf=handle.snapshot()['manifest']['objects'][0]['file_name']
            tx._manifest['binding']['run_id']='forged'
            self.assertEqual(handle.snapshot()['manifest']['binding']['run_id'],'r')
            handle._manifest['binding']['run_id']='forged'
            with self.assertRaisesRegex(pilot.Error,'owned manifest'):handle.snapshot()
        path=self.root/'objects'/leaf;os.chmod(path,0o600);path.write_bytes(b'corrupt')
        with self.assertRaisesRegex(pilot.Error,'encoded object changed'):
            with self.store():pass

    def test_inventory_scans_are_constant_across_multiblock_verification(self):
        args=self.capture();args['originals'].append(self.original(bytes(5*1024**2),'multi-block-metadata'))
        counts=[]
        for size in (64,65536):
            with self.store() as store:
                tx=store.publish(**args);read=self.codec.read;scan=store._scan;blocks=[]
                def split(*params,**kwargs):
                    for data in read(*params,**kwargs):
                        for offset in range(0,len(data),size):
                            blocks.append(1)
                            yield data[offset:offset+size]
                # Only split opaque output; primary row alignment remains fixed.
                def selected(*params,**kwargs):
                    if params[2]['encoding']=='bytes':yield from split(*params,**kwargs)
                    else:yield from read(*params,**kwargs)
                with patch.object(self.codec,'read',side_effect=selected),patch.object(store,'_scan',wraps=scan) as observed:
                    store.verify(tx)
                counts.append((observed.call_count,len(blocks)))
            # A second transaction/root avoids repeat/reopen handle adoption.
            if size==64:
                self.root=self.base/'second-store'
                self.scope=pilot.Store.initialize(self.root,store_id='second',binding_scope=self.capture_scope,codec=self.codec,reference_joiner=self.reference,limits=self.limits)
        self.assertEqual(counts[0][0],counts[1][0])
        self.assertLess(counts[0][0],20)
        self.assertGreater(counts[0][1],counts[1][1]*100)

    def test_late_other_object_tamper_is_caught_before_verification_receipt(self):
        args=self.capture();read=self.codec.read
        with self.store() as store:
            tx=store.publish(**args)
            path=self.root/'objects'/tx._manifest['objects'][0]['file_name']
            def late(*params,**kwargs):
                yield from read(*params,**kwargs)
                if params[2]['artifact_id']=='r-consumer' and kwargs['backend']=='reference':
                    os.chmod(path,0o600)
            with patch.object(self.codec,'read',side_effect=late),self.assertRaisesRegex(pilot.Error,'inventory changed'):store.verify(tx)
            self.assertTrue(store.failed)
        self.assertFalse(list((self.root/'receipts').iterdir()))

    def test_foreign_scope_or_shifted_window_is_rejected_before_publication(self):
        for key in pilot.SCOPE_FIELDS:
            with self.subTest(key=key),self.store() as store:
                args=self.capture()
                if key=='session_id':args['binding'][key]='foreign'
                elif key.endswith('_sha256'):args['binding'][key]='f'*64
                else:
                    args['binding']['window_start_monotonic_ns']+=1
                    args['binding']['window_end_monotonic_ns']+=1
                with self.assertRaisesRegex(pilot.Error,'foreign pilot binding scope'):store.publish(**args)
            self.assertFalse(list((self.root/'intents').iterdir()))

    def test_noncontiguous_capture_ordinals_preserve_one_scope(self):
        args=self.capture()
        with self.store() as store:
            store.verify(store.publish(**args))
            args['binding']['execution_ordinal']=1439
            store.verify(store.publish(**args))
            self.assertEqual(store._bindings,{0,1439})
        with self.store() as store:self.assertEqual(store._bindings,{0,1439})

    def test_dependency_file_and_parent_fsync_failures_leave_no_manifest_or_handle(self):
        raw=struct.pack('>2Q',1,27);path=self.base/'bank.be';path.write_bytes(raw)
        for target in ('file','parent'):
            args=self.capture();args['source_dependencies']=[dict(path=str(path),artifact_id='bank',
                canonical_format='SCHEDULE-ABS-U64BE-v1',size_bytes=len(raw),sha256=sha(raw))]
            with self.subTest(target=target),self.store() as store:
                sync=os.fsync
                def fail(fd):
                    selected=str(path) if target=='file' else str(path.parent)
                    if os.readlink(f'/proc/self/fd/{fd}')==selected:raise OSError('dependency fsync failed')
                    sync(fd)
                with patch.object(pilot.os,'fsync',side_effect=fail),self.assertRaisesRegex(OSError,'dependency fsync'):store.publish(**args)
                self.assertTrue(store.failed)
            self.assertEqual(path.read_bytes(),raw)
            self.assertFalse(list((self.root/'manifests').iterdir()))

    def test_dependency_mutation_during_durable_pin_is_rejected(self):
        raw=struct.pack('>2Q',1,27);path=self.base/'bank.be';path.write_bytes(raw)
        args=self.capture();args['source_dependencies']=[dict(path=str(path),artifact_id='bank',
            canonical_format='SCHEDULE-ABS-U64BE-v1',size_bytes=len(raw),sha256=sha(raw))]
        with self.store() as store:
            sync=os.fsync
            def changed(fd):
                sync(fd)
                if os.readlink(f'/proc/self/fd/{fd}')==str(path):path.write_bytes(raw+b'\0')
            with patch.object(pilot.os,'fsync',side_effect=changed),self.assertRaisesRegex(pilot.Error,'durable pin'):store.publish(**args)
        self.assertFalse(list((self.root/'receipts').iterdir()))

    def test_dependency_catalog_hash_is_not_repeated_for_later_captures(self):
        raw=struct.pack('>2Q',1,27);path=self.base/'bank.be';path.write_bytes(raw)
        args=self.capture();args['source_dependencies']=[dict(path=str(path),artifact_id='bank',
            canonical_format='SCHEDULE-ABS-U64BE-v1',size_bytes=len(raw),sha256=sha(raw))]
        reads=[];pread=os.pread
        def counted(fd,*params):
            if os.readlink(f'/proc/self/fd/{fd}')==str(path):reads.append(True)
            return pread(fd,*params)
        with self.store() as store,patch.object(pilot.os,'pread',side_effect=counted):
            store.verify(store.publish(**args))
            args['binding']['execution_ordinal']=7
            store.verify(store.publish(**args))
        self.assertEqual(len(reads),1)

    def test_dependency_on_other_actual_device_is_refused_before_hashing(self):
        raw=struct.pack('>2Q',1,27);path=self.base/'bank.be';path.write_bytes(raw)
        args=self.capture();args['source_dependencies']=[dict(path=str(path),artifact_id='bank',
            canonical_format='SCHEDULE-ABS-U64BE-v1',size_bytes=len(raw),sha256=sha(raw))]
        fstat=os.fstat
        def different(fd):
            result=fstat(fd)
            if os.readlink(f'/proc/self/fd/{fd}')==str(path):
                values=list(result);values[2]=result.st_dev+1;return os.stat_result(values)
            return result
        with self.store() as store,patch.object(pilot.os,'fstat',side_effect=different):
            with self.assertRaisesRegex(pilot.Error,'actual store device'):store.publish(**args)
        self.assertFalse(list((self.root/'manifests').iterdir()))

    def test_mutated_scope_cannot_publish_foreign_binding_under_original_hash(self):
        args=self.capture()
        with self.store() as store:
            store.scope['binding_scope']['session_id']='foreign-session'
            args['binding']['session_id']='foreign-session'
            self.assertEqual(store.scope_sha256,self.scope)
            with self.assertRaisesRegex(pilot.Error,'scope'):store.publish(**args)
            self.assertTrue(store.failed)
        self.assertFalse(list((self.root/'intents').iterdir()))
        self.assertFalse(list((self.root/'objects').iterdir()))

    def test_reopening_authenticates_actual_scope_bytes_not_reencoded_cache(self):
        path=self.root/'scope.json';raw=path.read_bytes()
        os.chmod(path,0o600);path.write_bytes(b' '+raw);os.chmod(path,0o400)
        self.assertEqual(json.loads(path.read_bytes()),json.loads(raw))
        with self.assertRaises((pilot.Error,archive.prior.ArchiveError)):
            with self.store():pass

    def dependency(self,name,size=600*1024):
        raw=bytes(size);path=self.base/name;path.write_bytes(raw)
        return dict(path=str(path),artifact_id=name,canonical_format='SCHEDULE-ABS-U64BE-v1',
            size_bytes=size,sha256=sha(raw))

    def small_store(self,name,**changes):
        self.root=self.base/name;self.limits=replace(self.limits,**changes)
        self.scope=pilot.Store.initialize(self.root,store_id=name,binding_scope=self.capture_scope,
            codec=self.codec,reference_joiner=self.reference,limits=self.limits)

    def test_two_unique_dependencies_exceed_archive_quota_live_and_after_reopen(self):
        deps=[self.dependency('quota-bank-'+str(i)) for i in range(2)]
        for reopen in (False,True):
            with self.subTest(reopen=reopen):
                self.small_store('quota-'+str(reopen),quota_bytes=1024**2)
                args=self.capture();args['source_dependencies']=[deps[0]]
                with self.store() as store:
                    store.verify(store.publish(**args))
                    if not reopen:
                        args['binding']['execution_ordinal']=1;args['source_dependencies']=[deps[1]]
                        with self.assertRaisesRegex(pilot.Error,'quota'):store.publish(**args)
                        self.assertTrue(store.failed)
                if reopen:
                    with self.store() as store:
                        args['binding']['execution_ordinal']=1;args['source_dependencies']=[deps[1]]
                        with self.assertRaisesRegex(pilot.Error,'quota'):store.publish(**args)
                        self.assertTrue(store.failed)
                self.assertEqual(len(list((self.root/'manifests').iterdir())),1)
                self.assertEqual(len(list((self.root/'intents').iterdir())),1)
        self.assertTrue(all(Path(dep['path']).exists() for dep in deps))

    def test_recovery_rejects_dependency_stock_exceeding_archive_quota(self):
        deps=[self.dependency('recovery-bank-'+str(i)) for i in range(2)]
        self.small_store('recovery-quota',quota_bytes=1024**2)
        args=self.capture()
        with self.store() as store:
            scan=store._scan
            # Simulate the former dependency-accounting omission during writing.
            # Recovery must independently enforce the actual cumulative stock.
            def omitted(*unused,**ignored):
                held=store._deps;store._deps={}
                try:return scan()
                finally:store._deps=held
            with patch.object(store,'_scan',side_effect=omitted):
                for ordinal,dep in enumerate(deps):
                    args['binding']['execution_ordinal']=ordinal;args['source_dependencies']=[dep]
                    store.verify(store.publish(**args))
        before=len(os.listdir('/proc/self/fd'))
        with self.assertRaisesRegex(pilot.Error,'quota'):
            with self.store():pass
        self.assertEqual(len(os.listdir('/proc/self/fd')),before)

    def test_unique_dependencies_consume_cumulative_file_budget(self):
        deps=[self.dependency('file-bank-'+str(i),8) for i in range(2)]
        self.small_store('file-quota',max_files=8)
        with self.store() as store:
            store._pin_dependency(deps[0])
            with self.assertRaisesRegex(pilot.Error,'files'):store._pin_dependency(deps[1])

    def test_dependency_accounting_deduplicates_physical_stock(self):
        dep=self.dependency('deduplicated-bank',8)
        with self.store() as store:
            _,before,files=store._scan();source=Path(dep['path']).stat()
            store._pin_dependency(dep);store._pin_dependency(dep)
            _,charged,count=store._scan(extra_dependencies=(source,source,(self.root/'scope.json').stat()))
            self.assertEqual(charged-before,max(source.st_size,source.st_blocks*512))
            self.assertEqual(count,files+1)

    def test_workspace_is_frozen_deduplicated_and_never_credits_missing_originals(self):
        args=self.capture();expected=sum(max(p.stat().st_size,p.stat().st_blocks*512) for p in self.originals.iterdir())
        with self.store() as store:
            first=store.verify(store.publish(**args));first_facts=first.snapshot()
            for row in first_facts['manifest']['objects']:
                original=row['original'];s=Path(original['path']).stat()
                self.assertEqual(original['size_bytes'],s.st_size)
                self.assertEqual(original['allocated_bytes'],s.st_blocks*512)
            args['binding']['execution_ordinal']=7
            store.verify(store.publish(**args))
            facts=store.accounting()
            self.assertEqual(facts['unreleased_original_bytes'],expected)
            self.assertEqual(facts['unreleased_original_files'],len(args['originals']))
        self.originals.rename(self.base/'retained-outside-original-paths')
        with self.store() as store:
            facts=store.accounting()
            self.assertEqual(facts['unreleased_original_bytes'],expected)
            self.assertEqual(facts['unreleased_original_files'],len(args['originals']))
            self.assertFalse(facts['whole_pilot_resources_qualified'])

    def test_workspace_high_water_uses_larger_logical_or_allocated_charge(self):
        with self.store() as store:
            def frozen(size,allocated,inode=1):
                return dict(path=str(self.base/'accounting-seam'),device=1,inode=inode,
                    size_bytes=size,allocated_bytes=allocated)
            store._account_original(frozen(32,8192),dict(size_bytes=32))
            store._account_original(frozen(4096,4096),dict(size_bytes=4096))
            self.assertEqual(store._workspace_bytes,8192)
            store._account_original(frozen(16384,4096),dict(size_bytes=16384))
            self.assertEqual(store._workspace_bytes,16384)
            with self.assertRaisesRegex(pilot.Error,'workspace'):
                store._account_original(frozen(1,pilot.WORKSPACE_BYTES,2),dict(size_bytes=1))
            self.assertEqual(store._workspace_bytes,16384)

    def test_cumulative_workspace_limit_blocks_publication_before_writes(self):
        args=self.capture()
        with self.store() as store:
            # A pure accounting seam stands for a preceding retained manifest.
            frozen=dict(path=str(self.base/'prior-manifest-original'),device=0,inode=0,
                size_bytes=pilot.WORKSPACE_BYTES-1,allocated_bytes=0)
            store._account_original(frozen,dict(size_bytes=frozen['size_bytes']))
            with patch.object(self.codec,'write',side_effect=AssertionError('no encoding')):
                with self.assertRaisesRegex(pilot.Error,'workspace'):store.publish(**args)
            self.assertTrue(store.failed)
        self.assertFalse(list((self.root/'intents').iterdir()))
        self.assertFalse(list((self.root/'objects').iterdir()))

    def test_sparse_original_logical_extent_cannot_escape_workspace_limit(self):
        self.small_store('sparse-workspace',max_original_bytes=pilot.WORKSPACE_BYTES+1)
        path=self.originals/'huge-sparse'
        with path.open('wb') as stream:stream.truncate(pilot.WORKSPACE_BYTES+1)
        row=dict(path=str(path),identity=archive.identity(artifact_id='sparse-original',
            size_bytes=pilot.WORKSPACE_BYTES+1,sha256='0'*64))
        with self.store() as store,patch.object(self.codec,'write',side_effect=AssertionError('no encoding')):
            with self.assertRaisesRegex(pilot.Error,'workspace'):
                store.publish(binding=self.binding(),originals=[row],joined=[])
        self.assertFalse(list((self.root/'intents').iterdir()))
        self.assertLess(path.stat().st_blocks*512,1024**2)

    def test_recovery_enforces_frozen_allocated_workspace_charge(self):
        with self.store() as store:
            handle=store.verify(store.publish(**self.capture()))
            facts=handle.snapshot();manifest_ref=facts['manifest_ref'];verification_ref=facts['verification_ref']
        manifest=facts['manifest'];manifest['objects'][0]['original']['allocated_bytes']=pilot.WORKSPACE_BYTES+512
        raw=archive.canonical(manifest)
        receipt=facts['verification'];receipt['manifest']=dict(manifest_ref,size_bytes=len(raw),sha256=sha(raw))
        for kind,name,data in (('manifests',manifest_ref['file_name'],raw),
                               ('receipts',verification_ref['file_name'],archive.canonical(receipt))):
            path=self.root/kind/name;os.chmod(path,0o600);path.write_bytes(data);os.chmod(path,0o400)
        before=len(os.listdir('/proc/self/fd'))
        with self.assertRaisesRegex(pilot.Error,'workspace'):
            with self.store():pass
        self.assertEqual(len(os.listdir('/proc/self/fd')),before)

    def test_accounting_boundaries_do_not_rehash_originals(self):
        with self.store() as store:
            store.verify(store.publish(**self.capture()))
            with patch.object(pilot.os,'pread',side_effect=AssertionError('no original hashing')):
                store.accounting();store._guard()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();PilotStoreTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
