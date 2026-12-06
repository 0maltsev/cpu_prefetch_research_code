"""SOFTWARE-only raw records and tiny accepted-generator sources; no stand."""
import array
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
import stage18_pilot_raw_phase_v1 as phase
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_sources_v1 import generate_bank
import stage18_join_reconstruction_v1 as reference


def deadline():return time.monotonic_ns()+90*10**9


def fixture(root,*,tiny=False):
    args=declared();args['declaration_id']='SOFTWARE-D419'
    for row in args['source_limits']:row['maximum_offered_count']=phase.kernel.MAX_MEASUREMENT+1
    declaration=phase.tail.inputs.build(**args,deadline_ns=deadline());expected=phase.sources.provenance._expected(declaration)
    for row in expected:row['nominal_offered_rate']=dict(numerator_events=1,denominator_ticks=100*10**12) if tiny else dict(numerator_events=3,denominator_ticks=5*10**11)
    records=generate_bank(root,expected)
    return declaration,expected,records


def bank(declaration,expected,records):
    now=time.monotonic_ns()
    context=phase.sources.verified_bank(declaration=declaration,records=records,maximum_source_bytes=1024**2,
        maximum_metadata_bytes=4*1024**2,maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,
        maximum_pair_loading_ns=120*10**9,descriptor_reserve=4,verification_deadline_ns=now+90*10**9,valid_until_ns=now+180*10**9)
    with patch.object(phase.sources.provenance,'_expected',return_value=expected):owner=context.__enter__()
    return context,owner


