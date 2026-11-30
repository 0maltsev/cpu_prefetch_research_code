"""Constructed native control files and tiny SOFTWARE sources; no stand."""
import copy
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage17_s180_capture_controls_v1 as old
import test_stage18_pilot_publication_v1 as sources
import stage18_pilot_controls_v1 as controls


def clock(tick,origin):return dict(status=0,absolute_nanoseconds=origin+tick//1000,relative_picoseconds=tick)


def fixture(root,declaration,records,ordinal=0):
    f=old.Fixture(root);capture=declaration['captures'][ordinal];g=f.capture['requested_geometry'];pre=f.control['native_result_before_publication_returns']
    origin=pre['clock_origin']['absolute_nanoseconds'];phases=[];schedules=[];bounds=[];initial=f.resources['initial_consumer_state']
    for i,w in enumerate(capture['native_phase_windows']):
        start=1000000 if i==0 else 1000000+capture['warmup_ns']*1000+10**9
        duration=w['duration_ticks'];raw=Path(records[w['source_ordinal']]['binary']['path']).read_bytes();values=[v[0] for v in struct.iter_unpack('>Q',raw)]
        last=None if not values else start+values[-1]-w['source_origin_ticks'];plast=start if last is None else (last+999)//1000*1000+4000
        clast=start+duration+1000000;checkpoint=clast+1000000
        phases.append(dict(origin_sample=dict(absolute_nanoseconds=origin+start//1000,relative_picoseconds=start),origin_status=0,observed_origin=start,
            window=dict(origin_ticks=start,duration_ticks=duration,producer_deadline_ticks=start+duration,drain_deadline_ticks=start+duration+10**7),
            released=True,before_observed=True,during_observed=True,after_observed=True,validated=True,
            producer=dict(arrivals_finished_published=True,last_clock_status=0,last_observed_tick=plast,attempted=len(values),accepted=len(values),full=0,deadline_reached=plast>=start+duration),
            consumer=dict(drained=True,last_clock_status=0,last_observed_tick=clast,polls=len(values)+1,consumed_including_drain=len(values),empty=1),drain_checkpoint=clock(checkpoint,origin)))
        schedules.append(dict(offered=len(values),source_origin_ticks=w['source_origin_ticks'],source_horizon_ticks=w['source_horizon_ticks'],producer_wait_polls=0,
            mapped_last_deadline=last,producer_completion=clock(plast,origin),mapped_schedule_validated=True,all_arrivals_attempted=True))
        bounds.append(dict(producer_attempt_limit=max(1,len(values)),consumer_poll_limit=len(values)+1,drain_duration_ticks=10**7))
        f.resources['phase_capacity'][i]=dict(producer_primary_rows=max(1,len(values)),consumer_primary_rows=max(1,len(values)))
    pre['session']=dict(initial_queue_reset=True,scheduled=dict(lifecycle=dict(clock_origin=dict(absolute_nanoseconds=origin),stop=1,
        prepared=[True,True],private_reset=[True,True],queue_reset=True,phases=phases),schedules=schedules))
    f.final['session']=copy.deepcopy(pre['session']);f.final['clock_origin']=copy.deepcopy(pre['clock_origin'])
    for name in ('placement','working_set_class','arena_namespace','node_order_namespace'):f.control['shared_data'][name]=capture[name]
    f.control.update(schema_version=controls.CONTROL,method_id=controls.METHOD,execution_ordinal=ordinal,
        prospective_capture=copy.deepcopy(capture),requested_geometry=copy.deepcopy(g),declaration_sha256=controls.phase.tail._sha(declaration))
    for row in f.control['residency']:
        phase=row['request']['phase'];moment=row['request']['moment'];i=row['request']['region_index'];state=phases[phase];start=state['observed_origin']
        offset=f.monitoring['during_offset_ticks'][phase] if moment==1 else 0
        tick=start-30000+i*2000 if moment==0 else start+offset+i*2000 if moment==1 else state['consumer']['last_observed_tick']+1000+i*2000
        row.update(begin=clock(tick,origin),end=clock(tick+1000,origin))
        if moment==1:row.update(wait_first=clock(tick,origin),wait_last=clock(tick,origin))
    if capture['placement']=='FAR':
        g['consumer_node']=1;f.resources['workers']['consumer_stack']['requested_node']=1
        for mapping in (f.control['worker_mappings'][2],f.final['worker_mappings'][2],f.control['worker_stacks'][1],f.final['worker_stacks'][1]):mapping['requested']['requested_node']=1
        f.control['regions'][2]['expected_node']=f.control['regions'][4]['expected_node']=1
        f.control['requested_geometry']=copy.deepcopy(g)
    # Construct consistent SOFTWARE raw/source extents for the declared Stage18 counts.
    workers=f.expected_layout['workers'];positions=dict(producer=1024,consumer=1024)
    workers['schedule_offsets']=[0,((len(Path(records[capture['native_phase_windows'][0]['source_ordinal']]['binary']['path']).read_bytes())+63)//64)*64]
    for i,cap in enumerate(f.resources['phase_capacity']):
        _,pb,cb,_=controls.phase.kernel.codec.row_layout(capture['warmup_run_id' if i==0 else 'run_id'])
        for role,width in (('producer',pb),('consumer',cb)):
            p=workers['phases'][i];p[role+'_object']=128+i*128;p[role+'_raw']=positions[role]
            p['raw'][role+'_bytes']=cap[role+'_primary_rows']*width
            positions[role]=((positions[role]+p['raw'][role+'_bytes']+63)//64)*64
    for i,role in ((1,'producer'),(2,'consumer')):
        size=((positions[role]+4095)//4096)*4096
        f.expected_layout['region_bytes'][i]=size;workers[role+'_bytes']=size;f.control['regions'][i]['bytes']=size
        for mapping in (f.control['worker_mappings'][i],f.final['worker_mappings'][i]):mapping['requested']['bytes']=size;mapping['prefaulted_pages']=size//4096
    f.expected_layout['total_mapping_bytes']=sum(f.expected_layout['region_bytes'])+f.expected_layout['monitor_bytes']+3*4096
    for k in ('core_bytes','monitor_bytes','total_mapping_bytes','region_bytes'):f.control['layout'][k]=copy.deepcopy(f.expected_layout[k])
    f.control['layout']['workers']={k:copy.deepcopy(v) for k,v in workers.items() if k!='phases'}
    f.control['layout']['workers']['phases']=[dict(producer_object=p['producer_object'],consumer_object=p['consumer_object'],producer_raw=p['producer_raw'],consumer_raw=p['consumer_raw'],producer_raw_bytes=p['raw']['producer_bytes'],consumer_raw_bytes=p['raw']['consumer_bytes']) for p in workers['phases']]
    for row in f.control['residency']:
        i=row['request']['region_index'];count=1 if row['request']['moment']==1 else f.control['regions'][i]['bytes']//4096
        row['page_addresses']=[f.control['regions'][i]['address']+n*4096 for n in range(count)]
        row['page_status']=[f.control['regions'][i]['expected_node']]*count
    env=old.old.qfixture.evidence.env_fixture;body=b''.join(env.vma(r['address'],r['address']+r['bytes']) for r in f.control['regions'])
    f.control['environment_samples']=[env.sample(body,f.monitoring['environment_sources'][0],0,group) for group in range(6)]
    f.cleanup=dict(binding={k:capture[k] for k in ('shared_context_ordinal','block_id','arena_namespace','node_order_namespace')},mappings=f.cleanup)
    f.capture=capture;f.geometry=g;f.bounds=bounds;f.cpus=[r['cpu'] for r in f.hardware['prestate']];return f


class ControlsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sources.PublicationTests.setUpClass()
        for name in ('declaration','records','owner','bank_root'):setattr(cls,name,getattr(sources.PublicationTests,name))
    @classmethod
    def tearDownClass(cls):sources.PublicationTests.tearDownClass()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-d423-software-');self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.root=self.base/'original';self.root.mkdir();self.scratch=self.base/'scratch';self.scratch.mkdir()
        self.f=fixture(self.root,self.declaration,self.records)
    def write(self):
        raw=json.dumps(self.f.control,separators=(',',':')).encode();(self.root/'control.json').write_bytes(raw)
        return dict(file_name='control.json',role='STAGE18_CAPTURE_CONTROL',schema_identity=controls.CONTROL,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    def run_case(self,ordinal=0,**changes):
        f=self.f
        with self.owner.pair_for_capture(ordinal,deadline_ns=sources.previous.raw.deadline()) as pair:
            args=dict(declaration=self.declaration,owner=self.owner,pair=pair,execution_ordinal=ordinal,control_artifact=self.write(),
                final=f.final,requested_geometry=f.geometry,resources=f.resources,monitoring=f.monitoring,hardware_control=f.hardware,
                expected_layout=f.expected_layout,phase_bounds=f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',family_context_cleanup=f.cleanup,expected_hardware_cpus=f.cpus,
                reader_limits=controls.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=self.scratch,
                maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=2**23,deadline_ns=pair.deadline_ns)
            args.update(changes);return controls.validate_control_file(self.root,**args)

    def test_all54_observations_hardware_mappings_and_cleanup_are_checked(self):
        r=self.run_case();controls._validator().validate(r)
        self.assertEqual(r['recorded_residency_queries_checked'],54);self.assertEqual(r['recorded_environment_groups_checked'],6)
        self.assertTrue(r['recorded_mapping_and_cleanup_evidence_verified']);self.assertTrue(r['recorded_hardware_readbacks_verified'])
        for key in controls.FALSE_FLAGS:self.assertIs(r[key],False)
        self.assertEqual(list(self.scratch.iterdir()),[])

    def test_200_second_window_matches_approved_source_without_s180_duration_change(self):
        ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)
        self.f=fixture(self.root,self.declaration,self.records,ordinal)
        r=self.run_case(ordinal);self.assertEqual(r['phase_windows'][1]['duration_ticks'],200*10**12)
        self.assertEqual(r['requested_hardware_state'],self.declaration['captures'][ordinal]['requested_hardware_state'])

    def test_h1_full_msr_readbacks_keep_requested_and_verified_separate(self):
        ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['requested_hardware_state']=='H1')
        self.f=fixture(self.root,self.declaration,self.records,ordinal)
        for row in self.f.control['controls']:
            row['hardware']['requested_state']=1
            for cpu in row['hardware']['cpus']:cpu.update(raw_bytes=list((15).to_bytes(8,'little')),observed_value=15,expected_value=15)
        r=self.run_case(ordinal);self.assertEqual(r['recorded_readback_state'],'H1');self.assertFalse(r['hardware_state_verified'])
        self.f.control['controls'][0]['hardware']['cpus'][0]['raw_bytes'][0]^=1
        with self.assertRaises(controls.Error):self.run_case(ordinal)

    def test_page_status_addresses_query_order_and_epoch_bounds_cannot_be_substituted(self):
        original=copy.deepcopy(self.f.control)
        for mutant in ('node','address','syscall','order','time','finished'):
            self.f.control=copy.deepcopy(original);row=self.f.control['residency'][17]
            if mutant=='node':row['page_status'][0]=99
            elif mutant=='address':row['page_addresses'][0]+=4096
            elif mutant=='syscall':row['query']['syscall_return']=-1
            elif mutant=='order':self.f.control['residency'][7],self.f.control['residency'][8]=self.f.control['residency'][8],self.f.control['residency'][7]
            elif mutant=='time':row['end']['relative_picoseconds']+=1000
            else:row['finished_after']=1
            with self.subTest(mutant=mutant),self.assertRaises(controls.Error):self.run_case()

    def test_private_shared_readonly_cleanup_and_environment_failures_are_fatal(self):
        for mutant in ('private','shared','readonly','environment','overlap'):
            self.f=fixture(self.root,self.declaration,self.records)
            if mutant=='private':self.f.final['worker_mappings'][0]['unmap']['return_value']=-1
            elif mutant=='shared':self.f.cleanup['mappings']['queues']['unlock']['return_value']=-1
            elif mutant=='readonly':self.f.control['shared_data']['mappings'][0]['read_only']['return_value']=-1
            elif mutant=='environment':self.f.control['environment_samples'].pop()
            else:self.f.control['regions'][8]['address']=self.f.control['regions'][7]['address']
            with self.subTest(mutant=mutant),self.assertRaises(controls.Error):self.run_case()

    def test_bound_declaration_watchdogs_cpu_set_layout_and_typed_inputs_are_exact(self):
        for change in (dict(expected_hardware_cpus=[]),dict(maximum_metadata_bytes=1),dict(maximum_metadata_nodes=1),dict(maximum_record_count=1),dict(deadline_ns=0)):
            with self.subTest(change=change),self.assertRaises(controls.Error):self.run_case(**change)
        for mutant in ('header','declaration','origin','layout','watchdog','reset'):
            self.f=fixture(self.root,self.declaration,self.records)
            if mutant=='header':self.f.control['schema_version']='cpu-prefetch-stage17-s180-capture-control/1'
            elif mutant=='declaration':self.f.control['declaration_sha256']='0'*64
            elif mutant=='origin':self.f.control['native_result_before_publication_returns']['session']['scheduled']['lifecycle']['phases'][1]['observed_origin']+=1
            elif mutant=='layout':self.f.control['layout']['workers']['schedule_offsets'][0]+=8
            elif mutant=='watchdog':self.f.bounds[1]['consumer_poll_limit']=1
            else:self.f.control['native_result_before_publication_returns']['session']['initial_queue_reset']=False
            with self.subTest(mutant=mutant),self.assertRaises(controls.Error):self.run_case()

    def test_failed_original_hash_or_deadline_retains_original_and_cleans_scratch(self):
        binding=self.write();binding['sha256']='0'*64
        with self.assertRaises(controls.Error):self.run_case(control_artifact=binding)
        self.assertTrue((self.root/'control.json').exists());self.assertEqual(list(self.scratch.iterdir()),[])

    def test_full_u64_msr_values_preserve_nonprefetch_bits(self):
        value=2**63+256
        for row in self.f.hardware['prestate']:row['value']=value
        for row in self.f.control['hardware_preparation']['cpus']:row.update(expected_h0=value,expected_h1=value|15)
        for group in self.f.control['controls']:
            for row in group['hardware']['cpus']:row.update(raw_bytes=list(value.to_bytes(8,'little')),observed_value=value,expected_value=value)
        self.assertTrue(self.run_case()['recorded_hardware_readbacks_verified'])
        self.f.control['controls'][0]['hardware']['cpus'][0]['raw_bytes'][7]^=1
        with self.assertRaises(controls.Error):self.run_case()

    def test_hardware_set_must_include_both_workers_and_keep_declared_siblings(self):
        missing=[self.f.geometry['producer_cpu']]
        with self.assertRaises(controls.Error):self.run_case(expected_hardware_cpus=missing)
        duplicate=self.f.cpus+[self.f.cpus[0]]
        with self.assertRaises(controls.Error):self.run_case(expected_hardware_cpus=duplicate)
        self.f.control['controls'][3]['hardware']['cpus'].pop()
        with self.assertRaises(controls.Error):self.run_case()

    def test_checkpoint_counter_tls_and_during_offset_failures_are_checked(self):
        for mutant in ('checkpoint','counter','tls','offset'):
            self.f=fixture(self.root,self.declaration,self.records)
            if mutant=='checkpoint':
                pre=self.f.control['native_result_before_publication_returns'];state=pre['session']['scheduled']['lifecycle']['phases'][0]
                state['drain_checkpoint']=clock(state['consumer']['last_observed_tick'],pre['clock_origin']['absolute_nanoseconds'])
                self.f.final['session']=copy.deepcopy(pre['session'])
            elif mutant=='counter':self.f.control['controls'][2]['workers'][0]['affinity_mask'][0]=0
            elif mutant=='tls':self.f.control['tls_snapshots'][1]['fs_base']=0
            else:self.f.monitoring['during_offset_ticks'][1]=self.declaration['captures'][0]['measurement_ns']*1000
            with self.subTest(mutant=mutant),self.assertRaises(controls.Error):self.run_case()

    def test_native_full_does_not_become_a_control_failure_or_zero_loss_claim(self):
        state=self.f.control['native_result_before_publication_returns']['session']['scheduled']['lifecycle']['phases'][1]
        state['producer']['accepted']-=1;state['producer']['full']+=1
        state['consumer']['consumed_including_drain']-=1;state['consumer']['polls']-=1
        self.f.final['session']=copy.deepcopy(self.f.control['native_result_before_publication_returns']['session'])
        r=self.run_case();self.assertTrue(r['recorded_mapping_and_cleanup_evidence_verified']);self.assertFalse(r['raw_reconciliation_performed'])

    def resource_call(self,geometry,resources,hardware=None,cpus=None):
        sources=[dict(offered_count=b['producer_attempt_limit']) for b in self.f.bounds]
        return controls._resource_view(self.f.capture,geometry,resources,self.f.monitoring,self.f.hardware if hardware is None else hardware,
            self.f.expected_layout,self.f.bounds,sources,self.f.cpus if cpus is None else cpus,'TIGHT_EXACT_COUNTS_V1')

    def test_cpu_indices_fit_native_u32_and_declared_affinity_storage_before_legacy(self):
        for cpu in (2**40,1000):
            g=copy.deepcopy(self.f.geometry);r=copy.deepcopy(self.f.resources);h=copy.deepcopy(self.f.hardware)
            previous=g['producer_cpu'];g['producer_cpu']=cpu;r['workers']['producer_stack']['owner_cpu']=cpu
            for row in h['prestate']:
                if row['cpu']==previous:row['cpu']=cpu
            cpus=[cpu if value==previous else value for value in self.f.cpus]
            with self.subTest(cpu=cpu),self.assertRaises(controls.Error):self.resource_call(g,r,h,cpus)

    def test_native_placement_and_controller_constraints_are_not_just_self_consistency(self):
        for mutant in ('near','shared','controller','node'):
            g=copy.deepcopy(self.f.geometry);r=copy.deepcopy(self.f.resources)
            if mutant=='near':g['consumer_node']=1;r['workers']['consumer_stack']['requested_node']=1
            elif mutant=='shared':g['shared_node']=1
            elif mutant=='controller':r['controller_stack']['owner_cpu']=g['producer_cpu']
            else:r['controller_stack']['requested_node']=64
            with self.subTest(mutant=mutant),self.assertRaises(controls.Error):self.resource_call(g,r)

    def test_last_producer_completion_cannot_precede_last_original_due_arrival(self):
        pre=self.f.control['native_result_before_publication_returns'];scheduled=pre['session']['scheduled'];state=scheduled['lifecycle']['phases'][1]
        start=state['observed_origin'];state['producer'].update(last_observed_tick=start,deadline_reached=False)
        scheduled['schedules'][1]['producer_completion']=clock(start,pre['clock_origin']['absolute_nanoseconds'])
        self.f.final['session']=copy.deepcopy(pre['session'])
        with self.assertRaises(controls.Error):self.run_case()

    def test_terminal_consumer_causality_does_not_require_waiting_for_producer_clock_sample(self):
        pre=self.f.control['native_result_before_publication_returns'];sched=pre['session']['scheduled'];state=sched['lifecycle']['phases'][1]
        state['consumer']['last_observed_tick']=state['observed_origin'];self.f.final['session']=copy.deepcopy(pre['session'])
        with self.assertRaises(controls.Error):self.run_case()
        self.f=fixture(self.root,self.declaration,self.records)
        pre=self.f.control['native_result_before_publication_returns'];sched=pre['session']['scheduled'];state=sched['lifecycle']['phases'][1]
        tick=state['consumer']['last_observed_tick']+1000;state['producer'].update(last_observed_tick=tick,deadline_reached=True)
        sched['schedules'][1]['producer_completion']=clock(tick,pre['clock_origin']['absolute_nanoseconds']);self.f.final['session']=copy.deepcopy(pre['session'])
        self.assertTrue(self.run_case()['recorded_mapping_and_cleanup_evidence_verified'])

    def test_scratch_integrity_guard_survives_final_original_namespace_work(self):
        original_snapshot=controls._snapshot;original_guard=controls.lifecycle._originals_unchanged;vectors=[]
        def capture(*args,**kwargs):
            value,refs=original_snapshot(*args,**kwargs);vectors.extend(refs);return value,refs
        def mutate(*args,**kwargs):
            original_guard(*args,**kwargs);fd=vectors[0]._store.file.fileno();byte=os.pread(fd,1,0);os.pwrite(fd,byte,0)
        with patch.object(controls,'_snapshot',side_effect=capture),patch.object(controls.lifecycle,'_originals_unchanged',side_effect=mutate),self.assertRaises(controls.Error):self.run_case()

    def test_shared_cleanup_cannot_be_relabelled_to_another_block_or_context(self):
        original=copy.deepcopy(self.f.cleanup)
        for key in ('shared_context_ordinal','block_id','arena_namespace','node_order_namespace'):
            self.f.cleanup=copy.deepcopy(original)
            self.f.cleanup['binding'][key]=1 if key=='shared_context_ordinal' else 'WRONG'
            with self.subTest(key=key),self.assertRaises(controls.Error):self.run_case()

    def test_final_schema_mutation_of_original_is_rejected(self):
        validator=controls._validator()
        class MutatingValidator:
            def iter_errors(inner,value):
                errors=list(validator.iter_errors(value))
                with (self.root/'control.json').open('r+b') as f:b=f.read(1);f.seek(0);f.write(b);f.flush()
                return iter(errors)
        with patch.object(controls,'_validator',return_value=MutatingValidator()),self.assertRaises(controls.Error):self.run_case()


if __name__=='__main__':unittest.main()
