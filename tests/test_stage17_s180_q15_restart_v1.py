"""D372 eligibility against retained facts and disjoint metadata fixtures."""
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_q15_restart_v1 as restart

REPO=Path(__file__).resolve().parents[1]


class RestartTests(unittest.TestCase):
    def setUp(self):
        self.stack=contextlib.ExitStack();self.addCleanup(self.stack.close)
        details=json.loads((REPO/restart.DETAILS).read_bytes())['documents']
        check=json.loads((REPO/'docs/evidence/stage17/PILOT-D369-STOP-20261125-01/d369-check-20261125.json').read_bytes())
        self.documents={n:copy.deepcopy(v['document']) for n,v in details.items() if n in restart.FILES}
        self.documents.update(check['failures']);self.documents['controller-intent.json']=check['controller_intent']
        self.documents['namespace/source-binding.json']={'software_fixture_only':True}
        self.expected=copy.deepcopy(details['pre-hardware-state.json']['document']['observation'])
        self.historical=json.loads((REPO/restart.HISTORY).read_bytes());self.unit=copy.deepcopy(self.historical['unit'])
        self.prestate=copy.deepcopy(details['pre-hardware-state.json']['document'])
        self.now=restart.OLD_WINDOW['end_monotonic_ns']+123456789
        self.stack.enter_context(mock.patch.object(restart.time,'monotonic_ns',side_effect=lambda:self.now))
        self.stack.enter_context(mock.patch.object(restart.compaction.environment,'_boot',return_value=restart.OLD_WINDOW['boot_id']))
        self.stack.enter_context(mock.patch.object(restart,'_WINDOW_CREATED',False))

    def assess(self,**changes):
        args=dict(documents=self.documents,unit=self.unit,historical_stop_post=self.historical['unit']['ExecStopPost'],
            present_stages=[],observed=self.expected,expected_observation=self.expected,boot_id=restart.OLD_WINDOW['boot_id'])
        args.update(changes);return restart.assess(**args)

    def test_exact_approval_and_historical_hashes_are_readable(self):
        self.assertEqual(restart.approval(),restart.APPROVAL_SHA)
        restart._frozen(restart.HISTORY,restart.HISTORY_SHA)
        restart._frozen(restart.DETAILS,restart.DETAILS_SHA)
        with self.assertRaisesRegex(restart.RestartError,'metadata changed'):restart._frozen(restart.HISTORY,'0'*64)

    def test_eligibility_does_not_start_window_or_reconstruct_owner(self):
        result=self.assess();self.assertFalse(result['operational_window_started'])
        self.assertFalse(result['old_live_owners_reconstructed']);self.assertFalse(restart._WINDOW_CREATED)
        self.assertEqual(result['previous_window_binding'],restart.OLD_WINDOW)
        self.assertEqual(result['remaining_declared_caps_ns'],71281*10**9)

    def test_one_new_window_uses_actual_start_and_original_boot_not_old_deadline(self):
        result=restart.new_window(proof=self.assess(),started_ns=self.now-10**9)
        self.assertEqual(result['start_monotonic_ns'],self.now-10**9)
        self.assertEqual(result['end_monotonic_ns']-result['start_monotonic_ns'],86400*10**9)
        self.assertNotEqual(result['end_monotonic_ns'],restart.OLD_WINDOW['end_monotonic_ns'])
        with self.assertRaisesRegex(restart.RestartError,'already consumed'):
            restart.new_window(proof=self.assess(),started_ns=self.now)

    def test_delayed_future_forged_or_foreign_boot_window_is_rejected(self):
        for started in (self.now+1,self.now-120*10**9-1,True):
            with self.subTest(started=started),self.assertRaises(restart.RestartError):
                restart.new_window(proof=self.assess(),started_ns=started)
        for key,value in [('status','ASSERTED_READY'),('approval_sha256','f'*64),('boot_id','other')]:
            proof=self.assess();proof[key]=value
            with self.subTest(key=key),self.assertRaises(restart.RestartError):restart.new_window(proof=proof,started_ns=self.now)
        self.assertFalse(restart._WINDOW_CREATED)

    def test_live_changed_or_restarted_original_service_is_rejected(self):
        for key,value in [('MainPID','12'),('ControlPID','12'),('NRestarts','1'),('InvocationID','other'),
                ('ActiveState','active'),('NeedDaemonReload','yes'),('Result','success')]:
            unit=dict(self.unit);unit[key]=value
            with self.subTest(key=key),self.assertRaises(restart.RestartError):self.assess(unit=unit)

    def test_failed_stop_post_is_rejected_but_exact_reload_clearing_is_bound_to_durable_success(self):
        for key in ('unit','historical_stop_post'):
            if key=='unit':args={key:dict(self.unit,ExecStopPost=self.unit['ExecStopPost'].replace('status=0','status=1'))}
            else:args={key:self.historical['unit']['ExecStopPost'].replace('status=0','status=1')}
            with self.subTest(key=key),self.assertRaises(restart.RestartError):self.assess(**args)
        command=self.unit['ExecStopPost'].split(' ; start_time=',1)[0]+' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }'
        self.assertTrue(self.assess(unit=dict(self.unit,ExecStopPost=command))['stop_post_status_cleared_by_reload'])

    def test_incomplete_restoration_different_failure_or_later_collection_is_rejected(self):
        for name,key,value in [('controller-failure.json','failure','another failure'),
                ('isolation/s180-restoration.json','errors',['failure']),
                ('q15-qualification/terminal.json','status','Q15_RW_VERIFIED')]:
            docs=copy.deepcopy(self.documents);docs[name][key]=value
            with self.subTest(name=name),self.assertRaises(restart.RestartError):self.assess(documents=docs)
        for name in restart.FORBIDDEN:
            with self.subTest(name=name),self.assertRaises(restart.RestartError):self.assess(present_stages=[name])
        wrong=copy.deepcopy(self.expected);wrong['compaction_value']=0
        with self.assertRaises(restart.RestartError):self.assess(observed=wrong)

    def prepare_disjoint_files(self):
        root=Path(self.stack.enter_context(tempfile.TemporaryDirectory(prefix='s180-q15-restart-',dir=REPO/'build')))
        old=root/'old';old.mkdir();bindings=[]
        for name,document in self.documents.items():
            p=old/name;p.parent.mkdir(parents=True,exist_ok=True);raw=restart.archive.canonical(document)
            if name in restart.RETAINED_REPORTS:raw+=b'\n'
            p.write_bytes(raw)
            if name in restart.RETAINED_REPORTS:p.chmod(0o400)
            bindings.append(dict(path=str(p),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
        raw=restart.archive.canonical(self.prestate);(old/'pre-hardware-state.json').write_bytes(raw)
        prestate=dict(document=self.prestate,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        bank=root/'bank';source=bank/'namespace/sources';source.mkdir(parents=True);(bank/'source-author').mkdir();rows=[]
        for i in range(36):
            record={}
            for kind in ('binary','envelope','derivation'):
                p=source/(str(i)+'-'+kind);p.write_bytes(b'SOFTWARE');record[kind]=dict(path=str(p),size_bytes=8)
            rows.append(dict(record=record))
        raw=restart.archive.canonical(dict(sources=rows));(bank/'source-author/bank.json').write_bytes(raw)
        self.stack.enter_context(mock.patch.object(restart.retained,'ROOT',bank))
        self.stack.enter_context(mock.patch.object(restart.retained,'ORIGINALS',{'source-author/bank.json':(len(raw),hashlib.sha256(raw).hexdigest())}))
        original=restart._frozen
        self.stack.enter_context(mock.patch.object(restart,'_frozen',side_effect=lambda path,digest:
            dict(self.historical,original_documents=bindings) if path==restart.HISTORY else
            dict(documents={'pre-hardware-state.json':prestate}) if path==restart.DETAILS else original(path,digest)))
        self.stack.enter_context(mock.patch.object(restart,'ROOT',old))
        # The single-ID root namespace maps the fixture's actual owner to0;
        # production retains the observed core policy UID1000, mode0400.
        self.stack.enter_context(mock.patch.object(restart,'REPORT_UID',os.getuid()))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_systemctl',side_effect=lambda *args,**kwargs:'\n'.join(k+'='+v for k,v in self.unit.items())))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_pre_hardware_observation',return_value=self.expected))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_ticks',side_effect=FileNotFoundError))
        return old,source

    def test_retained_core_reports_keep_exact_mode_and_single_link(self):
        self.assertEqual(restart.REPORT_UID,1000)
        old,_=self.prepare_disjoint_files();path=old/'isolation/restoration.json'
        self.assertTrue(restart._original_file('isolation/restoration.json',65536))
        path.chmod(0o600)
        with self.assertRaisesRegex(restart.RestartError,'protection differs'):
            restart._original_file('isolation/restoration.json',65536)
        path.chmod(0o400);os.link(path,old/'alias')
        with self.assertRaisesRegex(restart.RestartError,'protection differs'):
            restart._original_file('isolation/restoration.json',65536)

    def test_real_metadata_replay_preserves_all_originals_and_does_not_begin_source_ownership(self):
        old,_=self.prepare_disjoint_files();before={p:p.read_bytes() for p in old.rglob('*') if p.is_file()}
        with mock.patch.object(restart.retained,'own_retained_bank',side_effect=AssertionError('must not start source ownership')):
            result=restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)
        self.assertTrue(result['original_bank_metadata_verified']);self.assertFalse(result['source_provenance_verified'])
        self.assertEqual(result['source_payload_bytes_read'],0);self.assertFalse(restart._WINDOW_CREATED)
        self.assertEqual(before,{p:p.read_bytes() for p in old.rglob('*') if p.is_file()})

    def test_changed_original_receipt_or_bank_extent_cannot_pass(self):
        old,source=self.prepare_disjoint_files();p=old/'controller-failure.json';raw=p.read_bytes();p.write_bytes(raw+b' ')
        with self.assertRaisesRegex(restart.RestartError,'evidence changed'):
            restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)
        p.write_bytes(raw);(source/'0-binary').write_bytes(b'WRONG EXTENT')
        with self.assertRaisesRegex(restart.RestartError,'extent changed'):
            restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)

    def test_live_original_owner_is_rejected_using_integer_proc_start_ticks(self):
        self.prepare_disjoint_files()
        with mock.patch.object(restart.compaction,'_ticks',return_value=int(self.prestate['owner_start_ticks'])):
            with self.assertRaisesRegex(restart.RestartError,'still live'):
                restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)


if __name__=='__main__':unittest.main()
