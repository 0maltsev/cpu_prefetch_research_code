"""Demo deployment namespace checks; no deployment directory or OS mutation."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import types
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_campaign_budget_v1 as campaign
import stage18_demo_isolation_v1 as isolation
import stage18_demo_platform_v1 as platform
import stage18_demo_clocks_v1 as clocks
import stage18_demo_q15_authority_v1 as authority
import stage18_demo_exit_v1 as exit_check
import stage18_demo_service_v1 as service
import test_stage18_demo_q15_authority_v1 as authority_tests

OLD_ROOT='/home/omaltsev/stage17-owner-evidence/stage18-demo-01'
PREVIOUS_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-01'
RUNTIME02_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-02'
RUNTIME03_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-03'
RUNTIME04_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-04'
RUNTIME05_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-05'
RUNTIME06_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-06'
RUNTIME07_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-07'
RUNTIME08_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-08'
RUNTIME09_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-09'
RUNTIME10_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-10'
RUNTIME11_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-11'
RUNTIME12_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-12'
RUNTIME13_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-13'
NEW_ROOT='/var/lib/cpu-prefetch-stage18/stage18-demo-14'


class NamespaceTests(unittest.TestCase):
    def test_demo_core_configures_new_prefix_and_rejects_old_home_or_outside_prefix(self):
        path=ROOT/'tools/stage18_demo_isolation_core_v1.py'
        core=types.ModuleType('SOFTWARE_demo_isolation_core');core.__file__=str(path)
        exec(compile(path.read_bytes(),str(path),'exec'),core.__dict__)
        config=dict(unit_name=isolation.UNIT,source_revision='a'*40,boot_id='01234567-89ab-cdef-0123-456789abcdef',
                    lifecycle_seconds=1000,stop_seconds=120,protected_work_ns=100*10**9,
                    evidence_root=NEW_ROOT+'/isolation')
        with patch.object(core,'command',side_effect=AssertionError('OS command forbidden')), \
             patch.object(core,'write_control',side_effect=AssertionError('OS write forbidden')):
            core.configure(dict(operator_config=config))
            self.assertEqual(core.Q,isolation.EVIDENCE)
            self.assertEqual(core.CG,isolation.CG)
            self.assertEqual(core.CONFIG,config)
            for root in (OLD_ROOT+'/isolation','/var/lib/cpu-prefetch-stage18-other/isolation','/tmp/isolation'):
                with self.subTest(root=root),self.assertRaisesRegex(ValueError,'owned evidence root'):
                    core.configure(dict(operator_config=dict(config,evidence_root=root)))

    def test_all_demo_roots_and_recovery_dependency_use_the_new_namespace(self):
        self.assertEqual(isolation.EVIDENCE,Path(NEW_ROOT)/'isolation')
        self.assertEqual(platform.ROOT,Path(NEW_ROOT)/'platform')
        self.assertEqual(clocks.ROOT,Path(NEW_ROOT)/'clock-qualification')
        self.assertEqual(authority.ROOT,Path(NEW_ROOT)/'q15-qualification')
        self.assertEqual(exit_check.ROOT,Path(NEW_ROOT)/'exit')
        self.assertIn(ROOT/'tools/stage18_demo_isolation_core_v1.py',platform._dependency_sources())

    def test_service_recovery_and_observer_use_runtime14_deployment_prefixes(self):
        self.assertEqual(isolation.UNIT,'cpu-prefetch-recovery-stage18-demo-14.service')
        self.assertEqual(isolation.CG,Path('/sys/fs/cgroup/cpu-prefetch-recovery-stage18-demo-14.service/reserved'))
        self.assertEqual(platform.UNIT,'cpu-prefetch-stage18-demo-operator-14.service')
        self.assertEqual(platform.RECOVERY_SCRIPT,Path('/run/cpu-prefetch-stage18-demo-operator-14/stop_post.py'))
        self.assertEqual(exit_check.OBSERVER,'cpu-prefetch-stage18-demo-exit-14.service')
        self.assertEqual(service.PACKAGE,'/opt/cpu-prefetch-stage18-demo-14')
        self.assertEqual(service.SOURCE,service.PACKAGE+'/source')
        self.assertEqual(service.NATIVE,service.PACKAGE+'/native')
        self.assertEqual(exit_check.PACKAGE,Path(service.PACKAGE))
        self.assertEqual(exit_check.ENTRY,Path(service.PACKAGE)/'stage18_demo_service_v1.py')

    def test_real_protected_temporary_window_and_foreign_owned_ancestor_rejection(self):
        def budget():
            bindings=dict(zip(campaign.BINDINGS,('a'*64,'b'*64,'c'*64,'d'*64,'e'*64)))
            return campaign.prepare(bindings=bindings,allowances_ns={stage:10**9 for stage in campaign.STAGES})

        actual_stat=Path.stat

        def mapped_stat(path,*args,**kwargs):
            info=actual_stat(path,*args,**kwargs)
            # Only managed ancestor UID mapping is modeled; all modes and
            # private parents/files retain the actual filesystem checks.
            if str(path) in ('/','/tmp','/home') and info.st_uid==65534:
                return SimpleNamespace(st_mode=info.st_mode,st_uid=0)
            return info

        with tempfile.TemporaryDirectory(prefix='demo-namespace-SOFTWARE-') as name, \
             patch.object(Path,'stat',mapped_stat):
            parent=Path(name);parent.chmod(0o700)
            platform._namespace_ancestors(parent/'prospective-leaf')
            with campaign.Window(root=parent/'window',budget=budget()) as window:
                self.assertEqual((window.root/'start.json').read_bytes(),window._identity().raw)
                window.check()
            foreign_uid=1 if os.geteuid()==0 else os.geteuid()+1

            def foreign_stat(path,*args,**kwargs):
                info=mapped_stat(path,*args,**kwargs)
                if path==parent:return SimpleNamespace(st_mode=info.st_mode,st_uid=foreign_uid)
                return info

            with patch.object(Path,'stat',foreign_stat):
                with self.assertRaisesRegex(campaign.Error,'ancestors'):
                    campaign.Window(root=parent/'denied',budget=budget())
                with self.assertRaisesRegex(platform.Error,'namespace ancestor'):
                    platform._namespace_ancestors(parent/'denied')
            self.assertFalse((parent/'denied').exists())

    def test_schema_v1_preserved_and_v2_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v1.schema.json').read_bytes()
        self.assertEqual(len(old),13183)
        self.assertEqual(hashlib.sha256(old).hexdigest(),'0e62bcbd62db116cdfaeb12cd252d230ccf949706b854ee2e281fa95a8701dd4')
        expected=old
        for before,after in (
            (b'stage18-demo-q15-authorization-v1.schema.json',b'stage18-demo-q15-authorization-v2.schema.json'),
            (b'cpu-prefetch-stage18-demo-q15-authorization/1',b'cpu-prefetch-stage18-demo-q15-authorization/2'),
            ((OLD_ROOT+'/q15-qualification').encode(),(PREVIOUS_ROOT+'/q15-qualification').encode()),
        ):
            self.assertEqual(expected.count(before),1);expected=expected.replace(before,after,1)
        new=(directory/'stage18-demo-q15-authorization-v2.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v2_preserved_and_v3_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v2.schema.json').read_bytes()
        expected=old
        for before,after in (
            (b'stage18-demo-q15-authorization-v2.schema.json',b'stage18-demo-q15-authorization-v3.schema.json'),
            (b'cpu-prefetch-stage18-demo-q15-authorization/2',b'cpu-prefetch-stage18-demo-q15-authorization/3'),
            ((PREVIOUS_ROOT+'/q15-qualification').encode(),(RUNTIME02_ROOT+'/q15-qualification').encode()),
        ):
            self.assertEqual(expected.count(before),1);expected=expected.replace(before,after,1)
        new=(directory/'stage18-demo-q15-authorization-v3.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v3_preserved_and_v4_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v3.schema.json').read_bytes()
        expected=old
        for before,after in (
            (b'stage18-demo-q15-authorization-v3.schema.json',b'stage18-demo-q15-authorization-v4.schema.json'),
            (b'cpu-prefetch-stage18-demo-q15-authorization/3',b'cpu-prefetch-stage18-demo-q15-authorization/4'),
            ((RUNTIME02_ROOT+'/q15-qualification').encode(),(RUNTIME03_ROOT+'/q15-qualification').encode()),
        ):
            self.assertEqual(expected.count(before),1);expected=expected.replace(before,after,1)
        new=(directory/'stage18-demo-q15-authorization-v4.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v4_preserved_and_v5_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v4.schema.json').read_bytes()
        expected=old
        for before,after in (
            (b'stage18-demo-q15-authorization-v4.schema.json',b'stage18-demo-q15-authorization-v5.schema.json'),
            (b'cpu-prefetch-stage18-demo-q15-authorization/4',b'cpu-prefetch-stage18-demo-q15-authorization/5'),
            ((RUNTIME03_ROOT+'/q15-qualification').encode(),(RUNTIME04_ROOT+'/q15-qualification').encode()),
        ):
            self.assertEqual(expected.count(before),1);expected=expected.replace(before,after,1)
        new=(directory/'stage18-demo-q15-authorization-v5.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v5_preserved_and_v6_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v5.schema.json').read_bytes()
        expected=old.replace(b'authorization-v5.schema',b'authorization-v6.schema').replace(
            b'q15-authorization/5',b'q15-authorization/6').replace(
            (RUNTIME04_ROOT+'/q15-qualification').encode(),(RUNTIME05_ROOT+'/q15-qualification').encode())
        new=(directory/'stage18-demo-q15-authorization-v6.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))


    def test_schema_v6_preserved_and_v7_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v6.schema.json').read_bytes()
        expected=old.replace(b'authorization-v6.schema',b'authorization-v7.schema').replace(
            b'q15-authorization/6',b'q15-authorization/7').replace(
            (RUNTIME05_ROOT+'/q15-qualification').encode(),(RUNTIME06_ROOT+'/q15-qualification').encode())
        new=(directory/'stage18-demo-q15-authorization-v7.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))


    def test_schema_v7_preserved_and_v8_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v7.schema.json').read_bytes()
        expected=old.replace(b'authorization-v7.schema',b'authorization-v8.schema').replace(
            b'q15-authorization/7',b'q15-authorization/8').replace(
            (RUNTIME06_ROOT+'/q15-qualification').encode(),(RUNTIME07_ROOT+'/q15-qualification').encode())
        new=(directory/'stage18-demo-q15-authorization-v8.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v8_preserved_and_v9_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v8.schema.json').read_bytes()
        expected=old.replace(b'authorization-v8.schema',b'authorization-v9.schema').replace(
            b'q15-authorization/8',b'q15-authorization/9').replace(
            (RUNTIME07_ROOT+'/q15-qualification').encode(),(RUNTIME08_ROOT+'/q15-qualification').encode())
        new=(directory/'stage18-demo-q15-authorization-v9.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v9_preserved_and_v10_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v9.schema.json').read_bytes()
        expected=old.replace(b'authorization-v9.schema',b'authorization-v10.schema').replace(
            b'q15-authorization/9',b'q15-authorization/10').replace(
            (RUNTIME08_ROOT+'/q15-qualification').encode(),(RUNTIME09_ROOT+'/q15-qualification').encode())
        new=(directory/'stage18-demo-q15-authorization-v10.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v10_preserved_and_v11_changes_only_deployment_version_and_path(self):
        directory=ROOT/'config/schemas'
        old=(directory/'stage18-demo-q15-authorization-v10.schema.json').read_bytes()
        expected=old
        for before,after in (
            (b'authorization-v10.schema',b'authorization-v11.schema'),
            (b'q15-authorization/10',b'q15-authorization/11'),
            ((RUNTIME09_ROOT+'/q15-qualification').encode(),(RUNTIME10_ROOT+'/q15-qualification').encode()),
        ):
            self.assertEqual(expected.count(before),1);expected=expected.replace(before,after,1)
        new=(directory/'stage18-demo-q15-authorization-v11.schema.json').read_bytes()
        self.assertEqual(new,expected)
        Draft202012Validator.check_schema(json.loads(new))

    def test_schema_v11_through_v14_preserved_and_successors_change_only_version_and_path(self):
        directory=ROOT/'config/schemas'
        for version,successor,old_root,new_root in (
            (11,12,RUNTIME10_ROOT,RUNTIME11_ROOT),
            (12,13,RUNTIME11_ROOT,RUNTIME12_ROOT),
            (13,14,RUNTIME12_ROOT,RUNTIME13_ROOT),
            (14,15,RUNTIME13_ROOT,NEW_ROOT),
        ):
            with self.subTest(version=version,successor=successor):
                old=(directory/f'stage18-demo-q15-authorization-v{version}.schema.json').read_bytes()
                expected=old
                for before,after in (
                    (f'authorization-v{version}.schema'.encode(),f'authorization-v{successor}.schema'.encode()),
                    (f'q15-authorization/{version}'.encode(),f'q15-authorization/{successor}'.encode()),
                    ((old_root+'/q15-qualification').encode(),(new_root+'/q15-qualification').encode()),
                ):
                    self.assertEqual(expected.count(before),1);expected=expected.replace(before,after,1)
                new=(directory/f'stage18-demo-q15-authorization-v{successor}.schema.json').read_bytes()
                self.assertEqual(new,expected)
                Draft202012Validator.check_schema(json.loads(new))
        self.assertEqual(authority._schema().schema,json.loads(new))
        self.assertEqual(authority.SCHEMA,'cpu-prefetch-stage18-demo-q15-authorization/15')
        self.assertEqual(authority.CONTEXT,'cpu-prefetch-stage18-demo-q15-input-context/1')

    def test_schema_v15_accepts_root14_and_rejects_previous_roots_and_old_versions(self):
        fixture=authority_tests.AuthorityTests('runTest');fixture.setUp();self.addCleanup(fixture.doCleanups)
        validator=authority._schema()
        for context in (fixture.context,fixture.write_context()):
            value=fixture.document(context)
            self.assertEqual(value['schema_version'],'cpu-prefetch-stage18-demo-q15-authorization/15')
            self.assertEqual(value['evidence_root_binding']['absolute_path'],NEW_ROOT+'/q15-qualification')
            validator.validate(value)
            for field,replacement in (
                ('absolute_path',RUNTIME13_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME12_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME11_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME10_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME09_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME08_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME07_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME06_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME05_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME04_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME03_ROOT+'/q15-qualification'),
                ('absolute_path',RUNTIME02_ROOT+'/q15-qualification'),
                ('absolute_path',PREVIOUS_ROOT+'/q15-qualification'),
                ('absolute_path',OLD_ROOT+'/q15-qualification'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/1'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/2'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/3'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/4'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/5'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/6'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/7'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/8'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/9'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/10'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/11'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/12'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/13'),
                ('schema_version','cpu-prefetch-stage18-demo-q15-authorization/14'),
            ):
                altered=copy.deepcopy(value)
                if field=='absolute_path':altered['evidence_root_binding'][field]=replacement
                else:altered[field]=replacement
                with self.subTest(action=context['action_id'],field=field,replacement=replacement):
                    self.assertFalse(validator.is_valid(altered))
            authority._context(context,qualified_image=fixture.image,source_revision=fixture.revision,
                               operator_profile_sha256=fixture.profile)
            for root in (RUNTIME13_ROOT,RUNTIME12_ROOT,RUNTIME11_ROOT,RUNTIME10_ROOT,RUNTIME09_ROOT,RUNTIME08_ROOT,RUNTIME07_ROOT,RUNTIME06_ROOT,RUNTIME05_ROOT,RUNTIME04_ROOT,RUNTIME03_ROOT,RUNTIME02_ROOT,PREVIOUS_ROOT,OLD_ROOT):
                old_context=copy.deepcopy(context)
                old_context['evidence_root_binding']['absolute_path']=root+'/q15-qualification'
                with self.subTest(action=context['action_id'],root=root),self.assertRaises(authority.Error):
                    authority._context(old_context,qualified_image=fixture.image,source_revision=fixture.revision,
                                       operator_profile_sha256=fixture.profile)


if __name__=='__main__':unittest.main()
