"""Compact opaque IDs retain every full identity and every D402 scientific input."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import time
import unittest
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_input_v2 as compact
import stage18_pilot_layout_v1 as layout
import stage18_pilot_tail_v1 as tail
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_pilot_layout_v1 import fixture as requested
import test_stage18_native_entry_v1 as entry


class CompactTests(unittest.TestCase):
    native=None
    peer=None
    production=None

    @classmethod
    def setUpClass(cls):
        cls.arguments=declared()
        for limit in cls.arguments['source_limits']:limit['maximum_offered_count']=8192
        cls.full=compact.prior.build(**cls.arguments,deadline_ns=time.monotonic_ns()+90*10**9)
        cls.compact=compact.build(**cls.arguments,deadline_ns=time.monotonic_ns()+90*10**9)
        cls.validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-pilot-input-declaration-v2.schema.json').read_bytes()))

    def deadline(self):return time.monotonic_ns()+120*10**9

    def test_exact_full_identity_reconstruction_preserves_every_original_scientific_field(self):
        full=compact.full_identity_declaration(self.compact,deadline_ns=self.deadline())
        self.assertEqual(full,self.full)
        changed=copy.deepcopy(self.compact);changed.pop('run_id_encoding');changed['schema_version']=self.full['schema_version'];changed['method_id']=self.full['method_id']
        for a,b in zip(changed['captures'],self.full['captures'],strict=True):
            a['run_id']=b['run_id'];a['warmup_run_id']=b['warmup_run_id']
        self.assertEqual(changed,self.full)
        self.assertEqual(self.compact['schedules'],self.full['schedules'])
        self.assertEqual(self.compact['shared_contexts'],self.full['shared_contexts'])
        self.assertEqual(self.compact['minimum_windows_and_recovery_ns'],96080*10**9)

    def test_all2880_row_ids_are_fixed_size_unique_and_bind_exact_full_labels(self):
        aliases=self.compact['run_id_encoding']['aliases'];self.assertEqual(len(aliases),2880)
        self.assertEqual(len({r['run_id'] for r in aliases}),2880)
        for i,row in enumerate(aliases):
            self.assertEqual(row['execution_ordinal'],i//2);self.assertEqual(row['phase'],('warmup','measurement')[i%2])
            field='warmup_run_id' if i%2==0 else 'run_id'
            self.assertEqual(row['full_run_id'],self.full['captures'][i//2][field])
            self.assertEqual(row['run_id'],self.compact['captures'][i//2][field]);self.assertEqual(len(row['run_id']),44)
        self.assertEqual(compact.alias('software-example'),'RGT5PTQU9_nv-XUU-OvpTgM_iBZCvkjdolG_u2q0rYLQ')

    def test_old_and_new_versions_replay_without_reinterpreting_old_declarations(self):
        for value in (self.full,self.compact):self.assertEqual(compact.prior.verify(value,deadline_ns=self.deadline()),value)
        bad=copy.deepcopy(self.compact);bad['schema_version']=self.full['schema_version']
        with self.assertRaises(compact.prior.Error):compact.prior.verify(bad,deadline_ns=self.deadline())

    def test_changed_alias_manifest_full_hash_and_omissions_are_rejected(self):
        for kind in ('alias','duplicate','full-label','full-hash','omit','capture','phase'):
            d=copy.deepcopy(self.compact);enc=d['run_id_encoding']
            if kind=='alias':enc['aliases'][0]['run_id']='R'+'a'*43
            elif kind=='duplicate':enc['aliases'][1]['run_id']=enc['aliases'][0]['run_id']
            elif kind=='full-label':enc['aliases'][0]['full_run_id']+='X'
            elif kind=='full-hash':enc['full_identity_declaration_sha256']='0'*64
            elif kind=='omit':enc['aliases'].pop()
            elif kind=='capture':d['captures'][0]['run_id']=self.full['captures'][0]['run_id']
            else:enc['aliases'][0]['phase']='measurement'
            with self.subTest(kind=kind),self.assertRaises(compact.prior.Error):compact.prior.verify(d,deadline_ns=self.deadline())

    def test_strict_schema_and_worker_declaration_schema_cover_both_versions(self):
        self.validator.validate(self.compact)
        schema=json.loads((ROOT/'config/schemas/stage18-native-worker-entry-v1.schema.json').read_bytes())
        schema.pop('oneOf');schema['$ref']='#/$defs/declaration';validator=Draft202012Validator(schema)
        for value in (self.full,self.compact):validator.validate(value)
        for key in compact.prior.UNQUALIFIED_FIELDS:
            self.assertIs(self.compact[key],False)
        bad=copy.deepcopy(self.compact);bad['execution_authority']=True;self.assertTrue(list(self.validator.iter_errors(bad)))

    def test_same_complete_numerical_population_uses_the_manifested_opaque_identity(self):
        population=tail.compile_population(self.compact,deadline_ns=self.deadline())
        self.assertEqual(population.required_run_ids(),tuple(r['run_id'] for r in self.compact['captures']))
        self.assertEqual(len(population.required_run_ids()),1440)

    def family_request(self,declaration):
        ceiling=layout.prepare(declaration,**requested(declaration),deadline_ns=self.deadline())
        bindings=[dict(source_ordinal=s['source_ordinal'],artifact_id=s['artifact_id'],namespace_id=s['namespace_id'],
            canonical_sha256='a'*64,offered_count=4096,size_bytes=32768,origin_ticks=s['origin_ticks'],horizon_ticks=s['horizon_ticks']) for s in declaration['schedules']]
        return dict(schema_version='cpu-prefetch-stage18-exact-pilot-family-input/1',capacity_policy='TIGHT_EXACT_COUNTS_V1',
            ceiling_request=ceiling,source_bank_report_sha256='a'*64,source_bindings=bindings)

    def test_native_requested_layouts_reduce_row_buffers_in_all1440_hypothetical_captures(self):
        self.assertIsNotNone(self.native)
        image=layout.runtime.ImageBinding(self.native,self.native.stat().st_size,hashlib.sha256(self.native.read_bytes()).hexdigest())
        results=[]
        for declaration in (self.full,self.compact):
            request=self.family_request(declaration);results.append(layout._run(image,layout.archive.canonical(request),self.deadline()))
        for old,new in zip(results[0]['captures'],results[1]['captures'],strict=True):
            self.assertEqual(old['offered_counts'],new['offered_counts'])
            self.assertLess(new['expected_layout']['total_mapping_bytes'],old['expected_layout']['total_mapping_bytes'])
            for phase in new['expected_layout']['workers']['phases']:
                self.assertEqual(phase['raw'],dict(producer_bytes=4096*168,consumer_bytes=4096*128))
        self.assertEqual(results[0]['contexts'],results[1]['contexts'])
        self.assertFalse(results[1]['accepted_generation_verified']);self.assertFalse(results[1]['hardware_state_verified'])

    def test_real_native_entry_preflight_accepts_manifested_compact_ids_without_dispatch(self):
        if self.peer is None or self.production is None:self.skipTest('explicit software-only entry images required')
        entry.WorkerTests.peer=self.peer;entry.WorkerTests.production=self.production;entry.WorkerTests.setUpClass()
        worker=entry.WorkerTests('test_exact_entry_waits_for_actual_parent_before_test_linked_dispatch')
        def change(request,context,root):
            session=request['session'];family=self.family_request(self.compact)
            session['declaration']=self.compact;session['family_input']=family
            # The SOFTWARE entry budgets support4096 source words and remain
            # unchanged; no source payload, shared mapping or hardware executes.
            scope=session['scope'];scope['declaration_sha256']=layout.sha(self.compact);scope['exact_request_sha256']=layout.sha(family)
            for k in ('declaration_sha256','exact_request_sha256'):
                session['window'][k]=scope[k];context['program_scope'][k]=scope[k]
            scope['program_scope_sha256']=layout.sha(context['program_scope'])
        with worker.case(change=change) as (p,root,gate,context):
            observed=worker.entry(p,root)
            self.assertTrue(observed['waiting_for_parent_start_grant']);self.assertFalse((root/'software-dispatch.txt').exists())
            gate.shutdown(entry.socket.SHUT_WR);out,error=p.communicate(timeout=20)
            self.assertEqual(p.returncode,2,(out,error));self.assertFalse((root/'software-dispatch.txt').exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True)
    parser.add_argument('--peer',type=Path);parser.add_argument('--production',type=Path);args,rest=parser.parse_known_args()
    CompactTests.native=args.native.resolve(strict=True)
    CompactTests.peer=args.peer.resolve(strict=True) if args.peer else None
    CompactTests.production=args.production.resolve(strict=True) if args.production else None
    unittest.main(argv=[sys.argv[0],*rest])
