"""Real metadata files; synthetic scientific values grant no experiment authority."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import stage18_pilot_audit_v1 as audit


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'build')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.family = 'a' * 64

    def save(self, name, value):
        raw = json.dumps(value, sort_keys=True, separators=(',', ':')).encode()
        path = self.root / name;path.parent.mkdir(parents=True, exist_ok=True);path.write_bytes(raw)
        return dict(file_name=path.name, size_bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

    def packet(self, *, publication_change=None, numeric_change=None, plan_change=None):
        captures = [dict(execution_ordinal=i, cell_ordinal=i, run_id=f'run-{i}', warmup_run_id=f'warmup-{i}',
                         measurement_ns=10**9) for i in range(180)]
        plan = dict(blueprint=dict(captures=captures))
        if plan_change:plan_change(plan)
        plan_ref = self.save('source-author/plan.json', plan);self.family = plan_ref['sha256']
        sources = []
        for i in range(180):
            accepted = 499999 if i == 117 else 500000
            primary = dict(raw_count=accepted, status='UNDEFINED' if i == 1 else 'DEFINED',
                ips_status='UNRESOLVED' if i == 1 else 'DEFINED', ips_reason='SOFTWARE_UNRESOLVED' if i == 1 else None,
                correlation_horizon_events=None if i == 1 else 10, primary_200000_gate='UNRESOLVED' if i == 1 else 'FAIL',
                effective_count=None if i == 1 else dict(numerator_decimal='10000', denominator_decimal='1'))
            numeric = dict(method_id=audit.METHOD, raw_accepted_count=accepted, primary_tail=primary,
                           secondary_p9999_reported=False)
            if numeric_change:numeric_change(i, numeric)
            prefix=f'analysis/captures/capture-{i}/'
            numerical_ref=self.save(prefix+'tail-numerics.json',numeric)
            report=dict(plan_sha256=self.family, execution_ordinal=i, cell_ordinal=i, run_id=f'run-{i}',
                tail_numerics=numeric, phases=[dict(phase='WARMUP', run_id=f'warmup-{i}', offered_count=1,
                    accepted_count=1, full_count=0),dict(phase='MEASUREMENT',run_id=f'run-{i}',offered_count=500000,
                    accepted_count=accepted,full_count=500000-accepted)])
            validation_ref=self.save(prefix+'capture-validation.json',report)
            publication=dict(capture_validation=validation_ref,tail_numerics=numerical_ref)
            if publication_change:publication_change(i,publication)
            published=self.save(prefix+'complete.json',publication)
            sources.append(dict(execution_ordinal=i,publication_sha256=published['sha256'],
                                capture_report_sha256=validation_ref['sha256']))
        consistency=dict(status='PASSED',captures_verified=180,source_bindings=sources,
            measurement_zero_loss_failed_ordinals=[117],warmup_zero_loss_failed_ordinals=[],
            primary_effective_count_not_passed_ordinals=list(range(180)),secondary_quantile_withheld_ordinals=list(range(180)),
            phase_count_totals=dict(warmup=dict(offered=180,accepted=180,full=0),
                measurement=dict(offered=90000000,accepted=89999999,full=1)))
        family_ref=self.save('analysis/family-validation.json',dict(plan_sha256=self.family,
            family_data_consistency=consistency,archive_originals_inversely_verified=1440))
        handoff=self.save('controller-handoff.json',dict(plan_sha256=self.family,family_validation=family_ref,
            source_plan=dict(path=str(self.root/'source-author/plan.json'),size_bytes=plan_ref['size_bytes'],sha256=self.family)))
        result=self.save('scoped-stage17-exit.json',dict(status='SCOPED_STAGE17_OPERATIONALLY_COMPLETE',
            scope='D310-S180-DESCRIPTIVE-PILOT',phase18_authority=False,inferential_freeze_established=False,
            plan_sha256=self.family,family_validation=family_ref,
            controller_handoff=dict(path=str(self.root/'controller-handoff.json'),size_bytes=handoff['size_bytes'],sha256=handoff['sha256'])))
        return result['sha256']

    def run_audit(self, digest):
        return audit.audit(self.root,expected_exit_sha256=digest,deadline_ns=time.monotonic_ns()+30*10**9)

    def test_full_matrix_retains_failed_and_undefined_gates_and_cannot_admit(self):
        digest=self.packet();before={p:p.read_bytes() for p in self.root.rglob('*.json')}
        result=self.run_audit(digest)
        self.assertEqual(result['gate_counts'],dict(FAIL=179,UNRESOLVED=1))
        self.assertEqual(result['measurement_zero_loss_failed_ordinals'],[117])
        self.assertEqual(result['conditional_linear_projection']['unresolved_ordinals'],[1])
        self.assertEqual(result['conditional_linear_projection']['maximum_defined_duration_ns'],20*10**9)
        self.assertEqual(result['per_capture'][117]['measurement']['full'],1)
        self.assertEqual(result['protocol_count_floor']['captures_per_platform'],3600)
        self.assertFalse(result['scientific_freeze_established']);self.assertFalse(result['phase18_authority'])
        self.assertFalse(result['execution_authority']);self.assertEqual(result['raw_payload_bytes_read'],0)
        self.assertTrue(result['state'].startswith('BLOCKED'))
        self.assertEqual(before,{p:p.read_bytes() for p in before})

    def test_bound_metadata_tampering_is_rejected(self):
        digest=self.packet();path=self.root/'analysis/captures/capture-117/tail-numerics.json'
        path.write_bytes(path.read_bytes()+b' ')
        with self.assertRaisesRegex(audit.AuditError,'binding differs'):self.run_audit(digest)
        with self.assertRaisesRegex(audit.AuditError,'binding differs'):self.run_audit('0'*64)

    def test_unsafe_raw_reference_rejected_before_any_raw_file_open(self):
        def changed(i,publication):
            if i == 0:publication['tail_numerics']['file_name']='measurement-joined.bin'
        digest=self.packet(publication_change=changed)
        original=os.open;opened=[]
        def observe(path,*args,**kwargs):
            opened.append(str(path));return original(path,*args,**kwargs)
        with mock.patch.object(os,'open',side_effect=observe),self.assertRaisesRegex(audit.AuditError,'filename'):
            self.run_audit(digest)
        self.assertTrue(all(p.endswith('.json') for p in opened))

    def test_exact_fractions_do_not_round_a_gate_boundary_into_a_pass(self):
        def changed(i,numeric):
            if i == 0:numeric['primary_tail']['effective_count']=dict(numerator_decimal='599999',denominator_decimal='3')
        digest=self.packet(numeric_change=changed);result=self.run_audit(digest)
        self.assertEqual(result['per_capture'][0]['primary_gate'],'FAIL')
        self.assertEqual(result['per_capture'][0]['conditional_linear_primary_duration_ns'],1000001667)

    def test_contradictory_numeric_gate_is_rejected(self):
        digest=self.packet(numeric_change=lambda i,n:n['primary_tail'].update(primary_200000_gate='PASS') if i == 0 else None)
        with self.assertRaisesRegex(audit.AuditError,'contradicts'):self.run_audit(digest)

    def test_missing_or_duplicate_required_cells_cannot_pass_as_full_matrix(self):
        digest=self.packet(plan_change=lambda p:p['blueprint']['captures'][0].update(cell_ordinal=1))
        with self.assertRaisesRegex(audit.AuditError,'180-capture'):self.run_audit(digest)

    def test_symlink_metadata_and_expired_deadline_are_rejected(self):
        digest=self.packet();path=self.root/'analysis/captures/capture-0/tail-numerics.json';saved=path.with_suffix('.saved')
        path.rename(saved);path.symlink_to(saved.name)
        with self.assertRaisesRegex(audit.AuditError,'symlink'):self.run_audit(digest)
        with self.assertRaisesRegex(audit.AuditError,'deadline'):
            audit.audit(self.root,expected_exit_sha256=digest,deadline_ns=time.monotonic_ns()-1)

    def test_writable_or_oversized_metadata_is_rejected(self):
        path=self.root/'probe.json';path.write_text('{}');digest=hashlib.sha256(path.read_bytes()).hexdigest()
        path.chmod(0o666)
        reader=audit.MetadataReader(self.root,time.monotonic_ns()+10**9)
        with self.assertRaisesRegex(audit.AuditError,'unprotected'):reader.read('probe.json',digest=digest)
        path.chmod(0o600)
        with path.open('wb') as stream:stream.truncate(audit.MAX_FILE+1)
        with self.assertRaisesRegex(audit.AuditError,'byte bound'):reader.read('probe.json',digest=digest)

    def test_duplicate_fields_and_nonfinite_json_are_rejected(self):
        path=self.root/'probe.json'
        for raw,message in ((b'{"a":1,"a":2}','duplicate'),(b'{"a":NaN}','nonfinite')):
            path.write_bytes(raw)
            reader=audit.MetadataReader(self.root,time.monotonic_ns()+10**9)
            with self.assertRaisesRegex(audit.AuditError,message):
                reader.read('probe.json',digest=hashlib.sha256(raw).hexdigest())


if __name__=='__main__':unittest.main()
