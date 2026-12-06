"""Exact retained stop and fail-closed restart scope; no stand invocation."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage17_s180_runtime_restart_v4 as restart


class RestartTests(unittest.TestCase):
    def setUp(self):
        self.history=json.loads((ROOT/restart.HISTORY).read_bytes())
        self.unit=copy.deepcopy(self.history['unit'])
        self.observed=copy.deepcopy(self.history['files']['pre-hardware-state.json']['document']['observation'])
        self.boot=self.history['files']['controller-intent.json']['document']['window_binding']['boot_id']

    def assess(self):return restart.assess(self.history,self.unit,self.observed,self.boot)

    def test_exact_178_ack_179_archived_stop_is_eligible_but_has_no_execution_authority(self):
        result=self.assess()
        self.assertEqual(result['status'],'ELIGIBLE_D386_RESTART')
        self.assertFalse(result['execution_authority']);self.assertFalse(result['operational_window_started'])
        self.assertTrue(result['fresh_source_verification_required'])
        self.assertEqual(result['remaining_metadata_ns'],600*10**9)

    def test_changed_unit_boot_controls_qualification_or_stop_cannot_restart(self):
        original=copy.deepcopy(self.history)
        for key,value in (('InvocationID','other'),('NRestarts','1'),('MainPID','123'),('Result','success')):
            with self.subTest(key=key):
                self.unit=dict(original['unit'],**{key:value})
                with self.assertRaises(restart.RestartError):self.assess()
        self.unit=copy.deepcopy(original['unit'])
        self.observed['compaction_value']=0
        with self.assertRaises(restart.RestartError):self.assess()
        self.observed=copy.deepcopy(original['files']['pre-hardware-state.json']['document']['observation'])
        self.boot='different'
        with self.assertRaises(restart.RestartError):self.assess()
        self.boot=original['files']['controller-intent.json']['document']['window_binding']['boot_id']
        for path,key,value in (('source-author/completion.json','original_generation_repeated',True),
                ('q15-qualification/terminal.json','status','STOPPED'),
                ('isolation/s180-restoration.json','errors',['failure'])):
            self.history=copy.deepcopy(original);self.history['files'][path]['document'][key]=value
            with self.subTest(path=path),self.assertRaises(restart.RestartError):self.assess()
        self.history=copy.deepcopy(original)
        terminal=self.history['programme']['metadata'][f's180-launch-terminal-{restart.FAMILY}.json']['document']
        terminal['acknowledged_captures']=179
        with self.assertRaises(restart.RestartError):self.assess()

    def test_approval_keeps_180_settings_total_watchdog_and_no_old_deadline_extension(self):
        receipt=json.loads((ROOT/restart.APPROVAL).read_bytes())
        with mock.patch.object(restart,'_frozen',return_value=receipt):
            self.assertEqual(restart.approval(),restart.APPROVAL_SHA)
        for key,value in (('measurement_captures',179),('capture_watchdog_seconds',300),
                ('prospective_cold_archive_seconds',200),('previous_failed_deadline_extended',True),
                ('source_generation_authorized',True),('automatic_retry',True)):
            with self.subTest(key=key),mock.patch.object(restart,'_frozen',return_value=dict(receipt,**{key:value})), \
                    self.assertRaises(restart.RestartError):restart.approval()

    def test_window_is_once_only_and_cannot_renew_the_stopped_window(self):
        proof=self.assess();now=restart.time.monotonic_ns()
        with mock.patch.object(restart,'_WINDOW_CREATED',False),mock.patch.object(restart.compaction.environment,'_boot',return_value=self.boot):
            window=restart.new_window(proof=proof,started_ns=now)
            self.assertEqual(window['start_monotonic_ns'],now)
            self.assertEqual(window['end_monotonic_ns'],now+86400*10**9)
            with self.assertRaises(restart.RestartError):restart.new_window(proof=proof,started_ns=now)

    def test_bound_metadata_is_rehashed_and_rejects_changed_bytes(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=ROOT/'build') as tmp:
            path=Path(tmp)/'record.json';path.write_bytes(b'{}');s=path.stat()
            row=dict(size_bytes=2,sha256=restart.hashlib.sha256(b'{}').hexdigest(),uid=s.st_uid,gid=s.st_gid)
            self.assertEqual(restart._checked(path,row),b'{}')
            path.write_bytes(b'[]')
            with self.assertRaisesRegex(restart.RestartError,'bytes changed'):restart._checked(path,row)

    def test_full_replay_tip_unknown_activity_adoption_and_pending_custody_block(self):
        from types import SimpleNamespace
        import stage17_formal_archive_custody_v1 as custody
        p=self.history['programme'];sequence=p['ledger_sequence']
        def fixture():
            bindings=[None]*sequence;bindings[-1]=custody.BoundFile(**p['ledger_tip'])
            families={name:dict(storage_extension={}) for name in p['family_ids']}
            families[restart.FAMILY]=p['family_record']
            return SimpleNamespace(_check=lambda:None,_sequence=sequence,_record_bindings=bindings,
                family_id='0'*64,_families=families,_capture_pending=set(),_states={})
        mutations=[lambda s:setattr(s,'_sequence',sequence+1),
            lambda s:s._record_bindings.__setitem__(-1,custody.BoundFile(p['ledger_tip']['file_name'],1,'0'*64)),
            lambda s:setattr(s,'family_id',restart.FAMILY),
            lambda s:s._families.__setitem__('9'*64,dict(storage_extension={})),
            lambda s:s._capture_pending.add(('unexpected','checkpoint')),
            lambda s:s._states.__setitem__('unexpected',dict(kind='PUBLISHED'))]
        for mutate in mutations:
            store=fixture();mutate(store)
            with self.subTest(mutation=mutate),mock.patch.object(restart,'_frozen',return_value=self.history), \
                    self.assertRaises(restart.RestartError):restart.verify_preserved_programme(store)

    def test_historical_scope_uses_original_reader_and_pinned_hash_without_root_report_assumption(self):
        import tempfile
        import stage17_formal_archive_custody_v1 as custody
        with tempfile.TemporaryDirectory(dir=ROOT/'build') as tmp:
            program=Path(tmp)/'program'
            digest=custody.ProgramStore.initialize(program,program_id='software-scope-reader',
                storage_domain_id='software-disk',prospective_admission_sha256='a'*64)
            def inspected(store):
                self.assertEqual(store.scope_sha256,digest)
                self.assertEqual(store._sequence,0)
                self.assertEqual(store._families,{})
                return 'READ_ONLY_SOFTWARE_INSPECTION'
            with mock.patch.object(restart,'PROGRAM_SCOPE_SHA256',digest), \
                    mock.patch.object(restart,'verify_preserved_programme',side_effect=inspected), \
                    mock.patch.object(restart.compaction,'_root_file',side_effect=AssertionError('not a root controller report')):
                self.assertEqual(restart._inspect_preserved_programme(program,restart.time.monotonic_ns()+10**9),
                    'READ_ONLY_SOFTWARE_INSPECTION')
                scope=program/'scope.json';scope.chmod(0o600);scope.write_bytes(scope.read_bytes()+b' ')
                with self.assertRaisesRegex(custody.CustodyError,'program scope changed'):
                    restart._inspect_preserved_programme(program,restart.time.monotonic_ns()+10**9)


if __name__=='__main__':unittest.main()
