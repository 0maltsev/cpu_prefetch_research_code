"""Real cold native layout boundary; all requests are synthetic and unobserved."""
import argparse
import copy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_pilot_layout_v1 as layout
import stage18_pilot_input_v1 as inputs
import stage17_formal_archive_runtime_v1 as runtime
import stage17_raw_stream_decoder_v1 as wire
from test_stage18_pilot_input_v1 import fixture as input_fixture


def fixture(declaration):
    contexts=[]
    for row in declaration['shared_contexts']:
        far=row['placement']=='FAR'
        contexts.append(dict(shared_context_ordinal=row['shared_context_ordinal'],
            requested_geometry=dict(capacity=1024,cache_line_bytes=64,base_page_bytes=4096,
                producer_cpu=0,consumer_cpu=8 if far else 1,producer_node=0,consumer_node=1 if far else 0,shared_node=0),
            r2_distance=dict(cache_lines=2,calibration_sha256='a'*64)))
    captures=[]
    def stack(cpu,node):return dict(bytes=8192,requested_base_page_bytes=4096,owner_cpu=cpu,requested_node=node)
    for row in declaration['captures']:
        geo=contexts[row['shared_context_ordinal']]['requested_geometry']
        capacities=[dict(producer_primary_rows=p['count_ceiling'],consumer_primary_rows=p['count_ceiling'])
            for p in row['native_phase_windows']]
        captures.append(dict(execution_ordinal=row['execution_ordinal'],
            resources=dict(workers=dict(producer_stack=stack(geo['producer_cpu'],geo['producer_node']),
                consumer_stack=stack(geo['consumer_cpu'],geo['consumer_node'])),controller_stack=stack(2,0),
                tls_module_capacity=8,thread_stat_bytes=4096,thread_status_bytes=4096,thread_affinity_words=4,
                initial_consumer_state=17,phase_capacity=capacities),
            monitoring=dict(during_first_page=[0]*9,during_page_count=[1]*9,during_offset_ticks=[1,1],
                observer_wait_poll_limit=1_000_000,control_region_index=0,environment_sources=[],
                counter_limits=[[dict(minor_faults=None,major_faults=None,voluntary_switches=None,involuntary_switches=None)
                    for _ in range(2)] for _ in range(2)]),
            hardware=dict(identity=dict(family=6,model=62),declared_prestate=[dict(cpu=cpu,value=0) for cpu in (0,1,8)],
                software_prefetch_mapping_id='X86-64-PREFETCHT0-ONLY-v1'),
            phases=[dict(producer_attempt_limit=p['count_ceiling'],consumer_poll_limit=2048,drain_duration_ticks=20_000_000)
                    for p in row['native_phase_windows']],barrier_poll_limit=5_000_000))
    return dict(context_requests=contexts,capture_requests=captures)


