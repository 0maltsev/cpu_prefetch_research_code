"""Independent serialized-size and allocation checks; synthetic layout facts only."""
import json
from pathlib import Path
import random
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_control_budget_v1 as budget


def encoded(value):return len(json.dumps(value,separators=(',',':')).encode())


class BudgetTests(unittest.TestCase):
    def test_progressions_match_direct_json_including_digit_transitions(self):
        for start,step,count in ((0,1,0),(0,1,200),(9,1,100),(999,64,100),(2**64-1000,1,1000),(123456789,4096,4097)):
            self.assertEqual(budget.progression_bytes(start,step,count),encoded([start+i*step for i in range(count)]))
        rng=random.Random(397)
        for _ in range(80):
            start=rng.randrange(10**15);step=rng.randrange(1,65537);count=rng.randrange(200)
            self.assertEqual(budget.progression_bytes(start,step,count),encoded([start+i*step for i in range(count)]))

    def test_uniform_signed_status_arrays_match_direct_json(self):
        for value in (-2**63,-999,-1,0,1,2147483647,2**63-1):
            for count in (0,1,9,100):self.assertEqual(budget.uniform_bytes(value,count),encoded([value]*count))

    def test_invalid_integer_types_ranges_and_progression_overflow_fail(self):
        for args in ((True,1,1),(0,0,1),(-1,1,1),(2**64-1,1,2),(0,1,-1),(0,1,1.5)):
            with self.subTest(args=args),self.assertRaises(budget.BudgetError):budget.progression_bytes(*args)
        for value in (True,-2**63-1,2**63,None):
            with self.assertRaises(budget.BudgetError):budget.uniform_bytes(value,3)

    def test_full_layout_matches_explicit_snapshot_construction_and_block_slack(self):
        regions=[64*(i+1) for i in range(9)];during=[1]*9
        out=budget.residency_bounds(regions,64,during)
        counts=[n for _ in range(2) for moment in range(3) for n in (during if moment==1 else [s//64 for s in regions])]
        actual=sum(encoded([10_000+i*64 for i in range(n)])+encoded([1]*n) for n in counts)
        self.assertEqual(out['queried_page_pairs'],sum(counts))
        self.assertLessEqual(out['array_json_lower_bound_bytes'],actual)
        self.assertGreaterEqual(out['array_json_upper_bound_bytes'],actual)
        self.assertEqual(out['packed_heap_bytes_required'],sum(2*((n+8191)//8192)*8192*8 for n in counts))
        self.assertIsNone(out['total_control_upper_bound_bytes'])

    def test_raw_floor_detects_legacy_limits_without_guessing_other_metadata(self):
        phases=[dict(producer_rows=1_000_000,consumer_rows=1_000_000,producer_row_bytes=168,consumer_row_bytes=128),
                dict(producer_rows=500_000_000,consumer_rows=500_000_000,producer_row_bytes=168,consumer_row_bytes=128)]
        out=budget.raw_buffer_floor(phases,4096,control_limit_bytes=256*1024**2,packed_limit_bytes=256*1024**2)
        self.assertEqual(out['raw_buffer_bytes'],501_000_000*296)
        self.assertTrue(out['control_extent_provably_exceeds_limit'])
        self.assertTrue(out['packed_heap_provably_exceeds_limit'])
        self.assertIsNone(out['total_capture_memory_upper_bound_bytes'])
        self.assertFalse(out['execution_authority'])

    def test_raw_floor_remains_a_lower_bound_for_full_requested_layout(self):
        phases=[dict(producer_rows=10,consumer_rows=10,producer_row_bytes=128,consumer_row_bytes=88)]*2
        raw=budget.raw_buffer_floor(phases,4096,control_limit_bytes=10**9,packed_limit_bytes=10**9)
        full=budget.residency_bounds([4096,8192,8192]+[4096]*6,4096,[1]*9)
        self.assertLessEqual(raw['packed_heap_lower_bound_bytes'],full['packed_heap_bytes_required'])
        self.assertLessEqual(raw['array_json_lower_bound_bytes'],full['array_json_lower_bound_bytes'])
        self.assertFalse(raw['control_extent_provably_exceeds_limit'])
        # Each owner has its own mapping: tiny arrays still require two pages,
        # even when their combined byte extent would fit on a single page.
        tiny=[dict(producer_rows=1,consumer_rows=1,producer_row_bytes=8,consumer_row_bytes=8)]*2
        separate=budget.raw_buffer_floor(tiny,4096,control_limit_bytes=10**9,packed_limit_bytes=10**9)
        self.assertEqual(separate['raw_mapping_pages_lower_bound'],2)
        self.assertEqual(separate['array_json_lower_bound_bytes'],32)
        self.assertEqual(separate['packed_heap_lower_bound_bytes'],128)

    def test_incomplete_or_inconsistent_region_and_phase_inputs_fail(self):
        for regions,page,during in (([4096]*8,4096,[1]*9),([4097]*9,4096,[1]*9),([4096]*9,4096,[2]*9),([4096]*9,0,[1]*9),([4096]*9,4096,[0]*9)):
            with self.assertRaises(budget.BudgetError):budget.residency_bounds(regions,page,during)
        with self.assertRaises(budget.BudgetError):budget.raw_buffer_floor([],4096,control_limit_bytes=10,packed_limit_bytes=10)


if __name__=='__main__':unittest.main()
