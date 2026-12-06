"""Explicit native-join profile plus inherited complete custody/fault cases."""
import argparse
import base64
import io
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

import test_stage18_cold_store_v3 as previous
import stage18_cold_archive_v1 as v1
import stage18_cold_archive_v2 as v2
import stage18_cold_archive_v3 as v3
import stage18_cold_archive_v4 as v4
import stage18_cold_store_v1 as custody
import stage18_join_native_v1 as joined
import stage18_join_reconstruction_v1 as original

sha=previous.sha


class NativeJoinColdTests(previous.FastColdTests):
    join_library=None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if cls.join_library is None:raise unittest.SkipTest('explicit --join-library required')
        raw=cls.join_library.read_bytes()
        cls.codec=v4.Codec(cls.codec.native,cls.codec.zstd,sha(b'v4-software-closure'),
            zigzag=cls.codec.zigzag,zigzag_implementation_sha256=cls.codec.zigzag_implementation,
            independent=cls.codec.independent,independent_implementation_sha256=cls.codec.independent_implementation,
            joiner=joined.NativeJoiner(base64.b85encode(raw),len(raw),sha(raw)),joined_implementation_sha256=sha(b'join-source-closure'))

    def variant(self,**changes):
        args=dict(zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation,
            independent=self.codec.independent,independent_implementation_sha256=self.codec.independent_implementation,
            joiner=self.codec.joiner,joined_implementation_sha256=self.codec.joined_implementation)
        args.update(changes)
        return v4.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,**args)

    def test_compression_level_three_keeps_the_original_profile_and_known_frame(self):
        self.assertEqual(self.version_one().profile()['codec_id'],v1.PROFILE)
        self.assertEqual(self.codec.profile()['codec_id'],v4.PROFILE)
        self.assertEqual(self.codec.profile()['joined_image_sha256'],self.codec.joiner.image_sha256)
        self.assertEqual(self.codec.profile()['joined_reconstruction_profile'],joined.PROFILE)

    def test_cross_version_magic_footer_and_schema_require_explicit_codec(self):
        data=random.Random(408).randbytes(168*19);ident=self.ident(data,worker='producer',run_id='x'*40,phase='measurement')
        second=v2.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation)
        third=v3.Codec(self.codec.native,self.codec.zstd,self.codec.implementation,zigzag=self.codec.zigzag,zigzag_implementation_sha256=self.codec.zigzag_implementation,
            independent=self.codec.independent,independent_implementation_sha256=self.codec.independent_implementation)
        codecs=(self.version_one(),second,third,self.codec)
        for i,writer in enumerate(codecs):
            out=io.BytesIO();physical=writer.write(out,[data],ident,max_bytes=2**20,deadline=self.limits.deadline_ns)
            self.assertEqual(out.getvalue()[:8],(v1.MAGIC,v2.MAGIC,v3.MAGIC,v3.MAGIC)[i])
            for k,reader in enumerate(codecs):
                if i==k:continue
                with self.assertRaises(v1.Error):
                    list(reader.read(io.BytesIO(out.getvalue()),physical,ident,backend='reference',max_bytes=2**20,deadline=self.limits.deadline_ns))

    def test_joined_bytes_survive_both_native_paths_python_oracle_and_reopen(self):
        with self.store() as store:ref,_,_,expected=self.recipe(store)
        with self.store() as store:
            for backend in ('native','reference','python-reference'):
                self.assertEqual(b''.join(store.read_recipe(ref,backend=backend)),expected)
            value=v1.parse((self.root/'recipes'/ref['file_name']).read_bytes())
            self.assertEqual(value['reconstruction_profile'],joined.PROFILE)

    def test_joiner_failure_cannot_commit_or_fall_back(self):
        with self.store() as store,patch.object(self.codec.joiner,'reconstruct',return_value=iter([b'corrupt'])):
            with self.assertRaisesRegex(v1.Error,'complete joined'):self.recipe(store)
        self.assertEqual(len(list((self.root/'commits').iterdir())),2)
        self.assertEqual(len(list((self.root/'intents').iterdir())),3)
        with self.assertRaises(v1.Error):
            with self.store():pass

    def test_joiner_identity_binding_and_recipe_profile_are_not_substituted(self):
        for owner in (None,self.codec.native,self.codec.independent):
            with self.assertRaises(v1.Error):self.variant(joiner=owner)
        changed=self.variant(joined_implementation_sha256='0'*64)
        with self.assertRaisesRegex(v1.Error,'scope/profile'):
            with custody.Store(self.root,scope_sha256=self.scope,codec=changed,limits=self.limits):pass
        with self.store() as store:
            ref,_,_,_=self.recipe(store);value=v1.parse((self.root/'recipes'/ref['file_name']).read_bytes())
            value['reconstruction_profile']=original.PROFILE
            with self.assertRaisesRegex(v1.Error,'recipe profile'):list(store._reconstruct(value,'native'))

    def test_python_join_oracle_failure_is_not_hidden_or_called_by_native_join(self):
        with self.store() as store:ref,_,_,expected=self.recipe(store)
        with self.store() as store,patch.object(original,'reconstruct',side_effect=RuntimeError('Python join oracle failed')):
            with self.assertRaisesRegex(RuntimeError,'oracle failed'):list(store.read_recipe(ref,backend='python-reference'))
            self.assertEqual(b''.join(store.read_recipe(ref,backend='native')),expected)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    args,remaining=parser.parse_known_args()
    NativeJoinColdTests.library=args.library;NativeJoinColdTests.zigzag_library=args.zigzag_library
    NativeJoinColdTests.reference_library=args.reference_library;NativeJoinColdTests.join_library=args.join_library;NativeJoinColdTests.zstd=args.zstd
    unittest.main(argv=[sys.argv[0],*remaining])
