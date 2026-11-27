"""D385 eligibility uses real retained metadata, no live owner reconstruction."""
import copy
import json
from pathlib import Path
import sys
import time
import unittest
from unittest import mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_runtime_restart_v3 as restart


class RestartTests(unittest.TestCase):
    def setUp(self):
        self.h=json.loads((Path(__file__).resolve().parents[1]/restart.HISTORY).read_bytes())
        self.unit=copy.deepcopy(self.h['unit'])
        self.observation=copy.deepcopy(self.h['files']['pre-hardware-state.json']['document']['observation'])
        self.boot=self.h['files']['controller-intent.json']['document']['window_binding']['boot_id']

    def assess(self):return restart.assess(self.h,self.unit,self.observation,self.boot)

    def test_actual_stopped_metadata_requires_fresh_qualification_without_measurement_credit(self):
        proof=self.assess();self.assertEqual(proof['status'],'ELIGIBLE_D385_RESTART')
        self.assertTrue(proof['fresh_source_verification_required']);self.assertFalse(proof['execution_authority'])
        self.assertFalse(proof['operational_window_started']);self.assertFalse(proof['old_live_owners_reconstructed'])

    def test_live_changed_restarted_or_unsuccessfully_restored_invocation_rejected(self):
        original=copy.deepcopy(self.unit)
        for k,v in (('MainPID','55'),('NRestarts','1'),('InvocationID','changed'),('ActiveState','active'),('ExecStopPost','failed')):
            self.unit=dict(original,**{k:v})
            with self.subTest(k=k),self.assertRaises(restart.RestartError):self.assess()
        self.unit=original;self.observation['compaction_value']=100
        with self.assertRaises(restart.RestartError):self.assess()

    def test_different_qualification_or_cleanup_failure_is_not_adopted(self):
        original=copy.deepcopy(self.h)
        for changes in ({'read_result':{}},{'failure':'different'},{'status':'Q15_RW_VERIFIED'},
                {'console_hex':b'different rejection'.hex()},{'automatic_retries':1}):
            self.h=copy.deepcopy(original);self.h['qualified_files']['q15-qualification/terminal.json']['document'].update(changes)
            with self.subTest(changes=changes),self.assertRaises(restart.RestartError):self.assess()
        self.h=copy.deepcopy(original);self.h['qualified_files']['q15-qualification/terminal.json']['document']['cleanup']['returncode']=0
        with self.assertRaises(restart.RestartError):self.assess()

    def test_known_seventh_link_only_extends_the_exact_recovered_prefix(self):
        def frozen(path,digest):return json.loads((Path(__file__).resolve().parents[1]/path).read_bytes())
        with mock.patch.object(restart,'_frozen',side_effect=frozen):
            result=restart.recovered_history(self.h)
            self.assertEqual(result['programme']['ledger_sequence'],79951)
            self.assertIn('0000000000079950.json',result['programme']['ledger_records'])
            self.h['programme']['ledger_tip']['document']['previous_sha256']='0'*64
            with self.assertRaises(restart.RestartError):restart.recovered_history(self.h)

    def test_one_new_window_and_no_changed_boot_or_stale_start(self):
        proof=self.assess()
        with mock.patch.object(restart,'_WINDOW_CREATED',False),mock.patch.object(restart.compaction.environment,'_boot',return_value=self.boot):
            start=time.monotonic_ns();window=restart.new_window(proof=proof,started_ns=start)
            self.assertEqual(window['end_monotonic_ns']-window['start_monotonic_ns'],86400*10**9)
            with self.assertRaises(restart.RestartError):restart.new_window(proof=proof,started_ns=start)
        with mock.patch.object(restart,'_WINDOW_CREATED',False),mock.patch.object(restart.compaction.environment,'_boot',return_value=self.boot):
            with self.assertRaises(restart.RestartError):restart.new_window(proof=proof,started_ns=time.monotonic_ns()-121*10**9)


if __name__=='__main__':unittest.main()
