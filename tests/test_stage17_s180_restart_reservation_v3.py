"""Seven retained real families plus exactly one exclusive eighth reservation."""
import argparse
from dataclasses import asdict
import hashlib
from pathlib import Path
import resource
import sys
import unittest
from unittest import mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_restart_reservation_v3 as retired
import test_stage17_s180_restart_reservation_v2 as prior_tests


class ReservationTests(unittest.TestCase):
    encoder=None
    def setUp(self):
        self.f=prior_tests.RecoveredReservationTests();self.f.encoder=self.encoder;self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.old=self.f.old;self.seventh=hashlib.sha256(b'SOFTWARE_EMPTY_SEVENTH_FAMILY').hexdigest()
        with self.old.store(family_id=self.seventh) as store:
            primitive=retired.reservation
            store._extension_binding=store.retain_metadata(primitive._names(store)[0],retired.archive.canonical(primitive._extension(store)))
            store._reserving_directory=True
            try:retired.base.ProgramStore.prepare_family(store,self.seventh)
            finally:store._reserving_directory=False
            record=asdict(store.ledger_binding())
            document=dict(schema_version=primitive.RESERVATION_SCHEMA,family_id=self.seventh,
                program_scope_sha256=store.scope_sha256,storage_extension=asdict(store._extension_binding),family_record=record,
                evidence_root_binding=primitive._root(store),admission_bound=False,execution_authority=False,phase18_authority=False)
            store.retain_metadata(primitive._names(store)[1],retired.archive.canonical(document))
            def row(path):
                raw=path.read_bytes();return dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),document=retired.archive.parse_json(raw))
            tip=dict(record,document=row(store.root/'ledger'/record['file_name'])['document'])
            metadata={n:row(store.root/'metadata'/n) for n in primitive._names(store)[:2]}
            self.h=dict(family=self.seventh,programme=dict(ledger_sequence=store._sequence,ledger_tip=tip,metadata=metadata))
        self.stack=self.old.stack
        self.stack.enter_context(mock.patch.object(retired.restart,'FAMILY',self.seventh))
        self.stack.enter_context(mock.patch.object(retired.restart,'approval',return_value='SOFTWARE_APPROVED'))
        real=retired.restart._frozen
        self.stack.enter_context(mock.patch.object(retired.restart,'_frozen',side_effect=lambda path,digest:self.h if path==retired.restart.HISTORY else real(path,digest)))

    def test_eighth_is_fresh_and_every_old_byte_remains_unchanged(self):
        before={p:p.read_bytes() for directory in ('ledger','metadata','working') for p in (self.f.f.root/directory).rglob('*') if p.is_file()}
        with self.old.store() as store:
            proof=retired.verify_old_empty(store);self.assertEqual(len(proof['old_family_ids']),7)
            result=retired.reserve_family(store);self.assertFalse(result['document']['admission_bound'])
            retired.verify_old_empty(store,before_new_family=False)
            with self.assertRaises(retired.base.CustodyError):retired.reserve_family(store)
        self.assertEqual(before,{p:p.read_bytes() for p in before})

    def test_old_seventh_consumption_or_unknown_output_blocks(self):
        directory=self.f.f.root/'working'/self.seventh;(directory/'unknown.json').write_bytes(b'{}')
        with self.old.store() as store,self.assertRaises(retired.base.CustodyError):retired.reserve_family(store)
        self.assertFalse((self.f.f.root/'working'/self.old.new).exists())

    def test_old_seventh_cannot_be_adopted(self):
        with self.old.store(family_id=self.seventh) as store,self.assertRaises(retired.base.CustodyError):retired.reserve_family(store)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--encoder',type=Path,required=True)
    args,rest=parser.parse_known_args();ReservationTests.encoder=args.encoder.resolve()
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,resource.getrlimit(resource.RLIMIT_AS)[1]))
    unittest.main(argv=[sys.argv[0],*rest])
