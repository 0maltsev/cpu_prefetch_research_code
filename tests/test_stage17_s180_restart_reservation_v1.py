"""Real ledger/directory checks for one retained empty reservation exception."""
import contextlib
from pathlib import Path
from dataclasses import asdict
import sys
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_restart_reservation_v1 as retired
import test_stage17_s180_archive_reservation_v1 as fixtures


class RestartReservationTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.ReservationTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        result=self.f.reserve();self.old=self.f.family;self.second='e'*64;self.new='d'*64
        with self.f.store(family_id=self.second) as store:
            primitive=retired.reservation
            store._extension_binding=store.retain_metadata(primitive._names(store)[0],retired.archive.canonical(primitive._extension(store)))
            store._reserving_directory=True
            try:retired.base.ProgramStore.prepare_family(store,store.family_id)
            finally:store._reserving_directory=False
            doc=dict(schema_version=primitive.RESERVATION_SCHEMA,family_id=store.family_id,
                program_scope_sha256=store.scope_sha256,storage_extension=asdict(store._extension_binding),
                family_record=asdict(store.ledger_binding()),evidence_root_binding=primitive._root(store),
                admission_bound=False,execution_authority=False,phase18_authority=False)
            bound=store.retain_metadata(primitive._names(store)[1],retired.archive.canonical(doc))
            second=dict(document=doc,binding=asdict(bound))
        self.third='1'*64
        with self.f.store(family_id=self.third) as store:
            primitive=retired.reservation
            store._extension_binding=store.retain_metadata(primitive._names(store)[0],retired.archive.canonical(primitive._extension(store)))
            store._reserving_directory=True
            try:retired.base.ProgramStore.prepare_family(store,store.family_id)
            finally:store._reserving_directory=False
            doc=dict(schema_version=primitive.RESERVATION_SCHEMA,family_id=store.family_id,
                program_scope_sha256=store.scope_sha256,storage_extension=asdict(store._extension_binding),
                family_record=asdict(store.ledger_binding()),evidence_root_binding=primitive._root(store),
                admission_bound=False,execution_authority=False,phase18_authority=False)
            bound=store.retain_metadata(primitive._names(store)[1],retired.archive.canonical(doc));third=dict(document=doc,binding=asdict(bound))
        self.fourth='2'*64
        with self.f.store(family_id=self.fourth) as store:
            primitive=retired.reservation
            store._extension_binding=store.retain_metadata(primitive._names(store)[0],retired.archive.canonical(primitive._extension(store)))
            store._reserving_directory=True
            try:retired.base.ProgramStore.prepare_family(store,store.family_id)
            finally:store._reserving_directory=False
            doc=dict(schema_version=primitive.RESERVATION_SCHEMA,family_id=store.family_id,
                program_scope_sha256=store.scope_sha256,storage_extension=asdict(store._extension_binding),
                family_record=asdict(store.ledger_binding()),evidence_root_binding=primitive._root(store),
                admission_bound=False,execution_authority=False,phase18_authority=False)
            bound=store.retain_metadata(primitive._names(store)[1],retired.archive.canonical(doc));fourth=dict(document=doc,binding=asdict(bound))
        self.fifth='3'*64
        with self.f.store('4'*64,family_id=self.fifth) as store:
            primitive=retired.reservation
            store._extension_binding=store.retain_metadata(primitive._names(store)[0],retired.archive.canonical(primitive._extension(store)))
            store._reserving_directory=True
            try:retired.base.ProgramStore.prepare_family(store,store.family_id)
            finally:store._reserving_directory=False
            doc=dict(schema_version=primitive.RESERVATION_SCHEMA,family_id=store.family_id,
                program_scope_sha256=store.scope_sha256,storage_extension=asdict(store._extension_binding),
                family_record=asdict(store.ledger_binding()),evidence_root_binding=primitive._root(store),
                admission_bound=False,execution_authority=False,phase18_authority=False)
            bound=store.retain_metadata(primitive._names(store)[1],retired.archive.canonical(doc));fifth=dict(document=doc,binding=asdict(bound))
            fifth_admission=store.bind_admission()
        self.before={p:p.read_bytes() for p in self.f.root.rglob('*') if p.is_file()}
        self.stack=contextlib.ExitStack();self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.object(retired,'THIRD_FAMILY',self.third))
        self.stack.enter_context(mock.patch.object(retired,'THIRD_EXTENSION',retired.base.BoundFile(**third['document']['storage_extension'])))
        self.stack.enter_context(mock.patch.object(retired,'THIRD_RECORD',retired.base.BoundFile(**third['document']['family_record'])))
        self.stack.enter_context(mock.patch.object(retired,'THIRD_RESERVATION',retired.base.BoundFile(**third['binding'])))
        self.stack.enter_context(mock.patch.object(retired,'FIFTH_FAMILY',self.fifth))
        self.stack.enter_context(mock.patch.object(retired,'FIFTH_EXTENSION',retired.base.BoundFile(**fifth['document']['storage_extension'])))
        self.stack.enter_context(mock.patch.object(retired,'FIFTH_RECORD',retired.base.BoundFile(**fifth['document']['family_record'])))
        self.stack.enter_context(mock.patch.object(retired,'FIFTH_RESERVATION',retired.base.BoundFile(**fifth['binding'])))
        self.stack.enter_context(mock.patch.object(retired,'FIFTH_ADMISSION',fifth_admission))
        self.stack.enter_context(mock.patch.object(retired,'FIFTH_EXT009_SHA','4'*64))
        self.stack.enter_context(mock.patch.object(retired,'FOURTH_FAMILY',self.fourth))
        self.stack.enter_context(mock.patch.object(retired,'FOURTH_EXTENSION',retired.base.BoundFile(**fourth['document']['storage_extension'])))
        self.stack.enter_context(mock.patch.object(retired,'FOURTH_RECORD',retired.base.BoundFile(**fourth['document']['family_record'])))
        self.stack.enter_context(mock.patch.object(retired,'FOURTH_RESERVATION',retired.base.BoundFile(**fourth['binding'])))
        self.stack.enter_context(mock.patch.object(retired,'OLD_FAMILY',self.old))
        self.stack.enter_context(mock.patch.object(retired,'SECOND_FAMILY',self.second))
        self.stack.enter_context(mock.patch.object(retired,'SECOND_EXTENSION',retired.base.BoundFile(**second['document']['storage_extension'])))
        self.stack.enter_context(mock.patch.object(retired,'SECOND_RECORD',retired.base.BoundFile(**second['document']['family_record'])))
        self.stack.enter_context(mock.patch.object(retired,'SECOND_RESERVATION',retired.base.BoundFile(**second['binding'])))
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
            self.assertEqual(set(store._families),{self.f.prior,self.old,self.second,self.third,self.fourth,self.fifth,self.new})
            with self.assertRaises(retired.base.CustodyError):store.prepare_family(self.new)
        self.assertEqual(self.before,{p:p.read_bytes() for p in self.before})
        with self.store('e'*64) as store:
            store.bind_admission();self.assertEqual(store.prepare_family(self.new),store.working)
            retired.verify_old_empty(store,before_new_family=False)

    def test_repeated_third_and_old_family_reservations_cannot_be_adopted(self):
        self.reserve()
        for family in (self.old,self.second,self.third,self.fourth,self.fifth,self.new,'f'*64):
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
        with retired.base.ProgramStore(self.f.root,scope_sha256=self.f.scope,family_id='a'*64,
                limits=self.f.limits) as store:store.prepare_family('a'*64)
        with self.assertRaisesRegex(retired.base.CustodyError,'later ledger'):self.reserve()

    def test_orphan_new_outputs_remain_preserved(self):
        path=self.f.root/'metadata'/('s180-extension-'+self.new+'.json');path.write_bytes(b'SOFTWARE orphan')
        with self.assertRaisesRegex(retired.base.CustodyError,'orphan'):self.reserve()
        self.assertEqual(path.read_bytes(),b'SOFTWARE orphan')

    def test_extra_s180_family_still_rejects_under_original_api(self):
        with self.store() as store:
            with self.assertRaisesRegex(retired.base.CustodyError,'only one'):store.reserve_family()

    def test_second_retained_data_admission_and_changed_receipts_are_rejected(self):
        directory=self.f.root/'working'/self.second
        p=directory/'preserved-evidence';p.write_bytes(b'SOFTWARE')
        with self.assertRaisesRegex(retired.base.CustodyError,'empty/unadmitted'):self.reserve()
        p.unlink()
        p=self.f.root/'metadata'/retired.SECOND_RESERVATION.file_name;p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaises(retired.base.CustodyError):self.reserve()

    def test_fourth_retained_data_and_receipt_changes_block_before_any_new_family(self):
        p=self.f.root/'working'/self.fourth/'preserved';p.write_bytes(b'SOFTWARE')
        with self.assertRaisesRegex(retired.base.CustodyError,'empty/unadmitted'):self.reserve()
        p.unlink()
        p=self.f.root/'metadata'/retired.FOURTH_RESERVATION.file_name
        p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaises(retired.base.CustodyError):self.reserve()
        self.assertFalse((self.f.root/'working'/self.new).exists())
    def test_preserved_bound_fifth_family_with_attempt_marker_is_never_eligible(self):
        p=self.f.root/'metadata'/retired.parent._attempt_name(self.fifth);p.write_bytes(b'RETAINED ATTEMPT')
        with self.assertRaisesRegex(retired.base.CustodyError,'attempt was already consumed'):self.reserve()
        self.assertEqual(p.read_bytes(),b'RETAINED ATTEMPT')



if __name__=='__main__':unittest.main()
