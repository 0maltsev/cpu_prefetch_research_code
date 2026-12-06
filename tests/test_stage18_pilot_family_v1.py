"""Expanded family metadata from one real tiny SOFTWARE capture, not1440 runs."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_family_v1 as family
import test_stage18_pilot_capture_v1 as previous


def deadline():return time.monotonic_ns()+180*10**9


class FamilyFixture:
    def __init__(self,declaration,template):
        self.declaration=declaration;self.template=template;self.digest=family.sha(declaration)
        self.starts=[];self.ends=[];self.plots=[];tick=10**12
        self.hardware=copy.deepcopy(template['hardware_control']);self.cleanups={};self.shared={}
        for context in declaration['shared_contexts']:
            index=context['shared_context_ordinal'];value=copy.deepcopy(template['shared_data']);cleanup=copy.deepcopy(template['family_context_cleanup'])
            for k in ('placement','working_set_class','arena_namespace','node_order_namespace'):value[k]=context[k]
            cleanup['binding']={k:context[k] for k in ('shared_context_ordinal','block_id','arena_namespace','node_order_namespace')}
            # Deliberately reuse virtual addresses in later, disjoint block lifetimes.
            for i,name in enumerate(('records','queues')):
                address=0x10000000000+(index%6)*0x10000000+i*0x1000000
                value['mappings'][i]['mapping']['address']=address;cleanup['mappings'][name]['mapping']['address']=address
            base=value['mappings'][1]['mapping']['address'];value.update(arena_object=base,ring_object=base+64,linked_object=base+128,node_bytes=base+4096)
            self.shared[index]=value;self.cleanups[index]=cleanup
        pre=self.hardware['prestate']
        for plot in declaration['whole_plots']:
            begin=tick;end=begin+plot['recovery_before_ns'];first=plot['first_execution_ordinal']
            for row in declaration['captures'][first:first+90]:
                tick=end if row['execution_ordinal']==first else tick
                self.starts.append(tick);tick+=(row['warmup_ns']+row['measurement_ns'])+10**6;self.ends.append(tick)
                tick+=10**6
            state=plot['requested_hardware_state'];restore_begin=tick;restore_end=tick+1000000;tick=restore_end+1000000
            self.plots.append(dict(whole_plot_ordinal=plot['whole_plot_ordinal'],block_id=plot['block_id'],requested_hardware_state=state,
                recovery=dict(begin_absolute_nanoseconds=begin,end_absolute_nanoseconds=end,begin_status=0,end_status=0),
                restore_begin_absolute_nanoseconds=restore_begin,restore_end_absolute_nanoseconds=restore_end,
                apply_readbacks=[dict(cpu=r['cpu'],complete_value=r['value']|15) for r in pre] if state=='H1' else [],
                restore_readbacks=[dict(cpu=r['cpu'],complete_value=r['value']) for r in reversed(pre)] if state=='H1' else [],
                independent_restore_observations=[dict(cpu=r['cpu'],requested_prestate=r['value'],observed_value=r['value'],read_succeeded=True) for r in pre]))
        self.contexts=[]
        for context in declaration['shared_contexts']:
            index=context['shared_context_ordinal'];rows=[r['execution_ordinal'] for r in declaration['captures'] if r['shared_context_ordinal']==index]
            first=min(rows);last=max(rows)
            self.contexts.append(dict(shared_context_ordinal=index,begin_absolute_nanoseconds=self.starts[first]-1,
                release_begin_absolute_nanoseconds=self.ends[last]+1,release_end_absolute_nanoseconds=self.ends[last]+2,
                cleanup=copy.deepcopy(self.cleanups[index])))
        self.metadata=dict(schema_version=family.NATIVE,declaration_sha256=self.digest,family_id='SOFTWARE-D425',
            boot_id='SOFTWARE-NO-STAND-BOOT',clock_suite_id=family.capture.phase.kernel.raw.CLOCK_SUITE_ID,status='COMPLETE',
            whole_plots=self.plots,contexts=self.contexts,execution_authority=False,phase18_authority=False)

    def frames(self,count=1440):
        for ordinal,row in enumerate(self.declaration['captures'][:count]):
            frame=copy.deepcopy(self.template);context=row['shared_context_ordinal'];shared=self.shared[context]
            frame.update(execution_ordinal=ordinal,run_id=row['run_id'],declaration_sha256=self.digest,
                capture_binding={k:row[k] for k in family.BINDING},shared_data=copy.deepcopy(shared),family_context_cleanup=copy.deepcopy(self.cleanups[context]),
                observed_begin_absolute_nanoseconds=self.starts[ordinal],observed_end_absolute_nanoseconds=self.ends[ordinal],
                recorded_readback_state=row['requested_hardware_state'],prospective_capture_sha256=family.sha(row))
            frame['original_control_artifact']['sha256']=hashlib.sha256(('SOFTWARE-CONTROL-'+str(ordinal)).encode()).hexdigest()
            frame['combined_capture_report_sha256']=hashlib.sha256(('SOFTWARE-CAPTURE-'+str(ordinal)).encode()).hexdigest()
            warm=frame['observed_begin_absolute_nanoseconds']+30
            measure=warm+row['warmup_ns']+1000
            frame['phase_windows']=[dict(begin_absolute_nanoseconds=warm,checkpoint_absolute_nanoseconds=measure-1,duration_ticks=row['warmup_ns']*1000),dict(begin_absolute_nanoseconds=measure,checkpoint_absolute_nanoseconds=frame['observed_end_absolute_nanoseconds'],duration_ticks=row['measurement_ns']*1000)]
            for i,source in enumerate(frame['phase_sources']):
                scheduled=self.declaration['schedules'][row['native_phase_windows'][i]['source_ordinal']]
                for k in ('source_ordinal','artifact_id','phase','origin_ticks','horizon_ticks'):source[k]=scheduled[k]
                source['canonical_sha256']=hashlib.sha256(('SOFTWARE-SOURCE-'+str(source['source_ordinal'])).encode()).hexdigest()
            frame['requested_geometry']['consumer_node']=0 if row['placement']=='NEAR' else 1
            frame['shared_regions']=[dict(address=m['mapping']['address'],bytes=m['requested']['bytes'],expected_node=m['requested']['requested_node']) for m in shared['mappings']]
            frame['replay_binding_sha256']=hashlib.sha256(('SOFTWARE-REPLAY-'+str(context)).encode()).hexdigest()
            frame['shared_identity_sha256']=family.sha(dict(shared_data=shared,geometry=frame['requested_geometry'],node_sha256=frame['node_order_sha256'],replay_binding_sha256=frame['replay_binding_sha256']))
            yield frame


class FamilyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous.CaptureTests.setUpClass();cls.declaration=previous.CaptureTests.declaration
        case=previous.CaptureTests('test_original_control_derives_both_raw_phases_and_node_replay');case.setUp()
        try:
            f=case.f
            with case.owner.pair_for_capture(0,deadline_ns=previous.arena.previous.previous.raw.deadline()) as pair:
                args=dict(declaration=case.declaration,population=case.population,owner=case.owner,pair=pair,execution_ordinal=0,replay=case.replay,
                    control_artifact=case.write(),final=f.final,requested_geometry=f.geometry,resources=f.resources,monitoring=f.monitoring,hardware_control=f.hardware,
                    expected_layout=f.expected_layout,phase_bounds=f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',family_context_cleanup=f.cleanup,expected_hardware_cpus=f.cpus,
                    reader_limits=previous.controls.controls.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=case.scratch,
                    maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=4096,
                    maximum_schedule_payload_bytes=1024**2,candidates=[case.candidate(),case.candidate()],deadline_ns=pair.deadline_ns)
                cls.template=family.validate_family_capture(case.root,observation_binding=dict(family_id='SOFTWARE-D425',boot_id='SOFTWARE-NO-STAND-BOOT'),maximum_family_metadata_bytes=1024**2,maximum_family_metadata_nodes=50000,**args)
                validator=family._validator('frame');cls.guard_fault_attempted=False
                class Mutating:
                    def iter_errors(inner,value):
                        errors=list(validator.iter_errors(value));cls.guard_fault_attempted=True
                        with (case.root/'control.json').open('r+b') as out:b=out.read(1);out.seek(0);out.write(b);out.flush()
                        return iter(errors)
                args['candidates']=[case.candidate(),case.candidate()]
                with patch.object(family,'_validator',return_value=Mutating()),case.assertRaises(family.Error):
                    family.validate_family_capture(case.root,observation_binding=dict(family_id='SOFTWARE-D425',boot_id='SOFTWARE-NO-STAND-BOOT'),maximum_family_metadata_bytes=1024**2,maximum_family_metadata_nodes=50000,**args)
            assert not list(case.scratch.iterdir())
        finally:case.doCleanups();previous.CaptureTests.tearDownClass()
    def setUp(self):self.f=FamilyFixture(self.declaration,self.template)
    def run_case(self,frames=None,**changes):
        args=dict(declaration=self.declaration,frames=self.f.frames() if frames is None else frames,native_result=self.f.metadata,
            hardware_control=self.f.hardware,maximum_frame_bytes=1024**2,maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=100000,
            maximum_total_frame_bytes=128*1024**2,deadline_ns=deadline())
        args.update(changes);return family.validate_family(**args)
    def test_full_matrix_shared_lifetimes_restoration_and_recovery_are_recorded_only(self):
        r=self.run_case();self.assertEqual((r['captures_checked'],r['contexts_checked'],r['whole_plots_checked']),(1440,48,16))
        self.assertTrue(r['recorded_family_consistency_verified']);self.assertEqual(r['status'],'COMPLETE')
        for k in family.FALSE_FLAGS:self.assertIs(r[k],False)
    def test_real_family_capture_frame_binds_original_combined_validation(self):
        family._validator('frame').validate(self.template)
        self.assertTrue(self.template['original_control_derived']);self.assertEqual(self.template['recorded_residency_queries_checked'],54)
    def test_frame_schema_work_stays_inside_original_file_guards(self):
        self.assertTrue(self.guard_fault_attempted)
    def test_missing_duplicate_reordered_and_extra_frames_fail(self):
        for kind in ('missing','duplicate','order','extra'):
            def frames():
                for i,frame in enumerate(self.f.frames()):
                    if kind=='missing' and i==1439:return
                    if kind=='duplicate' and i==1:frame['execution_ordinal']=0
                    if kind=='order' and i==0:frame['execution_ordinal']=1
                    yield frame
                if kind=='extra':yield copy.deepcopy(self.template)
            with self.subTest(kind=kind),self.assertRaises(family.Error):self.run_case(frames())
    def test_wrong_context_shared_mutation_or_cleanup_is_rejected(self):
        for kind in ('context','mapping','node','cleanup'):
            def frames():
                for i,frame in enumerate(self.f.frames()):
                    if i==8:
                        if kind=='context':frame['capture_binding']['shared_context_ordinal']+=1
                        elif kind=='mapping':frame['shared_data']['arena_object']+=64
                        elif kind=='node':frame['node_order_sha256']='0'*64
                        else:frame['family_context_cleanup']['mappings']['records']['unmap']['return_value']=False
                    yield frame
            with self.subTest(kind=kind),self.assertRaises(family.Error):self.run_case(frames())
    def test_full_u64_restore_and_exact_cpu_coverage_are_required(self):
        for kind in ('missing','order','bits','read','type'):
            f=copy.deepcopy(self.f.metadata);plot=next(p for p in f['whole_plots'] if p['requested_hardware_state']=='H1')
            if kind=='missing':plot['independent_restore_observations'].pop()
            elif kind=='order':plot['restore_readbacks'].reverse()
            elif kind=='bits':plot['independent_restore_observations'][0]['observed_value']^=1<<60
            elif kind=='read':plot['independent_restore_observations'][0]['read_succeeded']=False
            else:plot['recovery']['begin_status']=False
            with self.subTest(kind=kind),self.assertRaises(family.Error):self.run_case(native_result=f)
    def test_recovery_is_sixty_seconds_before_plot_and_after_previous_restore(self):
        for kind in ('short','late','previous','suite'):
            f=copy.deepcopy(self.f.metadata);p=f['whole_plots'][1]
            if kind=='short':p['recovery']['end_absolute_nanoseconds']-=1
            elif kind=='late':p['recovery']['begin_absolute_nanoseconds']+=10**12;p['recovery']['end_absolute_nanoseconds']+=10**12
            elif kind=='previous':p['recovery']['begin_absolute_nanoseconds']=f['whole_plots'][0]['restore_end_absolute_nanoseconds']-1
            else:f['clock_suite_id']='CLOCK_MONOTONIC'
            with self.subTest(kind=kind),self.assertRaises(family.Error):self.run_case(native_result=f)
    def test_context_release_must_follow_last_capture_and_preserve_owner(self):
        for kind in ('early','owner'):
            f=copy.deepcopy(self.f.metadata);c=f['contexts'][0]
            if kind=='early':c['release_begin_absolute_nanoseconds']=c['begin_absolute_nanoseconds']+1
            else:c['cleanup']['mappings']['records']['before_touch']['thread_id']['return_value']+=1
            with self.subTest(kind=kind),self.assertRaises(family.Error):self.run_case(native_result=f)
    def test_overlapping_context_lifetimes_cannot_share_addresses(self):
        f=copy.deepcopy(self.f.metadata);f['contexts'][6]['begin_absolute_nanoseconds']=f['contexts'][0]['begin_absolute_nanoseconds']
        with self.assertRaises(family.Error):self.run_case(native_result=f)
    def test_private_regions_cannot_overlap_another_live_shared_context(self):
        def frames():
            for i,frame in enumerate(self.f.frames()):
                if i==20:frame['private_intervals'][0]['address']=self.f.shared[0]['mappings'][0]['mapping']['address']
                yield frame
        with self.assertRaises(family.Error):self.run_case(frames())
    def test_full_stops_prefix_without_retry_or_extension(self):
        f=copy.deepcopy(self.f.metadata);f['status']='STOPPED';f['whole_plots']=f['whole_plots'][:1]
        seen={r['shared_context_ordinal'] for r in self.declaration['captures'][:10]};f['contexts']=[c for c in f['contexts'] if c['shared_context_ordinal'] in seen]
        def frames(extra=False):
            for i,frame in enumerate(self.f.frames(11 if extra else 10)):
                if i==9:frame['measurement_estimability_gate']='FAIL';frame['phase_counts'][1]['full']=1;frame['phase_counts'][1]['accepted']-=1
                yield frame
        r=self.run_case(frames(),native_result=f);self.assertEqual(r['status'],'STOPPED');self.assertEqual(r['first_failed_gate_ordinal'],9)
        with self.assertRaises(family.Error):self.run_case(frames(True),native_result=f)
    def test_low_and_undefined_are_retained_without_becoming_complete_qualification(self):
        r=self.run_case();self.assertEqual(r['unresolved_estimability_count'],1440);self.assertFalse(r['scientific_family_qualified'])
    def test_known_low_count_stops_without_replacing_valid_observations(self):
        f=copy.deepcopy(self.f.metadata);f['status']='STOPPED';f['whole_plots']=f['whole_plots'][:1]
        seen={r['shared_context_ordinal'] for r in self.declaration['captures'][:10]};f['contexts']=[c for c in f['contexts'] if c['shared_context_ordinal'] in seen]
        def frames():
            for i,frame in enumerate(self.f.frames(10)):
                if i==9:frame['measurement_estimability_gate']='FAIL'
                yield frame
        r=self.run_case(frames(),native_result=f);self.assertEqual(r['first_failed_gate_ordinal'],9)
    def test_byte_budget_stops_before_pulling_the_rest_of_the_iterator(self):
        pulled=0
        def frames():
            nonlocal pulled
            for frame in self.f.frames():pulled+=1;yield frame
        with self.assertRaises(family.Error):self.run_case(frames(),maximum_total_frame_bytes=1)
        self.assertEqual(pulled,1)
    def test_bounds_deadlines_types_and_authority_mutants_fail(self):
        for change in (dict(deadline_ns=0),dict(maximum_frame_bytes=1),dict(maximum_metadata_bytes=1),dict(maximum_total_frame_bytes=1),dict(maximum_metadata_nodes=True)):
            with self.subTest(change=change),self.assertRaises(family.Error):self.run_case(**change)

    def test_mixed_boot_family_or_source_bank_cannot_be_joined(self):
        for key in ('boot_id','family_id','source_bank_report_sha256'):
            def frames():
                for i,frame in enumerate(self.f.frames()):
                    if i==3:frame[key]='0'*64
                    yield frame
            with self.subTest(key=key),self.assertRaises(family.Error):self.run_case(frames())

    def test_original_control_or_combined_receipt_cannot_be_reused_for_another_capture(self):
        for control in (True,False):
            first=None
            def frames():
                nonlocal first
                for i,frame in enumerate(self.f.frames()):
                    value=frame['original_control_artifact']['sha256'] if control else frame['combined_capture_report_sha256']
                    if i==0:first=value
                    if i==7:
                        if control:frame['original_control_artifact']['sha256']=first
                        else:frame['combined_capture_report_sha256']=first
                    yield frame
            with self.subTest(control=control),self.assertRaises(family.Error):self.run_case(frames())

    def test_distinct_contexts_cannot_reuse_a_context_bound_replay_digest(self):
        meta=copy.deepcopy(self.f.metadata);meta['status']='STOPPED';meta['whole_plots']=meta['whole_plots'][:3]
        seen={r['shared_context_ordinal'] for r in self.declaration['captures'][:181]};meta['contexts']=[c for c in meta['contexts'] if c['shared_context_ordinal'] in seen]
        first=None;mutated=0;target=self.declaration['captures'][180]['shared_context_ordinal']
        def frames():
            nonlocal first,mutated
            for frame in self.f.frames(181):
                if first is None:first=frame['replay_binding_sha256']
                if frame['capture_binding']['shared_context_ordinal']==target:
                    mutated+=1;frame['replay_binding_sha256']=first
                    frame['shared_identity_sha256']=family.sha(dict(shared_data=frame['shared_data'],geometry=frame['requested_geometry'],node_sha256=frame['node_order_sha256'],replay_binding_sha256=first))
                yield frame
        with self.assertRaises(family.Error):self.run_case(frames(),native_result=meta)
        self.assertEqual(mutated,1)

    def test_large_absolute_nanosecond_clock_does_not_require_u64_picoseconds(self):
        shift=10**18
        for c in self.f.metadata['contexts']:
            for k in ('begin_absolute_nanoseconds','release_begin_absolute_nanoseconds','release_end_absolute_nanoseconds'):c[k]+=shift
        for p in self.f.metadata['whole_plots']:
            for k in ('begin_absolute_nanoseconds','end_absolute_nanoseconds'):p['recovery'][k]+=shift
            for k in ('restore_begin_absolute_nanoseconds','restore_end_absolute_nanoseconds'):p[k]+=shift
        def frames():
            for frame in self.f.frames():
                for k in ('observed_begin_absolute_nanoseconds','observed_end_absolute_nanoseconds'):frame[k]+=shift
                for p in frame['phase_windows']:
                    for k in ('begin_absolute_nanoseconds','checkpoint_absolute_nanoseconds'):p[k]+=shift
                yield frame
        self.assertEqual(self.run_case(frames())['captures_checked'],1440)


if __name__=='__main__':unittest.main()
