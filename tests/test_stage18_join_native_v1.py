"""Native streamed merge versus the unchanged complete Python reconstruction."""
import argparse
import base64
from pathlib import Path
import random
import struct
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import stage18_join_native_v1 as native
import stage18_join_reconstruction_v1 as original
import test_stage18_join_reconstruction_v1 as old_tests
import hashlib
import fcntl


class NativeTests(old_tests.ReconstructionTests):
    library=other_library=None

    @classmethod
    def setUpClass(cls):
        if cls.library is None:raise unittest.SkipTest('explicit --library required')
        raw=cls.library.read_bytes();cls.owner=native.NativeJoiner(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest())

    def decode(self,producers=None,consumers=None,**changes):
        args=dict(run_id=old_tests.RUN,offered_count=3,accepted_count=2,deadline_ns=time.monotonic_ns()+10**9);args.update(changes)
        return b''.join(self.owner.reconstruct(producers if producers is not None else [old_tests.row(old_tests.P0),old_tests.row(old_tests.PF),old_tests.row(old_tests.P1)],
            consumers if consumers is not None else [old_tests.row(old_tests.Q0)+old_tests.row(old_tests.Q1)],**args))

    def test_output_is_bounded_and_batching_does_not_change_bytes(self):
        # Run the original assertion through the native owner, not the old module.
        def producers():
            for i in range(4097):
                p=old_tests.P0.copy();p[0]=p[13]=i;yield old_tests.row(p)
        def consumers():
            for i in range(4097):
                q=old_tests.Q0.copy();q[0]=i;yield old_tests.row(q)
        blocks=list(self.owner.reconstruct(producers(),consumers(),run_id='r',offered_count=4097,accepted_count=4097,deadline_ns=time.monotonic_ns()+10**9))
        self.assertEqual([len(b) for b in blocks],[4096*200,200])

    def test_random_full_interleaving_and_chunk_boundaries_match_original(self):
        rng=random.Random(408);ps=[];cs=[];accepted=0
        for i in range(17001):
            p=old_tests.P0.copy();p[0]=i;p[1]=i%13
            if rng.randrange(5)==0:
                p[9]=p[10]=p[13]=0;p[14]=1
            else:
                q=old_tests.Q0.copy();q[0]=accepted;q[1]=p[1];p[13]=accepted;accepted+=1;cs.append(old_tests.row(q))
            ps.append(old_tests.row(p))
        def chunks(rows,n):return [b''.join(rows[i:i+n]) for i in range(0,len(rows),n)]
        args=dict(run_id='r',offered_count=len(ps),accepted_count=accepted,deadline_ns=time.monotonic_ns()+10**9)
        expected=b''.join(original.reconstruct(chunks(ps,8192),chunks(cs,8192),**args))
        for pn,cn in ((8192,8192),(137,257),(1,1)):
            self.assertEqual(b''.join(self.owner.reconstruct(chunks(ps,pn),chunks(cs,cn),**args)),expected)

    def test_long_utf8_run_identity_has_bounded_native_output_and_exact_bytes(self):
        run='é'*2048;encoded=run.encode();width=(4+len(encoded)+7)&~7
        prefix=struct.pack('<I',len(encoded))+encoded+bytes(width-4-len(encoded));ps=[];cs=[]
        for i in range(1025):
            p=old_tests.P0.copy();q=old_tests.Q0.copy();p[0]=p[13]=q[0]=i
            ps.append(prefix+struct.pack('<15Q',*p));cs.append(prefix+struct.pack('<10Q',*q))
        args=dict(run_id=run,offered_count=1025,accepted_count=1025,deadline_ns=time.monotonic_ns()+10**9)
        expected=b''.join(original.reconstruct(ps,cs,**args));out=list(self.owner.reconstruct(ps,cs,**args))
        self.assertTrue(all(0<len(b)<=4*1024**2 for b in out));self.assertEqual(b''.join(out),expected)

    def test_full_source_generators_are_exhausted_before_success(self):
        seen=[]
        def rows(data,label):
            yield data;seen.append(label)
        p=old_tests.P0.copy();q=old_tests.Q0.copy()
        out=b''.join(self.owner.reconstruct(rows(old_tests.row(p),'p-eof'),rows(old_tests.row(q),'q-eof'),run_id='r',offered_count=1,accepted_count=1,deadline_ns=time.monotonic_ns()+10**9))
        self.assertEqual(set(seen),{'p-eof','q-eof'});self.assertEqual(len(out),200)

    def test_native_progress_corruption_is_not_trusted(self):
        def broken(pointer):
            pointer._obj.used_producer=999999;pointer._obj.used_consumer=pointer._obj.written=999999
            return 0
        with patch.object(self.owner,'_join',side_effect=broken),self.assertRaises(native.Error):self.decode()

    def test_sealed_image_hash_and_abi_rejection_do_not_poison_next_owner(self):
        raw=self.library.read_bytes();encoded=base64.b85encode(raw);digest=hashlib.sha256(raw).hexdigest()
        seals=fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL
        self.assertEqual(fcntl.fcntl(self.owner.descriptor,fcntl.F_GET_SEALS)&seals,seals)
        for blob,size,sha in ((encoded,len(raw),'0'*64),(encoded,len(raw)+1,digest),(b'',0,'0'*64)):
            with self.assertRaises(native.Error):native.NativeJoiner(blob,size,sha)
        if self.other_library is not None:
            other=self.other_library.read_bytes()
            with self.assertRaisesRegex(native.Error,'lacks ABI'):
                native.NativeJoiner(base64.b85encode(other),len(other),hashlib.sha256(other).hexdigest())
        owner=native.NativeJoiner(encoded,len(raw),digest)
        self.assertEqual(b''.join(owner.reconstruct([],[],run_id='r',offered_count=0,accepted_count=0,deadline_ns=time.monotonic_ns()+10**9)),b'')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--library',type=Path,required=True);parser.add_argument('--other-library',type=Path)
    args,remaining=parser.parse_known_args();NativeTests.library=args.library;NativeTests.other_library=args.other_library
    unittest.main(argv=[sys.argv[0],*remaining])
