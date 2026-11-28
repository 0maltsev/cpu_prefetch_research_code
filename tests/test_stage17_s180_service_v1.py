"""Fixed software profile and time accounting; no stand or experiment actions."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
from jsonschema.exceptions import SchemaError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_service_v1 as service


class BudgetTests(unittest.TestCase):
    def timing(self):
        return dict(status='SOFTWARE_METADATA_TIMING_PASS',scientific_captures_collected=0,
            original_research_raw_bytes_read=0,operational_window_started=False,
            original_header_receipt_metadata_180_repeated_same_capture_ns=7900050742,
            synthetic_family_roundtrip_ns=2609222920,synthetic_complete_family_consistency_ns=5314072535,
            total_measured_metadata_components_ns=15823346197)

    def test_whole_analysis_and_pilot_estimates_fit_original_caps(self):
        result=service.analysis_budget(self.timing())
        self.assertEqual(result['estimated_analysis_ns'],5356934515095)
        self.assertEqual(result['estimated_analysis_margin_ns'],43065484905)
        self.assertEqual(result['estimated_whole_run_ns'],44888*10**9)
        self.assertLess(result['estimated_whole_run_ns'],result['operational_cap_ns'])
        self.assertFalse(result['estimate_is_guarantee']);self.assertFalse(result['execution_authority'])

    def test_slow_inconsistent_or_empirical_input_cannot_pass_budget(self):
        rows=[]
        for key,value in (('operational_window_started',True),('scientific_captures_collected',1),
                ('original_research_raw_bytes_read',1),('status','ASSERTED_READY'),
                ('total_measured_metadata_components_ns',1)):
            row=self.timing();row[key]=value;rows.append(row)
        row=self.timing();row['original_header_receipt_metadata_180_repeated_same_capture_ns']+=60*10**9
        row['total_measured_metadata_components_ns']+=60*10**9;rows.append(row)
        for row in rows:
            with self.subTest(row=row),self.assertRaises(RuntimeError):service.analysis_budget(row)


class ProfileTests(unittest.TestCase):
    def test_complete_transaction_is_fixed_inside_unchanged_total_and_collector_caps(self):
        import stage17_s180_journal_v1 as journal
        import stage17_s180_platform_v1 as platform
        self.assertEqual(journal.METADATA_NS,360*10**9)
        self.assertEqual(platform.METADATA_NS,journal.METADATA_NS)
        self.assertEqual(platform.OBSERVATION_NS,120*10**9)
        self.assertIn('tools/stage17_s180_platform_v1.py',service.MEMBERS)
        self.assertIn(platform.REQUEST,service.MEMBERS);self.assertIn(platform.FOOTPRINT,service.MEMBERS)

    def test_units_require_explicit_stand_runtime_and_keep_start_stop_reserves(self):
        units=service.service_units('f'*64,runtime_max_seconds=70000)
        operator=units['cpu-prefetch-s180-operator-12.service']
        self.assertIn('RuntimeMaxSec=70000\n',operator)
        self.assertIn('TimeoutStartSec=120\n',operator);self.assertIn('TimeoutStopSec=120\n',operator)
        self.assertIn('Restart=no\n',operator)
        self.assertIn('RuntimeDirectory=cpu-prefetch-s180-operator-12\n',operator)
        self.assertIn('ExecStopPost=/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-12/stop_post.py\n',operator)
        for cap in (0,-1,86401,True,None):
            with self.subTest(cap=cap),self.assertRaises(RuntimeError):service.service_units('f'*64,runtime_max_seconds=cap)

    def verify(self,rows,files):
        root=Path('/opt/SOFTWARE');raw=json.dumps(dict(files=rows)).encode()
        def read(path,maximum):return raw if path.name=='manifest.json' else files[str(path.relative_to(root))]
        with mock.patch.object(service,'_read',side_effect=read),mock.patch.object(service,'_inventory',
                return_value=set(files)|{'manifest.json'}):
            return service._manifest(root,'manifest.json',hashlib.sha256(raw).hexdigest())

    def row(self,path,raw=b'SOFTWARE'):
        return dict(path=path,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

    def test_exact_source_bindings_are_checked_before_import(self):
        result,seen=self.verify([self.row('tools/a.py')],{'tools/a.py':b'SOFTWARE'})
        self.assertEqual(seen,{'tools/a.py'})
        with self.assertRaisesRegex(RuntimeError,'bytes differ'):
            self.verify([self.row('tools/a.py')],{'tools/a.py':b'CHANGED!'})

    def test_duplicate_absolute_and_traversal_member_rejected(self):
        for rows in ([self.row('../a')],[self.row('/absolute')],[self.row('a'),self.row('a')],[self.row('.')]):
            with self.subTest(rows=rows),self.assertRaisesRegex(RuntimeError,'unsafe or duplicate'):
                self.verify(rows,{'a':b'SOFTWARE'})

    def test_external_manifest_digest_is_required(self):
        with mock.patch.object(service,'_read',return_value=b'{}'):
            with self.assertRaisesRegex(RuntimeError,'externally pinned'):
                service._manifest(Path('/opt/SOFTWARE'),'manifest.json','0'*64)

    def test_extra_module_not_in_profile_is_rejected(self):
        row=self.row('a');raw=json.dumps(dict(files=[row])).encode()
        with mock.patch.object(service,'_read',side_effect=lambda path,maximum:raw if path.name=='manifest.json' else b'SOFTWARE'),mock.patch.object(
                service,'_inventory',return_value={'manifest.json','a','stage17_shadow.py'}):
            with self.assertRaisesRegex(RuntimeError,'unexpected or missing'):
                service._manifest(Path('/opt/SOFTWARE'),'manifest.json',hashlib.sha256(raw).hexdigest())

    def test_public_entry_rejects_wrong_source_location_before_controller_import(self):
        with mock.patch.object(service.os,'getresuid',return_value=(0,0,0)):
            with self.assertRaisesRegex(RuntimeError,'fixed service source location'):service.authenticate('f'*64)

    def test_profile_cannot_select_commands_keys_or_runtime_backends(self):
        self.assertNotIn('command',service.MEMBERS);self.assertNotIn('private-key',service.MEMBERS)
        self.assertIn(service.HEADER,service.MEMBERS)
        self.assertIn('tools/stage17_s180_qualification_evidence_v1.py',service.MEMBERS)
        self.assertIn('tools/stage17_s180_q15_session_v1.py',service.MEMBERS)
        self.assertIn('tools/stage17_s180_namespace_audit_v1.py',service.MEMBERS)
        self.assertIn('config/schemas/stage17-s180-q15-authorization-v1.schema.json',service.MEMBERS)
        self.assertIn('config/schemas/qualification-evidence-v3.schema.json',service.MEMBERS)


class RuntimeBridgePreflightTests(unittest.TestCase):
    def test_prospective_cold_binding_requires_fresh_live_qualification(self):
        import stage17_s180_execution_v1 as execution
        identity=dict(source_dirty=False,source_revision=execution.environment.NATIVE_REVISION,
            binary_sha256=execution.compaction.NATIVE_SHA,role=execution.q15.authority.ROLE,
            runtime_profile=execution.q15.authority.PROFILE)
        with mock.patch.object(service,'_qualification_identity',return_value=identity):
            report=service.runtime_bridge_dependencies(execution)
        self.assertEqual(report['status'],'ACTUAL_COLD_RUNTIME_BRIDGE_VERIFIED_FRESH_QUALIFICATION_REQUIRED')
        self.assertTrue(report['fresh_qualification_required'])
        bridge=report['bridge']
        self.assertEqual(bridge['qualification_runtime_binding']['role'],'STAGE17_FIXED_ACTION_WORKER')
        self.assertEqual(bridge['pilot_runtime_binding']['role'],'STAGE17_S180_NATIVE_WORKER')
        self.assertEqual(bridge['qualification_runtime_binding']['sha256'],bridge['pilot_runtime_binding']['sha256'])
        self.assertFalse(report['qualification_performed']);self.assertFalse(report['execution_authority'])


class HistoryPreflightTests(unittest.TestCase):
    def setUp(self):
        import test_stage17_s180_namespace_admission_v1 as fixture
        self.f=fixture.NamespaceAdmissionTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.admission=fixture.admission
        self.execution=SimpleNamespace(ROOT=self.f.root/'unused-operator',namespaces=fixture.admission)
        self.sizing=dict(blueprint=self.f.blueprint)

    def test_real_history_is_persisted_without_window_or_namespace_and_never_overwritten(self):
        first=service.history_preflight(self.execution,self.sizing)
        second=service.history_preflight(self.execution,self.sizing)
        for result in (first,second):
            self.assertEqual(result['status'],'PASS_SCOPED_HISTORY_AUDIT')
            self.assertFalse(result['operational_window_started']);self.assertFalse(result['namespace_registration_performed'])
            path=Path(result['report_binding']['path']);self.assertTrue(path.is_file())
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),result['report_binding']['sha256'])
        self.assertNotEqual(first['report_binding']['path'],second['report_binding']['path'])
        self.assertFalse(self.execution.ROOT.exists());self.assertFalse(self.f.root.joinpath('namespace').exists())

    def test_history_failure_precedes_restart_and_preserves_actual_collision_report(self):
        self.f.history.save(self.f.history.receipts/'collision.json',dict(seed=self.f.blueprint['master_seed_hex']))
        restart=mock.Mock(side_effect=AssertionError('restart must not be inspected before failing history'))
        self.execution.retained=SimpleNamespace(approval=lambda:None)
        self.execution.archive=SimpleNamespace(parse_json=json.loads)
        self.execution.author=SimpleNamespace(SIZING_PATH='software.json',requirements=lambda sizing:None)
        self.execution.restart=SimpleNamespace(verify_previous=restart)
        with mock.patch.object(service,'_read',return_value=json.dumps(self.sizing).encode()):
            with self.assertRaisesRegex(self.admission.NamespaceError,'stand history'):
                service.preflight(self.execution,dict(source_revision='a'*40))
        restart.assert_not_called()
        reports=list(self.f.root.glob('s180-history-preflight-*/stand-history.json'))
        self.assertEqual(len(reports),1)
        report=json.loads(reports[0].read_bytes());self.assertEqual(report['status'],'FAIL');self.assertTrue(report['matches'])
        self.assertFalse(self.execution.ROOT.exists());self.assertFalse(self.f.root.joinpath('namespace').exists())


class Q15PackagingTests(unittest.TestCase):
    REQUIRED_SCHEMAS=(
        'stage17-phase-action-result-v4.schema.json',
        'stage17-q15-r-address-residency-raw-v1.schema.json',
        'stage17-q15-r-atomic-layout-raw-v1.schema.json',
        'stage17-q15-r-cpu-migration-raw-v1.schema.json',
        'stage17-q15-r-output-v3.schema.json',
        'stage17-q15-r-software-prefetch-raw-v2.schema.json',
        'stage17-q15-w-output-v3.schema.json')
    DEFINITION='config/stage17/stage17-fixed-phase-actions-v5.json'

    def setUp(self):
        self.repo=Path(__file__).resolve().parents[1]
        temporary=tempfile.TemporaryDirectory(prefix='s180-q15-cold-package-')
        self.addCleanup(temporary.cleanup);self.root=Path(temporary.name)
        path=self.root/'tools/stage17_s180_q15_session_v1.py';path.parent.mkdir()
        path.write_bytes((self.repo/'tools'/path.name).read_bytes())
        spec=importlib.util.spec_from_file_location('s180_q15_package_fixture',path)
        self.q15=importlib.util.module_from_spec(spec);sys.modules[spec.name]=self.q15
        self.addCleanup(sys.modules.pop,spec.name,None);spec.loader.exec_module(self.q15)
        for name in service.MEMBERS:
            if name.startswith('config/'):
                target=self.root/name;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes((self.repo/name).read_bytes())

    def test_actual_relocated_loader_with_original_native_w_and_synthetic_r(self):
        validators=self.q15._schemas()
        self.assertEqual(set(validators),set(self.REQUIRED_SCHEMAS))
        original=json.loads((self.repo/'docs/evidence/stage17/PILOT-D369-STOP-20261125-01/d369-failure-details-20261125.json').read_bytes())['documents']
        from test_stage17_s180_q15_session_v1 import templates
        synthetic=templates()
        for phase,entries in self.q15.ARTIFACTS.items():
            for _,filename,schema in entries:
                document=(original['q15-qualification/'+filename]['document']
                    if phase=='Q15-W' else synthetic[filename])
                validators[schema][1].validate(document)
        validators['stage17-phase-action-result-v4.schema.json'][1].validate(
            original['q15-qualification/stage17-q15-w-result-v4.json']['document'])
        self.assertEqual((self.root/self.DEFINITION).read_bytes(),(self.repo/self.DEFINITION).read_bytes())

    def check(self):
        with mock.patch.object(service,'PACKAGE',self.root):
            return service.qualification_dependencies(SimpleNamespace(q15=self.q15))

    def test_cold_check_uses_real_consumer_and_binds_all_eight_original_files(self):
        result=self.check()
        bindings=result['bindings']
        expected={'config/schemas/'+n for n in self.REQUIRED_SCHEMAS}|{self.DEFINITION}
        self.assertEqual({str(Path(r['path']).relative_to(self.root)) for r in bindings},expected)
        for row in bindings:
            raw=Path(row['path']).read_bytes()
            self.assertEqual((row['size_bytes'],row['sha256']),(len(raw),hashlib.sha256(raw).hexdigest()))
        self.assertFalse(result['qualification_performed']);self.assertFalse(result['execution_authority'])
        self.assertEqual(result['hardware_writes'],0)
        self.assertFalse((self.root/'q15-qualification').exists())

    def test_each_missing_or_invalid_schema_blocks_before_any_run(self):
        for name in self.REQUIRED_SCHEMAS:
            p=self.root/'config/schemas'/name;original=p.read_bytes()
            with self.subTest(name=name):
                p.unlink()
                with self.assertRaises(FileNotFoundError):self.check()
                p.write_bytes(b'{"type":"INVALID-TYPE"}')
                with self.assertRaises(SchemaError):
                    self.check()
                p.write_bytes(original)
        (self.root/self.DEFINITION).unlink()
        with self.assertRaises(FileNotFoundError):self.check()

    def test_missing_package_dependencies_precede_restart_inspection(self):
        execution=SimpleNamespace(ROOT=self.root/'unused-run',retained=SimpleNamespace(approval=lambda:None),
            archive=SimpleNamespace(parse_json=json.loads),author=SimpleNamespace(SIZING_PATH='software.json',requirements=lambda value:None),
            q15=self.q15,restart=SimpleNamespace(verify_previous=mock.Mock(side_effect=AssertionError('restart must remain untouched'))))
        (self.root/'config/schemas'/self.REQUIRED_SCHEMAS[0]).unlink()
        with mock.patch.object(service,'PACKAGE',self.root),mock.patch.object(service,'_read',return_value=b'{}'), \
                mock.patch.object(service,'history_preflight',return_value={'status':'PASS_SCOPED_HISTORY_AUDIT'}):
            with self.assertRaises(FileNotFoundError):service.preflight(execution,{'source_revision':'a'*40})
        execution.restart.verify_previous.assert_not_called();self.assertFalse(execution.ROOT.exists())


class RecoveryPackagingTests(unittest.TestCase):
    def test_relocated_namespace_reader_requires_all_actual_frozen_declarations(self):
        import test_stage17_s180_namespace_admission_v1 as fixture
        fixture.LocalReviewTests.setUpClass()
        self.addCleanup(fixture.LocalReviewTests.tearDownClass)
        repo=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix='s180-history-neighbors-',dir=repo/'build') as temporary:
            root=Path(temporary);(root/'tools').mkdir();path=root/'tools/stage17_s180_namespace_admission_v1.py'
            path.write_bytes((repo/'tools'/path.name).read_bytes())
            spec=importlib.util.spec_from_file_location('s180_namespace_relocation_fixture',path)
            module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
            self.addCleanup(sys.modules.pop,spec.name,None);spec.loader.exec_module(module)
            module.LOCAL_BASE=str(fixture.LocalReviewTests.history.local)
            report=copy.deepcopy(fixture.LocalReviewTests.original)
            blueprint=fixture.LocalReviewTests.history.bp
            with self.assertRaises(FileNotFoundError):module.review_local_history(report,blueprint=blueprint)
            self.assertEqual(set(service.HISTORICAL_DECLARATIONS),set(module.DECLARATIONS))
            for name in module.DECLARATIONS:
                self.assertIn(name,service.MEMBERS)
                target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((repo/name).read_bytes())
            result=module.review_local_history(report,blueprint=blueprint)
            self.assertEqual(len(result['recognized_prospective_declarations']),3)
            self.assertFalse(result['source_generation_performed']);self.assertFalse(result['execution_authority'])

    def test_relocated_environment_requires_its_actual_frozen_core_neighbor(self):
        repo=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix='s180-core-neighbor-',dir=repo/'build') as temporary:
            root=Path(temporary);path=root/'stage17_s180_environment_v1.py'
            path.write_bytes((repo/'tools'/path.name).read_bytes())
            spec=importlib.util.spec_from_file_location('s180_cold_environment_fixture',path)
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            with self.assertRaises(FileNotFoundError):module._load_core()
            core=root/'stage17_recovery_isolation_core_v1.py'
            core.write_bytes((repo/'tools'/core.name).read_bytes());core.chmod(0o444)
            self.assertIn('tools/'+core.name,service.MEMBERS)
            loaded=module._load_core()
            self.assertEqual(loaded.__file__,str(core))
            self.assertIn('RuntimeMaxSec=3600',loaded.unit_text(module.UNIT,core,3600,120))

    def test_recovery_runtime_uses_verified_repair_overlay_and_preserves_common(self):
        with tempfile.TemporaryDirectory(prefix='s180-runtime-copy-',dir=Path(__file__).resolve().parents[1]/'build') as temporary:
            root=Path(temporary);common=root/'common';package=root/'package';runtime=root/'runtime'
            common.mkdir();package.mkdir();runtime.mkdir();rows=[]
            files={'tools/stage17_s180_compaction_v1.py':b'OLD COMMON RECOVERY',
                'tools/helper.py':b'COMMON HELPER','docs/proof.json':b'{}','config/input.json':b'{}'}
            for name,raw in files.items():
                p=common/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(0o444)
                rows.append(dict(path=name,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
            (common/'S180_COLD_SOURCE_MANIFEST.json').write_text(json.dumps(dict(files=rows)))
            repair=package/'tools/stage17_s180_compaction_v1.py';repair.parent.mkdir();repair.write_bytes(b'FIXED QUALIFIED RECOVERY')
            (package/'stop_post.py').write_bytes(b'FIXED ENTRY')
            execution=SimpleNamespace(compaction=SimpleNamespace(stop_post_script=lambda:b'FIXED ENTRY'))
            # Only the root ownership/ancestor observation is a software seam.
            # Actual directory copies, replacement, hashes and modes execute.
            with mock.patch.object(service,'COMMON',common),mock.patch.object(service,'PACKAGE',package), \
                    mock.patch.object(service,'RUN',runtime),mock.patch.object(service,'MEMBERS',frozenset({'tools/stage17_s180_compaction_v1.py'})), \
                    mock.patch.object(service,'_read',side_effect=lambda p,maximum:p.read_bytes()):
                service.prepare_runtime(execution)
            self.assertEqual((runtime/'tools/stage17_s180_compaction_v1.py').read_bytes(),b'FIXED QUALIFIED RECOVERY')
            self.assertEqual((common/'tools/stage17_s180_compaction_v1.py').read_bytes(),b'OLD COMMON RECOVERY')
            self.assertEqual((runtime/'tools/helper.py').read_bytes(),b'COMMON HELPER')
            self.assertEqual((runtime/'stop_post.py').stat().st_mode&0o777,0o444)
            # Restore only this disposable fixture's directory write modes.
            for p in runtime.rglob('*'):
                if p.is_dir():p.chmod(0o700)


if __name__=='__main__':unittest.main()
