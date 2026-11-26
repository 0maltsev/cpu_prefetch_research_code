"""D384 eligibility is evidence, never reconstructed execution permission."""
import contextlib
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_runtime_restart_v2 as restart

ROOT = Path(__file__).resolve().parents[1]


class RestartTests(unittest.TestCase):
    def setUp(self):
        self.h = restart._frozen(restart.HISTORY, restart.HISTORY_SHA)
        self.documents = {k: copy.deepcopy(v['document']) for k,v in self.h['files'].items()}

    def assess(self, **changes):
        args = dict(documents=self.documents, unit=self.h['unit'],
            historical_stop_post=self.h['unit']['ExecStopPost'], present_stages=[],
            observed=self.documents['pre-hardware-state.json']['observation'], boot_id=restart.OLD_WINDOW['boot_id'])
        args.update(changes)
        return restart.assess(**args)

    def test_exact_recovered_original_is_eligibility_only(self):
        self.assertEqual(restart.approval(), restart.APPROVAL_SHA)
        proof = self.assess()
        self.assertEqual(proof['status'], 'ELIGIBLE_D384_RESTART')
        self.assertFalse(proof['old_live_owners_reconstructed'])
        self.assertFalse(proof['operational_window_started'])
        self.assertFalse(proof['execution_authority'])

    def test_live_changed_or_restarted_original_cannot_qualify(self):
        for key,value in [('MainPID','1'),('ControlPID','1'),('NRestarts','1'),('InvocationID','other'),
                ('ActiveState','active'),('Result','success')]:
            with self.subTest(key=key), self.assertRaises(restart.RestartError):
                self.assess(unit={**self.h['unit'],key:value})

    def test_recovery_cannot_assert_ack_credit_or_replace_failure(self):
        for name,key,value in [('d384-custody-recovery-1/completion.json','native_acknowledgements',1),
                ('d384-custody-recovery-1/completion.json','measurement_captures_added',1),
                ('d384-custody-recovery-1/completion.json','original_terminal_unchanged',False),
                ('controller-failure.json','failure','other'),
                ('q15-qualification/terminal.json','failure','other')]:
            with self.subTest(name=name,key=key), self.assertRaises(restart.RestartError):
                documents=copy.deepcopy(self.documents);documents[name][key]=value
                self.assess(documents=documents)

    def test_unknown_later_stage_or_changed_controls_block(self):
        for name in restart.FORBIDDEN:
            with self.subTest(name=name), self.assertRaises(restart.RestartError):
                self.assess(present_stages=[name])
        observed=copy.deepcopy(self.documents['pre-hardware-state.json']['observation'])
        observed['compaction_value']=0
        with self.assertRaises(restart.RestartError):self.assess(observed=observed)

    def test_exactly_one_fresh_absolute_window(self):
        now=restart.OLD_WINDOW['end_monotonic_ns']+10**9
        with mock.patch.object(restart.time,'monotonic_ns',return_value=now), mock.patch.object(
                restart.compaction.environment,'_boot',return_value=restart.OLD_WINDOW['boot_id']), mock.patch.object(
                restart,'_WINDOW_CREATED',False):
            window=restart.new_window(proof=self.assess(),started_ns=now)
            self.assertEqual(window['end_monotonic_ns']-window['start_monotonic_ns'],86400*10**9)
            with self.assertRaisesRegex(restart.RestartError,'already consumed'):
                restart.new_window(proof=self.assess(),started_ns=now)

    def filesystem(self):
        stack=contextlib.ExitStack();self.addCleanup(stack.close)
        root=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='s180-recovered-guard-',dir=ROOT/'build')))
        h=copy.deepcopy(self.h);programme=h['programme']
        for folder,key in (('ledger','ledger_records'),('metadata','metadata'),('working/'+restart.FAMILY,'working_files')):
            directory=root/folder;directory.mkdir(parents=True)
            for name,row in programme[key].items():
                raw=restart.archive.canonical(row['document'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(),row['sha256'])
                (directory/name).write_bytes(raw)
        (root/'archives').mkdir()
        for row in programme['archive_epochs']:
            path=root/'archives'/Path(row['path']).name
            with path.open('xb') as stream:stream.truncate(row['size_bytes'])
            path.chmod(row['mode']);st=path.stat();row.update(path=str(path),device=st.st_dev,inode=st.st_ino,
                mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns,uid=st.st_uid,gid=st.st_gid)
        # A bounded fixture prefix retains all exact selected bytes; the
        # production guard separately pins its full 79,950-file count.
        programme['ledger_sequence']=len(programme['ledger_records'])
        stack.enter_context(mock.patch.object(restart,'ADMISSION_PATH',root/'metadata'/'admission.json'))
        return root,h

    def test_real_selected_bytes_and_epochs_preserved_then_mutation_rejected(self):
        root,h=self.filesystem()
        proof=restart.verify_recovered_programme(h)
        self.assertTrue(proof['old_attempt_preserved'])
        self.assertEqual(proof['measurement_credit'],0)
        p=root/'metadata'/('s180-parent-attempt-'+restart.FAMILY+'.json')
        p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaisesRegex(restart.RestartError,'original changed'):
            restart.verify_recovered_programme(h)

    def test_unknown_ledger_growth_and_archive_epoch_change_reject(self):
        root,h=self.filesystem();p=root/'ledger'/'0000000000079950.json';p.write_bytes(b'{}')
        with self.assertRaisesRegex(restart.RestartError,'later ledger activity'):
            restart.verify_recovered_programme(h)
        p.unlink();archive=Path(h['programme']['archive_epochs'][0]['path']);archive.chmod(0o400)
        with self.assertRaisesRegex(restart.RestartError,'archive epoch changed'):
            restart.verify_recovered_programme(h)


if __name__ == '__main__':unittest.main()
