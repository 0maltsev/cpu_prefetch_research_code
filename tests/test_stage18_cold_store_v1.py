"""Real codec/filesystem custody, tamper and interruption tests; no stand data."""
import argparse
import base64
from dataclasses import replace
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import random
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage17_archive_inverse_native_v1 as loader
import stage18_archive_predictor_native_v1 as native
import stage18_cold_archive_v1 as a
import stage18_cold_store_v1 as c
import stage18_join_reconstruction_v1 as j
import stage18_source_recipe_v1 as sources


def sha(data):return hashlib.sha256(data).hexdigest()


class ColdTests(unittest.TestCase):
    library=zstd=None

    @classmethod
    def setUpClass(cls):
        if cls.library is None:raise unittest.SkipTest('explicit --library and --zstd required')
        image=cls.library.read_bytes();z=cls.zstd.read_bytes()
        cls.owner=loader.NativeInverse(base64.b85encode(image),len(image),sha(image))
        cls.codec=a.Codec(native.NativePredictor(cls.owner),a.PinnedZstd(z,sha(z)),sha(b'software-qualification-closure'))

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'build');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'store'
        self.limits=c.Limits(16*1024**2,0,8*1024**2,256,time.monotonic_ns()+90*10**9)
        self.scope=c.Store.initialize(self.root,store_id='software-test',codec=self.codec,limits=self.limits)

    def store(self,**changes):return c.Store(self.root,scope_sha256=self.scope,codec=self.codec,limits=replace(self.limits,**changes))

    def ident(self,data,aid='data',**fields):return a.identity(artifact_id=aid,size_bytes=len(data),sha256=sha(data),**fields)

    def publish(self,store,data,aid='data',**fields):
        return store.publish_archive([data] if data else [],self.ident(data,aid,**fields))

    def recipe(self,store):
        prefix=struct.pack('<I',1)+b'r'+bytes(3)
        p=[0,11,5,100,10,101,12,102,14,103,16,104,18,0,15]
        q=[0,11,200,15,201,20,202,22,203,25]
        pb=prefix+struct.pack('<15Q',*p);cb=prefix+struct.pack('<10Q',*q)
        expected=prefix+struct.pack('<24Q',0,0,11,0,0,5,10,12,14,16,18,15,20,22,25,5,2,4,11,4,7,5,3,20)
        pr=self.publish(store,pb,'producer',worker='producer',run_id='r',phase='measurement')
        cr=self.publish(store,cb,'consumer',worker='consumer',run_id='r',phase='measurement')
        ref=store.publish_recipe(artifact_id='joined',run_id='r',phase='measurement',size_bytes=len(expected),sha256=sha(expected),
            producer=pr,consumer=cr,prior_validation=dict(record_id='original-validation',size_bytes=100,sha256=sha(b'prior')))
        return ref,pr,cr,expected

    def source_identity(self,data,aid='schedule',**changes):
        value=dict(artifact_id=aid,canonical_format='SCHEDULE-DEADLINES-U64LE-v1',
            size_bytes=len(data),sha256=sha(data),run_id='source-run',phase='measurement',
            context_id='NEAR_L2_L050',parent_plan_sha256=sha(b'parent-plan'))
        value.update(changes);return value

    def source_recipe(self,store,data,payload,aid='schedule',**changes):
        return store.publish_source_recipe(identity=self.source_identity(data,aid,**changes),payload=payload,
            prior_validation=dict(record_id='independent-original-validation',size_bytes=100,sha256=sha(b'validation')))

    def test_shared_source_payload_preserves_distinct_original_identities_after_reopen(self):
        data=struct.pack('<4Q',0,7,19,33)
        with self.store() as store:
            payload=self.publish(store,data,'shared-payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            first=self.source_recipe(store,data,payload,'original-1')
            second=self.source_recipe(store,data,payload,'original-2',run_id='paired-source-run')
        with self.store() as store:
            for ref in (first,second):
                for backend in ('native','reference'):self.assertEqual(b''.join(store.read_recipe(ref,backend=backend)),data)
            self.assertEqual(first['identity']['artifact_id'],'original-1')
            self.assertEqual(second['identity']['artifact_id'],'original-2')
            self.assertEqual(second['identity']['run_id'],'paired-source-run')
            self.assertEqual(len(list((self.root/'objects').iterdir())),1)
            self.assertEqual(len(list((self.root/'recipes').iterdir())),2)
            self.assertFalse(store.scope['release_authority'])

    def test_explicit_compression_profiles_roundtrip_and_bind_the_frozen_level(self):
        data=random.Random(396).randbytes(128*128)
        ident=self.ident(data,worker='producer',run_id='r',phase='measurement')
        for level in (3,5,7,9):
            with self.subTest(level=level):
                codec=a.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,compression_level=level)
                self.assertEqual(codec.profile()['level'],level)
                self.assertIn(f'-L{level}-',codec.profile()['codec_id'])
                out=io.BytesIO();physical=codec.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
                for backend in ('native','reference'):
                    self.assertEqual(b''.join(codec.read(io.BytesIO(out.getvalue()),physical,ident,backend=backend,
                        max_bytes=2**20,deadline=self.limits.deadline_ns)),data)

    def test_compression_level_three_keeps_the_original_profile_and_known_frame(self):
        data=struct.pack('<8Q',0,1,2,(1<<64)-1,1234567890,0,7,999999999)*128
        expected=bytes.fromhex('28b52ffd64001f45010098000001000200ffd2029649000700ffc99a3b000800b53f840e40d40063601464064603a30da00dfa866407')
        self.assertEqual(self.codec.zstd.compress(data,self.limits.deadline_ns),expected)
        self.assertEqual(self.codec.zstd.compress(data,self.limits.deadline_ns,level=3),expected)
        self.assertEqual(self.codec.profile()['codec_id'],a.PROFILE)
        self.assertEqual(self.codec.compression_level,3)
        with self.assertRaises(AttributeError):self.codec.compression_level=9

    def test_invalid_compression_choices_and_cross_profile_archive_reads_fail(self):
        for level in (True,False,0,1,4,10,19,3.0,'9',None):
            with self.subTest(level=level):
                with self.assertRaises(a.Error):a.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,compression_level=level)
                with self.assertRaises(a.Error):self.codec.zstd.compress(b'data',self.limits.deadline_ns,level=level)
        data=bytes(128);ident=self.ident(data,worker='producer',run_id='r',phase='measurement')
        codec=a.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,compression_level=9)
        out=io.BytesIO();physical=codec.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
        with self.assertRaisesRegex(a.Error,'header/profile'):
            list(self.codec.read(io.BytesIO(out.getvalue()),physical,ident,backend='native',max_bytes=2**20,deadline=self.limits.deadline_ns))

    def test_nondefault_profile_publishes_sources_and_reopens_with_its_exact_binding(self):
        codec=a.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,compression_level=7)
        path=Path(self.temp.name)/'level-seven'
        scope=c.Store.initialize(path,store_id='level-seven',codec=codec,limits=self.limits)
        data=struct.pack('<3Q',0,5,17)
        with c.Store(path,scope_sha256=scope,codec=codec,limits=self.limits) as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            alias=self.source_recipe(store,data,payload)
        with c.Store(path,scope_sha256=scope,codec=codec,limits=self.limits) as store:
            self.assertEqual(b''.join(store.read_recipe(alias,backend='reference')),data)
        with self.assertRaisesRegex(a.Error,'scope/profile'):
            with c.Store(path,scope_sha256=scope,codec=self.codec,limits=self.limits):pass

    def test_shared_node_order_can_retain_distinct_contexts_without_identity_loss(self):
        data=struct.pack('<3Q',2,0,1)
        with self.store() as store:
            payload=self.publish(store,data,'node-payload',canonical_format='NODEORDER-U64LE-v1')
            refs=[self.source_recipe(store,data,payload,'nodes-'+ctx,canonical_format='NODEORDER-U64LE-v1',
                run_id=None,phase=None,context_id=ctx) for ctx in ('NEAR_L2_L025','NEAR_L2_L075')]
        with self.store() as store:
            for ref in refs:self.assertEqual(b''.join(store.read_recipe(ref,backend='reference')),data)
            self.assertNotEqual(refs[0]['identity']['context_id'],refs[1]['identity']['context_id'])
            self.assertEqual(len(list((self.root/'objects').iterdir())),1)

    def test_source_recipe_rejects_mismatched_or_incomplete_bindings_before_intent(self):
        data=bytes(16)
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            changes=[dict(size_bytes=8),dict(sha256='0'*64),dict(canonical_format='NODEORDER-U64LE-v1',run_id=None,phase=None),
                dict(canonical_format='UNKNOWN'),dict(context_id='NEAR_L2_UNKNOWN'),dict(parent_plan_sha256='bad'),
                dict(run_id=None),dict(phase=None),dict(size_bytes=True),dict(unknown=True)]
            for fields in changes:
                with self.subTest(fields=fields),self.assertRaises(a.Error):
                    self.source_recipe(store,data,payload,**fields)
            self.assertEqual(len(list((self.root/'intents').iterdir())),1)
            self.assertEqual(b''.join(store.read_archive(payload,backend='reference')),data)

    def test_source_dependencies_cannot_be_chained_or_cross_scope(self):
        data=bytes(8)
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            alias=self.source_recipe(store,data,payload)
            with self.assertRaisesRegex(a.Error,'direct archive'):self.source_recipe(store,data,alias,'chain')
            foreign=dict(payload,scope_sha256='f'*64)
            with self.assertRaises(a.Error):self.source_recipe(store,data,foreign,'foreign')
            self.assertEqual(len(list((self.root/'recipes').iterdir())),1)

    def test_missing_source_payload_prevents_alias_read_and_fresh_owner_replay(self):
        data=bytes(8)
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            alias=self.source_recipe(store,data,payload)
            (self.root/'objects'/payload['file_name']).unlink()
            with self.assertRaises((a.Error,OSError)):list(store.read_recipe(alias,backend='native'))
        with self.assertRaises((a.Error,OSError)):
            with self.store():pass

    def test_source_publication_failure_retains_payload_and_incomplete_intent(self):
        data=bytes(8)
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            original=store.read_archive
            def broken(*args,**kw):
                if kw['backend']=='reference':raise a.Error('source readback interrupted')
                yield from original(*args,**kw)
            with patch.object(store,'read_archive',side_effect=broken),self.assertRaisesRegex(a.Error,'interrupted'):
                self.source_recipe(store,data,payload)
        self.assertEqual(len(list((self.root/'objects').iterdir())),1)
        self.assertEqual(len(list((self.root/'commits').iterdir())),1)
        self.assertEqual(len(list((self.root/'intents').iterdir())),2)
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_source_recipe_durability_failure_cannot_publish_a_commit(self):
        data=bytes(8);real=c._sync
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            def fail(fd):
                if fd==store.fds['recipes']:raise OSError('source recipe durability failed')
                return real(fd)
            with patch.object(c,'_sync',side_effect=fail),self.assertRaisesRegex(OSError,'durability'):
                self.source_recipe(store,data,payload)
        self.assertTrue(list((self.root/'pending').iterdir()))
        self.assertEqual(len(list((self.root/'commits').iterdir())),1)
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_source_stream_is_provisional_until_full_eof_hash_checks(self):
        data=bytes(8);value=dict(identity=self.source_identity(data))
        blocks=sources.reconstruct(value,[data,b'x'],deadline_ns=self.limits.deadline_ns)
        self.assertEqual(next(blocks),data)
        with self.assertRaises(a.Error):list(blocks)
        with self.assertRaises(a.Error):list(sources.reconstruct(value,[b'y'*8],deadline_ns=self.limits.deadline_ns))

    def test_source_recipe_profile_or_bytes_cannot_be_changed_after_publication(self):
        data=bytes(8)
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            alias=self.source_recipe(store,data,payload)
            path=self.root/'recipes'/alias['file_name'];value=a.parse(path.read_bytes())
            value['identity']['context_id']='FAR_L2_L050'
            path.chmod(0o600);path.write_bytes(a.canonical(value))
            with self.assertRaises(a.Error):list(store.read_recipe(alias,backend='reference'))
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_source_partial_evidence_cannot_be_aliased_as_a_whole_word_source(self):
        data=b'partial'
        with self.store() as store:
            payload=self.publish(store,data,'partial',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
            with self.assertRaisesRegex(a.Error,'whole uint64'):self.source_recipe(store,data,payload)
            self.assertEqual(b''.join(store.read_archive(payload,backend='reference')),data)

    def test_source_recipe_metadata_quota_is_reserved_before_reconstruction(self):
        data=bytes(8)
        with self.store() as store:
            payload=self.publish(store,data,'payload',canonical_format='SCHEDULE-DEADLINES-U64LE-v1')
        with self.store(max_object_bytes=16384) as store,patch.object(store,'_reconstruct') as reconstruct:
            with self.assertRaises(a.Error):self.source_recipe(store,data,payload)
            reconstruct.assert_not_called()
        with self.store() as store:self.assertEqual(b''.join(store.read_archive(payload,backend='native')),data)

    def test_scope_version_one_is_not_silently_adopted_by_new_recipe_reader(self):
        path=self.root/'scope.json';value=a.parse(path.read_bytes())
        value['schema_version']='cpu-prefetch-stage18-software-custody/1'
        raw=a.canonical(value);path.write_bytes(raw)
        legacy=c.Store(self.root,scope_sha256=sha(raw),codec=self.codec,limits=self.limits)
        with self.assertRaisesRegex(a.Error,'scope/profile'):
            with legacy:pass

    def test_primary_bytes_and_empty_objects_survive_both_backends_and_reopen(self):
        rng=random.Random(392)
        with self.store() as store:
            cases=[(b'',{}),(b'opaque\0\xff\r\n',{}),(rng.randbytes(168*8193),dict(worker='producer',run_id='x'*40,phase='warmup'))]
            refs=[]
            for i,(data,fields) in enumerate(cases):
                ref=self.publish(store,data,f'case{i}',**fields);refs.append((ref,data))
                for backend in ('native','reference'):self.assertEqual(b''.join(store.read_archive(ref,backend=backend)),data)
        with self.store() as store:
            for ref,data in refs:self.assertEqual(b''.join(store.read_archive(ref,backend='reference')),data)

    def test_chunk_boundaries_do_not_change_the_archive_bytes(self):
        data=random.Random(2).randbytes(168*17);ident=self.ident(data,worker='producer',run_id='x'*40,phase='measurement')
        wires=[]
        for step in (7,168,1000):
            out=io.BytesIO();physical=self.codec.write(out,(data[i:i+step] for i in range(0,len(data),step)),ident,max_bytes=2*1024**2,deadline=self.limits.deadline_ns)
            wires.append(out.getvalue())
            self.assertEqual(b''.join(self.codec.read(io.BytesIO(wires[-1]),physical,ident,backend='reference',max_bytes=2*1024**2,deadline=self.limits.deadline_ns)),data)
        self.assertEqual(wires[0],wires[1]);self.assertEqual(wires[1],wires[2])

    def test_partial_failed_raw_uses_explicit_opaque_fallback_without_losing_context(self):
        data=b'partial\0\xff'
        with self.store() as store:
            ref=self.publish(store,data,worker='producer',run_id='r',phase='warmup',byte_fallback_reason='retained partial original')
            self.assertEqual(ref['identity']['worker'],'producer');self.assertIsNone(ref['identity']['row_count'])
            self.assertEqual(ref['identity']['encoding'],'bytes')
            self.assertEqual(b''.join(store.read_archive(ref,backend='native')),data)

    def test_frame_origin_payload_header_footer_and_physical_hash_tampering_fail(self):
        data=bytes(168*2);ident=self.ident(data,worker='producer',run_id='x'*40,phase='measurement')
        out=io.BytesIO();physical=self.codec.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns);wire=out.getvalue()
        header_len=struct.unpack_from('<Q',wire,8)[0];start=16+header_len
        for offset in (0,20,start+32,start+105,len(wire)-1):
            bad=bytearray(wire);bad[offset]^=1;bad=bytes(bad)
            with self.subTest(offset=offset),self.assertRaises((a.Error,UnicodeError)):
                list(self.codec.read(io.BytesIO(bad),dict(size_bytes=len(bad),sha256=sha(bad)),ident,backend='native',max_bytes=2**20,deadline=self.limits.deadline_ns))
        with self.assertRaises(a.Error):list(self.codec.read(io.BytesIO(wire),dict(size_bytes=len(wire),sha256='0'*64),ident,backend='native',max_bytes=2**20,deadline=self.limits.deadline_ns))

    def test_source_failure_retains_intent_and_partial_object_and_blocks_reopen(self):
        def broken():yield b'part';raise RuntimeError('source interrupted')
        with self.store() as store:
            with self.assertRaisesRegex(RuntimeError,'interrupted'):store.publish_archive(broken(),self.ident(b'partial'))
            with self.assertRaises(a.Error):self.publish(store,b'other','other')
        self.assertTrue(list((self.root/'pending').iterdir()));self.assertTrue(list((self.root/'intents').iterdir()))
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_second_inverse_failure_never_commits_or_releases(self):
        original=self.codec.read
        def fail(*args,**kwargs):
            if kwargs['backend']=='reference':raise a.Error('independent inverse failed')
            yield from original(*args,**kwargs)
        with self.store() as store,patch.object(self.codec,'read',side_effect=fail):
            with self.assertRaisesRegex(a.Error,'independent'):self.publish(store,b'original')
        self.assertFalse(list((self.root/'commits').iterdir()))
        self.assertTrue(list((self.root/'pending').iterdir()))

    def test_fsync_failure_after_object_link_blocks_recovery_without_overwrite(self):
        real=c._sync;triggered=[]
        with self.store() as store:
            objects=store.fds['objects']
            def fail(fd):
                if fd==objects and not triggered:triggered.append(True);raise OSError('durability failure')
                return real(fd)
            with patch.object(c,'_sync',side_effect=fail),self.assertRaisesRegex(OSError,'durability'):
                self.publish(store,b'data')
        self.assertTrue(list((self.root/'objects').iterdir()));self.assertTrue(list((self.root/'pending').iterdir()))
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_recipe_reconstructs_after_reopen_and_has_no_release_or_run_authority(self):
        with self.store() as store:ref,pr,cr,expected=self.recipe(store)
        with self.store() as store:
            for backend in ('native','reference'):self.assertEqual(b''.join(store.read_recipe(ref,backend=backend)),expected)
            receipt=store._receipt(ref)
            self.assertFalse(receipt['release_authority']);self.assertFalse(receipt['phase18_authority'])
            self.assertFalse(hasattr(store,'release_working_copy'))

    def test_missing_or_modified_dependency_blocks_recipe_and_reopening(self):
        with self.store() as store:
            ref,pr,cr,_=self.recipe(store)
            path=self.root/'objects'/pr['file_name'];path.chmod(0o600);path.write_bytes(b'tampered')
            with self.assertRaises(a.Error):list(store.read_recipe(ref,backend='native'))
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_missing_archive_dependency_is_never_replaced_by_a_recipe(self):
        with self.store() as store:
            ref,pr,_,_=self.recipe(store)
            (self.root/'objects'/pr['file_name']).unlink()
            with self.assertRaises((OSError,a.Error)):
                list(store.read_recipe(ref,backend='reference'))
        with self.assertRaises((OSError,a.Error)):
            with self.store():pass

    def test_cross_scope_reference_and_duplicate_identity_cannot_be_adopted(self):
        with self.store() as store:
            ref=self.publish(store,b'data');bad=dict(ref,scope_sha256='f'*64)
            with self.assertRaises(a.Error):list(store.read_archive(bad,backend='native'))
            with self.assertRaises(a.Error):self.publish(store,b'new data')
        with self.store() as store:self.assertEqual(b''.join(store.read_archive(ref,backend='native')),b'data')

    def test_quota_and_closed_store_fail_before_source_is_consumed(self):
        calls=[]
        def source():calls.append(True);yield b'data'
        with self.store(max_object_bytes=10) as store:
            with self.assertRaises(a.Error):store.publish_archive(source(),self.ident(b'data'))
        self.assertEqual(calls,[])
        with self.store() as store:ref=self.publish(store,b'data')
        with self.assertRaises(a.Error):list(store.read_archive(ref,backend='native'))

    def test_symlinks_aliases_replacement_and_concurrent_owner_are_rejected(self):
        with self.store() as store:
            ref=self.publish(store,b'data')
            with self.assertRaises(BlockingIOError):
                with self.store():pass
            path=self.root/'objects'/ref['file_name'];os.link(path,self.root/'alias')
            with self.assertRaises(a.Error):list(store.read_archive(ref,backend='native'))
        # No cleanup/adoption inside Store; fixture teardown owns its disposable tree.
        with self.assertRaises(a.Error):
            with self.store():pass

    def test_metadata_parser_and_library_binding_reject_unsafe_inputs(self):
        for raw in (b'{"a":1,"a":2}',b'{"a":NaN}',b' {"a":1}',b'[]'):
            with self.assertRaises(a.Error):a.parse(raw)
        with self.assertRaises(a.Error):a.PinnedZstd(self.zstd.read_bytes(),'0'*64)
        seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
        self.assertEqual(fcntl.fcntl(self.codec.zstd.descriptor,fcntl.F_GET_SEALS)&seals,seals)

    def test_permission_drift_and_lock_replacement_block_live_owner(self):
        with self.store() as store:
            ref=self.publish(store,b'data')
            (self.root/'objects').chmod(0o755)
            with self.assertRaises(a.Error):list(store.read_archive(ref,backend='native'))
            (self.root/'objects').chmod(0o700)
            (self.root/'owner.lock').rename(self.root/'old.lock')
            (self.root/'owner.lock').write_bytes(b'')
            with self.assertRaises(a.Error):list(store.read_archive(ref,backend='native'))

    def test_wrong_source_or_joined_hash_leaves_failure_evidence_without_commit(self):
        with self.store() as store:
            with self.assertRaises(a.Error):store.publish_archive([b'wrong'],self.ident(b'right'))
        self.assertEqual(len(list((self.root/'intents').iterdir())),1)
        self.assertFalse(list((self.root/'commits').iterdir()))

    def test_source_backed_recipe_never_accepts_a_forged_joined_hash(self):
        with self.store() as store:
            ref,pr,cr,expected=self.recipe(store)
            with self.assertRaises(a.Error):store.publish_recipe(artifact_id='wrong-joined',run_id='r',phase='measurement',
                size_bytes=len(expected),sha256='0'*64,producer=pr,consumer=cr,
                prior_validation=dict(record_id='prior',size_bytes=10,sha256=sha(b'prior')))
        self.assertEqual(len(list((self.root/'commits').iterdir())),3)
        self.assertEqual(len(list((self.root/'intents').iterdir())),4)

    def test_provisional_prefix_is_not_complete_archive_verification(self):
        data=b'a'*(a.MAX_BLOCK+1);ident=self.ident(data);out=io.BytesIO()
        physical=self.codec.write(out,[data[:-1],data[-1:]],ident,max_bytes=8*1024**2,deadline=self.limits.deadline_ns)
        reader=self.codec.read(io.BytesIO(out.getvalue()[:-1]),physical,ident,backend='reference',max_bytes=8*1024**2,deadline=self.limits.deadline_ns)
        self.assertEqual(len(next(reader)),a.MAX_BLOCK)
        with self.assertRaises(a.Error):list(reader)

    def test_space_exhaustion_and_unowned_entries_prevent_publication(self):
        class Full:
            f_frsize=4096;f_bavail=0;f_favail=1000
        with self.store() as store,patch.object(os,'fstatvfs',return_value=Full()):
            with self.assertRaises(a.Error):self.publish(store,b'data')
        self.assertFalse(list((self.root/'intents').iterdir()))
        with self.store() as store:
            (self.root/'objects'/'unowned').write_bytes(b'foreign')
            with self.assertRaises(a.Error):self.publish(store,b'data')

    def test_live_directory_replacement_and_symlinked_objects_cannot_be_followed(self):
        with self.store() as store:
            ref=self.publish(store,b'data')
            directory=self.root/'objects';directory.rename(self.root/'old-objects');directory.mkdir(mode=0o700)
            with self.assertRaises(a.Error):list(store.read_archive(ref,backend='native'))
            directory.rmdir();(self.root/'old-objects').rename(directory)
            path=directory/ref['file_name'];path.unlink();path.symlink_to(self.root/'scope.json')
            with self.assertRaises((OSError,a.Error)):list(store.read_archive(ref,backend='native'))

    def test_origin_is_checked_even_with_a_recomputed_frame_and_physical_digest(self):
        data=bytes(168);ident=self.ident(data,worker='producer',run_id='x'*40,phase='measurement')
        out=io.BytesIO();self.codec.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
        wire=bytearray(out.getvalue());start=16+struct.unpack_from('<Q',wire,8)[0]
        wire[start+32]^=1;encoded=struct.unpack_from('<5Q',wire,start)[3]
        wire[start+40:start+72]=hashlib.sha256(wire[start:start+40]+wire[start+104:start+104+encoded]).digest()
        wire=bytes(wire)
        for backend in ('native','reference'):
            with self.assertRaisesRegex(a.Error,'canonical frame'):
                list(self.codec.read(io.BytesIO(wire),dict(size_bytes=len(wire),sha256=sha(wire)),ident,
                    backend=backend,max_bytes=2**20,deadline=self.limits.deadline_ns))

    def test_concatenated_zstd_frames_are_rejected(self):
        frame=self.codec.zstd.compress(b'a',self.limits.deadline_ns)
        with self.assertRaisesRegex(a.Error,'concatenated'):
            self.codec.zstd.decompress(frame+frame,1,self.limits.deadline_ns)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--library',type=Path,required=True);parser.add_argument('--zstd',type=Path,required=True)
    args,remaining=parser.parse_known_args();ColdTests.library=args.library.resolve();ColdTests.zstd=args.zstd.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
