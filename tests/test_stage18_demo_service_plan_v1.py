"""Prospective admission arithmetic and bounded resource-readback SOFTWARE tests."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_demo_service_plan_v1 as plan


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.value=json.loads((ROOT/'config/stage18/candidates/demo360-d532-20261205/service-plan.json').read_bytes())

    def test_d532_has_disjoint_identity_and_preserves_scientific_limits_and_all_numeric_budgets(self):
        directory=ROOT/'config/stage18/candidates'
        previous=json.loads((directory/'demo360-restart13-20261205/service-plan.json').read_bytes())
        expected=copy.deepcopy(previous)
        expected['identity']['session_id']='STAGE18-DEMO360-D532-20261205-01'
        expected['identity']['family_id']='STAGE18-DEMO360-D532-20261205-01/FAMILY'
        expected['identity']['namespace_id']='2.0.0-pre.3/STAGE18/DEMO/CPU-PREFETCH-V5/DEMO-D532-01/DEMO360-D532-20261205-01'
        self.assertTrue(all(previous['identity'][key]!=expected['identity'][key] for key in expected['identity']))
        expected['measured_budget_sha256']=self.value['measured_budget_sha256']
        self.assertEqual(self.value,expected)
        raw=(directory/'demo360-d532-20261205/measured-budget.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),self.value['measured_budget_sha256'])
        evidence=json.loads(raw)
        old=json.loads((directory/'demo360-restart13-20261205/measured-budget.json').read_bytes())
        caveat=evidence['caveats'][-1]
        self.assertIn('D532',caveat);self.assertIn('fresh',caveat)
        expected=copy.deepcopy(old);expected['caveats'].append(caveat)
        parameters={key:item for key,item in self.value.items() if key!='measured_budget_sha256'}
        expected['plan_parameters_sha256']=hashlib.sha256(json.dumps(
            parameters,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
        self.assertEqual(evidence,expected)

    def test_complete_plan_and_all_bound_component_evidence(self):
        self.assertEqual(plan.validate(self.value),self.value)
        result=plan.verify_evidence(self.value,ROOT,time.monotonic_ns()+10*plan.NS)
        self.assertEqual(result['total_window_allocation_ns'],321920*plan.NS)
        self.assertEqual(result['total_service_allocation_ns'],323120*plan.NS)
        self.assertLess(result['total_service_allocation_ns'],345600*plan.NS)
        self.assertFalse(result['compression_credit'])

    def test_d532_fresh_stand_source_authoring_and_replay_keep_separate_finite_reserves(self):
        evidence=plan.verify_evidence(self.value,ROOT,time.monotonic_ns()+10*plan.NS)
        allowances=self.value['allowances_ns']
        self.assertEqual(allowances['source_author'],5400*plan.NS)
        self.assertEqual(allowances['source_verify'],5400*plan.NS)
        self.assertEqual(sum(allowances.values()),321920*plan.NS)
        self.assertEqual(evidence['total_service_allocation_ns'],323120*plan.NS)
        self.assertEqual(evidence['operational_cap_ns'],345600*plan.NS)
        self.assertFalse(evidence['measured_whole_lifecycle'])
        self.assertFalse(evidence['completion_time_guaranteed'])
        self.assertFalse(evidence['scientific_measurements_authorized'])
        caveat=evidence['caveats'][-1]
        self.assertIn('fresh generation',caveat)
        self.assertIn('no source reuse',caveat)
        self.assertIn('before freeze',caveat)

    def test_historical_runtime12_checkpoint_metadata_mismatch_rejects_at_preflight(self):
        historical=json.loads((ROOT/'config/stage18/candidates/demo360-restart12-20261205/service-plan.json').read_bytes())
        self.assertEqual(historical['analysis']['maximum_checkpoint_bytes'],16*1024**2)
        self.assertEqual(historical['analysis']['maximum_metadata_bytes'],8*1024**2)
        with self.assertRaisesRegex(plan.Error,'checkpoint exceeds analysis metadata or original'):
            plan.validate(historical)

    def test_successor_checkpoint_caps_match_without_raising_metadata_or_publication_limits(self):
        self.assertEqual(self.value['analysis']['maximum_checkpoint_bytes'],8*1024**2)
        self.assertEqual(self.value['native_budgets']['checkpoint_bytes'],8*1024**2)
        for group in ('analysis','retention_limits','workspace_limits'):
            self.assertEqual(self.value[group]['maximum_metadata_bytes'],8*1024**2)
        self.assertEqual(self.value['native_budgets']['capture_record_bytes'],16*1024**2)
        self.assertEqual(plan.validate(self.value),self.value)

    def test_checkpoint_pair_and_analysis_cap_boundaries_reject_before_execution(self):
        cap=self.value['analysis']['maximum_checkpoint_bytes']
        for group,field,value,message in (
            ('native_budgets','checkpoint_bytes',cap-1,'native and analysis checkpoint caps differ'),
            ('native_budgets','checkpoint_bytes',cap+1,'native and analysis checkpoint caps differ'),
            ('analysis','maximum_metadata_bytes',cap-1,'checkpoint exceeds analysis metadata or original'),
            ('analysis','maximum_original_bytes',cap-1,'checkpoint exceeds analysis metadata or original'),
        ):
            with self.subTest(group=group,field=field,value=value):
                changed=copy.deepcopy(self.value);changed[group][field]=value
                with self.assertRaisesRegex(plan.Error,message):plan.validate(changed)

    def test_retention_must_cover_analysis_metadata_bytes_and_nodes(self):
        for field in ('maximum_metadata_bytes','maximum_metadata_nodes'):
            with self.subTest(field=field):
                changed=copy.deepcopy(self.value)
                changed['retention_limits'][field]=changed['analysis'][field]-1
                with self.assertRaisesRegex(plan.Error,'retention cannot cover analysis metadata'):
                    plan.validate(changed)

    def test_workspace_metadata_limit_remains_independent_of_analysis(self):
        changed=copy.deepcopy(self.value)
        changed['workspace_limits']['maximum_metadata_bytes']=4*1024**2
        self.assertEqual(plan.validate(changed),changed)

    def test_native_entry_requires_full_64k_headroom_before_source_replay(self):
        for extra in (32768,65535):
            with self.subTest(extra=extra):
                value=copy.deepcopy(self.value)
                value['sink_limits']['total_bytes']=value['native_budgets']['total_output_bytes']+extra
                with self.assertRaisesRegex(plan.Error,'bounded native sink'):
                    plan.validate(value)
        value=copy.deepcopy(self.value)
        value['sink_limits']['total_bytes']=value['native_budgets']['total_output_bytes']+65536
        self.assertEqual(plan.validate(value),value)

    def test_native_sink_covers_all_capture_files_and_two_fixed_records(self):
        value=copy.deepcopy(self.value);value['sink_limits']['maximum_files']=360*9+1
        with self.assertRaises(plan.Error):
            plan.validate(value)
        value['sink_limits']['maximum_files']=360*9+2
        self.assertEqual(plan.validate(value),value)

    def test_every_missing_top_level_field_rejects(self):
        for field in plan.FIELDS:
            with self.subTest(field=field):
                value=copy.deepcopy(self.value);value.pop(field)
                with self.assertRaises(plan.Error):plan.validate(value)

    def test_every_missing_nested_field_rejects(self):
        for group,fields in plan.GROUPS.items():
            for field in fields.split():
                with self.subTest(group=group,field=field):
                    value=copy.deepcopy(self.value);value[group].pop(field)
                    with self.assertRaises(plan.Error):plan.validate(value)

    def test_complete_runtime_finalization_and_cap_are_not_optional(self):
        for group,field,value in [('allowances_ns','collection',1),('allowances_ns','finalization',1),
                ('allowances_ns','external_exit_publication',1),('allowances_ns','source_author',plan.CAP_NS),
                ('native_budgets','worker_ns',65*plan.NS),('source_limits','maximum_pair_loading_ns',519*plan.NS),
                ('native_budgets','worker_output_bytes',8*plan.GIB),
                ('retention_limits','metadata_quota_bytes',32*1024**2),('native_budgets','total_output_bytes',1),
                ('sink_limits','total_bytes',1),('finalization','maximum_total_frame_bytes',1)]:
            with self.subTest(group=group,field=field):
                changed=copy.deepcopy(self.value);changed[group][field]=value
                with self.assertRaises(plan.Error):plan.validate(changed)

    def test_quotas_must_cover_control_memory_disk_and_all_feedback(self):
        for group,field,value in [('reader_limits','resident_nodes',10_000_000),('reader_limits','page_arrays',107),
                ('reader_limits','input_bytes',1),('final_limits','maximum_control_bytes',1),
                ('process_limits','memory_available_bytes',175*plan.GIB),
                ('process_limits','address_space_bytes',4*plan.GIB),('process_limits','descriptor_limit',128),
                ('process_limits','filesystem_free_bytes',5_000_000_000_000),('store_limits','quota_bytes',1)]:
            with self.subTest(group=group,field=field):
                changed=copy.deepcopy(self.value);changed[group][field]=value
                with self.assertRaises(plan.Error):plan.validate(changed)

    def test_duplicate_source_cpus_and_unapproved_prestate_reject(self):
        self.value['source_pool']['cpus']=[0,0]
        with self.assertRaises(plan.Error):plan.validate(self.value)
        self.setUp();self.value['declared_prestate'][0]['value']=1
        with self.assertRaises(plan.Error):plan.validate(self.value)

    def test_change_that_fits_arithmetic_still_requires_exact_evidence_binding(self):
        self.value['native_budgets']['worker_ns']-=1
        plan.validate(self.value)
        with self.assertRaisesRegex(plan.Error,'complete plan allocation differs'):
            plan.verify_evidence(self.value,ROOT,time.monotonic_ns()+10*plan.NS)

    def test_changed_budget_or_component_bytes_reject(self):
        read=plan._bound_file
        for suffix in ('measured-budget.json','cold-planning.json'):
            with self.subTest(suffix=suffix):
                def changed(path,maximum,deadline):
                    raw=read(path,maximum,deadline)
                    return raw+b' ' if path.name==suffix else raw
                with patch.object(plan,'_bound_file',side_effect=changed),self.assertRaises(plan.Error):
                    plan.verify_evidence(self.value,ROOT,time.monotonic_ns()+10*plan.NS)

    def test_bounded_file_rejects_fifo_symlink_oversize_expiry_and_mutation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);file=root/'input';file.write_bytes(b'original')
            deadline=time.monotonic_ns()+10*plan.NS
            self.assertEqual(plan._bound_file(file,8,deadline),b'original')
            with self.assertRaises(plan.Error):plan._bound_file(file,7,deadline)
            with self.assertRaises(plan.Error):plan._bound_file(file,8,1)
            fifo=root/'fifo';os.mkfifo(fifo)
            with self.assertRaises(plan.Error):plan._bound_file(fifo,8,deadline)
            alias=root/'alias';alias.symlink_to(file)
            with self.assertRaises(OSError):plan._bound_file(alias,8,deadline)
            read=os.read
            def changed(descriptor,size):
                block=read(descriptor,size)
                if block:file.write_bytes(b'changed!')
                return block
            with patch.object(plan.os,'read',side_effect=changed),self.assertRaisesRegex(plan.Error,'changed'):
                plan._bound_file(file,8,deadline)

    def observed(self,*,available=200*plan.GIB,free=6_000_000_000_000,duplicate_core=False):
        real_read=Path.read_bytes
        def read(path):
            if str(path)=='/proc/meminfo':return ('MemTotal: 260000000 kB\nMemAvailable: '+str(available//1024)+' kB\n').encode()
            return real_read(path)
        def topology(path):return 0 if path.name=='physical_package_id' or duplicate_core else int(path.parent.parent.name[3:])
        with patch.object(plan.os,'getresuid',return_value=(0,0,0)),patch.object(plan.os,'sched_getaffinity',return_value=set(range(32))),\
             patch.object(plan.os,'sysconf',return_value=4096),patch.object(plan,'_read_uint',side_effect=topology),\
             patch.object(Path,'read_bytes',read),patch.object(plan,'_limit',return_value={'soft':-1,'hard':-1}),\
             patch.object(plan,'_cgroup_memory',return_value=[{'memory_max_bytes':128*plan.GIB}]),\
             patch.object(plan.os,'statvfs',return_value=SimpleNamespace(f_bavail=free//4096,f_frsize=4096,f_favail=100000)):
            return plan.observe_resources(self.value)

    def test_actual_resource_readbacks_remain_distinct_from_requests(self):
        result=self.observed()
        self.assertEqual(len(result['physical_cores']),16)
        self.assertEqual(result['memory_bytes']['MemAvailable'],200*plan.GIB)
        self.assertEqual(result['requested_limits']['memory_available_bytes'],176*plan.GIB)
        self.assertFalse(result['performance_claim'])

    def test_insufficient_actual_memory_storage_and_physical_cores_reject(self):
        for arguments in ({'available':175*plan.GIB},{'free':5_000_000_000_000},{'duplicate_core':True}):
            with self.subTest(arguments=arguments),self.assertRaises(plan.Error):self.observed(**arguments)

    def test_insufficient_actual_rlimit_rejects(self):
        with patch.object(plan.resource,'getrlimit',return_value=(4096,8192)),self.assertRaises(plan.Error):
            plan._limit(plan.resource.RLIMIT_AS,32*plan.GIB,'address space')

    def test_cgroup_ceiling_and_each_ancestor_are_read_back(self):
        real=Path.read_bytes
        def run(*,own='137438953472',parent='max'):
            def read(path):
                name=str(path)
                if name=='/proc/self/cgroup':return b'0::/system.slice/demo.service\n'
                if name.endswith('demo.service/memory.max'):return own.encode()
                if name.startswith('/sys/fs/cgroup') and path.name=='memory.max':return parent.encode()
                return real(path)
            with patch.object(Path,'read_bytes',read),patch.object(Path,'resolve',lambda path,**kwargs:path),\
                 patch.object(Path,'exists',return_value=True):
                return plan._cgroup_memory(128*plan.GIB)
        self.assertEqual(len(run()),3)
        for arguments in ({'own':'max'},{'own':'4294967296'},{'parent':'1073741824'}):
            with self.subTest(arguments=arguments),self.assertRaises(plan.Error):run(**arguments)


if __name__=='__main__':unittest.main()
