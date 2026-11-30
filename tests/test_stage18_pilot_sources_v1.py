"""Real accepted-generator/fs tests at tiny SOFTWARE rates, no research sources.

Only the test expectation mapper is substituted for positive byte tests. D411's
actual replay, generator, binary/metadata validation and filesystem are real.
Unpatched approved-rate expectations are checked separately without generation.
"""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_sources_v1 as sources
from test_stage18_pilot_input_v1 import fixture as declared


def deadline():return time.monotonic_ns()+90*10**9


def template():
    args=declared();args['declaration_id']='SOFTWARE-D413'
    for limit in args['source_limits']:limit['maximum_offered_count']=128
    declaration=sources.inputs.build(**args,deadline_ns=deadline())
    # Tiny rates are explicitly distinct from the retained scientific rates.
    expected=sources._expected(declaration)
    for e in expected:
        e['nominal_offered_rate']=dict(numerator_events=1,denominator_ticks=100*10**12)
    return declaration,expected


def generate_bank(root,expected):
    records=[];generator=sources.original.generator
    for e in expected:
        i=e['source_ordinal'];rate=e['nominal_offered_rate']
        spec=generator.ScheduleSpec(e['schedule_id'],e['schedule_kind'],e['namespace_id'],e['parent_namespace_id'],
            e['seed_id'],f'SOFTWARE-D413-DERIVATION-{i}',bytes.fromhex(e['master_seed_hex']),e['origin_ticks'],e['horizon_ticks'],
            rate['numerator_events'],rate['denominator_ticks'],e['binary_artifact_id'],f'software-source-{i}.bin')
        made=generator.generate_schedule(spec)
        record={key:e[key] for key in ('source_ordinal','block_id','context_id','phase')}
        record['offered_count']=len(made.deadlines)
        for name,artifact,raw in (('binary',e['binary_artifact_id'],made.artifact_bytes),
            ('envelope',f'SOFTWARE-D413-ENVELOPE-{i}',made.envelope_bytes),
            ('derivation',f'SOFTWARE-D413-DERIVATION-ARTIFACT-{i}',made.derivation_record_bytes)):
            path=root/f'{i}-{name}';path.write_bytes(raw)
            record[name]=dict(artifact_id=artifact,path=str(path),size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        records.append(record)
    return records


class SourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-d413-software-template-')
        cls.declaration,cls.expected=template();cls.root=Path(cls.temp.name)
        cls.records=generate_bank(cls.root,cls.expected)

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='stage18-d413-software-case-');self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'bank';shutil.copytree(type(self).root,self.root)
        self.records=copy.deepcopy(type(self).records)
        for r in self.records:
            for name in ('binary','envelope','derivation'):r[name]['path']=str(self.root/Path(r[name]['path']).name)

    def verify(self,**changes):
        args=dict(declaration=self.declaration,records=self.records,maximum_source_bytes=1024**2,
            maximum_metadata_bytes=4*1024**2,deadline_ns=deadline());args.update(changes)
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            return sources.verify_source_bank(**args)

    def rewrite(self,binding,raw):
        Path(binding['path']).write_bytes(raw);binding.update(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

    def metadata(self,record,kind,change):
        binding=record[kind];value=json.loads(Path(binding['path']).read_bytes());change(value)
        field='schedule_sha256' if kind=='envelope' else 'record_sha256'
        value[field]='0'*64;value[field]=hashlib.sha256(sources.original.archive.canonical(value)).hexdigest()
        self.rewrite(binding,sources.original.archive.canonical(value)+b'\n')

    def test_all288_low_rate_originals_replay_and_remain_byte_identical(self):
        before={p.name:p.read_bytes() for p in self.root.iterdir()}
        report=self.verify(records=list(reversed(self.records)))
        self.assertEqual(report['source_count'],288);self.assertEqual(report['temporal_blocks'],8)
        self.assertEqual([r['source_ordinal'] for r in report['sources']],list(range(288)))
        self.assertTrue(report['accepted_generation_verified']);self.assertTrue(report['native_layout_recalculation_required'])
        self.assertEqual(report['original_source_bytes'],sum(r['binary']['size_bytes'] for r in self.records))
        self.assertEqual(report['original_metadata_bytes'],sum(r[k]['size_bytes'] for r in self.records for k in ('envelope','derivation')))
        self.assertEqual(report['declaration_sha256'],sources.layouts.sha(self.declaration))
        for key in sources.UNQUALIFIED:self.assertIs(report[key],False,key)
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.root.iterdir()})
        schema=json.loads((ROOT/'config/schemas/stage18-pilot-source-provenance-v1.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema);Draft202012Validator(schema).validate(report)

    def test_approved_unpatched_expectations_cover_all_blocks_rates_and_windows(self):
        expected=sources.expected_sources(self.declaration,deadline_ns=deadline())
        self.assertEqual(len(expected),288);self.assertEqual(len({e['master_seed_hex'] for e in expected}),8)
        for e,row in zip(expected,self.declaration['schedules'],strict=True):
            self.assertEqual(e['horizon_ticks'],row['duration_ticks'])
            self.assertEqual(e['origin_ticks']+e['horizon_ticks'],row['horizon_ticks'])
            self.assertEqual(e['schedule_id'],row['artifact_id']);self.assertEqual(e['schedule_kind'],row['seed_role'])
            self.assertEqual(e['parent_namespace_id'],row['parent_namespace_id']);self.assertEqual(e['seed_id'],row['seed_id'])
            self.assertEqual(e['nominal_offered_rate']['numerator_events']*row['nominal_rate_events_per_second']['denominator']*10**12,
                             row['nominal_rate_events_per_second']['numerator']*e['nominal_offered_rate']['denominator_ticks'])
            rate=e['nominal_offered_rate']
            spec=sources.original.generator.ScheduleSpec(e['schedule_id'],e['schedule_kind'],e['namespace_id'],e['parent_namespace_id'],e['seed_id'],
                'SOFTWARE-METADATA-CHECK',bytes.fromhex(e['master_seed_hex']),e['origin_ticks'],e['horizon_ticks'],rate['numerator_events'],rate['denominator_ticks'],e['binary_artifact_id'],'software-check.bin')
            sources.original.generator.validate_spec(spec)

    def test_unpatched_public_boundary_rejects_low_rate_fixture_and_declaration_drift(self):
        with self.assertRaises(sources.Error):sources.verify_source_bank(declaration=self.declaration,records=self.records,
            maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,deadline_ns=deadline())
        for key in ('measurement_ns','requested_hardware_state'):
            changed=copy.deepcopy(self.declaration);changed['captures'][0][key]=1
            with self.subTest(key=key),self.assertRaises(sources.Error):self.verify(declaration=changed)

    def test_zero_warmup_and_measurement_counts_are_retained(self):
        report=self.verify()
        empty=[r for r in report['sources'] if r['offered_count']==0]
        self.assertEqual({r['phase'] for r in empty},{'warmup','measurement'})
        self.assertTrue(all(r['binary']['size_bytes']==0 for r in empty))
        self.assertEqual(report['source_count_basis'],'EXACT_REPLAYED_ORIGINAL_COUNTS')
        self.assertFalse(report['native_sources_prepared'])

    def test_preflight_refuses_missing_duplicate_foreign_coordinates_and_extra_fields(self):
        for change in ('missing','duplicate','block','context','phase','extra','float','bool','count_ceiling','binary_size','artifact','path'):
            records=copy.deepcopy(self.records)
            if change=='missing':records.pop()
            elif change=='duplicate':records[1]=copy.deepcopy(records[0])
            elif change=='block':records[0]['block_id']=records[36]['block_id']
            elif change=='context':records[0]['context_id']='NEAR_OTHER'
            elif change=='phase':records[0]['phase']='measurement'
            elif change=='extra':records[0]['native_ready']=True
            elif change=='float':records[0]['offered_count']=0.0
            elif change=='bool':records[0]['source_ordinal']=False
            elif change=='count_ceiling':records[0]['offered_count']=129
            elif change=='binary_size':records[0]['binary']['size_bytes']+=8
            elif change=='artifact':records[1]['envelope']['artifact_id']=records[0]['envelope']['artifact_id']
            elif change=='path':records[1]['envelope']['path']=records[0]['envelope']['path']
            with patch.object(sources._Files,'open',side_effect=AssertionError('no original I/O allowed')),\
                 self.subTest(change=change),self.assertRaises(sources.Error):self.verify(records=records)

    def test_all_byte_budgets_are_checked_before_original_reads(self):
        for limits in (dict(maximum_source_bytes=1),dict(maximum_metadata_bytes=1),dict(maximum_source_bytes=True),
                       dict(maximum_metadata_bytes=0),dict(maximum_source_bytes=2**64)):
            with patch.object(sources._Files,'open',side_effect=AssertionError('no original I/O allowed')),\
                 self.subTest(limits=limits),self.assertRaises(sources.Error):self.verify(**limits)

    def test_changed_binary_bytes_and_rehashed_truncation_refuse(self):
        full=next(r for r in self.records if r['offered_count']>0)
        original=Path(full['binary']['path']).read_bytes()
        self.rewrite(full['binary'],b'\0'*len(original))
        self.metadata(full,'envelope',lambda v:v['deadline_storage'].update(artifact_sha256=full['binary']['sha256']))
        with self.assertRaises(sources.Error):self.verify()
        self.rewrite(full['binary'],original[:-8]);full['offered_count']-=1
        self.metadata(full,'envelope',lambda v:v.update(offered_count=full['offered_count'],deadline_storage=dict(v['deadline_storage'],
            artifact_sha256=full['binary']['sha256'],byte_count=full['binary']['size_bytes'],row_count=full['offered_count'])))
        with self.assertRaisesRegex(sources.Error,'omits generated'):self.verify()

    def test_role_seed_ancestry_rate_and_endpoint_changes_refuse_even_rehashed(self):
        original=copy.deepcopy(self.records[0])
        originals={k:Path(original[k]['path']).read_bytes() for k in ('envelope','derivation')}
        for field in ('schedule_kind','parent_namespace_id','rate','origin','horizon','decoded_hash','key'):
            record=copy.deepcopy(original);self.records[0]=record
            for k,raw in originals.items():self.rewrite(record[k],raw)
            if field=='schedule_kind':self.metadata(record,'envelope',lambda v:v.update(schedule_kind='PILOT'))
            elif field=='parent_namespace_id':self.metadata(record,'derivation',lambda v:v.update(parent_namespace_id='OTHER'))
            elif field=='rate':self.metadata(record,'envelope',lambda v:v['nominal_offered_rate'].update(numerator_events=2))
            elif field=='origin':self.metadata(record,'envelope',lambda v:v.update(origin_ticks=1))
            elif field=='horizon':self.metadata(record,'envelope',lambda v:v.update(horizon_ticks=v['horizon_ticks']+1))
            elif field=='decoded_hash':self.metadata(record,'envelope',lambda v:v.update(decoded_deadlines_sha256='0'*64))
            elif field=='key':self.metadata(record,'derivation',lambda v:v.update(derived_key_u32be_hex='0'*16))
            with self.subTest(field=field),self.assertRaises(sources.Error):self.verify()

    def test_cross_block_originals_do_not_substitute_for_each_other(self):
        for name in ('binary','envelope','derivation'):
            self.records[0][name]=copy.deepcopy(self.records[36][name])
        with self.assertRaises(sources.Error):self.verify()

    def test_hardlinked_originals_and_reused_derivation_ids_refuse(self):
        empty=[r for r in self.records if r['offered_count']==0]
        left,right=empty[:2];target=Path(right['binary']['path']);target.unlink()
        target.hardlink_to(left['binary']['path'])
        with self.assertRaisesRegex(sources.Error,'inode reused'):self.verify()
        target.unlink();target.write_bytes(b'')
        reused=json.loads(Path(self.records[0]['derivation']['path']).read_bytes())['record_id']
        self.metadata(self.records[1],'derivation',lambda v:v.update(record_id=reused))
        self.metadata(self.records[1],'envelope',lambda v:v['rng'].update(derivation_record_id=reused))
        with self.assertRaisesRegex(sources.Error,'derivation record identity reused'):self.verify()

    def test_derivation_record_identity_uses_a_256_byte_bound(self):
        for value in ('x'*256,'é'*128,'x'*257,'é'*129):
            self.metadata(self.records[0],'derivation',lambda v:v.update(record_id=value))
            self.metadata(self.records[0],'envelope',lambda v:v['rng'].update(derivation_record_id=value))
            with self.subTest(bytes=len(value.encode())):
                if len(value.encode())<=256:self.assertEqual(self.verify()['sources'][0]['derivation_record_id'],value)
                else:
                    with self.assertRaisesRegex(sources.Error,'identity byte bound'):self.verify()

    def test_metadata_nesting_float_and_duplicate_json_reject(self):
        binding=self.records[0]['envelope']
        for raw in (b'['*10000+b']'*10000,b'{"x":1,"x":2}',b'{"origin_ticks":0.0}'):
            self.rewrite(binding,raw)
            with self.subTest(raw=raw[:30]),self.assertRaises(sources.Error):self.verify()
        sources._structure(b'{"quoted":"'+b'['*10000+b'\\\"still quoted'+b']'*10000+b'"}',deadline())

    def test_original_change_during_verification_blocks_complete_success(self):
        finish=sources._Files.finish
        def changed(files):
            p=Path(self.records[-1]['derivation']['path']);p.write_bytes(p.read_bytes()+b' ')
            finish(files)
        with patch.object(sources._Files,'finish',changed),self.assertRaisesRegex(sources.Error,'changed'):self.verify()

    def test_deadline_expiry_and_symbolic_links_refuse(self):
        with self.assertRaises(sources.Error):self.verify(deadline_ns=1)
        binding=self.records[0]['envelope'];path=Path(binding['path']);copy_path=path.with_name('untrusted-copy')
        path.rename(copy_path);path.symlink_to(copy_path)
        with self.assertRaises(sources.Error):self.verify()


if __name__=='__main__':unittest.main()
