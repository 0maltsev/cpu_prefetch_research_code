"""Independent byte goldens, full geometry and actual sealed native parity."""
import argparse
import base64
import hashlib
from pathlib import Path
import random
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import stage17_archive_inverse_native_v1 as loader
import stage18_byteplanes_v1 as codec


class ReferenceTests(unittest.TestCase):
    def test_explicit_two_column_golden_and_inverse(self):
        raw = bytes(range(48))
        expected = bytes([0,8,16,1,9,17,2,10,18,3,11,19,4,12,20,5,13,21,
                          6,14,22,7,15,23,24,32,40,25,33,41,26,34,42,27,35,43,
                          28,36,44,29,37,45,30,38,46,31,39,47])
        self.assertEqual(codec.transform(raw, row_bytes=16), expected)
        self.assertEqual(codec.transform(expected, row_bytes=16, inverse=True), raw)

    def test_all_octets_empty_tail_and_maximum_roundtrip(self):
        for rows, width in ((0,8),(1,8),(3,128),(8192,168),(8192,512),(1,codec.MAX_BYTES)):
            raw = bytes(range(256))*(rows*width//256) + bytes(range(rows*width % 256))
            encoded = codec.transform(raw, row_bytes=width)
            self.assertEqual(len(encoded), len(raw))
            self.assertEqual(codec.transform(encoded, row_bytes=width, inverse=True), raw)

    def test_invalid_geometry_and_direction(self):
        for data, width, direction in ((bytearray(8),8,False),(bytes(8),True,False),
                (bytes(8),0,False),(bytes(8),7,False),(bytes(9),8,False),
                (bytes(8*8193),8,False),(bytes(codec.MAX_BYTES+8),512,False),
                (b'',codec.MAX_BYTES+8,False),(bytes(8),8,0),(bytes(8),8,None)):
            with self.subTest(width=width), self.assertRaises(ValueError):
                codec.transform(data, row_bytes=width, inverse=direction)


class NativeTests(unittest.TestCase):
    library = None

    @classmethod
    def setUpClass(cls):
        if cls.library is None:
            raise unittest.SkipTest('explicit --library required')
        raw = cls.library.read_bytes()
        cls.image = loader.NativeInverse(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest())
        cls.codec = codec.NativeByteplanes(cls.image)

    def deadline(self):
        return time.monotonic_ns()+30*10**9

    def test_native_matches_independent_reference_in_both_directions(self):
        rng = random.Random(403)
        for rows, width in ((0,8),(1,8),(3,128),(8192,168),(8192,512),(1,codec.MAX_BYTES)):
            raw = rng.randbytes(rows*width)
            for inverse in (False,True):
                self.assertEqual(self.codec.transform(raw,row_bytes=width,inverse=inverse,
                    deadline_ns=self.deadline()),codec.transform(raw,row_bytes=width,inverse=inverse))

    def test_geometry_deadlines_and_owner_fail_closed(self):
        for data,width,inverse in ((bytes(8),True,False),(bytes(9),8,False),
                (bytes(8),8,1),(bytearray(8),8,False),(bytes(8*8193),8,False)):
            with self.assertRaises(ValueError):
                self.codec.transform(data,row_bytes=width,inverse=inverse,deadline_ns=self.deadline())
        for deadline in (0, True, None):
            with self.assertRaises(ValueError):
                self.codec.transform(bytes(8),row_bytes=8,deadline_ns=deadline)
        for owner in (None, self.image.library):
            with self.assertRaises(ValueError):
                codec.NativeByteplanes(owner)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--library',type=Path)
    args, remaining = parser.parse_known_args()
    NativeTests.library = args.library
    unittest.main(argv=[sys.argv[0]]+remaining)
