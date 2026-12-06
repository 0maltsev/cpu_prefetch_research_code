"""V2 envelope plus all existing filesystem/custody fault cases; synthetic only."""
import argparse
import base64
import hashlib
import io
from pathlib import Path
import random
import struct
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import test_stage18_cold_store_v1 as original
import stage17_archive_inverse_native_v1 as loader
import stage18_cold_archive_v1 as v1
import stage18_cold_archive_v2 as v2
import stage18_cold_store_v1 as custody
import stage18_zigzag_byteplanes_v1 as zigzag


def sha(data):return hashlib.sha256(data).hexdigest()


class ZigzagColdTests(original.ColdTests):
    zigzag_library=None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if cls.zigzag_library is None:
            raise unittest.SkipTest('explicit --zigzag-library required')
        raw=cls.zigzag_library.read_bytes()
        cls.zigzag_owner=loader.NativeInverse(base64.b85encode(raw),len(raw),sha(raw))
        cls.codec=v2.Codec(cls.codec.native,cls.codec.zstd,sha(b'v2-software-closure'),
            zigzag=zigzag.NativeZigzagByteplanes(cls.zigzag_owner),
            zigzag_implementation_sha256=sha(b'zigzag-software-closure'))

    def version_one(self):
        return v1.Codec(self.codec.native,self.codec.zstd,self.codec.implementation)

    def test_compression_level_three_keeps_the_original_profile_and_known_frame(self):
        # Preserve the legacy guarantee while the fixture exercises explicit v2.
        legacy=self.version_one()
        data=struct.pack('<8Q',0,1,2,(1<<64)-1,1234567890,0,7,999999999)*128
        expected=bytes.fromhex('28b52ffd64001f45010098000001000200ffd2029649000700ffc99a3b000800b53f840e40d40063601464064603a30da00dfa866407')
        self.assertEqual(legacy.zstd.compress(data,self.limits.deadline_ns),expected)
        self.assertEqual(legacy.profile()['codec_id'],v1.PROFILE)
        self.assertEqual(self.codec.profile()['codec_id'],v2.PROFILE)
        self.assertEqual(self.codec.profile()['zigzag_image_sha256'],self.zigzag_owner.image_sha256)
        with self.assertRaises(AttributeError):self.codec.compression_level=9

    def test_cross_version_magic_footer_and_schema_require_explicit_codec(self):
        data=random.Random(405).randbytes(168*19)
        ident=self.ident(data,worker='producer',run_id='x'*40,phase='measurement')
        legacy=self.version_one()
        for writer,reader,magic,end,schema in ((legacy,self.codec,v1.MAGIC,v1.END,v1.SCHEMA),
                (self.codec,legacy,v2.MAGIC,v2.END,v2.SCHEMA)):
            out=io.BytesIO();physical=writer.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
            wire=out.getvalue();self.assertEqual(wire[:8],magic);self.assertEqual(wire[-56:-48],end)
            length=struct.unpack_from('<Q',wire,8)[0]
            self.assertEqual(v1.parse(wire[16:16+length])['schema_version'],schema)
            for backend in ('native','reference'):
                with self.assertRaises(v1.Error):
                    list(reader.read(io.BytesIO(wire),physical,ident,backend=backend,max_bytes=2**20,deadline=self.limits.deadline_ns))

    def test_new_profiles_cover_both_workers_and_partial_blocks_at_all_levels(self):
        rng=random.Random(405)
        for worker,width in (('producer',168),('consumer',128)):
            data=rng.randbytes(width*8193)
            ident=self.ident(data,worker=worker,run_id='x'*40,phase='warmup')
            for level in (3,5,7,9):
                codec=v2.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,
                    zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation,
                    compression_level=level)
                out=io.BytesIO();physical=codec.write(out,[data],ident,max_bytes=4*1024**2,deadline=self.limits.deadline_ns)
                self.assertEqual(codec.header(ident)['blocks'],2)
                for backend in ('native','reference'):
                    self.assertEqual(b''.join(codec.read(io.BytesIO(out.getvalue()),physical,ident,backend=backend,
                        max_bytes=4*1024**2,deadline=self.limits.deadline_ns)),data)

    def test_missing_or_wrong_zigzag_context_or_binding_cannot_be_admitted(self):
        for context in (None,self.codec.native,self.codec.zigzag.image):
            with self.assertRaises(v1.Error):
                v2.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,
                    zigzag=context,zigzag_implementation_sha256=self.codec.zigzag_implementation)
        with self.assertRaises(v1.Error):
            v2.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,
                zigzag=self.codec.zigzag,zigzag_implementation_sha256='bad')
        with self.assertRaisesRegex(ValueError,'lacks zigzag'):
            zigzag.NativeZigzagByteplanes(self.codec.native.image)

    def test_profile_binding_change_rejects_archive_and_reopening(self):
        data=bytes(128);ident=self.ident(data,worker='producer',run_id='r',phase='measurement')
        out=io.BytesIO();physical=self.codec.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
        changed=v2.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,
            zigzag=self.codec.zigzag,zigzag_implementation_sha256='0'*64)
        with self.assertRaisesRegex(v1.Error,'header/profile'):
            list(changed.read(io.BytesIO(out.getvalue()),physical,ident,backend='native',
                max_bytes=2**20,deadline=self.limits.deadline_ns))
        with self.assertRaisesRegex(v1.Error,'scope/profile'):
            with custody.Store(self.root,scope_sha256=self.scope,codec=changed,limits=self.limits):pass

    def test_independent_zigzag_inverse_is_required_before_commit(self):
        data=random.Random(406).randbytes(168*19)
        with self.store() as store,patch.object(zigzag,'transform',side_effect=lambda data,**kw:bytes(len(data))) as inverse:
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
        pending=self.root/'pending'/'data'
        wire=pending.read_bytes()
        header=16+struct.unpack_from('<Q',wire,8)[0]
        self.assertGreater(len(wire),header+104)
        self.assertEqual(wire[:8],v2.MAGIC)
        self.assertFalse(list((self.root/'commits').iterdir()))
        with self.assertRaises(v1.Error):
            with self.store():pass

    def test_unregistered_subclass_is_rejected_before_creating_store(self):
        class Unregistered(v2.Codec):pass
        codec=Unregistered(self.codec.native,self.codec.zstd,self.codec.implementation,
            zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation)
        root=Path(self.temp.name)/'unregistered'
        with self.assertRaises(v1.Error):custody.Store.initialize(root,store_id='bad',codec=codec,limits=self.limits)
        self.assertFalse(root.exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--library',type=Path,required=True)
    parser.add_argument('--zigzag-library',type=Path,required=True)
    parser.add_argument('--zstd',type=Path,required=True)
    args,remaining=parser.parse_known_args()
    ZigzagColdTests.library=args.library.resolve()
    ZigzagColdTests.zigzag_library=args.zigzag_library.resolve()
    ZigzagColdTests.zstd=args.zstd.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
