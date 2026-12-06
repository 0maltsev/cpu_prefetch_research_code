"""Exact scalar oracle versus independent packed-byte implementation."""
import argparse
import base64
import hashlib
from pathlib import Path
import random
import struct
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_byteplanes_v1 as planes
import stage18_zigzag_byteplanes_v1 as zigzag
import stage17_archive_inverse_native_v1 as loader

MASK = (1<<64)-1


class ReferenceTests(unittest.TestCase):
    def test_explicit_extreme_word_goldens(self):
        raw = struct.pack('<8Q',0,1,MASK,2,MASK-1,1<<63,(1<<63)-1,1<<62)
        expected_words = (0,2,1,4,3,MASK,MASK-1,1<<63)
        encoded = planes.transform(struct.pack('<8Q',*expected_words),row_bytes=8)
        self.assertEqual(zigzag.transform(raw,row_bytes=8),encoded)
        self.assertEqual(zigzag.transform(encoded,row_bytes=8,inverse=True),raw)

    def test_scalar_oracle_all_octets_random_words_and_partial_rows(self):
        rng = random.Random(404)
        for rows,width in ((0,8),(1,8),(2,16),(7,128),(8,168),(9,128),(8191,128),(8192,512)):
            raw = rng.randbytes(rows*width)
            mapped = b''.join((((v<<1)^(MASK if v>>63 else 0))&MASK).to_bytes(8,'little')
                              for (v,) in struct.iter_unpack('<Q',raw))
            expected = planes.transform(mapped,row_bytes=width)
            out = zigzag.transform(raw,row_bytes=width)
            self.assertEqual(out,expected)
            self.assertEqual(zigzag.transform(out,row_bytes=width,inverse=True),raw)

    def test_independent_inverse_on_arbitrary_encoded_bytes(self):
        raw = bytes(range(256))*32
        columns = planes.transform(raw,row_bytes=128,inverse=True)
        expected = b''.join(((v>>1)^(MASK if v&1 else 0)).to_bytes(8,'little')
                            for (v,) in struct.iter_unpack('<Q',columns))
        self.assertEqual(zigzag.transform(raw,row_bytes=128,inverse=True),expected)

    def test_invalid_geometry_and_direction(self):
        for data,width,inverse in ((bytearray(8),8,False),(bytes(8),True,False),
                (bytes(8),0,False),(bytes(8),7,False),(bytes(9),8,False),
                (bytes(8193*8),8,False),(bytes(planes.MAX_BYTES+8),8,False),
                (b'',planes.MAX_BYTES+8,False),(bytes(8),8,0)):
            with self.assertRaises(ValueError):
                zigzag.transform(data,row_bytes=width,inverse=inverse)


class NativeTests(unittest.TestCase):
    library = None

    @classmethod
    def setUpClass(cls):
        if cls.library is None:
            raise unittest.SkipTest('explicit --library required')
        raw = cls.library.read_bytes()
        cls.image = loader.NativeInverse(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest())
        cls.codec = zigzag.NativeZigzagByteplanes(cls.image)

    def deadline(self):
        return time.monotonic_ns()+30*10**9

    def test_reference_parity_forward_and_inverse_arbitrary_payloads(self):
        rng = random.Random(404)
        for rows,width in ((0,8),(1,8),(3,128),(7,168),(8191,128),(8192,512),(1,planes.MAX_BYTES)):
            raw = rng.randbytes(rows*width)
            for inverse in (False,True):
                out = self.codec.transform(raw,row_bytes=width,inverse=inverse,deadline_ns=self.deadline())
                self.assertEqual(out,zigzag.transform(raw,row_bytes=width,inverse=inverse))

    def test_invalid_inputs_deadlines_and_owner_fail_closed(self):
        for data,width,inverse in ((bytearray(8),8,False),(bytes(8),True,False),
                (bytes(9),8,False),(bytes(8),8,1),(bytes(8193*8),8,False)):
            with self.assertRaises(ValueError):
                self.codec.transform(data,row_bytes=width,inverse=inverse,deadline_ns=self.deadline())
        for deadline in (0,None,True):
            with self.assertRaises(ValueError):
                self.codec.transform(bytes(8),row_bytes=8,deadline_ns=deadline)
        for owner in (None,self.image.library):
            with self.assertRaises(ValueError):
                zigzag.NativeZigzagByteplanes(owner)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--library',type=Path)
    args,remaining = parser.parse_known_args()
    NativeTests.library = args.library
    unittest.main(argv=[sys.argv[0]]+remaining)
