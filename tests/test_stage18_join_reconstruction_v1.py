"""Independent byte goldens and rejection paths; no scientific validity claim."""
from pathlib import Path
import struct
import sys
import time
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage18_join_reconstruction_v1 as codec

RUN='r'
PREFIX=struct.pack('<I',1)+b'r'+bytes(3)
P0=[0,11,5,100,10,101,12,102,14,103,16,104,18,0,15]
PF=[1,77,30,110,32,111,34,112,36,0,0,114,38,0,1]
P1=[2,11,40,120,45,121,47,122,49,123,51,124,53,1,15]
Q0=[0,11,200,15,201,20,202,22,203,25]
Q1=[1,11,210,50,211,55,212,57,213,60]


def row(values):return PREFIX+struct.pack('<'+'Q'*len(values),*values)


class ReconstructionTests(unittest.TestCase):
    def decode(self, producers=None, consumers=None, **changes):
        args=dict(run_id=RUN,offered_count=3,accepted_count=2,deadline_ns=time.monotonic_ns()+10**9)
        args.update(changes)
        return b''.join(codec.reconstruct(producers if producers is not None else [row(P0),row(PF),row(P1)],
            consumers if consumers is not None else [row(Q0)+row(Q1)],**args))

    def test_exact_canonical_goldens_and_repeating_record_indices(self):
        first=(0,0,11,0,0,5,10,12,14,16,18,15,20,22,25,5,2,4,11,4,7,5,3,20)
        second=(1,2,11,2,1,40,45,47,49,51,53,50,55,57,60,5,2,4,11,4,7,5,3,20)
        expected=PREFIX+struct.pack('<24Q',*first)+PREFIX+struct.pack('<24Q',*second)
        self.assertEqual(self.decode(),expected)
        self.assertEqual(self.decode([row(P0)+row(PF)+row(P1)],[row(Q0),row(Q1)]),expected)

    def test_all_full_and_empty_streams_are_preserved_as_empty_joined_bytes(self):
        full=PF.copy();full[0]=0
        self.assertEqual(self.decode([row(full)],[],offered_count=1,accepted_count=0),b'')
        self.assertEqual(self.decode([],[],offered_count=0,accepted_count=0),b'')

    def test_missing_extra_and_misidentified_rows_fail(self):
        cases=[([row(P0),row(PF)],[row(Q0),row(Q1)]),
               ([row(P0),row(PF),row(P1)],[row(Q0)]),
               ([row(P0),row(PF),row(P1)],[row(Q0),row(Q1),row(Q1)]),
               ([row(P0)+b'x',row(PF),row(P1)],[row(Q0),row(Q1)]),
               ([bytes(len(row(P0))),row(PF),row(P1)],[row(Q0),row(Q1)])]
        for p,c in cases:
            with self.subTest(case=len(p)),self.assertRaises(codec.ReconstructionError):self.decode(p,c)

    def test_flags_full_fields_and_accepted_ordinals_cannot_be_repaired(self):
        for index,value in ((14,777),(13,1)):
            p=P0.copy();p[index]=value
            with self.assertRaises(codec.ReconstructionError):self.decode([row(p),row(PF),row(P1)])
        full=PF.copy();full[13]=9
        with self.assertRaises(codec.ReconstructionError):self.decode([row(P0),row(full),row(P1)])
        q=Q1.copy();q[0]=0
        with self.assertRaises(codec.ReconstructionError):self.decode(consumers=[row(Q0),row(q)])

    def test_inconsistent_latency_arithmetic_fails_without_clipping(self):
        p=P0.copy();p[4]=0
        with self.assertRaises(codec.ReconstructionError):self.decode([row(p),row(PF),row(P1)])

    def test_metadata_bounds_and_expired_deadline_fail(self):
        for fields in (dict(run_id=''),dict(run_id='x'*4097),dict(offered_count=True),
                       dict(accepted_count=4),dict(deadline_ns=0)):
            with self.subTest(fields=list(fields)),self.assertRaises(codec.ReconstructionError):self.decode(**fields)

    def test_output_is_bounded_and_batching_does_not_change_bytes(self):
        p=P0.copy();q=Q0.copy()
        def producers():
            for i in range(4097):
                r=p.copy();r[0]=r[13]=i;yield row(r)
        def consumers():
            for i in range(4097):
                r=q.copy();r[0]=i;yield row(r)
        blocks=list(codec.reconstruct(producers(),consumers(),run_id=RUN,offered_count=4097,
            accepted_count=4097,deadline_ns=time.monotonic_ns()+10**9))
        self.assertEqual([len(x) for x in blocks],[4096*200,200])


if __name__=='__main__':unittest.main()
