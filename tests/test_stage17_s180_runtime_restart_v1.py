"""D381 exact restored admission-deadline and one-window software regressions."""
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
import stage17_s180_runtime_restart_v1 as restart

REPO=Path(__file__).resolve().parents[1]


class RestartTests(unittest.TestCase):
    def setUp(self):
        self.stack=contextlib.ExitStack();self.addCleanup(self.stack.close)
        self.historical=json.loads((REPO/restart.HISTORY).read_bytes())
        self.documents={k:copy.deepcopy(v.get('document','SOFTWARE_SIGNATURE_BYTES')) for k,v in self.historical['files'].items()}
        self.unit=copy.deepcopy(self.historical['unit'])
        self.expected=copy.deepcopy(self.documents['pre-hardware-state.json']['observation'])
        self.now=restart.OLD_WINDOW['end_monotonic_ns']+123456789
        self.stack.enter_context(mock.patch.object(restart.time,'monotonic_ns',side_effect=lambda:self.now))
        self.stack.enter_context(mock.patch.object(restart.compaction.environment,'_boot',return_value=restart.OLD_WINDOW['boot_id']))
        self.stack.enter_context(mock.patch.object(restart,'_WINDOW_CREATED',False))

    def assess(self,**changes):
        args=dict(documents=self.documents,unit=self.unit,historical_stop_post=self.historical['unit']['ExecStopPost'],
            present_stages=[],observed=self.expected,boot_id=restart.OLD_WINDOW['boot_id']);args.update(changes)
        return restart.assess(**args)

    def test_exact_owner_approval_and_original_inspection_are_hash_bound(self):
        self.assertEqual(restart.approval(),restart.APPROVAL_SHA)
        restart._frozen(restart.HISTORY,restart.HISTORY_SHA)
        with self.assertRaisesRegex(restart.RestartError,'metadata changed'):restart._frozen(restart.HISTORY,'0'*64)

    def test_verified_restoration_is_eligibility_only_not_a_window_or_owner(self):
        proof=self.assess();self.assertFalse(proof['operational_window_started'])
        self.assertFalse(proof['old_live_owners_reconstructed']);self.assertTrue(proof['old_restoration_verified'])
        self.assertEqual(proof['previous_window_binding'],restart.OLD_WINDOW);self.assertFalse(restart._WINDOW_CREATED)
        self.assertEqual(proof['remaining_declared_caps_ns'],71281*10**9)

    def test_one_new_window_uses_actual_start_not_the_old_deadline(self):
        result=restart.new_window(proof=self.assess(),started_ns=self.now-10**9)
        self.assertEqual(result['start_monotonic_ns'],self.now-10**9)
        self.assertEqual(result['end_monotonic_ns']-result['start_monotonic_ns'],86400*10**9)
        self.assertNotEqual(result['end_monotonic_ns'],restart.OLD_WINDOW['end_monotonic_ns'])
        with self.assertRaisesRegex(restart.RestartError,'already consumed'):
            restart.new_window(proof=self.assess(),started_ns=self.now)

    def test_wrong_or_expired_start_proof_cannot_create_window(self):
        for start in (self.now+1,self.now-120*10**9-1,True):
            with self.subTest(start=start),self.assertRaises(restart.RestartError):restart.new_window(proof=self.assess(),started_ns=start)
        for key,value in [('status','ASSERTED_READY'),('approval_sha256','f'*64),('boot_id','other')]:
            proof=self.assess();proof[key]=value
            with self.subTest(key=key),self.assertRaises(restart.RestartError):restart.new_window(proof=proof,started_ns=self.now)
        self.assertFalse(restart._WINDOW_CREATED)

    def test_live_changed_restarted_or_other_old_invocation_is_rejected(self):
        for key,value in [('MainPID','12'),('ControlPID','12'),('NRestarts','1'),('InvocationID','other'),
                ('ActiveState','active'),('NeedDaemonReload','yes'),('Result','success')]:
            unit=dict(self.unit);unit[key]=value
            with self.subTest(key=key),self.assertRaises(restart.RestartError):self.assess(unit=unit)

    def test_stop_post_requires_original_durable_success_even_after_reload(self):
        for key in ('unit','historical_stop_post'):
            args={key:dict(self.unit,ExecStopPost=self.unit['ExecStopPost'].replace('status=0','status=1'))} if key=='unit' else {
                key:self.historical['unit']['ExecStopPost'].replace('status=0','status=1')}
            with self.subTest(key=key),self.assertRaises(restart.RestartError):self.assess(**args)
        cleared=self.unit['ExecStopPost'].split(' ; start_time=',1)[0]+' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }'
        self.assertTrue(self.assess(unit=dict(self.unit,ExecStopPost=cleared))['stop_post_status_cleared_by_reload'])

    def test_other_failure_unverified_abort_changed_controls_or_later_stage_is_rejected(self):
        for name,key,value in [('controller-failure.json','failure','other'),('source-author/completion.json','independent_generation_verification_passes',0),
                ('clock-qualification/completion.json','clock_pairs_qualified',False),
                ('isolation/s180-restoration.json','compaction_restoration_verified',False),('namespace/failure.json','status','READY')]:
            docs=copy.deepcopy(self.documents);docs[name][key]=value
            with self.subTest(name=name,key=key),self.assertRaises(restart.RestartError):self.assess(documents=docs)
        for name in restart.FORBIDDEN:
            with self.subTest(stage=name),self.assertRaises(restart.RestartError):self.assess(present_stages=[name])
        observed=copy.deepcopy(self.expected);observed['compaction_value']=0
        with self.assertRaises(restart.RestartError):self.assess(observed=observed)

    def prepare_files(self):
        root=Path(self.stack.enter_context(tempfile.TemporaryDirectory(prefix='s180-history-restart-',dir=REPO/'build')))
        old=root/'old';old.mkdir();bindings={}
        owner=b'SOFTWARE';self.stack.enter_context(mock.patch.object(restart,'OWNER',(len(owner),hashlib.sha256(owner).hexdigest())))
        self.documents['compaction/normal-platform.json']['owner_sha256']=hashlib.sha256(owner).hexdigest()
        pairs=[]
        for pair in ('near','far'):
            for name in ('result.json','clock-raw.json'):
                path=old/'clock-qualification'/pair/name;path.parent.mkdir(parents=True,exist_ok=True)
                raw=b'{"software_fixture_only":true}';path.write_bytes(raw)
                pairs.append(dict(path=str(path),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
        self.documents['clock-qualification/completion.json']['pair_results']=pairs
        for name,doc in self.documents.items():
            path=old/name;path.parent.mkdir(parents=True,exist_ok=True);raw=restart.archive.canonical(doc);path.write_bytes(raw)
            bindings[name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),document=doc,
                uid=path.stat().st_uid,gid=path.stat().st_gid,mode=path.stat().st_mode&0o777)
        (old/'compaction/owner.json').write_bytes(owner)
        self.assertEqual(bindings['pre-hardware-state.json']['sha256'],self.documents['hardware-preparation-intent.json']['original_pre_hardware_sha256'])
        qualified={}
        for name in self.historical['qualified_files']:
            path=old/name;path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(b'SOFTWARE')
            raw=path.read_bytes();qualified[name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        admission=root/'old-admission.json';admission.write_bytes(restart.archive.canonical(self.historical['admission']['document']))
        self.stack.enter_context(mock.patch.object(restart,'ADMISSION_PATH',admission))
        # Synthetic record bytes differ from the production receipt; bind the
        # isolated software admission to that exact synthetic EXT009 record.
        doc=restart.archive.parse_json(admission.read_bytes());doc['ext009_resolution_sha256']=bindings['scoped-journal/record-009.json']['sha256']
        admission.write_bytes(restart.archive.canonical(doc));admission_row=dict(self.historical['admission'],
            size_bytes=admission.stat().st_size,sha256=hashlib.sha256(admission.read_bytes()).hexdigest())
        bank=root/'bank';source=bank/'namespace/sources';source.mkdir(parents=True);(bank/'source-author').mkdir();rows=[]
        for i in range(36):
            record={}
            for kind in ('binary','envelope','derivation'):
                path=source/(str(i)+'-'+kind);path.write_bytes(b'SOFTWARE');record[kind]=dict(path=str(path),size_bytes=8)
            rows.append(dict(record=record))
        raw=restart.archive.canonical(dict(sources=rows));(bank/'source-author/bank.json').write_bytes(raw)
        self.stack.enter_context(mock.patch.object(restart.retained,'ROOT',bank))
        self.stack.enter_context(mock.patch.object(restart.retained,'ORIGINALS',{'source-author/bank.json':(len(raw),hashlib.sha256(raw).hexdigest())}))
        original=restart._frozen
        self.stack.enter_context(mock.patch.object(restart,'_frozen',side_effect=lambda p,d:dict(self.historical,files=bindings,qualified_files=qualified,admission=admission_row)
            if p==restart.HISTORY else original(p,d)))
        self.stack.enter_context(mock.patch.object(restart,'ROOT',old))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_systemctl',side_effect=lambda *args,**kw:'\n'.join(k+'='+v for k,v in self.unit.items())))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_pre_hardware_observation',return_value=self.expected))
        self.stack.enter_context(mock.patch.object(restart.compaction,'_ticks',side_effect=FileNotFoundError))
        return old,source

    def test_completed_plan_support_cannot_mask_resource_admission_or_a_different_image(self):
        for mutate in (
                lambda p:p.update(scoped_ext008_semantics_verified=False),
                lambda p:p.update(full_programme_resource_admission=True),
                lambda p:p['runtime_identity_bridge'].update(same_image_verified=False),
                lambda p:p['runtime_identity_bridge']['pilot_runtime_binding'].update(sha256='f'*64)):
            docs=copy.deepcopy(self.documents);mutate(docs['plan-admission/plan-evidence.json'])
            with self.assertRaisesRegex(restart.RestartError,'completed plan bridge'):
                self.assess(documents=docs)

    def test_extra_plan_support_file_is_not_accepted_as_old_verified_evidence(self):
        old,_=self.prepare_files();(old/'plan-admission/unbound.json').write_bytes(b'{}')
        with self.assertRaisesRegex(restart.RestartError,'plan-support inventory'):
            restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)

    def test_actual_metadata_replay_preserves_originals_and_constructs_no_source_owner(self):
        old,_=self.prepare_files();before={p:p.read_bytes() for p in old.rglob('*') if p.is_file()}
        with mock.patch.object(restart.retained,'own_retained_bank',side_effect=AssertionError('no early source owner')):
            proof=restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)
        self.assertTrue(proof['original_bank_metadata_verified']);self.assertFalse(proof['source_provenance_verified'])
        self.assertEqual(proof['source_payload_bytes_read'],0);self.assertFalse(restart._WINDOW_CREATED)
        self.assertEqual(before,{p:p.read_bytes() for p in before})

    def test_changed_old_receipt_or_bank_extent_is_rejected(self):
        old,source=self.prepare_files();path=old/'controller-failure.json';raw=path.read_bytes();path.write_bytes(raw+b' ')
        with self.assertRaisesRegex(restart.RestartError,'evidence changed'):restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)
        path.write_bytes(raw);(source/'0-binary').write_bytes(b'WRONG EXTENT')
        with self.assertRaisesRegex(restart.RestartError,'extent changed'):restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)

    def test_integer_proc_identity_rejects_a_live_original_owner(self):
        self.prepare_files();ticks=int(self.documents['pre-hardware-state.json']['owner_start_ticks'])
        with mock.patch.object(restart.compaction,'_ticks',return_value=ticks):
            with self.assertRaisesRegex(restart.RestartError,'still live'):
                restart.verify_previous(hardware_prestate=[],deadline_ns=self.now+30*10**9)


if __name__=='__main__':unittest.main()
