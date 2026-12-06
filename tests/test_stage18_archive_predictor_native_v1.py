"""Actual sealed native image versus independent Python and byte goldens."""
import argparse
import base64
import fcntl
import hashlib
from pathlib import Path
import random
import struct
import sys
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage17_archive_inverse_native_v1 as loader
import stage18_archive_predictor_v1 as reference
import stage18_archive_predictor_native_v1 as native


class NativeTests(unittest.TestCase):
    library = None

    @classmethod
    def setUpClass(cls):
        if cls.library is None:raise unittest.SkipTest('explicit --library required')
        raw=cls.library.read_bytes()
        cls.image=loader.NativeInverse(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest())
        cls.codec=native.NativePredictor(cls.image)

    def deadline(self):return time.monotonic_ns()+30*10**9

    def test_exact_python_parity_including_arbitrary_invalid_and_wrapping_words(self):
        rng=random.Random(391)
        for worker,width in (('producer',168),('consumer',128)):
            for rows in (1,2,17,8192):
                raw=rng.randbytes(rows*width)
                expected,origin=reference.forward(raw,row_bytes=width,worker=worker)
                result,actual=self.codec.forward(raw,row_bytes=width,worker=worker,deadline_ns=self.deadline())
                self.assertEqual((result,actual),(expected,origin))
                self.assertEqual(self.codec.inverse(result,row_bytes=width,worker=worker,origin=actual,deadline_ns=self.deadline()),raw)

    def test_full_sentinels_and_clock_goldens(self):
        raw=struct.pack('<15Q',1,2,3,110,10000,120,20000,130,30000,0,0,150,50000,0,1)
        result,origin=self.codec.forward(raw,row_bytes=120,worker='producer',deadline_ns=self.deadline())
        self.assertEqual(origin,100)
        expected=struct.pack('<15Q',1,2,3,110,0,10,0,20,0,(-110)&reference.MASK,(-100000)&reference.MASK,40,0,0,1)
        self.assertEqual(result,expected)
        self.assertEqual(self.codec.inverse(result,row_bytes=120,worker='producer',origin=origin,deadline_ns=self.deadline()),raw)

    def test_column_transform_matches_independent_row_wise_octet_oracle(self):
        rng=random.Random(392)
        for rows,width in ((0,8),(1,168),(2,128),(8192,168)):
            raw=rng.randbytes(rows*width);previous=[0]*(width//8);expected=bytearray(len(raw))
            for row in range(rows):
                for col in range(width//8):
                    value=int.from_bytes(raw[row*width+col*8:row*width+col*8+8],'little')
                    offset=(col*rows+row)*8
                    expected[offset:offset+8]=((value-previous[col])&reference.MASK).to_bytes(8,'little')
                    previous[col]=value
            out=self.codec.columns(raw,row_bytes=width,inverse=False,deadline_ns=self.deadline())
            self.assertEqual(out,bytes(expected))
            self.assertEqual(self.codec.columns(out,row_bytes=width,inverse=True,deadline_ns=self.deadline()),raw)

    def test_bad_geometry_metadata_and_deadlines_fail_without_fallback(self):
        for data,width,worker in ((b'',128,'consumer'),(bytes(128),True,'consumer'),
                (bytes(128),128,None),(bytes(64),64,'consumer'),(bytes(128*8193),128,'consumer')):
            with self.subTest(width=width,worker=worker),self.assertRaises(ValueError):
                self.codec.forward(data,row_bytes=width,worker=worker,deadline_ns=self.deadline())
        for origin in (True,-1,1<<64,None):
            with self.assertRaises(ValueError):
                self.codec.inverse(bytes(128),row_bytes=128,worker='consumer',origin=origin,deadline_ns=self.deadline())
        with self.assertRaisesRegex(ValueError,'deadline'):
            self.codec.forward(bytes(128),row_bytes=128,worker='consumer',deadline_ns=0)
        with patch.object(native.time,'monotonic_ns',side_effect=(0,100)):
            with self.assertRaisesRegex(ValueError,'deadline'):
                self.codec.forward(bytes(128),row_bytes=128,worker='consumer',deadline_ns=50)
        with self.assertRaises(ValueError):native.NativePredictor(None)

    def test_image_stays_sealed_and_contains_the_preserved_inverse(self):
        seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
        self.assertEqual(fcntl.fcntl(self.image.descriptor,fcntl.F_GET_SEALS)&seals,seals)
        self.assertEqual(self.image.inverse(bytes(16),8,deadline_ns=self.deadline()),bytes(16))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--library',type=Path,required=True)
    args,remaining=parser.parse_known_args();NativeTests.library=args.library.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
