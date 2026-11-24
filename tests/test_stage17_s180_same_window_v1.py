"""Real retained receipt/files; explicit systemd/hardware/clock seams only."""
import contextlib
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_same_window_v1 as restart

REPO=Path(__file__).resolve().parents[1]


class RestartTests(unittest.TestCase):
    def setUp(self):
        self.stack=contextlib.ExitStack();self.addCleanup(self.stack.close)
        t=self.stack.enter_context(tempfile.TemporaryDirectory(prefix='s180-same-window-',dir=REPO/'build'))
        self.root=Path(t);self.old=self.root/'old';self.old.mkdir(mode=0o700)
        evidence=REPO/'docs/evidence/stage17/PILOT-D367-CONTINUATION-20261124-01'
        records=json.loads((evidence/'d367-failure-restoration.json').read_bytes())
        self.historical_stop_post=dict(row.split('=',1) for row in records['unit'].splitlines())['ExecStopPost']
        intent=json.loads((evidence/'d367-start-status-3.json').read_bytes())['controller_intent']
        self.documents={n:(intent if n=='controller-intent.json' else records[n]['document']) for n in restart.FILES}
        for n,d in self.documents.items():(self.old/n).write_bytes(restart.archive.canonical(d))
        self.observed=copy.deepcopy(self.documents['pre-hardware-abort.json']['unchanged_original_state'])
        self.unit=dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',Result='exit-code',
            NeedDaemonReload='no',InvocationID='6dafa31c04b8435493d91e73041e5b95',
            ExecStopPost='{ path=/usr/bin/python3.14 ; argv[]=/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-2/stop_post.py ; code=exited ; status=0 }')
        self.now=restart.WINDOW['start_monotonic_ns']+60*10**9
        self.stack.enter_context(mock.patch.object(restart,'ROOT',self.old))
        self.stack.enter_context(mock.patch.object(restart.time,'monotonic_ns',side_effect=lambda:self.now))
        self.stack.enter_context(mock.patch.object(restart.compaction.environment,'_boot',return_value=restart.WINDOW['boot_id']))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_systemctl',side_effect=lambda *a,**kw:
            '\n'.join(k+'='+v for k,v in self.unit.items())))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_pre_hardware_observation',side_effect=lambda *a:
            copy.deepcopy(self.observed)))
        bank_root=self.root/'original-bank';source=bank_root/'namespace/sources';source.mkdir(parents=True,mode=0o700)
        (bank_root/'source-author').mkdir();rows=[]
        for i in range(36):
            record={}
            for kind in ('binary','envelope','derivation'):
                p=source/(str(i)+'-'+kind);p.write_bytes(b'SOFTWARE');record[kind]=dict(path=str(p),size_bytes=8)
            rows.append(dict(record=record))
        raw=restart.archive.canonical(dict(source_count=36,sources=rows));(bank_root/'source-author/bank.json').write_bytes(raw)
        self.stack.enter_context(mock.patch.object(restart.retained,'ROOT',bank_root))
        self.stack.enter_context(mock.patch.object(restart.retained,'ORIGINALS',{
            'source-author/bank.json':(len(raw),hashlib.sha256(raw).hexdigest())}))

    def assess(self,**changes):
        args=dict(documents=self.documents,unit=self.unit,historical_stop_post=self.historical_stop_post,present_stages=[],observed=self.observed,
            boot_id=restart.WINDOW['boot_id'],now_ns=self.now);args.update(changes)
        return restart.assess(**args)

    def verify(self):return restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)

    def test_real_hash_bound_receipts_return_same_window_and_no_owners(self):
        before={p:p.read_bytes() for p in self.old.iterdir()}
        proof=self.verify()
        self.assertEqual(proof['window_binding'],restart.WINDOW)
        self.assertEqual(proof['failed_metadata_charge_ns'],30*10**9)
        self.assertEqual(proof['remaining_metadata_ns'],570*10**9)
        self.assertFalse(proof['old_live_owners_reconstructed']);self.assertFalse(proof['source_provenance_verified'])
        self.assertEqual(proof['source_payload_bytes_read'],0)
        self.assertEqual(before,{p:p.read_bytes() for p in self.old.iterdir()})
        restart.archive.canonical(proof)

    def test_changed_failure_receipt_rejects_before_any_owner(self):
        p=self.old/'controller-failure.json';p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaisesRegex(restart.RestartError,'bytes changed'):self.verify()

    def test_missing_or_replaced_original_file_rejects(self):
        p=self.old/'pre-hardware-abort.json';p.unlink()
        with self.assertRaises(FileNotFoundError):self.verify()

    def test_live_restarted_or_other_old_invocation_rejects(self):
        for k,v in [('MainPID','123'),('ControlPID','123'),('NRestarts','1'),('ActiveState','active'),
                    ('InvocationID','another'),('Result','success')]:
            unit=dict(self.unit);unit[k]=v
            with self.subTest(field=k),self.assertRaises(restart.RestartError):self.assess(unit=unit)

    def test_failed_or_replaced_stop_post_rejects(self):
        for command in (self.unit['ExecStopPost'].replace('status=0','status=1'),
                        self.unit['ExecStopPost'].replace('operator-2','operator-9')):
            with self.assertRaisesRegex(restart.RestartError,'stop-post'):self.assess(unit=dict(self.unit,ExecStopPost=command))

    def test_reload_clears_volatile_status_but_exact_durable_success_is_required(self):
        before=copy.deepcopy(self.unit)
        self.unit['ExecStopPost']=self.historical_stop_post.split(' ; start_time=',1)[0]+' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }'
        proof=self.verify();self.assertTrue(proof['stop_post_status_cleared_by_reload'])
        self.assertTrue(proof['original_stop_post_success_durably_verified'])
        with self.assertRaisesRegex(restart.RestartError,'durable original'):
            self.assess(historical_stop_post=self.historical_stop_post.replace('status=0','status=1'))
        self.unit=before

    def test_later_source_or_hardware_stage_forbids_restart(self):
        for name in restart.FORBIDDEN:
            with self.subTest(stage=name),self.assertRaisesRegex(restart.RestartError,'progressed'):
                self.assess(present_stages=[name])

    def test_changed_original_controls_reject(self):
        bad=copy.deepcopy(self.observed);bad['compaction_value']=0
        with self.assertRaisesRegex(restart.RestartError,'controls differ'):self.assess(observed=bad)

    def test_boot_expiry_and_insufficient_remaining_time_never_reset(self):
        with self.assertRaises(restart.RestartError):self.assess(boot_id='another')
        for now in (restart.WINDOW['start_monotonic_ns']-1,restart.WINDOW['end_monotonic_ns'],
                    restart.WINDOW['end_monotonic_ns']-restart.REMAINING_CAPS_NS):
            with self.subTest(now=now),self.assertRaises(restart.RestartError):self.assess(now_ns=now)

    def test_changed_window_or_unverified_abort_rejects(self):
        bad=copy.deepcopy(self.documents);bad['controller-intent.json']['window_binding']['end_monotonic_ns']+=1
        with self.assertRaisesRegex(restart.RestartError,'window differs'):self.assess(documents=bad)
        bad=copy.deepcopy(self.documents);bad['pre-hardware-abort.json']['original_owner_gone']=False
        with self.assertRaisesRegex(restart.RestartError,'verified pre-hardware'):self.assess(documents=bad)

    def test_original_bank_extent_or_inventory_change_rejects_without_payload_read(self):
        p=restart.retained.ROOT/'namespace/sources/0-binary';p.write_bytes(b'CHANGED EXTENT')
        with self.assertRaisesRegex(restart.RestartError,'extent changed'):self.verify()
        p.write_bytes(b'SOFTWARE');extra=p.parent/'extra';extra.write_bytes(b'SOFTWARE')
        with self.assertRaisesRegex(restart.RestartError,'inventory differs'):self.verify()


if __name__=='__main__':unittest.main()
