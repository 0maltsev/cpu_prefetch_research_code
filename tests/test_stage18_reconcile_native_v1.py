"""Independent Python row oracle and adversarial complete-file native checks."""
import argparse
import array
import base64
import copy
import hashlib
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_reconcile_native_v1 as native
from test_stage17_s180_raw_join_v1 import JoinTests


class ReconcileTests(unittest.TestCase):
    image=None

    @classmethod
    def setUpClass(cls):
        raw=cls.image.read_bytes()
        cls.backend=native.NativeReconciler(base64.b85encode(raw),len(raw),hashlib.sha256(raw).hexdigest(),maximum_array_bytes=64*1024**2)

    def setUp(self):
        self.f=JoinTests('test_all_arrivals_full_repeating_index_drain_and_exact_joined_rows');self.f.setUp()
        self.addCleanup(self.f.doCleanups)

    def run_native(self,**changes):
        self.f.candidate()
        args=dict(root=self.f.root,contract=self.f.contract,order=self.f.order,payloads=self.f.payload,
            schedule=self.f.schedule,candidate=self.f.output,deadline_ns=time.monotonic_ns()+30*10**9)
        args.update(changes);return self.backend.derive(**args)

    def test_exact_oracle_audit_latencies_and_joined_bytes_for_loss_and_drain(self):
        for phase in ('WARMUP','MEASUREMENT'):
            for full in ((),(1,),tuple(range(4))):
                with self.subTest(phase=phase,full=full):
                    self.f.fixture(phase=phase,full=full);self.f.candidate()
                    expected,values=self.f.call();self.f.output.seek(0);data=self.f.output.read()
                    result,latencies=self.run_native();self.f.output.seek(0)
                    self.assertEqual(result,expected);self.assertEqual(latencies,values);self.assertEqual(self.f.output.read(),data)
        self.f.fixture(phase='WARMUP',count=0);self.f.candidate();expected,values=self.f.call()
        result,latencies=self.run_native();self.assertEqual(result,expected);self.assertEqual(latencies,values)

    def test_each_primary_observation_word_mutation_is_rejected(self):
        for role,width in (('p',15),('q',10)):
            for row in range(2 if role=='p' else 1):
                for column in range(width):
                    with self.subTest(role=role,row=row,column=column):
                        self.f.fixture();getattr(self.f,role)[row][column]^=1;self.f.write_inputs()
                        with self.assertRaises((ValueError,OSError)):self.run_native()

    def test_original_source_record_payload_and_checksum_mutants_rejected(self):
        for kind in ('due','order','payload','checksum','trailing-consumer','prefix'):
            self.f.fixture()
            if kind=='due':self.f.schedule[0]+=1
            elif kind=='order':self.f.order=array.array('Q',[0,1])
            elif kind=='payload':self.f.payload[1]^=1
            elif kind=='checksum':self.f.contract['expected_checksum']^=1
            elif kind=='trailing-consumer':self.f.q.append(copy.deepcopy(self.f.q[-1]));self.f.write_inputs()
            else:
                path=self.f.root/'producer.bin';data=bytearray(path.read_bytes());data[len(self.f.prefix)-1]^=1;path.write_bytes(data)
                self.f.contract['streams']['producer']['sha256']=hashlib.sha256(data).hexdigest()
            with self.subTest(kind=kind),self.assertRaises((ValueError,OSError)):self.run_native()
            self.f.order=array.array('Q',[1,0]);self.f.payload=array.array('Q',[77,88])

    def test_actual_stream_hash_and_same_byte_epoch_drift_are_rejected(self):
        self.f.contract['streams']['producer']['sha256']='0'*64
        with self.assertRaises(ValueError):self.run_native()
        self.f.fixture();read=native.original.raw._HashedStream.read;changed=False
        def mutate(stream,n):
            nonlocal changed
            result=read(stream,n)
            if stream.label=='producer' and not changed:
                changed=True
                with (self.f.root/'producer.bin').open('r+b') as out:b=out.read(1);out.seek(0);out.write(b)
            return result
        with patch.object(native.original.raw._HashedStream,'read',mutate),self.assertRaises(ValueError):self.run_native()
        self.assertTrue(changed)

    def test_packed_copy_quota_and_original_deadline_are_hard_bounds(self):
        bound=self.backend.maximum_array_bytes
        try:
            self.backend.maximum_array_bytes=1
            with self.assertRaises(ValueError):self.run_native()
        finally:self.backend.maximum_array_bytes=bound
        with self.assertRaises(ValueError):self.run_native(deadline_ns=time.monotonic_ns()-1)

    def test_accepted_timestamp_bracket_order_and_u64_overflow_are_not_relaxed(self):
        for kind in ('producer','consumer','origin','end'):
            self.f.fixture()
            if kind=='producer':
                self.f.p[0][9]=self.f.origin+100000//1000;self.f.p[0][10]=100000;self.f.write_inputs()
            elif kind=='consumer':
                self.f.q[0][2]=self.f.origin+99000//1000;self.f.q[0][3]=99000;self.f.write_inputs()
            elif kind=='origin':self.f.contract['clock_origin_absolute_nanoseconds']=2**64-1
            else:self.f.contract['duration_ticks']=2**64-1
            with self.subTest(kind=kind),self.assertRaises(ValueError):self.run_native()

    def test_candidate_must_be_fresh_and_complete_writes_are_required(self):
        self.f.candidate();self.f.output.write(b'keep');self.f.output.flush()
        with self.assertRaises(ValueError):self.run_native(candidate=self.f.output)
        self.f.candidate()
        with patch.object(self.f.output,'write',return_value=0),self.assertRaises(ValueError):self.run_native(candidate=self.f.output)

    def test_many_rows_cross_input_and_output_batches_without_reordering(self):
        self.f.fixture(full=())
        # Repeat independently valid clock/identity observations with a simple
        # constant source interval, retaining the two-record repeating order.
        count=20001;self.f.p=[];self.f.q=[];self.f.schedule=array.array('Q');checksum=3
        for i in range(count):
            due=self.f.start+10000*(i+1);record=self.f.order[i%2]
            def clock(t):return self.f.origin+t//1000,t
            self.f.schedule.append(self.f.source_origin+due-self.f.start)
            self.f.p.append([i,record,due,*clock(due),*clock(due+1000),*clock(due+2000),*clock(due+3000),*clock(due+4000),i,15])
            self.f.q.append([i,record,*clock(due+4000),*clock(due+5000),*clock(due+6000),*clock(due+7000)])
            checksum=native.original.mix(checksum,record,self.f.payload[record])
        self.f.contract.update(expected_checksum=checksum,maximum_offered=count);self.f.write_inputs();self.f.candidate()
        expected,values=self.f.call();self.f.output.seek(0);digest=hashlib.sha256(self.f.output.read()).hexdigest()
        result,latencies=self.run_native();self.f.output.seek(0)
        self.assertEqual(result,expected);self.assertEqual(latencies,values);self.assertEqual(hashlib.sha256(self.f.output.read()).hexdigest(),digest)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--library',type=Path,required=True);args,rest=parser.parse_known_args()
    ReconcileTests.image=args.library.resolve(strict=True)
    # Do not rerun the imported legacy class: it is the independent oracle seam.
    unittest.main(argv=[sys.argv[0],*rest],defaultTest='ReconcileTests')
