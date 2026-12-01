"""Ledger projection goldens from scripted metadata; zero measurements."""
import copy
import json
import os
from pathlib import Path
import sys
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_native_family_projection_v1 as projection
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_family_v1 import FamilyFixture


class ProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        template=json.loads((ROOT/'docs/evidence/stage18/FINAL-CAPTURE-D451-20261201-01/software-validation.json').read_bytes())['family_capture_frame']
        template.update(family_id='SOFTWARE-D425',boot_id='SOFTWARE-NO-STAND-BOOT')
        controls=declared()
        for row in controls['source_limits']:row['maximum_offered_count']=64
        cls.declaration=projection.family.capture.phase.tail.inputs.build(**controls,deadline_ns=time.monotonic_ns()+120*10**9)
        cls.f=FamilyFixture(cls.declaration,template)
        cls.base=json.loads((ROOT/'docs/evidence/stage18/NATIVE-D450-20261201-01/software-packet-3.json').read_bytes())
        cls.scope=copy.deepcopy(cls.base['binding']);cls.scope['declaration_sha256']=projection.family.sha(cls.declaration)
        cls.cleanups={i:copy.deepcopy(c) for i,c in cls.f.cleanups.items()}

    def fixture(self,count=1440):
        d=copy.deepcopy(self.base);f=self.f
        d['binding']=copy.deepcopy(self.scope);d['family_id']=f.metadata['family_id'];d['requested_boot_id']=f.metadata['boot_id']
        d['session_result_before_final_publication'].update(stop=1 if count==1440 else 8,
            attempted=count,completed=count,retained=count,analyzed=count,plots_attempted=(count+89)//90,
            restoration_attempts=(count+89)//90)
        d['capture_records']=[dict(copy.deepcopy(self.base['capture_records'][0]),execution_ordinal=i) for i in range(count)]
        for i,c in enumerate(d['contexts']):
            times=f.contexts[i];c.update(mappings=copy.deepcopy(self.cleanups[i]['mappings']),worker_calls=sum(r['shared_context_ordinal']==i for r in self.declaration['captures'][:count]))
            for name,value in (('preparation_begin',times['begin_absolute_nanoseconds']),
                ('preparation_end',times['begin_absolute_nanoseconds']),
                ('release_begin',times['release_begin_absolute_nanoseconds']),
                ('release_end',times['release_end_absolute_nanoseconds'])):
                c[name]=dict(status=0,absolute_nanoseconds=value)
        recovery=[];hardware=[];pre=f.hardware['prestate']
        observed=[dict(cpu=v['cpu'],requested_prestate=v['value'],observed_value=v['value']) for v in pre]
        for i,p in enumerate(f.plots[:(count+89)//90]):
            r=copy.deepcopy(self.base['recovery'][0]);h=copy.deepcopy(self.base['hardware'][0])
            r.update(ordinal=i,before_idle=dict(cpus=copy.deepcopy(observed),identity_verified=True,verified=True),
                after_idle=dict(cpus=copy.deepcopy(observed),identity_verified=True,verified=True),
                restoration_timing_verified=True)
            for name,value in (('recovery_begin',p['recovery']['begin_absolute_nanoseconds']),
                ('application_begin',p['recovery']['end_absolute_nanoseconds']),
                ('application_end',p['recovery']['end_absolute_nanoseconds']),
                ('restore_begin',p['restore_begin_absolute_nanoseconds']),
                ('restore_end',p['restore_end_absolute_nanoseconds'])):
                r[name]=dict(status=0,absolute_nanoseconds=value)
            h.update(ordinal=i,requested_state=p['requested_hardware_state'],
                identity_verified=True,entry_succeeded=True,restoration_attempted=True,restoration_verified=True,
                apply_readbacks=copy.deepcopy(p['apply_readbacks']),restore_readbacks=copy.deepcopy(p['restore_readbacks']),
                independent_restore_observations=copy.deepcopy(observed))
            recovery.append(r);hardware.append(h)
        d['recovery']=recovery;d['hardware']=hardware
        return d

    def call(self,ledger=None,count=1440,**changes):
        if ledger is None:ledger=self.fixture(count)
        custody=ledger['requested_encoded_custody']
        args=dict(declaration=self.declaration,ledger=ledger,expected_scope=self.scope,
            observation_binding={k:self.f.metadata[k] for k in ('family_id','boot_id')},hardware_control=self.f.hardware,
            store_scope_sha256=custody['store_scope_sha256'],execution_admission_sha256=custody['execution_admission_sha256'],
            retained_ordinals=tuple(range(count)),maximum_metadata_bytes=16*1024**2,maximum_metadata_nodes=500000,
            deadline_ns=time.monotonic_ns()+120*10**9)
        args.update(changes);return projection.project(**args)

    def test_exact_complete_metadata_equals_original_d425_input(self):
        result=self.call()
        self.assertEqual(result['native_result'],self.f.metadata)
        self.assertEqual(result['context_cleanups'],self.cleanups)
        self.assertEqual(result['contexts_without_retained_frames'],[])
        for k in ('native_process_exit_verified','host_binding_authenticated','physical_qualification_verified',
                  'final_custody_verified','execution_authority','phase18_authority'):self.assertIs(result[k],False)
        arguments=dict(declaration=self.declaration,frames=self.f.frames(),native_result=result['native_result'],
            hardware_control=self.f.hardware,maximum_frame_bytes=1024**2,maximum_metadata_bytes=8*1024**2,
            maximum_metadata_nodes=100000,maximum_total_frame_bytes=128*1024**2,deadline_ns=time.monotonic_ns()+120*10**9)
        report=projection.family.validate_family(**arguments)
        self.assertEqual(report['captures_checked'],1440)
        self.assertFalse(report['scientific_family_qualified'])
        if destination:=os.environ.get('D453_SOFTWARE_EVIDENCE_DIRECTORY'):
            path=Path(destination);path.mkdir(parents=True,exist_ok=False)
            for name,value in (('native-family-observations',result['native_result']),('family-validation',report)):
                (path/(name+'.json')).write_bytes(projection.family.capture.phase.tail.inputs.archive.canonical(value))

    def test_prefix_preserves_all_prepared_cleanup_without_inventing_frames(self):
        result=self.call(count=1)
        self.assertEqual(len(result['context_cleanups']),48)
        self.assertEqual(len(result['native_result']['contexts']),1)
        self.assertEqual(result['native_result']['status'],'STOPPED')
        self.assertEqual(len(result['contexts_without_retained_frames']),47)

    def test_missing_failed_and_null_cleanup_clocks_rejected(self):
        for field in ('preparation_begin','release_begin','release_end'):
            d=self.fixture();d['contexts'][0][field]=None
            with self.subTest(field=field),self.assertRaises(projection.Error):self.call(d)

    def test_failed_mapping_even_without_a_retained_frame_rejected(self):
        d=self.fixture(count=1);d['contexts'][47]['mappings']['queues']['unmap']['return_value']=-1
        with self.assertRaises(projection.Error):self.call(d,count=1)

    def test_short_recovery_wrong_baseline_and_wrong_restore_rejected(self):
        for kind in ('short','baseline','restore','conservative'):
            d=self.fixture()
            if kind=='short':d['recovery'][0]['application_begin']['absolute_nanoseconds']=d['recovery'][0]['recovery_begin']['absolute_nanoseconds']+59*10**9
            elif kind=='baseline':d['recovery'][0]['after_idle']['cpus'][0]['observed_value']+=1
            elif kind=='restore':d['hardware'][0]['independent_restore_observations'][0]['observed_value']=None
            else:d['recovery'][0]['restoration_interval_conservative']=True
            with self.subTest(kind=kind),self.assertRaises(projection.Error):self.call(d)

    def test_changed_scope_or_admission_rejected(self):
        for kwargs in (dict(execution_admission_sha256='0'*64),dict(store_scope_sha256='0'*64),
                       dict(expected_scope=dict(self.scope,session_id='other'))):
            with self.subTest(kwargs=kwargs),self.assertRaises(projection.Error):self.call(**kwargs)

    def test_omitting_acknowledged_prefix_or_missing_native_record_rejected(self):
        with self.assertRaises(projection.Error):self.call(retained_ordinals=(0,))
        d=self.fixture();d['capture_records'].pop()
        with self.assertRaises(projection.Error):self.call(d)

    def test_uncertain_publication_and_clock_failure_not_promoted(self):
        for name in ('unconfirmed_write_may_exist','monotonic_clock_failed'):
            d=self.fixture();d[name]=True
            with self.subTest(name=name),self.assertRaises(projection.Error):self.call(d)


if __name__=='__main__':unittest.main()
