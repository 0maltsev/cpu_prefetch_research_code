"""Tiny original SOFTWARE bank and constructed native publications; no stand."""
import copy
import json
import os
import shutil
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage18_pilot_lifecycle_v1 as previous
import stage18_pilot_publication_v1 as pub


def publication(f):
    rows=[];capacities=[]
    for i,d in enumerate(f['data']):
        o=f['observations'][i];state=f['before']['session']['scheduled']['lifecycle']['phases'][i]
        cap=max(1,d['source_count']);capacities.append(dict(producer_primary_rows=cap,consumer_primary_rows=cap))
        p=dict(requests=d['source_count'],retained_attempts=d['source_count'],accepted=len(d['consumers']),
            full=d['source_count']-len(d['consumers']),retained_consumed_including_drain=len(d['consumers']),
            polls=state['consumer']['polls'],empty=state['consumer']['empty'],initial_checksum=3,checksum=o['expected_checksum'],
            consumer_last_join=dict(status=1,matched=len(d['consumers']),failed_producer_row=None))
        run=d['run'];prefix,pb,cb,jb=pub.phase.kernel.codec.row_layout(run)
        layout=dict(run_id_bytes=len(run.encode()),prefix_bytes=prefix,producer_row_bytes=pb,consumer_row_bytes=cb,joined_row_bytes=jb)
        for kind,role,width in ((0,'producer',pb),(1,'consumer',cb)):
            binding=o['streams'][role];count=binding['row_count']
            p[role+'_available']=True;p[role+'_stopped']=False;p[role+'_layout']=copy.deepcopy(layout)
            p[role]=dict(file_name=binding['path'],role='STAGE18_PRIMARY_RAW',schema_identity=pub.phase.kernel.codec.FORMAT_ID,
                size_bytes=binding['size_bytes'],sha256=binding['sha256'])
            p[role+'_snapshot']=dict(run_id=run,row_count=count,row_capacity=cap,row_bytes=width,
                completeness='SEALED_COMPLETE',overflowed=False,retained_bytes=binding['size_bytes'],stream_kind=kind)
            p[role+'_last_append']=0 if role=='producer' and count else None
        p['producer_current']=None
        if d['producers']:
            v=d['producers'][-1];accepted=v[14]==pub.phase.kernel.codec.ACCEPTED_FLAGS
            observation=dict(logical_sequence=v[0],record_index=v[1],scheduled_arrival=v[2],outcome=0 if accepted else 1,
                accepted_ordinal=v[13] if accepted else None,enqueue_linearization=dict(absolute_nanoseconds=v[9],relative_picoseconds=v[10]) if accepted else None)
            for key,offset in (('producer_handle_begin',3),('record_lookup_completion',5),('enqueue_invocation',7),('enqueue_attempt_completion',11)):
                observation[key]=dict(absolute_nanoseconds=v[offset],relative_picoseconds=v[offset+1])
            p['producer_current']=dict(status=0,failed_boundary=None,clock_status=0,observation=observation)
        p['consumer_current']=dict(status=1,failed_boundary=None,clock_status=0,record_status=0,observation=None)
        rows.append(p)
    return rows,capacities


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous.LifecycleTests.setUpClass()
        for name in ('declaration','expected','records','population','owner','bank_root'):setattr(cls,name,getattr(previous.LifecycleTests,name))
    @classmethod
    def tearDownClass(cls):previous.LifecycleTests.tearDownClass()
    setUp=previous.LifecycleTests.setUp
    candidate=previous.LifecycleTests.candidate
    def fixture(self,**options):return previous.fixture(self.root,self.declaration,self.records,**options)
    def run_case(self,f,*,publications=None,capacities=None,candidates=None,ordinal=0,**changes):
        p,c=publication(f);publications=p if publications is None else publications;capacities=c if capacities is None else capacities
        candidates=[self.candidate(),self.candidate()] if candidates is None else candidates
        with self.owner.pair_for_capture(ordinal,deadline_ns=previous.raw.deadline()) as pair:
            args=dict(declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,execution_ordinal=ordinal,
                native_before=f['before'],native_final=f['final'],phase_bounds=f['bounds'],phase_publications=publications,
                phase_capacities=capacities,capacity_policy='TIGHT_EXACT_COUNTS_V1',initial_consumer_state=3,record_order=f['data'][0]['order'],payloads=f['data'][0]['payload'],
                maximum_record_count=2,maximum_schedule_payload_bytes=1024**2,candidates=candidates,deadline_ns=pair.deadline_ns)
            args.update(changes);return pub.validate_capture(self.root,**args)

    def test_native_publication_derives_both_original_raw_phases_and_retains_partial_scope(self):
        f=self.fixture();r=self.run_case(f);pub._validator().validate(r)
        self.assertTrue(r['phase_publication_evidence_verified']);self.assertTrue(r['raw_snapshots_and_current_events_verified'])
        self.assertEqual(r['lifecycle_report']['phase_reports'][1]['reconciliation']['accepted_count'],len(f['data'][1]['consumers']))
        for key in pub.FALSE_FLAGS:self.assertIs(r[key],False)

    def test_200_second_window_uses_declared_capacities_without_s180_cap_widening(self):
        ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)
        f=self.fixture(ordinal=ordinal);r=self.run_case(f,ordinal=ordinal)
        self.assertEqual(r['lifecycle_report']['phase_reports'][1]['declared_duration_ticks'],200*10**12)
        self.assertEqual(r['measurement_estimability_gate'],'FAIL');self.assertEqual(pub.phase.kernel.MAX_MEASUREMENT,2505857)

    def test_warmup_and_measurement_full_remain_separate(self):
        for name in ('warmup_full','measurement_full'):
            directory=self.root/name;directory.mkdir();f=previous.fixture(directory,self.declaration,self.records,**{name:True})
            for o in f['observations']:
                for b in o['streams'].values():b['path']=name+'/'+b['path']
            r=self.run_case(f)
            self.assertEqual(r['lifecycle_report']['phase_reports'][0 if name=='warmup_full' else 1]['reconciliation']['full_count'],1)
            self.assertEqual(r['measurement_estimability_gate'],r['lifecycle_report']['measurement_estimability_gate'])

    def test_snapshot_layout_capacity_completeness_append_and_role_mutants_fail_before_writes(self):
        f=self.fixture();original,capacities=publication(f)
        for mutant in ('capacity','count','layout','overflow','incomplete','retained','run','kind','stopped','available','append','role','format','float','extra'):
            p=copy.deepcopy(original);r=p[1];snapshot=r['producer_snapshot']
            if mutant=='capacity':snapshot['row_capacity']+=1
            elif mutant=='count':snapshot['row_count']+=1
            elif mutant=='layout':r['producer_layout']['producer_row_bytes']+=8
            elif mutant=='overflow':snapshot['overflowed']=True
            elif mutant=='incomplete':snapshot['completeness']='SEALED_INCOMPLETE'
            elif mutant=='retained':snapshot['retained_bytes']+=1
            elif mutant=='run':snapshot['run_id']='WRONG'
            elif mutant=='kind':snapshot['stream_kind']=1
            elif mutant=='stopped':r['producer_stopped']=True
            elif mutant=='available':r['consumer_available']=False
            elif mutant=='append':r['consumer_last_append']=0
            elif mutant=='role':r['producer']['role']='S180_PRIMARY_RAW'
            elif mutant=='format':r['producer']['schema_identity']='WRONG'
            elif mutant=='float':snapshot['row_capacity']=float(snapshot['row_capacity'])
            else:r['completion_interval']=None
            outputs=[self.candidate(),self.candidate()]
            with self.subTest(mutant=mutant),self.assertRaises(pub.Error):self.run_case(f,publications=p,capacities=capacities,candidates=outputs)
            self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])

    def test_last_producer_observation_and_terminal_empty_cannot_be_forged(self):
        f=self.fixture();original,capacities=publication(f)
        for mutant in ('producer','clock','outcome','consumer','join'):
            p=copy.deepcopy(original)
            if mutant=='producer':p[1]['producer_current']['observation']['record_index']^=1
            elif mutant=='clock':p[1]['producer_current']['observation']['producer_handle_begin']['relative_picoseconds']+=1000
            elif mutant=='outcome':p[1]['producer_current']['observation']['accepted_ordinal']=None
            elif mutant=='consumer':p[1]['consumer_current']['status']=0
            else:p[1]['consumer_last_join']['matched']+=1
            with self.subTest(mutant=mutant),self.assertRaises(pub.Error):self.run_case(f,publications=p,capacities=capacities)

    def test_published_counts_polls_and_checksums_bind_to_native_and_complete_raw(self):
        f=self.fixture();original,capacities=publication(f)
        for field in ('requests','retained_attempts','accepted','full','retained_consumed_including_drain','polls','empty','checksum','initial_checksum'):
            p=copy.deepcopy(original);p[1][field]+=1
            with self.subTest(field=field),self.assertRaises(pub.Error):self.run_case(f,publications=p,capacities=capacities)

    def test_explicit_capacity_bounds_and_missing_metadata_are_required(self):
        f=self.fixture();p,c=publication(f)
        for change in (dict(phase_capacities=[]),dict(phase_publications=[]),dict(initial_consumer_state=True),dict(deadline_ns=0),dict(maximum_record_count=1)):
            with self.subTest(change=change),self.assertRaises(pub.Error):self.run_case(f,**change)
        c[1]['producer_primary_rows']=1;p[1]['producer_snapshot']['row_capacity']=1
        with self.assertRaises(pub.Error):self.run_case(f,publications=p,capacities=c)

    def test_evidence_alias_and_changed_input_reject_without_a_capture_receipt(self):
        f=self.fixture();p,c=publication(f);p[1]['producer']['file_name']=p[0]['producer']['file_name']
        with self.assertRaises(pub.Error):self.run_case(f,publications=p,capacities=c)
        path=self.root/f['observations'][1]['streams']['producer']['path'];path.write_bytes(path.read_bytes()[:-1])
        with self.assertRaises(pub.Error) as e:self.run_case(f)
        self.assertTrue(e.exception.audit['partial_evidence_must_be_retained']);self.assertTrue(path.exists())

    def test_final_full_current_uses_null_accepted_fields(self):
        f=self.fixture();d=f['data'][1];row=d['producers'][-1]
        row[9]=row[10]=row[13]=0;row[14]=1;d['consumers'].pop()
        checksum=3
        for consumer in d['consumers']:checksum=pub.phase.kernel.mix(checksum,consumer[1],d['payload'][consumer[1]])
        d['observation']['expected_checksum']=checksum
        paths={role:d['observation']['streams'][role]['path'] for role in ('producer','consumer')}
        previous.raw.write_raw(d)
        for role,path in paths.items():d['observation']['streams'][role]['path']=path
        state=f['before']['session']['scheduled']['lifecycle']['phases'][1]
        state['producer']['accepted']-=1;state['producer']['full']+=1
        state['consumer']['consumed_including_drain']-=1;state['consumer']['polls']-=1
        f['final']['session']=copy.deepcopy(f['before']['session'])
        r=self.run_case(f)
        self.assertEqual(r['lifecycle_report']['phase_reports'][1]['reconciliation']['full_count'],1)
        self.assertEqual(r['measurement_estimability_gate'],'FAIL')

    def test_sparse_originals_preserve_empty_warmup_and_real_accepted_ordinal_zero(self):
        import tempfile
        with tempfile.TemporaryDirectory(prefix='stage18-d421-sparse-software-') as directory:
            declaration,expected,records=previous.raw.fixture(Path(directory),tiny=True)
            context,owner=previous.raw.bank(declaration,expected,records)
            try:
                self.declaration=declaration;self.records=records;self.owner=owner
                self.population=pub.phase.tail.compile_population(declaration,deadline_ns=previous.raw.deadline())
                ordinal=next(c['execution_ordinal'] for c in declaration['captures']
                    if Path(records[c['native_phase_windows'][1]['source_ordinal']]['binary']['path']).stat().st_size==8
                    and Path(records[c['native_phase_windows'][0]['source_ordinal']]['binary']['path']).stat().st_size==0)
                f=previous.fixture(self.root,declaration,records,ordinal);p,c=publication(f)
                self.assertIsNone(p[0]['producer_current']);self.assertIsNone(p[0]['producer_last_append'])
                self.assertEqual(p[1]['producer_current']['observation']['accepted_ordinal'],0)
                r=self.run_case(f,ordinal=ordinal,publications=p,capacities=c)
                self.assertEqual(r['lifecycle_report']['phase_reports'][0]['reconciliation']['offered_count'],0)
                self.assertEqual(r['lifecycle_report']['phase_reports'][1]['reconciliation']['accepted_count'],1)
            finally:context.__exit__(None,None,None)

    def test_preserve_requested_capacity_policy_does_not_silently_select_tight_counts(self):
        f=self.fixture();p,c=publication(f)
        for i in range(2):
            for role in ('producer','consumer'):
                c[i][role+'_primary_rows']+=17;p[i][role+'_snapshot']['row_capacity']+=17
        r=self.run_case(f,publications=p,capacities=c,capacity_policy='PRESERVE_REQUESTED_BOUNDS')
        self.assertEqual(r['capacity_policy'],'PRESERVE_REQUESTED_BOUNDS');self.assertFalse(r['native_layout_binding_verified'])
        for policy in ('TIGHT_EXACT_COUNTS_V1','UNKNOWN'):
            with self.assertRaises(pub.Error):self.run_case(f,publications=p,capacities=c,capacity_policy=policy)

    def test_d420_root_descriptor_extension_rejects_wrong_identity_before_writes(self):
        f=self.fixture();fd=os.open(self.bank_root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            for value in (fd,True,-1):
                outputs=[self.candidate(),self.candidate()]
                with self.assertRaises(pub.lifecycle.Error):
                    previous.LifecycleTests.run_case(self,f,candidates=outputs,primary_root_fd=value)
                self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])
        finally:os.close(fd)

    def test_empty_original_consumer_cannot_be_output_even_if_inner_paths_are_replaced(self):
        f=self.fixture();d=f['data'][1];d['consumers'].clear()
        for row in d['producers']:row[9]=row[10]=row[13]=0;row[14]=1
        d['observation']['expected_checksum']=3
        paths={role:d['observation']['streams'][role]['path'] for role in ('producer','consumer')}
        previous.raw.write_raw(d)
        for role,path in paths.items():d['observation']['streams'][role]['path']=path
        state=f['before']['session']['scheduled']['lifecycle']['phases'][1]
        state['producer'].update(accepted=0,full=d['source_count'])
        state['consumer'].update(consumed_including_drain=0,polls=1,empty=1)
        f['final']['session']=copy.deepcopy(f['before']['session'])
        actual=pub.lifecycle.validate_capture
        def replace(*args,**kwargs):
            original=self.root/'MEASUREMENT';original.rename(self.root/'SAVED_MEASUREMENT')
            shutil.copytree(self.root/'SAVED_MEASUREMENT',original)
            return actual(*args,**kwargs)
        path=self.root/f['observations'][1]['streams']['consumer']['path']
        with path.open('r+b') as original,patch.object(pub.lifecycle,'validate_capture',side_effect=replace),self.assertRaises(pub.Error):
            self.run_case(f,candidates=[original,self.candidate()])
            self.fail('no paired success receipt permitted')
        self.assertEqual((self.root/'SAVED_MEASUREMENT'/'consumer.bin').read_bytes() if (self.root/'SAVED_MEASUREMENT').exists() else path.read_bytes(),b'')
        r=self.run_case(f)
        self.assertEqual(r['lifecycle_report']['phase_reports'][1]['reconciliation']['accepted_count'],0)
        self.assertEqual(r['measurement_estimability_gate'],'FAIL')

    def test_mutation_during_outer_schema_validation_is_rejected(self):
        f=self.fixture();validator=pub._validator()
        for mutate_primary in (False,True):
            outputs=[self.candidate(),self.candidate()]
            class MutatingValidator:
                def iter_errors(inner,value):
                    errors=list(validator.iter_errors(value))
                    target=(self.root/f['observations'][0]['streams']['producer']['path']).open('r+b') if mutate_primary else outputs[0]
                    try:target.seek(0);b=target.read(1);target.seek(0);target.write(b);target.flush()
                    finally:
                        if mutate_primary:target.close()
                    return iter(errors)
            with self.subTest(primary=mutate_primary),patch.object(pub,'_validator',return_value=MutatingValidator()),self.assertRaises(pub.Error):self.run_case(f,candidates=outputs)


if __name__=='__main__':unittest.main()
