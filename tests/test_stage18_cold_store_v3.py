"""V3 exact verification plus inherited custody faults, with Python qualification."""
import argparse
import base64
import io
from pathlib import Path
import random
import struct
import sys
import unittest
from unittest.mock import patch

import test_stage18_cold_store_v2 as previous
import stage18_cold_archive_v1 as v1
import stage18_cold_archive_v2 as v2
import stage18_cold_archive_v3 as v3
import stage18_cold_store_v1 as custody
import stage18_reference_decoder_v1 as independent
import stage18_zigzag_byteplanes_v1 as zigzag


sha=previous.sha


class FastColdTests(previous.ZigzagColdTests):
    reference_library=None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if cls.reference_library is None:raise unittest.SkipTest('explicit --reference-library required')
        raw=cls.reference_library.read_bytes()
        owner=independent.ReferenceDecoder(base64.b85encode(raw),len(raw),sha(raw))
        cls.codec=v3.Codec(cls.codec.native,cls.codec.zstd,sha(b'v3-software-closure'),
            zigzag=cls.codec.zigzag,zigzag_implementation_sha256=cls.codec.zigzag_implementation,
            independent=owner,independent_implementation_sha256=sha(b'independent-source-closure'))

    def variant(self,**changes):
        args=dict(zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation,
            independent=self.codec.independent,independent_implementation_sha256=self.codec.independent_implementation)
        args.update(changes)
        return v3.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,**args)

    def test_compression_level_three_keeps_the_original_profile_and_known_frame(self):
        data=struct.pack('<8Q',0,1,2,(1<<64)-1,1234567890,0,7,999999999)*128
        expected=bytes.fromhex('28b52ffd64001f45010098000001000200ffd2029649000700ffc99a3b000800b53f840e40d40063601464064603a30da00dfa866407')
        self.assertEqual(self.version_one().zstd.compress(data,self.limits.deadline_ns),expected)
        self.assertEqual(self.version_one().profile()['codec_id'],v1.PROFILE)
        self.assertEqual(self.codec.profile()['codec_id'],v3.PROFILE)
        self.assertEqual(self.codec.profile()['reference_image_sha256'],self.codec.independent.image_sha256)

    def test_cross_version_magic_footer_and_schema_require_explicit_codec(self):
        data=random.Random(407).randbytes(168*19)
        ident=self.ident(data,worker='producer',run_id='x'*40,phase='measurement')
        middle=v2.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,
            zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation)
        codecs=(self.version_one(),middle,self.codec)
        for i,writer in enumerate(codecs):
            out=io.BytesIO();physical=writer.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
            self.assertEqual(out.getvalue()[:8],(v1.MAGIC,v2.MAGIC,v3.MAGIC)[i])
            self.assertEqual(out.getvalue()[-56:-48],(v1.END,v2.END,v3.END)[i])
            for j,reader in enumerate(codecs):
                if i==j:continue
                with self.assertRaises(v1.Error):
                    list(reader.read(io.BytesIO(out.getvalue()),physical,ident,backend='reference',max_bytes=2**20,deadline=self.limits.deadline_ns))

    def test_new_profiles_cover_both_workers_and_partial_blocks_at_all_levels(self):
        rng=random.Random(407)
        for worker,width in (('producer',168),('consumer',128)):
            data=rng.randbytes(width*8193);ident=self.ident(data,worker=worker,run_id='x'*40,phase='warmup')
            for level in (3,5,7,9):
                codec=self.variant(compression_level=level);out=io.BytesIO()
                physical=codec.write(out,[data],ident,max_bytes=4*1024**2,deadline=self.limits.deadline_ns)
                for backend in ('native','reference','python-reference'):
                    self.assertEqual(b''.join(codec.read(io.BytesIO(out.getvalue()),physical,ident,backend=backend,
                        max_bytes=4*1024**2,deadline=self.limits.deadline_ns)),data)

    def test_independent_zigzag_inverse_is_required_before_commit(self):
        data=random.Random(408).randbytes(168*19)
        with self.store() as store,patch.object(self.codec.independent,'decode',side_effect=lambda data,**kw:bytes(len(data))) as inverse:
            with self.assertRaisesRegex(v1.Error,'canonical frame'):
                self.publish(store,data,'raw',worker='producer',run_id='x'*40,phase='measurement')
            inverse.assert_called()
        self.assertFalse(list((self.root/'commits').iterdir()))
        self.assertTrue(list((self.root/'pending').iterdir()))
        with self.assertRaises(v1.Error):
            with self.store():pass

    def test_primary_source_interruption_preserves_written_frame_without_commit(self):
        data=random.Random(407).randbytes(128*8193)
        ident=self.ident(data,'interrupted-primary',worker='consumer',run_id='x'*40,phase='measurement')
        def interrupted():
            yield data[:128*8192]
            raise RuntimeError('primary interrupted after a complete transformed frame')
        with self.store() as store:
            with self.assertRaisesRegex(RuntimeError,'after a complete'):
                store.publish_archive(interrupted(),ident)
        wire=(self.root/'pending'/'data').read_bytes()
        self.assertGreater(len(wire),16+struct.unpack_from('<Q',wire,8)[0]+104)
        self.assertEqual(wire[:8],v3.MAGIC)
        self.assertFalse(list((self.root/'commits').iterdir()))
        with self.assertRaises(v1.Error):
            with self.store():pass

    def test_reference_identity_or_binding_cannot_be_substituted(self):
        for owner in (None,self.codec.native,self.codec.zigzag):
            with self.assertRaises(v1.Error):self.variant(independent=owner)
        with self.assertRaises(v1.Error):self.variant(independent_implementation_sha256='bad')
        changed=self.variant(independent_implementation_sha256='0'*64)
        with self.assertRaisesRegex(v1.Error,'scope/profile'):
            with custody.Store(self.root,scope_sha256=self.scope,codec=changed,limits=self.limits):pass

    def test_python_qualification_failure_is_not_used_or_hidden_by_native_backends(self):
        data=random.Random(409).randbytes(128*19);ident=self.ident(data,worker='consumer',run_id='x'*40,phase='measurement')
        out=io.BytesIO();physical=self.codec.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
        with patch.object(zigzag,'transform',side_effect=RuntimeError('Python qualification error')):
            with self.assertRaisesRegex(RuntimeError,'qualification error'):
                list(self.codec.read(io.BytesIO(out.getvalue()),physical,ident,backend='python-reference',max_bytes=2**20,deadline=self.limits.deadline_ns))
            for backend in ('native','reference'):
                self.assertEqual(b''.join(self.codec.read(io.BytesIO(out.getvalue()),physical,ident,backend=backend,
                    max_bytes=2**20,deadline=self.limits.deadline_ns)),data)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    args,remaining=parser.parse_known_args()
    FastColdTests.library=args.library;FastColdTests.zigzag_library=args.zigzag_library
    FastColdTests.reference_library=args.reference_library;FastColdTests.zstd=args.zstd
    unittest.main(argv=[sys.argv[0],*remaining])
