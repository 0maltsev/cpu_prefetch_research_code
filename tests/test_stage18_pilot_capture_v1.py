"""Combined original SOFTWARE controls/raw/node fixtures; no stand observations."""
import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import stage18_pilot_capture_v1 as capture
import test_stage18_pilot_controls_v1 as controls
import test_stage18_pilot_arena_v1 as arena


def fixture(root,declaration,records,replay,ordinal=0,*,full=False):
    f=controls.fixture(root,declaration,records,ordinal)
    f.resources['initial_consumer_state']=3
    f.geometry['capacity']=len(replay._order);f.control['requested_geometry']=copy.deepcopy(f.geometry)
    pre=f.control['native_result_before_publication_returns'];states=pre['session']['scheduled']['lifecycle']['phases'];data=[];observations=[]
    for i,kind in enumerate(('WARMUP','MEASUREMENT')):
        directory=root/kind;directory.mkdir()
        d=arena.previous.previous.raw.make_raw(directory,declaration,records,ordinal,kind=kind,full=(1,) if full else ())
        o=d['observation'];shift=states[i]['observed_origin']-o['phase_origin_relative_picoseconds']
        absolute_shift=shift//1000+pre['clock_origin']['absolute_nanoseconds']-o['clock_origin_absolute_nanoseconds']
        for p in d['producers']:
            p[2]+=shift
            for absolute in (3,5,7,9,11):
                if absolute==9 and p[14]==1:continue
                p[absolute]+=absolute_shift;p[absolute+1]+=shift
        for q in d['consumers']:
            for absolute in (2,4,6,8):q[absolute]+=absolute_shift;q[absolute+1]+=shift
        o['clock_origin_absolute_nanoseconds']=pre['clock_origin']['absolute_nanoseconds']
        o['phase_origin_relative_picoseconds']+=shift;o['drain_deadline_ticks']+=shift
        for role in ('producer','consumer'):o['streams'][role]['path']=kind+'/'+o['streams'][role]['path']
        if full:
            states[i]['producer']['accepted']-=1;states[i]['producer']['full']+=1
            states[i]['consumer']['consumed_including_drain']-=1;states[i]['consumer']['polls']-=1
        data.append(d);observations.append(o)
    f.final['session']=copy.deepcopy(pre['session'])
    raw=dict(data=data,observations=observations,before=pre,final=f.final,bounds=f.bounds)
    meta=arena.make(raw,replay,root)
    # Keep original mapping identities; enlarge only the constructed shared extents.
    for i,name in enumerate(('records','queues')):
        region=f.control['regions'][7+i];region['bytes']=meta['regions'][i]['bytes']
        for mapping in (f.control['shared_data']['mappings'][i],f.cleanup['mappings'][name]):
            mapping['requested']['bytes']=region['bytes'];mapping['prefaulted_pages']=region['bytes']//4096
        f.expected_layout['region_bytes'][7+i]=region['bytes']
    meta['published']['storage_address']=f.control['regions'][7]['address']
    base=f.control['regions'][8]['address']
    meta['shared'].update(arena_object=base,ring_object=base+64,linked_object=base+128,node_bytes=base+4096)
    f.control['shared_data'].update(meta['shared'])
    f.control.update(arena=meta['published'],phases=meta['publications'],node_order=meta['node'],node_order_count=len(replay._nodes))
    f.expected_layout['total_mapping_bytes']=sum(f.expected_layout['region_bytes'])+f.expected_layout['monitor_bytes']+3*4096
    for k in ('region_bytes','total_mapping_bytes'):f.control['layout'][k]=copy.deepcopy(f.expected_layout[k])
    for row in f.control['residency']:
        r=f.control['regions'][row['request']['region_index']];count=1 if row['request']['moment']==1 else r['bytes']//4096
        row['page_addresses']=[r['address']+i*4096 for i in range(count)];row['page_status']=[r['expected_node']]*count
    env=controls.old.old.qfixture.evidence.env_fixture;body=b''.join(env.vma(r['address'],r['address']+r['bytes']) for r in f.control['regions'])
    f.control['environment_samples']=[env.sample(body,f.monitoring['environment_sources'][0],0,group) for group in range(6)]
    return f


class CaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        arena.ArenaTests.setUpClass()
        for name in ('declaration','records','owner','population','bank_root','replay'):setattr(cls,name,getattr(arena.ArenaTests,name))
    @classmethod
    def tearDownClass(cls):arena.ArenaTests.tearDownClass()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-d424-software-');self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.root=self.base/'original';self.root.mkdir();self.scratch=self.base/'scratch';self.scratch.mkdir()
        self.f=fixture(self.root,self.declaration,self.records,self.replay)
    def candidate(self):
        out=tempfile.NamedTemporaryFile('w+b',dir=self.base,delete=False);self.addCleanup(out.close);return out
    def write(self):
        raw=json.dumps(self.f.control,separators=(',',':')).encode();(self.root/'control.json').write_bytes(raw)
        return dict(file_name='control.json',role='STAGE18_CAPTURE_CONTROL',schema_identity=controls.controls.CONTROL,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    def run_case(self,ordinal=0,**changes):
        f=self.f;outputs=changes.pop('candidates',[self.candidate(),self.candidate()])
        with self.owner.pair_for_capture(ordinal,deadline_ns=arena.previous.previous.raw.deadline()) as pair:
            args=dict(declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,execution_ordinal=ordinal,replay=self.replay,
                control_artifact=self.write(),final=f.final,requested_geometry=f.geometry,resources=f.resources,monitoring=f.monitoring,
                hardware_control=f.hardware,expected_layout=f.expected_layout,phase_bounds=f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',
                family_context_cleanup=f.cleanup,expected_hardware_cpus=f.cpus,
                reader_limits=controls.controls.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=self.scratch,
                maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=4096,
                maximum_schedule_payload_bytes=1024**2,candidates=outputs,deadline_ns=pair.deadline_ns)
            args.update(changes);return capture.validate_capture(self.root,**args)

    def test_original_control_derives_both_raw_phases_and_node_replay(self):
        r=self.run_case();capture._validator().validate(r)
        self.assertTrue(r['combined_recorded_capture_evidence_verified'])
        self.assertEqual(r['controls_report']['recorded_residency_queries_checked'],54)
        self.assertTrue(r['arena_report']['original_node_order_bytes_verified'])
        self.assertTrue(r['arena_report']['publication_report']['lifecycle_report']['both_original_raw_phases_reconciled'])
        self.assertEqual(r['measurement_estimability_gate'],'UNRESOLVED')
        self.assertTrue(r['raw_reconciliation_performed'])
        self.assertFalse(r['controls_report']['raw_reconciliation_performed'])
        for k in capture.FALSE_FLAGS:self.assertIs(r[k],False)
        self.assertEqual(list(self.scratch.iterdir()),[])

    def test_full_evidence_is_retained_with_failed_zero_loss_gate(self):
        self.root=self.base/'full';self.root.mkdir()
        self.f=fixture(self.root,self.declaration,self.records,self.replay,full=True)
        r=self.run_case();phases=r['arena_report']['publication_report']['lifecycle_report']['phase_reports']
        self.assertEqual([p['reconciliation']['full_count'] for p in phases],[1,1])
        self.assertEqual(r['measurement_estimability_gate'],'FAIL')

    def test_wrong_geometry_or_context_replay_fails_before_writes(self):
        outputs=[self.candidate(),self.candidate()];g=copy.deepcopy(self.f.geometry);g['capacity']=2048
        with self.assertRaises(capture.Error):self.run_case(requested_geometry=g,candidates=outputs)
        self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])

    def test_original_phase_publication_mismatch_fails_before_writes(self):
        self.f.control['phases'][1]['producer_snapshot']['row_capacity']+=1;outputs=[self.candidate(),self.candidate()]
        with self.assertRaises(capture.Error):self.run_case(candidates=outputs)
        self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])

    def test_control_node_or_raw_cannot_alias_output(self):
        for name in ('control.json','node-order.bin','MEASUREMENT/producer.bin'):
            self.write();path=self.root/name;raw=path.read_bytes()
            with path.open('r+b') as out,self.subTest(name=name),self.assertRaises(capture.Error):self.run_case(candidates=[out,self.candidate()])
            self.assertEqual(path.read_bytes(),raw)

    def test_failed_raw_retains_all_originals_and_private_candidates(self):
        path=self.root/'MEASUREMENT/consumer.bin';path.write_bytes(path.read_bytes()[:-1]);outputs=[self.candidate(),self.candidate()]
        with self.assertRaises(capture.Error) as raised:self.run_case(candidates=outputs)
        self.assertTrue(raised.exception.audit['partial_evidence_must_be_retained'])
        self.assertTrue(path.exists());self.assertTrue(all(Path(c.name).exists() for c in outputs))
        self.assertEqual(list(self.scratch.iterdir()),[])

    def test_layout_regions_and_requested_geometry_cannot_disagree(self):
        self.f.control['regions'][7]['address']+=4096;outputs=[self.candidate(),self.candidate()]
        with self.assertRaises(capture.Error):self.run_case(candidates=outputs)
        self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])

    def test_outer_schema_mutation_of_original_or_candidate_is_rejected(self):
        validator=capture._validator()
        for target in ('node-order.bin','control.json','MEASUREMENT/producer.bin','candidate'):
            outputs=[self.candidate(),self.candidate()]
            class Mutating:
                def iter_errors(inner,value):
                    errors=list(validator.iter_errors(value));out=outputs[0] if target=='candidate' else (self.root/target).open('r+b')
                    try:out.seek(0);b=out.read(1);out.seek(0);out.write(b);out.flush()
                    finally:
                        if target!='candidate':out.close()
                    return iter(errors)
            with self.subTest(target=target),patch.object(capture,'_validator',return_value=Mutating()),self.assertRaises(capture.Error):self.run_case(candidates=outputs)

    def test_scratch_stays_live_through_raw_join_and_final_validation(self):
        actual=capture.arena.validate_capture
        def check(*args,**kwargs):
            self.assertTrue(any(self.scratch.iterdir()));return actual(*args,**kwargs)
        with patch.object(capture.arena,'validate_capture',side_effect=check):self.run_case()
        self.assertEqual(list(self.scratch.iterdir()),[])

    def test_deadline_and_limits_reject_without_writes(self):
        for changes in (dict(deadline_ns=0),dict(maximum_schedule_payload_bytes=1),dict(maximum_metadata_bytes=1),dict(maximum_record_count=4095)):
            outputs=[self.candidate(),self.candidate()]
            with self.subTest(changes=changes),self.assertRaises(capture.Error):self.run_case(candidates=outputs,**changes)
            self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])

    def test_200_second_window_and_h1_use_the_same_original_control_path(self):
        for name,ordinal in [('long',next(c['execution_ordinal'] for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)),
                             ('h1',next(c['execution_ordinal'] for c in self.declaration['captures'] if c['requested_hardware_state']=='H1'))]:
            self.root=self.base/name;self.root.mkdir();context=self.declaration['captures'][ordinal]['shared_context_ordinal']
            self.replay=capture.arena.compile_context(self.declaration,shared_context_ordinal=context,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
                maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,
                deadline_ns=arena.previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+300*10**9)
            self.f=fixture(self.root,self.declaration,self.records,self.replay,ordinal)
            if name=='h1':
                for group in self.f.control['controls']:
                    group['hardware']['requested_state']=1
                    for cpu in group['hardware']['cpus']:cpu.update(raw_bytes=list((15).to_bytes(8,'little')),observed_value=15,expected_value=15)
            r=self.run_case(ordinal)
            if name=='long':self.assertEqual(r['controls_report']['phase_windows'][1]['duration_ticks'],200*10**12)
            else:self.assertEqual(r['controls_report']['recorded_readback_state'],'H1')

    def test_final_reader_work_cannot_hide_raw_or_candidate_mutation(self):
        actual=capture.lifecycle._originals_unchanged
        for candidate in (False,True):
            outputs=[self.candidate(),self.candidate()]
            def mutate(root,fd,dirs,streams,epochs,deadline):
                actual(root,fd,dirs,streams,epochs,deadline)
                if len(streams)==1 and streams[0].label=='original Stage18 control':
                    out=outputs[0] if candidate else (self.root/'MEASUREMENT/producer.bin').open('r+b')
                    try:out.seek(0);b=out.read(1);out.seek(0);out.write(b);out.flush()
                    finally:
                        if not candidate:out.close()
            with self.subTest(candidate=candidate),patch.object(capture.lifecycle,'_originals_unchanged',side_effect=mutate),self.assertRaises(capture.Error):
                self.run_case(candidates=outputs)

    def test_wrong_pinned_root_is_rejected_before_join_writes(self):
        actual=capture.arena.validate_capture;fd=os.open(self.bank_root,os.O_RDONLY|os.O_DIRECTORY);self.addCleanup(os.close,fd)
        for wrong in (fd,True,-1):
            outputs=[self.candidate(),self.candidate()]
            def replace(*args,**kwargs):kwargs['primary_root_fd']=wrong;return actual(*args,**kwargs)
            with self.subTest(fd=wrong),patch.object(capture.arena,'validate_capture',side_effect=replace),self.assertRaises(capture.Error):
                self.run_case(candidates=outputs)
            self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])


if __name__=='__main__':unittest.main()