class LayoutTests(unittest.TestCase):
    native=None

    @staticmethod
    def deadline():return time.monotonic_ns()+90*10**9

    @classmethod
    def setUpClass(cls):
        cls.declaration=inputs.build(**input_fixture(),deadline_ns=cls.deadline())
        cls.requests=fixture(cls.declaration)
        cls.request=layout.prepare(cls.declaration,**cls.requests,deadline_ns=cls.deadline())
        raw=cls.native.read_bytes()
        cls.image=runtime.ImageBinding(cls.native,len(raw),hashlib.sha256(raw).hexdigest())
        cls.proof=layout.describe(cls.declaration,**cls.requests,image=cls.image,deadline_ns=cls.deadline())

    def native_call(self,request):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'metadata.json';path.write_bytes(layout.archive.canonical(request))
            return subprocess.run([str(self.native),str(path)],capture_output=True,timeout=30)

    def test_actual_native_complete_matrix_is_only_ceiling_software_evidence(self):
        proof=self.proof;report=proof['report']
        self.assertEqual(len(report['captures']),1440);self.assertEqual(len(report['contexts']),48)
        self.assertEqual(proof['native_image_sha256'],self.image.sha256)
        self.assertEqual(report['native_request_sha256'],layout.sha(self.request))
        self.assertEqual(report['declaration_sha256'],layout.sha(self.declaration))
        self.assertTrue(proof['native_input_adapter_implemented']);self.assertTrue(proof['native_layouts_computed'])
        for key in inputs.UNQUALIFIED_FIELDS:
            if key!='native_input_adapter_implemented':self.assertIs(proof[key],False,key)
        self.assertFalse(proof['hardware_observation_performed']);self.assertFalse(proof['source_payload_verification_performed'])

    def test_all_packages_blocks_and_approved_durations_reach_native_calculator(self):
        self.assertEqual({r['package'] for r in self.request['captures']},{'R0','R1','R2','L0','L1'})
        for block in range(8):
            rows=self.request['captures'][180*block:180*(block+1)]
            self.assertEqual({r['cell_ordinal'] for r in rows},set(range(180)))
        durations={r['measurement_ns']//10**9 for r in self.request['captures']}
        self.assertEqual(durations,{5,6,7,8,11,33,83,133,171,200})
        self.assertEqual(sum(r['warmup_ns']+r['measurement_ns'] for r in self.request['captures'])+960*10**9,96080*10**9)

    def test_strict_schema_matches_native_requested_boundary(self):
        schema=json.loads((ROOT/'config/schemas/stage18-pilot-native-layout-request-v1.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
        validator.validate(self.request)
        request=copy.deepcopy(self.request);request['captures'][0]['execution_authority']=True
        self.assertFalse(validator.is_valid(request))

    def test_layout_raw_bytes_match_independent_wire_width_and_mapping_accounting(self):
        for requested,result in zip(self.request['captures'],self.proof['report']['captures'],strict=True):
            expected=result['expected_layout'];regions=expected['region_bytes'];workers=expected['workers']
            self.assertEqual(len(regions),9)
            self.assertEqual(expected['total_mapping_bytes'],sum(regions)+expected['monitor_bytes']+3*4096)
            for i,run in enumerate((requested['warmup_run_id'],requested['run_id'])):
                _,pw,cw,_=wire.row_layout(run)
                capacities=requested['resources']['phase_capacity'][i]
                raw=workers['phases'][i]['raw']
                self.assertEqual(raw['producer_bytes'],capacities['producer_primary_rows']*pw)
                self.assertEqual(raw['consumer_bytes'],capacities['consumer_primary_rows']*cw)
            context=self.proof['report']['contexts'][requested['shared_context_ordinal']]
            schedule_bytes=sum(p['count_ceiling']*8 for p in requested['phases'])
            self.assertEqual(regions[0],(schedule_bytes+4095)//4096*4096)
            self.assertEqual(regions[7],context['records_bytes'])
            self.assertEqual(regions[8],context['queues_bytes'])

    def test_phase_origin_and_variable_per_block_ceilings_preserved(self):
        args=input_fixture();args['source_limits'][0]['maximum_offered_count']=64
        changed=inputs.build(**args,deadline_ns=self.deadline());reqs=fixture(changed)
        result=layout.describe(changed,**reqs,image=self.image,deadline_ns=self.deadline())
        request=layout.prepare(changed,**reqs,deadline_ns=self.deadline())
        for row in request['captures']:
            self.assertEqual(row['phases'][1]['source_origin_ticks'],17)
        first=[i for i,r in enumerate(request['captures']) if r['phases'][0]['source_ordinal']==0]
        self.assertEqual(len(first),10)
        for i in first:
            self.assertEqual(request['captures'][i]['phases'][0]['count_ceiling'],64)
            self.assertGreater(result['report']['captures'][i]['expected_layout']['workers']['phases'][0]['raw']['producer_bytes'],
                               self.proof['report']['captures'][i]['expected_layout']['workers']['phases'][0]['raw']['producer_bytes'])
        self.assertEqual(request['captures'][180]['phases'][0]['count_ceiling'],8)

    def test_billion_row_ceiling_is_sized_without_allocating_represented_arrays(self):
        request=copy.deepcopy(self.request)
        for row in request['captures']:
            for phase,capacity in zip(row['phases'],row['resources']['phase_capacity'],strict=True):
                phase['count_ceiling']=phase['producer_attempt_limit']=10**9
                capacity['producer_primary_rows']=capacity['consumer_primary_rows']=10**9
        result=self.native_call(request)
        self.assertEqual(result.returncode,0,result.stderr[:1024])
        report=json.loads(result.stdout)
        self.assertGreater(report['captures'][0]['expected_layout']['total_mapping_bytes'],10**11)
        self.assertLess(len(result.stdout),layout.METADATA_LIMIT)

    def test_native_refuses_matrix_source_geometry_resource_and_overflow_drift(self):
        def change(name,request):
            row=request['captures'][0];context=request['contexts'][0]
            if name=='missing_capture':request['captures'].pop()
            elif name=='missing_context':request['contexts'].pop()
            elif name=='selector':request['approved_selector_sha256']='0'*64
            elif name=='method':request['approved_method_contract_sha256']='0'*64
            elif name=='basis':request['source_count_basis']='EXACT_DECLARED_COUNTS'
            elif name=='duration':row['measurement_ns']=10**9
            elif name=='duplicate_cell':request['captures'][1]['cell_ordinal']=row['cell_ordinal']
            elif name=='wholeplot':row['requested_hardware_state']='H1'
            elif name=='context':row['shared_context_ordinal']=6
            elif name=='seed':request['contexts'][6]['seed_hex']=context['seed_hex']
            elif name=='page':context['requested_geometry']['base_page_bytes']=3
            elif name=='cpu':row['resources']['workers']['consumer_stack']['owner_cpu']=0
            elif name=='node':context['requested_geometry']['consumer_node']=1
            elif name=='stack_page':row['resources']['controller_stack']['requested_base_page_bytes']=8192
            elif name=='prestate':row['hardware']['declared_prestate']=[]
            elif name=='distance':context['r2_distance']['cache_lines']=0
            elif name=='capacity':row['resources']['phase_capacity'][0]['producer_primary_rows']=1
            elif name=='attempt':row['phases'][0]['producer_attempt_limit']=1
            elif name=='endpoint':row['phases'][0]['source_horizon_ticks']+=1
            elif name=='source_pair':request['captures'][1]['phases'][0]['namespace_id']='other'
            elif name=='source_ordinal':row['phases'][0]['source_ordinal']=2
            elif name=='monitor':row['monitoring']['during_page_count'][0]=2**63
            elif name=='overflow':row['resources']['phase_capacity'][0]['producer_primary_rows']=2**64-1
            elif name=='live_source':row['phases'][0]['offered_count']=8
            elif name=='verified_page':row['resources']['controller_stack']['verified_base_page_bytes']=4096
            elif name=='bool':row['cell_ordinal']=False
            elif name=='float':row['phases'][0]['count_ceiling']=8.5
        names=('missing_capture','missing_context','selector','method','basis','duration','duplicate_cell','wholeplot','context',
               'seed','page','cpu','node','stack_page','prestate','distance','capacity','attempt','endpoint','source_pair',
               'source_ordinal','monitor','overflow','live_source','verified_page','bool','float')
        for name in names:
            request=copy.deepcopy(self.request);change(name,request)
            with self.subTest(name=name):self.assertNotEqual(self.native_call(request).returncode,0)

    def test_wrapper_replays_d411_and_rejects_missing_or_unselected_controls(self):
        declaration=copy.deepcopy(self.declaration);declaration['captures'][0]['measurement_ns']+=1
        with self.assertRaises(layout.Error):layout.prepare(declaration,**self.requests,deadline_ns=self.deadline())
        for key in ('context_requests','capture_requests'):
            requests=copy.deepcopy(self.requests);requests[key].pop()
            with self.subTest(key=key),self.assertRaises(layout.Error):layout.prepare(self.declaration,**requests,deadline_ns=self.deadline())
        for key,value in (('execution_ordinal',0.0),('execution_authority',True)):
            requests=copy.deepcopy(self.requests);requests['capture_requests'][0][key]=value
            with self.subTest(key=key),self.assertRaises(layout.Error):layout.prepare(self.declaration,**requests,deadline_ns=self.deadline())

    def test_wrapper_refuses_wrong_image_deadline_and_metadata_bound(self):
        with self.assertRaises(layout.Error):layout.describe(self.declaration,**self.requests,
            image=replace(self.image,sha256='0'*64),deadline_ns=self.deadline())
        with self.assertRaises(layout.Error):layout.describe(self.declaration,**self.requests,image=self.image,deadline_ns=1)
        requests=copy.deepcopy(self.requests);requests['context_requests'][0]['extra']='x'*(layout.METADATA_LIMIT+1)
        with self.assertRaises(layout.Error):layout.prepare(self.declaration,**requests,deadline_ns=self.deadline())

    def test_wrapper_rejects_report_rebinding_and_false_readiness(self):
        for field,value in (('native_request_sha256','0'*64),('execution_authority',True),('source_count_basis','EXACT_DECLARED_COUNTS')):
            report=copy.deepcopy(self.proof['report']);report[field]=value
            with patch.object(layout,'_run',return_value=report),self.subTest(field=field),self.assertRaises(layout.Error):
                layout.describe(self.declaration,**self.requests,image=self.image,deadline_ns=self.deadline())

    def test_missing_malformed_layouts_and_extra_authority_cannot_be_proof(self):
        for change in ('missing_layout','missing_shared','negative','float','extra_authority','bad_total'):
            report=copy.deepcopy(self.proof['report'])
            if change=='missing_layout':del report['captures'][0]['expected_layout']
            elif change=='missing_shared':del report['contexts'][0]['records_bytes']
            elif change=='negative':report['captures'][0]['expected_layout']['workers']['phases'][0]['raw']['producer_bytes']=-1
            elif change=='float':report['captures'][0]['expected_layout']['region_bytes'][0]=4096.0
            elif change=='extra_authority':report['captures'][0]['expected_layout']['launch_ready']=True
            else:report['captures'][0]['expected_layout']['total_mapping_bytes']+=4096
            with patch.object(layout,'prepare',return_value=self.request),patch.object(layout,'_run',return_value=report),\
                 self.subTest(change=change),self.assertRaises(layout.Error):
                layout.describe(self.declaration,**self.requests,image=self.image,deadline_ns=self.deadline())

    def test_aggregate_and_escaped_metadata_reject_before_canonical_encoding(self):
        for value in (['x'*(layout.METADATA_LIMIT//2)]*2,['\0'*(layout.METADATA_LIMIT//5)]):
            with patch.object(layout.archive,'canonical',side_effect=AssertionError('encoding must not happen')),\
                 self.assertRaises(layout.Error):layout._metadata(value,self.deadline())

    def test_native_pipe_bounds_and_timeout_reap_the_owned_child(self):
        popen=subprocess.Popen
        for script in ('import os;os.write(1,b"x"*4097)',
                       'import os;os.write(2,b"x"*4097)',
                       'import time;time.sleep(10)'):
            children=[]
            def start(*args,**kwargs):
                child=popen([sys.executable,'-B','-c',script],stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                children.append(child);return child
            with patch.object(layout,'prepare',return_value=self.request),patch.object(layout.subprocess,'Popen',side_effect=start),\
                 patch.object(layout,'METADATA_LIMIT',4096),patch.object(layout,'STDERR_LIMIT',4096),\
                 self.subTest(script=script),self.assertRaises(layout.Error):
                layout.describe(self.declaration,**self.requests,image=self.image,deadline_ns=time.monotonic_ns()+2*10**9)
            self.assertEqual(len(children),1);self.assertIsNotNone(children[0].poll())
            self.assertTrue(children[0].stdout.closed);self.assertTrue(children[0].stderr.closed)

    def test_cli_rejects_malformed_and_excessive_metadata_without_native_action(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'bad.json'
            for raw in (b'{',b'[]',b'{"x":1,"x":2}',b'['*10000+b']'*10000,b' '*(layout.METADATA_LIMIT+1)):
                path.write_bytes(raw)
                result=subprocess.run([str(self.native),str(path)],capture_output=True,timeout=30)
                self.assertNotEqual(result.returncode,0);self.assertFalse(result.stdout)
        result=subprocess.run([str(self.native)],capture_output=True,timeout=30)
        self.assertNotEqual(result.returncode,0)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True)
    args,remaining=parser.parse_known_args();LayoutTests.native=args.native.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
