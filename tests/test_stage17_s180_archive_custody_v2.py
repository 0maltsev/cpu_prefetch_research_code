"""Same public accounting/replay, including S180 additions, with fresh scans."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_archive_custody_v2 as fast
import test_stage17_s180_archive_reservation_v1 as fixtures


class FastCustodyTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.ReservationTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.f.reserve()
        with self.f.store('a'*64) as store:store.bind_admission();store.prepare_family(self.f.family)

    def observe(self,cls):
        with cls(self.f.root,scope_sha256=self.f.scope,family_id=self.f.family,
                ext009_resolution_sha256='a'*64,limits=self.f.limits) as store:
            store.prepare_family(self.f.family)
            return store.physical_accounting(),store._sequence,store._previous,dict(store._families)

    def test_s180_native_metadata_charges_and_complete_replay_are_identical(self):
        before=self.observe(fast.ProgramStore)
        directory=self.f.root/'working'/self.f.family
        for name in ('s180-session-entry.json','s180-session-result.json','s180-e0-attempt.json'):
            (directory/name).write_bytes(b'x'*65536)
        original=self.observe(fast.original.ProgramStore);accelerated=self.observe(fast.ProgramStore)
        self.assertEqual(original,accelerated)
        self.assertGreaterEqual(accelerated[0].quota_bytes-before[0].quota_bytes,3*65536)

    def test_every_call_observes_new_allocations_and_preserves_hardlink_accounting(self):
        before=self.observe(fast.ProgramStore)[0]
        p=self.f.root/'archives'/'new.cpfa';p.write_bytes(b'x'*65536)
        (p.parent/'same-inode.cpfa').hardlink_to(p)
        observed=self.observe(fast.ProgramStore)[0]
        self.assertEqual(observed,self.observe(fast.original.ProgramStore)[0])
        self.assertGreaterEqual(observed.quota_bytes-before.quota_bytes,65536)
        self.assertLess(observed.quota_bytes-before.quota_bytes,2*65536)

    def test_new_symlink_is_rejected_by_both_fresh_inventory_paths(self):
        self.observe(fast.ProgramStore)
        (self.f.root/'metadata'/'bad.json').symlink_to(self.f.root/'scope.json')
        for cls in (fast.ProgramStore,fast.original.ProgramStore):
            with self.subTest(cls=cls),self.assertRaises(fast.original.base.CustodyError):
                self.observe(cls)


if __name__=='__main__':unittest.main()