def make_raw(root,declaration,records,ordinal,*,kind='MEASUREMENT',full=(),all_full=False):
    c=declaration['captures'][ordinal];index=0 if kind=='WARMUP' else 1;expected=c['native_phase_windows'][index]
    record=records[expected['source_ordinal']];raw=Path(record['binary']['path']).read_bytes()
    schedule=[x[0] for x in struct.iter_unpack('>Q',raw)]
    run=c['warmup_run_id' if index==0 else 'run_id'];duration=expected['duration_ticks'];start=100000;origin=1000
    order=array.array('Q',[1,0]);payload=array.array('Q',[77,88]);checksum=3;accepted=0;producers=[];consumers=[]
    previous_p=previous_q=start
    def clocks(t):return origin+t//1000,t
    for logical,tick in enumerate(schedule):
        due=start+tick-expected['source_origin_ticks'];begin=max(((due+999)//1000)*1000,previous_p)
        end=begin+4000;record_id=order[logical%2]
        p=[logical,record_id,due,*clocks(begin),*clocks(begin+1000),*clocks(begin+2000),*clocks(begin+3000),*clocks(end),accepted,15]
        if all_full or logical in full:p[9]=p[10]=p[13]=0;p[14]=1
        else:
            qbegin=max(end,previous_q)
            if logical==len(schedule)-1:qbegin=max(qbegin,start+duration+1000)
            q=[accepted,record_id,*clocks(qbegin),*clocks(qbegin+1000),*clocks(qbegin+2000),*clocks(qbegin+3000)]
            checksum=phase.kernel.mix(checksum,record_id,payload[record_id]);accepted+=1;previous_q=qbegin+3000;consumers.append(q)
        producers.append(p);previous_p=end
    observation=dict(schema_version=phase.OBSERVATION,clock_suite_id=phase.kernel.raw.CLOCK_SUITE_ID,time_unit=phase.kernel.raw.TIME_UNIT,
        ticks_per_second=phase.kernel.raw.TICKS_PER_SECOND,clock_origin_absolute_nanoseconds=origin,
        phase_origin_relative_picoseconds=start,drain_deadline_ticks=start+duration+10000000,
        initial_checksum=3,expected_checksum=checksum,streams={})
    data=dict(root=root,run=run,observation=observation,order=order,payload=payload,producers=producers,consumers=consumers,source_count=len(schedule))
    write_raw(data);return data


def write_raw(data):
    run=data['run'];prefix,*_=phase.kernel.codec.row_layout(run);encoded=run.encode();header=struct.pack('<I',len(encoded))+encoded+bytes(prefix-4-len(encoded))
    for role,words,rows in [('producer',15,data['producers']),('consumer',10,data['consumers'])]:
        raw=b''.join(header+struct.pack('<'+'Q'*words,*row) for row in rows);path=data['root']/(role+'.bin');path.write_bytes(raw)
        data['observation']['streams'][role]=dict(path=path.name,size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),row_count=len(rows))


class RawPhaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-d419-bank-software-');cls.root=Path(cls.temp.name)
        cls.declaration,cls.expected,cls.records=fixture(cls.root)
        cls.population=phase.tail.compile_population(cls.declaration,deadline_ns=deadline())
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def setUp(self):
        self.temp_case=tempfile.TemporaryDirectory(prefix='stage18-d419-raw-software-');self.addCleanup(self.temp_case.cleanup);self.root_case=Path(self.temp_case.name)
        self.bank,self.owner=bank(self.declaration,self.expected,self.records);self.addCleanup(self.bank.__exit__,None,None,None)
    def candidate(self):
        file=tempfile.NamedTemporaryFile('w+b',dir=self.root_case,delete=False);self.addCleanup(file.close);return file
    def validate(self,data,pair,candidate,ordinal=0,kind='MEASUREMENT',**changes):
        args=dict(declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,execution_ordinal=ordinal,phase=kind,
            observation=data['observation'],record_order=data['order'],payloads=data['payload'],maximum_record_count=2,
            maximum_schedule_payload_bytes=1024**2,candidate=candidate,deadline_ns=pair.deadline_ns)
        args.update(changes);return phase.validate_phase(self.root_case,**args)
    def pair(self,ordinal=0):return self.owner.pair_for_capture(ordinal,deadline_ns=deadline())

    def test_original_schedule_raw_join_full_repeating_indices_and_normal_drain_reach_tail(self):
        data=make_raw(self.root_case,self.declaration,self.records,0,full=(1,));out=self.candidate()
        with self.pair() as pair:
            offsets=[os.lseek(fd,3+i,os.SEEK_SET) for i,fd in enumerate(pair._fds)]
            r=self.validate(data,pair,out)
            self.assertEqual([os.lseek(fd,0,os.SEEK_CUR) for fd in pair._fds],offsets)
        a=r['reconciliation'];self.assertEqual(a['offered_count'],data['source_count']);self.assertEqual(a['full_count'],1)
        self.assertEqual(a['zero_loss_status'],'FAIL');self.assertEqual(r['measurement_estimability_gate'],'FAIL')
        self.assertEqual(r['numerical_run_report']['tail']['raw_accepted_count'],len(data['consumers']))
        self.assertTrue(r['raw_reconciliation_performed']);self.assertTrue(r['original_schedule_generation_verified'])
        self.assertFalse(r['record_index_is_event_identity']);self.assertFalse(r['full_capture_validity_assessed'])
        self.assertGreater(data['consumers'][-1][9],100000+r['declared_duration_ticks'])
        blocks=reference.reconstruct([(self.root_case/'producer.bin').read_bytes()],[(self.root_case/'consumer.bin').read_bytes()],
            run_id=data['run'],offered_count=len(data['producers']),accepted_count=len(data['consumers']),deadline_ns=deadline())
        out.seek(0);self.assertEqual(out.read(),b''.join(blocks))

    def test_warmup_full_remains_separate_and_never_supplies_numerical_measurement(self):
        data=make_raw(self.root_case,self.declaration,self.records,0,kind='WARMUP',full=(1,));out=self.candidate()
        with self.pair() as pair:r=self.validate(data,pair,out,kind='WARMUP')
        self.assertEqual(r['reconciliation']['zero_loss_status'],'FAIL');self.assertIsNone(r['numerical_run_report'])
        self.assertEqual(r['primary_effective_count_gate'],'NOT_EVALUATED');self.assertEqual(r['measurement_estimability_gate'],'NOT_APPLICABLE')
        self.assertEqual(r['reconciliation']['measurement_latencies_including_normal_drain'],0)

    def test_long_approved_window_and_large_declared_ceiling_do_not_widen_s180(self):
        ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)
        data=make_raw(self.root_case,self.declaration,self.records,ordinal);out=self.candidate()
        with self.pair(ordinal) as pair:r=self.validate(data,pair,out,ordinal)
        self.assertEqual(r['declared_duration_ticks'],200*10**12);self.assertGreater(data['source_count'],1000)
        self.assertEqual(r['primary_effective_count_gate'],'FAIL');self.assertEqual(r['measurement_estimability_gate'],'FAIL')
        self.assertEqual(r['reconciliation']['full_count'],0);self.assertFalse(r['next_capture_authorized'])
        contract=dict(schema_version=phase.kernel.CONTRACT,run_id=data['run'],phase='MEASUREMENT',clock_origin_absolute_nanoseconds=1000,
            phase_origin_relative_picoseconds=100000,duration_ticks=200*10**12,drain_deadline_ticks=data['observation']['drain_deadline_ticks'],
            source_origin_ticks=0,source_horizon_ticks=200*10**12,maximum_offered=phase.kernel.MAX_MEASUREMENT+1,
            initial_checksum=3,expected_checksum=data['observation']['expected_checksum'],streams=data['observation']['streams'])
        with self.assertRaises(phase.kernel.JoinError):phase.kernel._contract(contract)
        self.assertEqual(phase.kernel.MAX_MEASUREMENT,2505857)

    def test_missing_extra_reordered_ordinal_clock_or_arrival_corruption_refuses_and_retains(self):
        for mutation in ('missing','extra','ordinal','clock','arrival'):
            data=make_raw(self.root_case,self.declaration,self.records,0)
            if mutation=='missing':data['consumers'].pop()
            elif mutation=='extra':data['consumers'].append(data['consumers'][-1][:])
            elif mutation=='ordinal':data['consumers'][1][0]=0
            elif mutation=='clock':data['producers'][0][3]+=1
            else:data['producers'][0][2]+=1
            write_raw(data);original=(self.root_case/'producer.bin').read_bytes();out=self.candidate()
            with self.pair() as pair,self.assertRaises(phase.Error) as e:self.validate(data,pair,out)
            self.assertFalse(e.exception.audit['joined_dataset_published']);self.assertTrue(e.exception.audit['partial_evidence_must_be_retained'])
            self.assertTrue(Path(out.name).exists());self.assertEqual((self.root_case/'producer.bin').read_bytes(),original)

    def test_all_full_is_reconciled_valid_bytes_with_zero_loss_failure_and_undefined_tail(self):
        data=make_raw(self.root_case,self.declaration,self.records,0,all_full=True);out=self.candidate()
        with self.pair() as pair:r=self.validate(data,pair,out)
        self.assertEqual(r['reconciliation']['accepted_count'],0);self.assertEqual(r['reconciliation']['full_count'],data['source_count'])
        self.assertEqual(r['reconciliation']['joined_sha256'],hashlib.sha256(b'').hexdigest());self.assertEqual(r['measurement_estimability_gate'],'FAIL')
        self.assertEqual(r['numerical_run_report']['tail']['primary_tail']['ips_status'],'UNDEFINED')

    def test_live_source_identity_capture_binding_and_explicit_memory_bounds_are_required(self):
        data=make_raw(self.root_case,self.declaration,self.records,0)
        with self.pair() as pair:
            for change in (dict(owner=self.owner.proof()),dict(execution_ordinal=1),dict(maximum_record_count=1),dict(maximum_schedule_payload_bytes=1),dict(record_order=[1,0])):
                out=self.candidate()
                with self.assertRaises(phase.Error):self.validate(data,pair,out,**change)
                self.assertEqual(os.fstat(out.fileno()).st_size,0)
        with self.assertRaises(phase.Error):self.validate(data,pair,self.candidate())

    def test_declared_window_overflow_extra_fields_and_payload_checksum_mismatch_refuse(self):
        for change in (lambda o:o.update(phase_origin_relative_picoseconds=100001),lambda o:o.update(clock_origin_absolute_nanoseconds=2**64-1),
                       lambda o:o.update(duration_ticks=1),lambda o:o.update(expected_checksum=0),lambda o:o.update(ticks_per_second=1),
                       lambda o:o['streams']['producer'].update(path='../producer.bin')):
            data=make_raw(self.root_case,self.declaration,self.records,0);change(data['observation']);out=self.candidate()
            with self.pair() as pair,self.assertRaises(phase.Error):self.validate(data,pair,out)

    def test_same_byte_candidate_mutation_and_pair_expiry_after_analysis_cannot_issue_receipt(self):
        data=make_raw(self.root_case,self.declaration,self.records,0);out=self.candidate();actual=self.population.analyze_run
        def mutate(*args,**kwargs):
            result=actual(*args,**kwargs);out.seek(0);first=out.read(1);out.seek(0);out.write(first);out.flush();return result
        with self.pair() as pair,patch.object(self.population,'analyze_run',side_effect=mutate),self.assertRaisesRegex(phase.Error,'candidate changed'):self.validate(data,pair,out)
        out=self.candidate()
        def expire(*args,**kwargs):result=actual(*args,**kwargs);self.owner._close();return result
        with self.pair() as pair,patch.object(self.population,'analyze_run',side_effect=expire),self.assertRaises(phase.Error):self.validate(data,pair,out)

    def test_candidate_changed_at_kernel_handoff_cannot_issue_receipt(self):
        data=make_raw(self.root_case,self.declaration,self.records,0);out=self.candidate();actual=phase.kernel._derive
        def corrupt(*args,**kwargs):
            result=actual(*args,**kwargs);out.seek(0);first=out.read(1);out.seek(0);out.write(bytes([first[0]^1]));out.flush();return result
        with self.pair() as pair,patch.object(phase.kernel,'_derive',side_effect=corrupt),self.assertRaisesRegex(phase.Error,'hash differs at validation handoff'):
            self.validate(data,pair,out)
        self.assertGreater(os.fstat(out.fileno()).st_size,0)

    def test_empty_original_is_valid_data_and_never_writable_join_scratch(self):
        with tempfile.TemporaryDirectory(prefix='stage18-d419-empty-software-') as directory:
            root=Path(directory);declaration,expected,records=fixture(root,tiny=True)
            population=phase.tail.compile_population(declaration,deadline_ns=deadline());context,owner=bank(declaration,expected,records)
            try:
                ordinals={}
                for c in declaration['captures']:
                    size=Path(records[c['native_phase_windows'][1]['source_ordinal']]['binary']['path']).stat().st_size
                    ordinals.setdefault(bool(size),c['execution_ordinal'])
                self.assertEqual(set(ordinals),{False,True})
                empty=Path(next(r['binary']['path'] for r in records if Path(r['binary']['path']).stat().st_size==0))
                for present in (True,False):
                    ordinal=ordinals[present];data=make_raw(self.root_case,declaration,records,ordinal)
                    with owner.pair_for_capture(ordinal,deadline_ns=deadline()) as pair:
                        args=dict(declaration=declaration,population=population,owner=owner,execution_ordinal=ordinal)
                        with empty.open('r+b') as out,self.assertRaisesRegex(phase.Error,'aliases an original source'):
                            self.validate(data,pair,out,**args)
                        self.assertEqual(empty.read_bytes(),b'')
                        if not present:
                            r=self.validate(data,pair,self.candidate(),**args)
                            self.assertEqual(r['reconciliation']['offered_count'],0)
                            self.assertEqual(r['reconciliation']['accepted_count'],0)
                            self.assertEqual(r['reconciliation']['zero_loss_status'],'PASS')
                            self.assertEqual(r['measurement_estimability_gate'],'UNRESOLVED')
                            self.assertEqual(r['numerical_run_report']['tail']['raw_accepted_count'],0)
                            self.assertEqual(r['reconciliation']['joined_sha256'],hashlib.sha256(b'').hexdigest())
            finally:context.__exit__(None,None,None)

    def test_output_schema_preserves_false_qualification_and_rejects_authority_mutants(self):
        data=make_raw(self.root_case,self.declaration,self.records,0);out=self.candidate()
        with self.pair() as pair:r=self.validate(data,pair,out)
        phase._validator('output').validate(r)
        for flag in phase.FLAGS:
            self.assertIs(r[flag],False);bad=copy.deepcopy(r);bad[flag]=True;self.assertTrue(list(phase._validator('output').iter_errors(bad)))
        self.assertFalse(r['reconciliation']['source_provenance_verified']);self.assertFalse(r['numerical_run_report']['tail']['raw_reconciliation_performed'])
        self.assertTrue(r['numerical_report_from_checked_raw_latencies'])


if __name__=='__main__':unittest.main()
