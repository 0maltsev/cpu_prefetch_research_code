"""Native cold-engine integration using a synthetic retained-reference fixture."""
import argparse
import copy
from dataclasses import FrozenInstanceError,replace
import hashlib
from pathlib import Path
import sys
import time
import unittest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
import stage18_retained_layout_replay_v1 as r
import test_stage17_s180_resource_plan_v1 as fixture_module

ERRORS=(ValueError,r.native.archive.ArchiveError)


class ReplayTests(unittest.TestCase):
    worker=None

    @classmethod
    def setUpClass(cls):
        if cls.worker is None:raise unittest.SkipTest('explicit --worker required')
        fixture=fixture_module.ResourceTests
        fixture.worker=cls.worker;fixture.setUpClass();cls.image=fixture.image
        sizing=copy.deepcopy(fixture.bounded);sizing['source_count_basis']='EXACT_DECLARED_COUNTS'
        rows=sorted(sizing['blueprint']['captures'],key=lambda x:x['execution_ordinal'])
        for entry,row in zip(sizing['captures'],rows,strict=True):
            for j,p in enumerate(entry['phases']):
                p['offered_count']=max(1,p['offered_count']//2)
                p['source_artifact']=dict(artifact_id='SOFTWARE/'+row['placement']+'/'+row['working_set_class']+'/'+row['load_level']+'/'+str(j),sha256='0'*64)
        cls.before=r.native.native_layouts(sizing,worker=cls.image,deadline_ns=time.monotonic_ns()+60*10**9)
        ref=copy.deepcopy(sizing);ref['schema_version']=r.native.PLAN;del ref['source_count_basis']
        for entry,computed in zip(ref['captures'],cls.before['captures'],strict=True):entry['expected_layout']=computed['expected_layout']
        cls.raw=r.native.archive.canonical(ref);cls.digest=hashlib.sha256(cls.raw).hexdigest()
        cls.replay=r.prepare(cls.raw,expected_size=len(cls.raw),expected_sha256=cls.digest)
        cls.after=r.native.native_layouts(r.native.archive.parse_json(cls.replay.candidate_raw),worker=cls.image,deadline_ns=time.monotonic_ns()+60*10**9)

    def prepare(self,data):return r.prepare(data,expected_size=len(data),expected_sha256=hashlib.sha256(data).hexdigest())

    def test_all180_real_native_layout_pairs_preserve_exact_rows_and_reduce_mappings(self):
        out=r.compare(self.replay,self.before,self.after)
        self.assertEqual(out['verified_layout_pairs'],180);self.assertTrue(out['baseline_reproduces_all_retained_layouts'])
        self.assertGreater(out['summed_raw_capacity_saving_bytes'],0)
        self.assertLess(out['candidate_peak_family_mapping_bytes'],out['baseline_peak_family_mapping_bytes'])
        self.assertEqual(len({row['cell_ordinal'] for row in out['captures']}),180)
        self.assertFalse(out['execution_authority']);self.assertFalse(out['whole_resource_profile_qualified'])

    def test_only_raw_capacities_and_execution_attempt_bounds_change(self):
        old=r.native.archive.parse_json(self.replay.baseline_raw);new=r.native.archive.parse_json(self.replay.candidate_raw)
        self.assertEqual({k:v for k,v in old.items() if k!='captures'},{k:v for k,v in new.items() if k!='captures'})
        for a,b in zip(old['captures'],new['captures'],strict=True):
            self.assertEqual({k:v for k,v in a.items() if k not in ('resources','phases')},{k:v for k,v in b.items() if k not in ('resources','phases')})
            self.assertEqual({k:v for k,v in a['resources'].items() if k!='phase_capacity'},{k:v for k,v in b['resources'].items() if k!='phase_capacity'})
            for p,q in zip(a['phases'],b['phases'],strict=True):self.assertEqual({k:v for k,v in p.items() if k!='producer_attempt_limit'},{k:v for k,v in q.items() if k!='producer_attempt_limit'})
        self.assertEqual(hashlib.sha256(self.replay.reference_raw).hexdigest(),self.digest)

    def test_hash_size_schema_missing_sources_and_overrun_fail(self):
        for changes in ({'expected_size':True},{'expected_size':len(self.raw)-1},{'expected_sha256':'1'*64}):
            args=dict(expected_size=len(self.raw),expected_sha256=self.digest);args.update(changes)
            with self.assertRaises(ERRORS):r.prepare(self.raw,**args)
        for mode in ('schema','source','overrun','blueprint'):
            ref=r.native.archive.parse_json(self.raw)
            if mode=='schema':ref['schema_version']=r.native.SIZING
            elif mode=='source':ref['captures'][0]['phases'][0]['source_artifact']=None
            elif mode=='overrun':ref['captures'][0]['phases'][0]['offered_count']=2**63-1
            else:ref['blueprint']['captures'][0]['measurement_ns']+=1
            with self.subTest(mode=mode),self.assertRaises(ERRORS):self.prepare(r.native.archive.canonical(ref))

    def test_mutable_aliases_and_manually_changed_prepared_bytes_are_rejected(self):
        with self.assertRaises(FrozenInstanceError):self.replay.candidate_raw=b'{}'
        new=r.native.archive.parse_json(self.replay.candidate_raw);new['captures'][0]['phases'][0]['consumer_poll_limit']+=1
        forged=replace(self.replay,candidate_raw=r.native.archive.canonical(new))
        with self.assertRaises(ERRORS):r.compare(forged,self.before,self.after)

    def test_wrong_native_identity_authority_order_and_input_binding_fail(self):
        for mode in ('binary','authority','order','binding','context'):
            a=copy.deepcopy(self.after)
            if mode=='binary':a['binary_sha256']='1'*64
            elif mode=='authority':a['execution_authority']=True
            elif mode=='order':a['captures'][0]['execution_ordinal']=True
            elif mode=='binding':a['sizing_plan_sha256']='1'*64
            else:a['contexts'][0]['records_bytes']+=4096
            with self.subTest(mode=mode),self.assertRaises(ERRORS):r.compare(self.replay,self.before,a)

    def test_changed_baseline_raw_extent_or_candidate_guard_total_fail(self):
        old=copy.deepcopy(self.before);old['captures'][0]['expected_layout']['monitor_bytes']+=4096
        with self.assertRaises(ERRORS):r.compare(self.replay,old,self.after)
        for mode in ('raw','total','schedule'):
            new=copy.deepcopy(self.after);layout=new['captures'][0]['expected_layout']
            if mode=='raw':layout['workers']['phases'][0]['raw']['producer_bytes']+=8
            elif mode=='total':layout['total_mapping_bytes']+=4096
            else:layout['workers']['schedule_offsets'][0]+=64
            with self.subTest(mode=mode),self.assertRaises(ERRORS):r.compare(self.replay,self.before,new)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--worker',type=Path,required=True);args,remaining=parser.parse_known_args()
    ReplayTests.worker=args.worker;unittest.main(argv=[sys.argv[0],*remaining])
