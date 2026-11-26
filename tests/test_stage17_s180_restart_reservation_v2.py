"""Real six-family store/custody and exclusive seventh-family reservation."""
import argparse
from dataclasses import asdict
import hashlib
from pathlib import Path
import resource
import sys
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_restart_reservation_v2 as retired
import test_stage17_s180_restart_reservation_v1 as old_tests
import test_stage17_s180_archive_broker_v1 as codec_tests


class RecoveredReservationTests(unittest.TestCase):
    encoder=None

    def setUp(self):
        self.old=old_tests.RestartReservationTests();self.old.setUp();self.addCleanup(self.old.doCleanups)
        self.f=codec_tests.S180BrokerTests();self.f.encoder=self.encoder;self.f.setUp();self.addCleanup(self.f.doCleanups)
        f=self.f;originals=dict(f.originals)
        f.root=self.old.f.root;f.scope=self.old.f.scope
        f.request['plan']['storage'].update(program_scope_sha256=f.scope,program_id='synthetic-program')
        f.family=hashlib.sha256(retired.archive.canonical(f.request['plan'])).hexdigest()
        f.working=f.root/'working'/f.family;f.document.update(plan_sha256=f.family,program_scope_sha256=f.scope)
        with f.store() as store:
            primitive=retired.reservation
            store._extension_binding=store.retain_metadata(primitive._names(store)[0],retired.archive.canonical(primitive._extension(store)))
            store._reserving_directory=True
            try:retired.base.ProgramStore.prepare_family(store,f.family)
            finally:store._reserving_directory=False
            record=asdict(store.ledger_binding())
            doc=dict(schema_version=primitive.RESERVATION_SCHEMA,family_id=f.family,
                program_scope_sha256=f.scope,storage_extension=asdict(store._extension_binding),
                family_record=record,evidence_root_binding=primitive._root(store),
                admission_bound=False,execution_authority=False,phase18_authority=False)
            store.retain_metadata(primitive._names(store)[1],retired.archive.canonical(doc))
            store.bind_admission();store.prepare_family(f.family)
            for name,raw in originals.items():(f.working/name).write_bytes(raw)
            f.write_checkpoint()
            capture=codec_tests.broker.capture_contract(f.request,0)
            sources,jobs=codec_tests.broker.build_capture_jobs(store=store,action='S180',capture=capture,
                document=f.document,profile=f.profile,storage=f.request['plan']['storage'],
                maximum_capture_bytes=4*1024**2,deadline_ns=f.deadline,verify_quiescence=lambda:None)
            engine=codec_tests.runtime.ColdArchiveRuntime(store,profile=f.profile,limits=f.limits)
            engine.archive_capture(f.checkpoint,sources,jobs,verify_checkpoint=lambda *_:None)
            store.retain_metadata('s180-parent-attempt-'+f.family+'.json',b'{"synthetic_consumed":true}')
            store.retain_metadata('s180-launch-terminal-'+f.family+'.json',retired.archive.canonical(dict(
                status='STOPPED',acknowledged_captures=0,failure='broker cleanup incomplete/descendant/deadline failure',
                automatic_retries=0,quarantined=False,native_pid=1073741824,native_start_ticks=1)))
            for name in ('s180-e0-attempt.json','s180-session-entry.json'):
                (f.working/name).write_bytes(b'{"software_only":true}')
            def row(p):
                raw=p.read_bytes();return dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                    document=retired.archive.parse_json(raw))
            epochs=[]
            for p in (f.root/'archives').iterdir():
                st=p.stat();epochs.append(dict(path=str(p),device=st.st_dev,inode=st.st_ino,size_bytes=st.st_size,
                    mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns,nlink=st.st_nlink,uid=st.st_uid,gid=st.st_gid,mode=st.st_mode&0o777))
            self.h=dict(programme=dict(ledger_records={p.name:row(p) for p in (f.root/'ledger').iterdir()},
                metadata={p.name:row(p) for p in (f.root/'metadata').iterdir()},
                working_files={p.name:row(p) for p in f.working.iterdir()},archive_epochs=epochs,
                ledger_sequence=store._sequence,ledger_tip=asdict(store.ledger_binding()),family_record=store._families[f.family],
                family_states={k:v for k,v in store._states.items() if k.startswith(f.family+':')},
                no_pending_custody=True,all_states_released=True))
        stack=self.old.stack
        stack.enter_context(mock.patch.object(retired,'SIXTH_FAMILY',f.family))
        stack.enter_context(mock.patch.object(retired.restart,'FAMILY',f.family))
        stack.enter_context(mock.patch.object(retired.restart,'ADMISSION_PATH',f.root/'metadata'/'test-admission.json'))
        real=retired.restart._frozen
        stack.enter_context(mock.patch.object(retired.restart,'_frozen',side_effect=lambda path,sha:
            self.h if path==retired.restart.HISTORY else real(path,sha)))

    def test_seventh_family_is_fresh_and_all_six_originals_unchanged(self):
        before={p:p.read_bytes() for directory in ('ledger','metadata','working')
            for p in (self.f.root/directory).rglob('*') if p.is_file()}
        with self.old.store() as store:
            proof=retired.verify_old_empty(store)
            self.assertFalse(proof['old_directory_empty'])
            self.assertTrue(proof['old_attempted_family_preserved'])
            result=retired.reserve_family(store)
            self.assertFalse(result['document']['execution_authority'])
            self.assertFalse(result['document']['admission_bound'])
            retired.verify_old_empty(store,before_new_family=False)
            with self.assertRaises(retired.base.CustodyError):retired.reserve_family(store)
        self.assertEqual(before,{p:p.read_bytes() for p in before})
        with self.old.store('e'*64) as store:
            store.bind_admission();self.assertEqual(store.prepare_family(self.old.new),store.working)

    def test_altered_consumed_marker_blocks_before_new_metadata(self):
        p=self.f.root/'metadata'/('s180-parent-attempt-'+self.f.family+'.json')
        p.write_bytes(p.read_bytes()+b' ')
        with self.old.store() as store,self.assertRaises(retired.restart.RestartError):retired.reserve_family(store)
        self.assertFalse((self.f.root/'metadata'/('s180-extension-'+self.old.new+'.json')).exists())

    def test_unexpected_old_output_or_adoption_is_rejected(self):
        (self.f.working/'unknown.json').write_bytes(b'{}')
        with self.old.store() as store,self.assertRaises(retired.restart.RestartError):retired.reserve_family(store)
        with self.old.store(family_id=self.f.family) as store,self.assertRaises(retired.base.CustodyError):
            retired.reserve_family(store)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--encoder',type=Path,required=True)
    args,rest=parser.parse_known_args();RecoveredReservationTests.encoder=args.encoder.resolve()
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,resource.getrlimit(resource.RLIMIT_AS)[1]))
    unittest.main(argv=[sys.argv[0],*rest])
