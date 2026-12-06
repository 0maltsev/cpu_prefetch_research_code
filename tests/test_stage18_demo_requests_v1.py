"""Pure requested-control compilation from frozen candidate and pinned ancestry.

No entropy, source generation, native execution or hardware observation occurs.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_demo_operator_v1 as operator


class RequestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=(ROOT/'config/stage18/candidates/demo360-20261202-01/declaration.json').read_bytes()
        if len(raw)!=905880 or hashlib.sha256(raw).hexdigest()!='60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97':
            raise AssertionError('original frozen D494 candidate changed')
        cls.declaration=operator.archive.parse_json(raw)
        cls.blueprint=json.loads((ROOT/'config/stage17/d310-s180-blueprint-v1.json').read_bytes())
        cls.sizing=json.loads((ROOT/'config/stage17/d386-s180-retained-sizing-v1.json').read_bytes())
        cls.prestate=[dict(cpu=0,value=0),dict(cpu=1,value=256),dict(cpu=8,value=2**64-16)]
        cls.contexts,cls.captures=operator.compile_requests(
            cls.declaration,declared_prestate=cls.prestate,deadline_ns=time.monotonic_ns()+120*10**9)
        cls.legacy_by_cell={row['cell_ordinal']:cls.sizing['captures'][row['execution_ordinal']]
                            for row in cls.blueprint['captures']}

    def deadline(self):return time.monotonic_ns()+120*10**9

    def compile(self,**changes):
        arguments=dict(declared_prestate=self.prestate,deadline_ns=self.deadline())
        arguments.update(changes)
        return operator.compile_requests(self.declaration,**arguments)

    def test_full_frozen360_candidate_compiles_through_layout_prepare_without_authority(self):
        prestate=copy.deepcopy(self.prestate)
        with patch.object(operator.pool,'execute') as execute:
            contexts,captures=self.compile(declared_prestate=prestate)
            request=operator.owned.layouts.prepare(self.declaration,context_requests=contexts,
                capture_requests=captures,deadline_ns=self.deadline())
            execute.assert_not_called()
        self.assertEqual((len(contexts),len(captures)),(12,360))
        self.assertEqual(request['schema_version'],operator.owned.layouts.DEMO_REQUEST)
        self.assertEqual(request['declaration_sha256'],hashlib.sha256(operator.archive.canonical(self.declaration)).hexdigest())
        for actual,declared in zip(request['captures'],self.declaration['captures'],strict=True):
            for key in ('execution_ordinal','cell_ordinal','run_id','warmup_run_id','package','requested_hardware_state'):
                self.assertEqual(actual[key],declared[key])
            self.assertEqual((actual['warmup_ns'],actual['measurement_ns']),(5*10**9,10**9))
            for phase,window in zip(actual['phases'],declared['native_phase_windows'],strict=True):
                schedule=self.declaration['schedules'][window['source_ordinal']]
                self.assertEqual(phase['source_ordinal'],schedule['source_ordinal'])
                self.assertEqual(phase['schedule_id'],schedule['artifact_id'])
                self.assertEqual(phase['namespace_id'],schedule['namespace_id'])
                self.assertEqual(phase['source_horizon_ticks'],schedule['horizon_ticks'])
        prestate[0]['value']=16
        self.assertEqual(captures[0]['hardware']['declared_prestate'][0]['value'],0)
        captures[0]['hardware']['declared_prestate'][0]['value']=32
        self.assertEqual(captures[1]['hardware']['declared_prestate'][0]['value'],0)
        contexts[0]['requested_geometry']['capacity']=8
        self.assertEqual(contexts[6]['requested_geometry']['capacity'],512)

    def test_all_contexts_cells_permutations_and_current_source_ceilings(self):
        accepted={}
        for row in self.blueprint['captures']:
            accepted[row['placement'],row['working_set_class']]=row
        for actual,declared in zip(self.contexts,self.declaration['shared_contexts'],strict=True):
            old=accepted[declared['placement'],declared['working_set_class']]
            self.assertEqual(actual['shared_context_ordinal'],declared['shared_context_ordinal'])
            self.assertEqual(actual['requested_geometry'],old['requested_geometry'])
            self.assertEqual(actual['r2_distance'],dict(cache_lines=old['distance']['d2_cache_lines'],
                calibration_sha256=self.blueprint['calibration_freeze']['sha256']))
        self.assertEqual([r['execution_ordinal'] for r in self.captures],list(range(360)))
        self.assertTrue(any(row['cell_ordinal']!=self.sizing['captures'][i%180]['cell_ordinal']
                            for i,row in enumerate(self.declaration['captures'])))
        for actual,declared in zip(self.captures,self.declaration['captures'],strict=True):
            old=self.legacy_by_cell[declared['cell_ordinal']]
            for role in ('producer_stack','consumer_stack'):
                for key in ('owner_cpu','requested_node'):
                    self.assertEqual(actual['resources']['workers'][role][key],old['resources']['workers'][role][key])
            for phase,capacity,window in zip(actual['phases'],actual['resources']['phase_capacity'],
                                               declared['native_phase_windows'],strict=True):
                ceiling=self.declaration['schedules'][window['source_ordinal']]['maximum_offered_count']
                self.assertEqual(phase['producer_attempt_limit'],ceiling)
                self.assertEqual(capacity,dict(producer_primary_rows=ceiling,consumer_primary_rows=ceiling))

    def test_inherited_phase_bounds_resources_and_requested_stack_rename(self):
        for actual,declared in zip(self.captures,self.declaration['captures'],strict=True):
            old=self.legacy_by_cell[declared['cell_ordinal']]
            expected=copy.deepcopy(old['resources'])
            for stack in [expected['controller_stack'],*expected['workers'].values()]:
                stack['requested_base_page_bytes']=stack.pop('verified_base_page_bytes')
            expected['phase_capacity']=actual['resources']['phase_capacity']
            self.assertEqual(actual['resources'],expected)
            for phase,original in zip(actual['phases'],old['phases'],strict=True):
                self.assertEqual(set(phase),{'producer_attempt_limit','consumer_poll_limit','drain_duration_ticks'})
                self.assertEqual(phase['consumer_poll_limit'],original['consumer_poll_limit'])
                self.assertEqual(phase['drain_duration_ticks'],original['drain_duration_ticks'])
            self.assertEqual(actual['barrier_poll_limit'],old['execution_budget']['barrier_poll_limit'])
            self.assertEqual(actual['hardware'],dict(identity=self.sizing['hardware']['identity'],
                software_prefetch_mapping_id=self.sizing['hardware']['software_prefetch_mapping_id'],
                declared_prestate=self.prestate))

    def test_exact_five_scope_paths_and_d482_monitor_reject_unknown_or_changed_plans(self):
        names={'cpuset.cpus','cpuset.cpus.effective','cpuset.cpus.exclusive',
               'cpuset.cpus.partition','cpuset.mems.effective'}
        expected_paths={str(operator.isolation.CG/name) for name in names}
        for actual,declared in zip(self.captures,self.declaration['captures'],strict=True):
            old=self.legacy_by_cell[declared['cell_ordinal']]['monitoring']
            monitoring=actual['monitoring']
            self.assertEqual({s['path'] for s in monitoring['environment_sources']
                              if s['path'].startswith('/sys/fs/cgroup')},expected_paths)
            self.assertEqual([s for s in monitoring['environment_sources'] if s['path']==operator.compaction.PATH],
                             [dict(path='/proc/sys/vm/compact_unevictable_allowed',byte_capacity=32,
                                   chunk_bytes=32,max_data_reads=2,requested=[True]*6)])
            for key in old:
                if key!='environment_sources':self.assertEqual(monitoring[key],old[key])
            for source,original in zip(monitoring['environment_sources'],old['environment_sources'],strict=True):
                expected=copy.deepcopy(original)
                if original['path'].startswith('/sys/fs/cgroup/'):
                    expected['path']=str(operator.isolation.CG/Path(original['path']).name)
                self.assertEqual(source,expected)
        for fault in ('unknown-scope','changed-monitor','missing-monitor'):
            original=copy.deepcopy(self.sizing['captures'][0]['monitoring'])
            sources=original['environment_sources']
            if fault=='unknown-scope':
                next(s for s in sources if s['path'].startswith('/sys/fs/cgroup/'))['path']='/sys/fs/cgroup/foreign/cpuset.cpus'
            elif fault=='changed-monitor':
                next(s for s in sources if s['path']==operator.compaction.PATH)['max_data_reads']=3
            else:original['environment_sources']=[s for s in sources if s['path']!=operator.compaction.PATH]
            with self.subTest(fault=fault),self.assertRaises(operator.Error):operator._request_monitoring(original)

    def test_declared_prestate_requires_exact_cpu_uint64_and_h0_bits(self):
        invalid=[]
        for value in (True,-1,2**64,1):
            rows=copy.deepcopy(self.prestate);rows[0]['value']=value;invalid.append(rows)
        rows=copy.deepcopy(self.prestate);rows[0]['cpu']=False;invalid.append(rows)
        rows=copy.deepcopy(self.prestate);rows[2]['cpu']=1;invalid.append(rows)
        rows=copy.deepcopy(self.prestate);rows[0]['observed']=True;invalid.append(rows)
        invalid.append(copy.deepcopy(self.prestate[:2]))
        with patch.object(operator,'_request_original') as read:
            for rows in invalid:
                with self.subTest(rows=rows),self.assertRaises(operator.Error):self.compile(declared_prestate=rows)
            read.assert_not_called()

    def test_both_physical_ancestry_pins_and_embedded_blueprint_are_required(self):
        relatives=('config/stage17/d310-s180-blueprint-v1.json','config/stage17/d386-s180-retained-sizing-v1.json')
        with tempfile.TemporaryDirectory(prefix='demo-request-ancestry-SOFTWARE-') as name:
            root=Path(name)
            for relative in relatives:
                path=root/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/relative).read_bytes())
            with patch.object(operator,'_REQUEST_ROOT',root):
                for relative in relatives:
                    path=root/relative;raw=path.read_bytes();path.write_bytes(raw[:-1]+b' ')
                    with self.subTest(relative=relative),self.assertRaisesRegex(operator.Error,'physical hash'):
                        self.compile()
                    path.write_bytes(raw)
        altered=copy.deepcopy(self.sizing)
        altered['blueprint']['captures'][0]['requested_geometry']['capacity']*=2
        # Isolate the semantic equality gate after the separately tested
        # physical-byte gate; no altered production pin is accepted here.
        with patch.object(operator,'_request_original',side_effect=[self.blueprint,altered]):
            with self.assertRaisesRegex(operator.Error,'embedded blueprint'):self.compile()


if __name__=='__main__':unittest.main()
