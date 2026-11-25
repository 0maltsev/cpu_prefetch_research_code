"""Real ledger/directory checks for one retained empty reservation exception."""
import contextlib
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_restart_reservation_v1 as retired
import test_stage17_s180_archive_reservation_v1 as fixtures


class RestartReservationTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.ReservationTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        result=self.f.reserve();self.old=self.f.family;self.new='d'*64
        self.before={p:p.read_bytes() for p in self.f.root.rglob('*') if p.is_file()}
        self.stack=contextlib.ExitStack();self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.object(retired,'OLD_FAMILY',self.old))
        self.stack.enter_context(mock.patch.object(retired,'OLD_EXTENSION',retired.base.BoundFile(**result['document']['storage_extension'])))
        self.stack.enter_context(mock.patch.object(retired,'OLD_RECORD',retired.base.BoundFile(**result['document']['family_record'])))
        self.stack.enter_context(mock.patch.object(retired,'OLD_RESERVATION',retired.base.BoundFile(**result['binding'])))

    def store(self,ext009=None,**changes):return self.f.store(ext009,family_id=changes.get('family_id',self.new))

    def reserve(self):
        with self.store() as store:return retired.reserve_family(store)

    def test_one_fresh_reservation_preserves_original_bytes_and_quotas_without_capture_authority(self):
        with self.store() as store:
            proof=retired.verify_old_empty(store);self.assertTrue(proof['old_directory_empty'])
            result=retired.reserve_family(store)
            self.assertFalse(result['document']['admission_bound'])
            self.assertFalse(result['document']['execution_authority'])
            self.assertEqual(store.scope['shared_program_quota_bytes'],6000000000000)
            self.assertEqual(set(store._families),{self.f.prior,self.old,self.new})
            with self.assertRaises(retired.base.CustodyError):store.prepare_family(self.new)
        self.assertEqual(self.before,{p:p.read_bytes() for p in self.before})
        with self.store('e'*64) as store:
            store.bind_admission();self.assertEqual(store.prepare_family(self.new),store.working)
            retired.verify_old_empty(store,before_new_family=False)

    def test_repeated_third_and_old_family_reservations_cannot_be_adopted(self):
        self.reserve()
        for family in (self.old,self.new,'f'*64):
            with self.subTest(family=family),self.store(family_id=family) as store:
                before=store._sequence
                with self.assertRaises(retired.base.CustodyError):retired.reserve_family(store)
                self.assertEqual(store._sequence,before)

    def test_old_data_or_admission_is_never_ignored(self):
        path=self.f.root/'working'/self.old/'old-attempt';path.write_bytes(b'SOFTWARE')
        with self.assertRaisesRegex(retired.base.CustodyError,'empty/unadmitted'):self.reserve()
        path.unlink()
        with self.f.store('e'*64) as store:store.bind_admission()
        with self.assertRaisesRegex(retired.base.CustodyError,'empty/unadmitted'):self.reserve()

    def test_old_receipt_changes_are_rejected_before_new_metadata(self):
        path=self.f.root/'metadata'/retired.OLD_RESERVATION.file_name;path.write_bytes(path.read_bytes()+b' ')
        with self.assertRaises(retired.base.CustodyError):self.reserve()
        self.assertFalse((self.f.root/'metadata'/('s180-extension-'+self.new+'.json')).exists())

    def test_missing_old_family_or_later_ledger_activity_is_rejected(self):
        with mock.patch.object(retired,'OLD_FAMILY','f'*64):
            with self.assertRaisesRegex(retired.base.CustodyError,'exact old'):self.reserve()
        with retired.base.ProgramStore(self.f.root,scope_sha256=self.f.scope,family_id='e'*64,
                limits=self.f.limits) as store:store.prepare_family('e'*64)
        with self.assertRaisesRegex(retired.base.CustodyError,'later ledger'):self.reserve()

    def test_orphan_new_outputs_remain_preserved(self):
        path=self.f.root/'metadata'/('s180-extension-'+self.new+'.json');path.write_bytes(b'SOFTWARE orphan')
        with self.assertRaisesRegex(retired.base.CustodyError,'orphan'):self.reserve()
        self.assertEqual(path.read_bytes(),b'SOFTWARE orphan')

    def test_extra_s180_family_still_rejects_under_original_api(self):
        with self.store() as store:
            with self.assertRaisesRegex(retired.base.CustodyError,'only one'):store.reserve_family()


if __name__=='__main__':unittest.main()
