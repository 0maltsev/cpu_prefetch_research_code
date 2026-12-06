"""Constructed native metadata and tiny original schedules; no stand execution."""
import copy
import os
import shutil
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_lifecycle_v1 as life
import test_stage18_pilot_raw_phase_v1 as raw


def clock(tick):return dict(status=0,absolute_nanoseconds=1000+tick//1000,relative_picoseconds=tick)


def fixture(root,declaration,records,ordinal=0,*,warmup_full=False,measurement_full=False):
    observations=[];states=[];schedules=[];bounds=[];data=[];checksums=[];previous=0
    for i,kind in enumerate(('WARMUP','MEASUREMENT')):
        directory=root/kind;directory.mkdir();d=raw.make_raw(directory,declaration,records,ordinal,kind=kind,
            full=(1,) if (warmup_full if i==0 else measurement_full) else ())
        # Translate measurement after the entire warmup checkpoint in logical ps.
        shift=previous if i else 0;o=d['observation']
        if shift:
            o['phase_origin_relative_picoseconds']+=shift;o['drain_deadline_ticks']+=shift
            for row in d['producers']:
                row[2]+=shift
                for absolute in (3,5,7,9,11):
                    if absolute==9 and row[14]==1:continue
                    row[absolute]+=shift//1000;row[absolute+1]+=shift
            for row in d['consumers']:
                for absolute in (2,4,6,8):row[absolute]+=shift//1000;row[absolute+1]+=shift
            raw.write_raw(d)
        for role in ('producer','consumer'):o['streams'][role]['path']=kind+'/'+o['streams'][role]['path']
        start=o['phase_origin_relative_picoseconds'];duration=declaration['captures'][ordinal]['native_phase_windows'][i]['duration_ticks']
        end=start+duration;count=d['source_count'];accepted=len(d['consumers'])
        plast=max([start]+[p[12] for p in d['producers']]);clast=max([start]+[c[9] for c in d['consumers']])+1000
        state=dict(origin_sample={k:v for k,v in clock(start).items() if k!='status'},origin_status=0,observed_origin=start,
            window=dict(origin_ticks=start,duration_ticks=duration,producer_deadline_ticks=end,drain_deadline_ticks=o['drain_deadline_ticks']),
            released=True,before_observed=True,during_observed=True,after_observed=True,validated=True,
            producer=dict(arrivals_finished_published=True,last_clock_status=0,last_observed_tick=plast,
                attempted=count,accepted=accepted,full=count-accepted,deadline_reached=plast>=end),
            consumer=dict(drained=True,last_clock_status=0,last_observed_tick=clast,polls=accepted+1,consumed_including_drain=accepted,empty=1),
            drain_checkpoint=clock(max(plast,clast)+2000))
        previous=state['drain_checkpoint']['relative_picoseconds'];window=declaration['captures'][ordinal]['native_phase_windows'][i]
        last=None if not count else d['producers'][-1][2]
        schedules.append(dict(offered=count,source_origin_ticks=window['source_origin_ticks'],source_horizon_ticks=window['source_horizon_ticks'],
            producer_wait_polls=0,mapped_last_deadline=last,producer_completion=clock(plast),mapped_schedule_validated=True,all_arrivals_attempted=True))
        bounds.append(dict(producer_attempt_limit=max(1,count),consumer_poll_limit=accepted+1,drain_duration_ticks=10000000))
        states.append(state);observations.append(o);data.append(d)
        checksums.append(dict(initial_checksum=3,checksum=o['expected_checksum']))
    session=dict(initial_queue_reset=True,scheduled=dict(lifecycle=dict(clock_origin=dict(absolute_nanoseconds=1000),stop=1,
        prepared=[True,True],private_reset=[True,True],queue_reset=True,phases=states),schedules=schedules))
    before=dict(stop=14,cleanup_scope=life.SCOPE,publication_attempted=True,publication_succeeded=False,
        clock_origin=dict(status=0,absolute_nanoseconds=1000),session=session)
    final=copy.deepcopy(before);final['publication_succeeded']=True
    return dict(before=before,final=final,bounds=bounds,observations=observations,checksums=checksums,data=data)


class LifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-d420-software-bank-');cls.bank_root=Path(cls.temp.name)
        cls.declaration,cls.expected,cls.records=raw.fixture(cls.bank_root)
        cls.population=life.phase.tail.compile_population(cls.declaration,deadline_ns=raw.deadline())
        now=time.monotonic_ns();cls.context=life.phase.sources.verified_bank(declaration=cls.declaration,records=cls.records,
            maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,maximum_sealed_pair_bytes=1024**2,
            maximum_vector_bytes=1024**2,maximum_pair_loading_ns=120*10**9,descriptor_reserve=4,
            verification_deadline_ns=now+90*10**9,valid_until_ns=now+900*10**9)
        with patch.object(life.phase.sources.provenance,'_expected',return_value=cls.expected):cls.owner=cls.context.__enter__()
    @classmethod
    def tearDownClass(cls):cls.context.__exit__(None,None,None);cls.temp.cleanup()
    def setUp(self):
        self.temp_case=tempfile.TemporaryDirectory(prefix='stage18-d420-software-');self.addCleanup(self.temp_case.cleanup);self.root=Path(self.temp_case.name)
    def candidate(self):
        out=tempfile.NamedTemporaryFile('w+b',dir=self.root,delete=False);self.addCleanup(out.close);return out
    def run_case(self,f,ordinal=0,*,candidates=None,**changes):
        candidates=[self.candidate(),self.candidate()] if candidates is None else candidates
        with self.owner.pair_for_capture(ordinal,deadline_ns=raw.deadline()) as pair:
            args=dict(declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,execution_ordinal=ordinal,
                native_before=f['before'],native_final=f['final'],phase_bounds=f['bounds'],phase_observations=f['observations'],
                native_phase_checksums=f['checksums'],initial_consumer_state=3,record_order=f['data'][0]['order'],payloads=f['data'][0]['payload'],
                maximum_record_count=2,maximum_schedule_payload_bytes=1024**2,candidates=candidates,deadline_ns=pair.deadline_ns)
            args.update(changes);return life.validate_capture(self.root,**args)
    def sync(self,f):f['final']['session']=copy.deepcopy(f['before']['session'])

    def test_two_complete_original_phases_match_native_lifecycle(self):
        f=fixture(self.root,self.declaration,self.records);r=self.run_case(f)
        life._validator().validate(r);self.assertTrue(r['both_original_raw_phases_reconciled']);self.assertTrue(r['recorded_lifecycle_consistency_verified'])
        self.assertEqual([x['phase'] for x in r['phase_reports']],['WARMUP','MEASUREMENT'])
        self.assertEqual(r['phase_reports'][0]['declared_arena_inputs_sha256'],r['phase_reports'][1]['declared_arena_inputs_sha256'])
        self.assertEqual(r['declared_arena_inputs_sha256'],r['phase_reports'][0]['declared_arena_inputs_sha256'])
        for flag in life.FALSE_FLAGS:self.assertIs(r[flag],False)

    def test_warmup_full_preserved_and_does_not_decide_measurement_gate(self):
        f=fixture(self.root,self.declaration,self.records,warmup_full=True);r=self.run_case(f)
        self.assertEqual(r['phase_reports'][0]['reconciliation']['full_count'],1)
        self.assertEqual(r['phase_reports'][0]['measurement_estimability_gate'],'NOT_APPLICABLE')
        self.assertEqual(r['measurement_estimability_gate'],r['phase_reports'][1]['measurement_estimability_gate'])

    def test_measurement_full_is_retained_with_separate_failed_gate(self):
        f=fixture(self.root,self.declaration,self.records,measurement_full=True);r=self.run_case(f)
        self.assertEqual(r['phase_reports'][1]['reconciliation']['full_count'],1);self.assertEqual(r['measurement_estimability_gate'],'FAIL')

    def test_200_second_window_retains_low_count_and_no_retry_authority(self):
        ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)
        f=fixture(self.root,self.declaration,self.records,ordinal);r=self.run_case(f,ordinal)
        self.assertEqual(r['phase_reports'][1]['declared_duration_ticks'],200*10**12)
        self.assertEqual(r['measurement_estimability_gate'],'FAIL');self.assertFalse(r['next_capture_authorized'])

    def test_reset_phase_order_window_origin_and_publication_mutants_fail_before_writes(self):
        for mutant in ('initial','private','queue','order','duration','origin','final','publication','phase_count','checksum_reset'):
            directory=self.root/mutant;directory.mkdir();f=fixture(directory,self.declaration,self.records)
            # Bind root-relative paths to this test's subdirectory.
            for o in f['observations']:
                for b in o['streams'].values():b['path']=mutant+'/'+b['path']
            session=f['before']['session'];states=session['scheduled']['lifecycle']['phases']
            if mutant=='initial':session['initial_queue_reset']=False
            elif mutant=='private':session['scheduled']['lifecycle']['private_reset'][0]=False
            elif mutant=='queue':session['scheduled']['lifecycle']['queue_reset']=False
            elif mutant=='order':states[0]['drain_checkpoint']=clock(states[1]['observed_origin']+1000)
            elif mutant=='duration':states[1]['window']['duration_ticks']=1000
            elif mutant=='origin':states[1]['origin_sample']['absolute_nanoseconds']+=1
            elif mutant=='publication':f['before']['publication_succeeded']=True
            elif mutant=='phase_count':states.pop()
            elif mutant=='checksum_reset':f['checksums'][1]['initial_checksum']+=1
            self.sync(f)
            if mutant=='final':f['final']['session']['initial_queue_reset']=False
            candidates=[self.candidate(),self.candidate()]
            with self.subTest(mutant=mutant),self.assertRaises(life.Error):self.run_case(f,candidates=candidates)
            self.assertEqual([os.fstat(c.fileno()).st_size for c in candidates],[0,0])

    def test_native_source_counts_equations_watchdogs_last_deadline_and_terminal_empty(self):
        for mutant in ('count','accepted','polls','watchdog','empty','last','source','clock'):
            directory=self.root/mutant;directory.mkdir();f=fixture(directory,self.declaration,self.records)
            for o in f['observations']:
                for b in o['streams'].values():b['path']=mutant+'/'+b['path']
            scheduled=f['before']['session']['scheduled'];state=scheduled['lifecycle']['phases'][1]
            if mutant=='count':state['producer']['attempted']+=1
            elif mutant=='accepted':state['producer']['accepted']+=1
            elif mutant=='polls':state['consumer']['polls']+=1
            elif mutant=='watchdog':f['bounds'][1]['consumer_poll_limit']=1
            elif mutant=='empty':state['consumer']['empty']=0;state['consumer']['polls']-=1
            elif mutant=='last':scheduled['schedules'][1]['mapped_last_deadline']+=1000
            elif mutant=='source':scheduled['schedules'][1]['source_origin_ticks']+=1
            else:state['producer']['last_clock_status']=1
            self.sync(f)
            with self.subTest(mutant=mutant),self.assertRaises(life.Error):self.run_case(f)

    def test_native_counts_cannot_agree_only_with_each_other_when_raw_differs(self):
        f=fixture(self.root,self.declaration,self.records);state=f['before']['session']['scheduled']['lifecycle']['phases'][1]
        state['producer']['accepted']-=1;state['producer']['full']+=1
        state['consumer']['consumed_including_drain']-=1;state['consumer']['polls']-=1;self.sync(f)
        with self.assertRaisesRegex(life.Error,'raw/native producer'):self.run_case(f)

    def test_phase_output_alias_cannot_overwrite_other_phase_primaries_or_source(self):
        f=fixture(self.root,self.declaration,self.records);path=self.root/f['observations'][1]['streams']['producer']['path'];before=path.read_bytes()
        with path.open('r+b') as out,self.assertRaisesRegex(life.Error,'aliases'):self.run_case(f,candidates=[out,self.candidate()])
        self.assertEqual(path.read_bytes(),before)
        out=self.candidate()
        with self.assertRaisesRegex(life.Error,'aliases'):self.run_case(f,candidates=[out,out])
        self.assertEqual(os.fstat(out.fileno()).st_size,0)

    def test_warmup_candidate_mutation_during_measurement_invalidates_paired_receipt(self):
        f=fixture(self.root,self.declaration,self.records);actual=self.population.analyze_run
        for change_byte in (True,False):
            candidates=[self.candidate(),self.candidate()]
            def corrupt(*args,**kwargs):
                r=actual(*args,**kwargs);candidates[0].seek(0);b=candidates[0].read(1);candidates[0].seek(0)
                candidates[0].write(bytes([b[0]^1]) if change_byte else b);candidates[0].flush();return r
            with patch.object(self.population,'analyze_run',side_effect=corrupt),self.assertRaisesRegex(life.Error,'candidate changed'):
                self.run_case(f,candidates=candidates)
            self.assertTrue(all(os.fstat(c.fileno()).st_size>0 for c in candidates))

    def test_measurement_failure_retains_successful_warmup_without_capture_receipt(self):
        f=fixture(self.root,self.declaration,self.records);path=self.root/f['observations'][1]['streams']['producer']['path']
        candidates=[self.candidate(),self.candidate()];actual=life.phase.validate_phase
        def fail_after_warmup(*args,**kwargs):
            result=actual(*args,**kwargs)
            if kwargs['phase']=='WARMUP':path.write_bytes(path.read_bytes()[:-1])
            return result
        with patch.object(life.phase,'validate_phase',side_effect=fail_after_warmup),self.assertRaises(life.Error) as e:self.run_case(f,candidates=candidates)
        life._validator().validate(e.exception.audit)
        self.assertTrue(e.exception.audit['partial_evidence_must_be_retained']);self.assertTrue(path.exists())
        self.assertGreater(os.fstat(candidates[0].fileno()).st_size,0)
        self.assertEqual(os.fstat(candidates[1].fileno()).st_size,0)
        self.assertFalse(e.exception.audit['run_validity_assessed'])

    def test_file_guards_remain_live_through_receipt_schema_validation(self):
        f=fixture(self.root,self.declaration,self.records);validator=life._validator()
        for mutate_primary in (False,True):
            candidates=[self.candidate(),self.candidate()]
            class MutatingValidator:
                def iter_errors(inner,result):
                    errors=list(validator.iter_errors(result))
                    target=(self.root/f['observations'][0]['streams']['producer']['path']).open('r+b') if mutate_primary else candidates[0]
                    try:target.seek(0);b=target.read(1);target.seek(0);target.write(b);target.flush()
                    finally:
                        if mutate_primary:target.close()
                    return iter(errors)
            with self.subTest(primary=mutate_primary),patch.object(life,'_validator',return_value=MutatingValidator()),self.assertRaises(life.Error):
                self.run_case(f,candidates=candidates)

    def test_same_byte_phase_directory_replacement_cannot_change_pinned_primary_identity(self):
        f=fixture(self.root,self.declaration,self.records);actual=life.phase.validate_phase
        def replace(*args,**kwargs):
            if kwargs['phase']=='WARMUP':
                directory=self.root/'WARMUP';directory.rename(self.root/'SAVED');shutil.copytree(self.root/'SAVED',directory)
            return actual(*args,**kwargs)
        with patch.object(life.phase,'validate_phase',side_effect=replace),self.assertRaises(life.Error):self.run_case(f)

    def test_empty_original_measurement_cannot_claim_successful_native_lifecycle(self):
        with tempfile.TemporaryDirectory(prefix='stage18-d420-empty-bank-') as directory:
            declaration,expected,records=raw.fixture(Path(directory),tiny=True)
            context,owner=raw.bank(declaration,expected,records)
            try:
                self.declaration=declaration;self.records=records;self.owner=owner
                self.population=life.phase.tail.compile_population(declaration,deadline_ns=raw.deadline())
                ordinal=next(c['execution_ordinal'] for c in declaration['captures']
                    if Path(records[c['native_phase_windows'][1]['source_ordinal']]['binary']['path']).stat().st_size==0)
                f=fixture(self.root,declaration,records,ordinal);candidates=[self.candidate(),self.candidate()]
                with self.assertRaisesRegex(life.Error,'empty measurement'):self.run_case(f,ordinal,candidates=candidates)
                self.assertEqual([os.fstat(c.fileno()).st_size for c in candidates],[0,0])
            finally:context.__exit__(None,None,None)

    def test_d419_pinned_root_reader_ignores_replaced_absolute_parent_path(self):
        parent=self.root/'PARENT';parent.mkdir();directory=parent/'RAW';directory.mkdir()
        f=fixture(directory,self.declaration,self.records);out=self.candidate();actual=life.phase.kernel._derive
        root_fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
        def redirect(*args,**kwargs):
            parent.rename(self.root/'ORIGINAL_PARENT');shutil.copytree(self.root/'ORIGINAL_PARENT',parent)
            path=directory/f['observations'][0]['streams']['producer']['path'];path.write_bytes(b'corrupt replacement')
            try:return actual(*args,**kwargs)
            finally:shutil.rmtree(parent);(self.root/'ORIGINAL_PARENT').rename(parent)
        try:
            with self.owner.pair_for_capture(0,deadline_ns=raw.deadline()) as pair,patch.object(life.phase.kernel,'_derive',side_effect=redirect):
                report=life.phase.validate_phase(directory,declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,
                    execution_ordinal=0,phase='WARMUP',observation=f['observations'][0],record_order=f['data'][0]['order'],payloads=f['data'][0]['payload'],
                    maximum_record_count=2,maximum_schedule_payload_bytes=1024**2,candidate=out,deadline_ns=pair.deadline_ns,primary_root_fd=root_fd)
            self.assertTrue(report['raw_reconciliation_performed'])
        finally:os.close(root_fd)

    def test_d419_pinned_root_rejects_wrong_descriptor_without_writes(self):
        f=fixture(self.root,self.declaration,self.records)
        root_fd=os.open(self.bank_root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            with self.owner.pair_for_capture(0,deadline_ns=raw.deadline()) as pair:
                for fd in (root_fd,True,-1):
                    out=self.candidate()
                    with self.assertRaises(life.phase.Error):
                        life.phase.validate_phase(self.root,declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,
                            execution_ordinal=0,phase='WARMUP',observation=f['observations'][0],record_order=f['data'][0]['order'],payloads=f['data'][0]['payload'],
                            maximum_record_count=2,maximum_schedule_payload_bytes=1024**2,candidate=out,deadline_ns=pair.deadline_ns,primary_root_fd=fd)
                    self.assertEqual(os.fstat(out.fileno()).st_size,0)
        finally:os.close(root_fd)

    def test_exact_types_missing_bounds_wrong_capture_and_expired_deadline(self):
        f=fixture(self.root,self.declaration,self.records)
        for change in (dict(initial_consumer_state=True),dict(phase_bounds=[]),dict(native_phase_checksums=[]),dict(deadline_ns=0),dict(execution_ordinal=1)):
            with self.subTest(change=change),self.assertRaises(life.Error):self.run_case(f,**change)


if __name__=='__main__':unittest.main()
