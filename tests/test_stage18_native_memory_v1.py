"""Exact-source allocation candidates and phase accounting, no execution."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage18_native_memory_v1 as m


class MemoryTests(unittest.TestCase):
    def fixture(self):
        resources=dict(phase_capacity=[dict(producer_primary_rows=100,consumer_primary_rows=100),dict(producer_primary_rows=200,consumer_primary_rows=200)],other={'queue_capacity':512})
        phases=[dict(offered_count=n,producer_attempt_limit=limit,source_artifact=dict(artifact_id='original-'+str(i),sha256=str(i+1)*64)) for i,(n,limit) in enumerate(((49,100),(101,200)))]
        return resources,phases

    def candidate(self,r,p,**changes):
        args=dict(resources=r,phases=p,run_ids=['warmup-run','measurement-run'],count_basis='EXACT_DECLARED_COUNTS');args.update(changes);return m.exact_capacity_candidate(**args)

    def test_exact_counts_preserve_input_and_every_noncapacity_field(self):
        r,p=self.fixture();before=copy.deepcopy((r,p));out=self.candidate(r,p)
        self.assertEqual((r,p),before);self.assertEqual(out['resources_candidate']['other'],r['other'])
        self.assertEqual(out['resources_candidate']['phase_capacity'],[dict(producer_primary_rows=n,consumer_primary_rows=n) for n in (49,101)])
        for i,row in enumerate(out['phases']):
            self.assertEqual(row['source_artifact'],p[i]['source_artifact']);self.assertEqual(row['declared_offered_count'],p[i]['offered_count'])
        for original,candidate in zip(p,out['phases_candidate'],strict=True):
            self.assertEqual({k:v for k,v in candidate.items() if k!='producer_attempt_limit'}, {k:v for k,v in original.items() if k!='producer_attempt_limit'})
            self.assertEqual(candidate['producer_attempt_limit'],candidate['offered_count'])
        self.assertLess(out['candidate_raw_buffer_bytes'],out['original_raw_buffer_bytes'])
        self.assertFalse(out['execution_authority']);self.assertFalse(out['source_payload_verification_performed'])

    def test_sizes_follow_wire_run_identity_and_full_counts_not_acceptance(self):
        r,p=self.fixture();out=self.candidate(r,p,run_ids=['r','x'*73])
        # Independent length-prefix/padding and wire word count calculation.
        widths=[((4+len(run)+7)//8*8+120,(4+len(run)+7)//8*8+80) for run in ('r','x'*73)]
        self.assertEqual(out['candidate_raw_buffer_bytes'],sum(n*sum(w) for n,w in zip((49,101),widths)))
        self.assertEqual(out['original_raw_buffer_bytes'],sum(n*sum(w) for n,w in zip((100,200),widths)))

    def test_ceiling_basis_missing_binding_bad_count_and_overrun_are_rejected(self):
        r,p=self.fixture()
        with self.assertRaises(m.Error):self.candidate(r,p,count_basis='PROSPECTIVE_COUNT_CEILINGS')
        for bad in (-1,True,1.5,201):
            q=copy.deepcopy(p);q[1]['offered_count']=bad
            with self.subTest(bad=bad),self.assertRaises(m.Error):self.candidate(r,q)
        for binding in (None,{},dict(artifact_id='x',sha256='bad')):
            q=copy.deepcopy(p);q[0]['source_artifact']=binding
            with self.assertRaises(m.Error):self.candidate(r,q)
        q=copy.deepcopy(p);q[0]['producer_attempt_limit']=48
        with self.assertRaises(m.Error):self.candidate(r,q)

    def test_zero_warmup_keeps_positive_native_bound_but_no_source_event(self):
        r,p=self.fixture();p[0]['offered_count']=0
        out=self.candidate(r,p)
        self.assertEqual(out['resources_candidate']['phase_capacity'][0]['producer_primary_rows'],1)
        self.assertEqual(out['phases_candidate'][0]['producer_attempt_limit'],1)
        self.assertEqual(out['phases_candidate'][0]['offered_count'],0)
        p[1]['offered_count']=0
        with self.assertRaises(m.Error):self.candidate(r,p)

    def test_mutually_exclusive_copy_and_control_peaks_are_compared_not_added(self):
        regions=[4096]*9;layout=dict(region_bytes=regions,monitor_bytes=8192,total_mapping_bytes=14*4096)
        out=m.publication_ledger(layout=layout,page_bytes=4096,persistent_shared_bytes=4*4096,retained_source_vector_bytes=100,
            maximum_primary_copy_bytes=500,control_heap_model_bytes=700,sink_retained_payload_bytes=0,external_process_caps_bytes={'parent':1000,'sealed_sources':200})
        base=(14-2+4)*4096+100
        self.assertEqual(out['native_raw_publication_logical_bytes'],base+500)
        self.assertEqual(out['native_control_model_bytes'],base+700)
        self.assertEqual(out['whole_collection_model_bytes'],base+700+1200)
        self.assertFalse(out['whole_resource_profile_qualified'])

    def test_unknown_costs_stay_unknown_and_inconsistent_layout_is_rejected(self):
        args=dict(layout=dict(region_bytes=[4096]*9,monitor_bytes=8192,total_mapping_bytes=14*4096),page_bytes=4096,
            persistent_shared_bytes=8192,retained_source_vector_bytes=0,maximum_primary_copy_bytes=100,
            control_heap_model_bytes=None,sink_retained_payload_bytes=None,external_process_caps_bytes={})
        out=m.publication_ledger(**args);self.assertIsNone(out['whole_collection_model_bytes']);self.assertIsNone(out['whole_memory_upper_bound_bytes'])
        args['layout']['total_mapping_bytes']+=1
        with self.assertRaises(m.Error):m.publication_ledger(**args)


if __name__=='__main__':unittest.main()
