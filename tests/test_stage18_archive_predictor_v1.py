"""Cold predictor goldens and arbitrary-byte preservation, no empirical claims."""
import array
import hashlib
from pathlib import Path
import random
import struct
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage18_archive_predictor_v1 as predictor


class PredictorTests(unittest.TestCase):
    def roundtrip(self, raw, row_bytes, worker):
        transformed,origin=predictor.forward(raw,row_bytes=row_bytes,worker=worker)
        restored=predictor.inverse(transformed,row_bytes=row_bytes,worker=worker,origin=origin)
        self.assertEqual(restored,raw)
        self.assertEqual(hashlib.sha256(restored).digest(),hashlib.sha256(raw).digest())
        self.assertEqual(len(transformed),len(raw))
        return transformed,origin

    def test_producer_golden_preserves_prefix_fields_and_removes_only_predictable_redundancy(self):
        prefix=b'opaque-prefix-16'
        values=[4,77,9000,110,10000,120,20000,130,30000,140,40000,150,50000,4,1]
        raw=prefix+struct.pack('<15Q',*values)
        transformed,origin=self.roundtrip(raw,136,'producer')
        self.assertEqual(origin,100);self.assertEqual(transformed[:16],prefix)
        expected=[4,77,9000,110,0,10,0,20,0,30,0,40,0,4,1]
        self.assertEqual(struct.unpack('<15Q',transformed[16:]),tuple(expected))

    def test_consumer_golden(self):
        raw=struct.pack('<10Q',9,888,210,10000,212,12000,220,20000,230,30000)
        transformed,origin=self.roundtrip(raw,80,'consumer')
        self.assertEqual(origin,200)
        self.assertEqual(struct.unpack('<10Q',transformed),(9,888,210,0,2,0,10,0,20,0))

    def test_full_sentinel_pairs_and_invalid_counter_evidence_are_not_normalized(self):
        first=[1,2,3,110,10000,120,20000,130,30000,0,0,150,50000,0,2]
        second=[8,9,11,0,predictor.MASK,2,17,6,37,0,0,3,1001,42,777]
        raw=struct.pack('<30Q',*(first+second))
        self.roundtrip(raw,120,'producer')

    def test_inconsistent_tick_pairs_keep_their_residuals(self):
        raw=struct.pack('<10Q',0,99,1,1001,0,9,5,1000,predictor.MASK,17)
        transformed,origin=self.roundtrip(raw,80,'consumer')
        self.assertNotEqual(transformed,bytes(len(transformed)))

    def test_arbitrary_bytes_and_modulo_wraps_roundtrip_for_both_layouts(self):
        rng=random.Random(318390)
        for worker,row_bytes in (('producer',168),('consumer',128)):
            for rows in (1,2,17,257):
                with self.subTest(worker=worker,rows=rows):
                    self.roundtrip(rng.randbytes(row_bytes*rows),row_bytes,worker)
            self.roundtrip(bytes([255])*(row_bytes*2),row_bytes,worker)
            self.roundtrip(bytes(row_bytes*2),row_bytes,worker)

    def test_exact_maximum_block_is_supported(self):
        self.roundtrip(bytes(168*8192),168,'producer')

    def test_invalid_geometry_and_worker_fail_before_prediction(self):
        for raw,row,worker in ((b'',128,'consumer'),(bytes(127),128,'consumer'),
            (bytes(128),True,'consumer'),(bytes(128),7,'consumer'),(bytes(64),64,'consumer'),
            (bytes(128*8193),128,'consumer'),(bytes(128),128,'unknown'),
            (bytearray(128),128,'consumer'),(bytes(predictor.MAX_BYTES+128),128,'consumer')):
            with self.subTest(row=row,worker=worker),self.assertRaises(predictor.PredictorError):
                predictor.forward(raw,row_bytes=row,worker=worker)

    def test_missing_or_malformed_origin_is_rejected(self):
        for origin in (True,-1,1<<64,'0',None):
            with self.subTest(origin=origin),self.assertRaises(predictor.PredictorError):
                predictor.inverse(bytes(128),row_bytes=128,worker='consumer',origin=origin)

    def test_transform_is_deterministic_and_does_not_mutate_source(self):
        raw=random.Random(340).randbytes(168*3);before=raw
        self.assertEqual(predictor.forward(raw,row_bytes=168,worker='producer'),
                         predictor.forward(raw,row_bytes=168,worker='producer'))
        self.assertEqual(raw,before)


if __name__=='__main__':unittest.main()
