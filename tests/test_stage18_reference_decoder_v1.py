"""Separate native implementation versus the original full Python inverse."""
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

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_reference_decoder_v1 as reference
import stage18_zigzag_byteplanes_v1 as zigzag
import stage17_formal_archive_v1 as original
import stage18_archive_predictor_v1 as predictor


def sha(raw):return hashlib.sha256(raw).hexdigest()


class ReferenceTests(unittest.TestCase):
    library=other_library=None

    @classmethod
    def setUpClass(cls):
        if cls.library is None:raise unittest.SkipTest('explicit --library required')
        cls.raw=cls.library.read_bytes()
        cls.decoder=reference.ReferenceDecoder(base64.b85encode(cls.raw),len(cls.raw),sha(cls.raw))

    def deadline(self):return time.monotonic_ns()+30*10**9

    def test_original_python_parity_on_arbitrary_encoded_words_and_origins(self):
        rng=random.Random(407)
        for worker,width in (('producer',120),('producer',168),('consumer',80),('consumer',128)):
            for rows in (1,2,19,8192):
                encoded=rng.randbytes(rows*width)
                for origin in (0,(1<<64)-1,(1<<63)+123):
                    columns=zigzag.transform(encoded,row_bytes=width,inverse=True)
                    predicted=original.inverse_columns(columns,width,deadline_ns=self.deadline())
                    expected=predictor.inverse(predicted,row_bytes=width,worker=worker,origin=origin)
                    out=self.decoder.decode(encoded,row_bytes=width,worker=worker,origin=origin,deadline_ns=self.deadline())
                    self.assertEqual(out,expected)

    def test_manual_consumer_golden_and_empty_geometry(self):
        encoded=struct.pack('<10Q',8,154,220,0,4,0,20,0,40,0)
        expected=struct.pack('<10Q',4,77,110,10000,112,12000,120,20000,130,30000)
        self.assertEqual(self.decoder.decode(encoded,row_bytes=80,worker='consumer',origin=100,deadline_ns=self.deadline()),expected)
        self.assertEqual(self.decoder.decode(b'',row_bytes=128,worker='consumer',origin=0,deadline_ns=self.deadline()),b'')

    def test_invalid_geometry_metadata_and_deadline_fail_closed(self):
        for data,width,worker,origin in ((bytearray(128),128,'consumer',0),(bytes(128),True,'consumer',0),
                (bytes(129),128,'consumer',0),(bytes(64),64,'consumer',0),(bytes(128),128,'bad',0),
                (bytes(128),128,'consumer',True),(bytes(128),128,'consumer',-1),
                (bytes(128),128,'consumer',1<<64),(bytes(128*8193),128,'consumer',0)):
            with self.assertRaises(ValueError):self.decoder.decode(data,row_bytes=width,worker=worker,origin=origin,deadline_ns=self.deadline())
        for deadline in (0,None,True):
            with self.assertRaises(ValueError):self.decoder.decode(bytes(128),row_bytes=128,worker='consumer',origin=0,deadline_ns=deadline)

    def test_sealing_wrong_image_binding_and_missing_abi_do_not_poison_next_owner(self):
        seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
        self.assertEqual(fcntl.fcntl(self.decoder.descriptor,fcntl.F_GET_SEALS)&seals,seals)
        for encoded,size,digest in ((base64.b85encode(self.raw),len(self.raw),'0'*64),
                (base64.b85encode(self.raw),len(self.raw)+1,sha(self.raw)),(b'',0,'0'*64)):
            with self.assertRaises(ValueError):reference.ReferenceDecoder(encoded,size,digest)
        if self.other_library is not None:
            raw=self.other_library.read_bytes()
            with self.assertRaisesRegex(ValueError,'lacks decode ABI'):
                reference.ReferenceDecoder(base64.b85encode(raw),len(raw),sha(raw))
        owner=reference.ReferenceDecoder(base64.b85encode(self.raw),len(self.raw),sha(self.raw))
        self.assertEqual(owner.decode(bytes(128),row_bytes=128,worker='consumer',origin=0,deadline_ns=self.deadline()),bytes(128))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--library',type=Path,required=True)
    parser.add_argument('--other-library',type=Path)
    args,remaining=parser.parse_known_args();ReferenceTests.library=args.library;ReferenceTests.other_library=args.other_library
    unittest.main(argv=[sys.argv[0],*remaining])
