"""Exact prospective demo shape, randomization, identities and full-mode isolation."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_input_v1 as demo
import test_stage18_pilot_input_v1 as legacy


def fixture():
    args=legacy.fixture();blocks=[dict(block_id=b,seed_hex=bytes((j+i)%256 for j in range(32)).hex()) for i,b in enumerate(demo.BLOCK_IDS)]
    limits=[]
    for i,block in enumerate(blocks):
        for row in args['source_limits'][i*36:(i+1)*36]:limits.append(dict(row,block_id=block['block_id']))
    return dict(declaration_id='SOFTWARE-DEMO360',platform_id='SOFTWARE-PLATFORM',build_id='SOFTWARE-BUILD',block_inputs=blocks,source_limits=limits)


class DemoInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arguments=fixture();cls.document=demo.build(**cls.arguments,deadline_ns=time.monotonic_ns()+90*10**9)
        cls.validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-demo-input-declaration-v1.schema.json').read_bytes()))

    def deadline(self):return time.monotonic_ns()+90*10**9

    def test_exact_360_capture_72_source_12_context_four_plot_demo(self):
        d=self.document
        self.assertEqual((len(d['captures']),len(d['schedules']),len(d['shared_contexts']),len(d['whole_plots'])),(360,72,12,4))
        self.assertEqual(d['minimum_windows_and_recovery_ns'],2400*10**9);self.assertEqual(d['operational_cap_ns'],4*86400*10**9)
        for block in range(2):
            rows=d['captures'][block*180:(block+1)*180]
            self.assertEqual({r['cell_ordinal'] for r in rows},set(range(180)))
            for row in rows:
                self.assertEqual((row['warmup_ns'],row['measurement_ns']),(5*10**9,10**9))
                self.assertEqual(row['run_identity']['stage'],'STAGE18_EXPLORATORY_DEMO')
        self.assertEqual({r['duration_ns'] for r in d['schedules'] if r['phase']=='measurement'},{10**9})

    def test_balanced_reversed_whole_plots_and_all_101_distinct_namespaces(self):
        d=self.document;states=[p['requested_hardware_state'] for p in d['whole_plots']]
        self.assertEqual(states[0],states[3]);self.assertEqual(states[1],states[2]);self.assertNotEqual(states[0],states[1])
        names=d['randomization']['namespaces']+[r['namespace_id'] for r in d['schedules']]+[r[k] for r in d['shared_contexts'] for k in ('arena_namespace','node_order_namespace')]
        self.assertEqual(len(names),len(set(names)));self.assertEqual(len(names),101)
        self.assertTrue(all('/STAGE18/DEMO/' in name for name in names))
        for entry in d['randomization']['cell_orders_by_block']:
            for state in ('H0','H1'):
                self.assertEqual(set(entry['cell_orders'][state]),{c[0] for c in demo.prior.CELLS if c[1]==state})
        self.assertEqual(demo.verify(d,deadline_ns=self.deadline()),d)

    def test_compact_row_ids_reconstruct_every_full_demo_identity(self):
        d=self.document;full=demo.full_identity_declaration(d,deadline_ns=self.deadline());seen=set()
        for row in d['run_id_encoding']['aliases']:
            seen.add(row['run_id']);self.assertEqual(len(row['run_id']),44);self.assertEqual(row['run_id'],demo.compact.alias(row['full_run_id']))
        self.assertEqual(len(seen),720)
        self.assertEqual(hashlib.sha256(demo.prior.archive.canonical(full)).hexdigest(),d['run_id_encoding']['full_identity_declaration_sha256'])
        for a,b in zip(d['captures'],full['captures'],strict=True):
            self.assertEqual(demo.compact.alias(b['run_id']),a['run_id']);self.assertIn('/STAGE18/DEMO/',b['run_id'])

    def test_strict_demo_schema_and_public_dispatch(self):
        self.validator.validate(self.document)
        self.assertEqual(demo.prior.verify(self.document,deadline_ns=self.deadline()),self.document)
        changed=copy.deepcopy(self.document);changed['extra']=True;self.assertTrue(list(self.validator.iter_errors(changed)))
        for flag in demo.prior.UNQUALIFIED_FIELDS:self.assertIs(self.document[flag],False)
        self.assertIs(self.document['demo_interpretation']['formal_d402_qualification_permitted'],False)

    def test_old_full_profile_cannot_be_relabelled_as_demo_or_mutated_by_demo(self):
        before=demo.prior.build(**legacy.fixture(),deadline_ns=self.deadline())
        self.assertEqual((len(before['captures']),before['operational_cap_ns']),(1440,7*86400*10**9))
        full=copy.deepcopy(before);full['schema_version']=demo.SCHEMA
        with self.assertRaises(demo.Error):demo.verify(full,deadline_ns=self.deadline())
        changed=copy.deepcopy(self.document);changed['schema_version']=demo.prior.SCHEMA
        with self.assertRaises(demo.Error):demo.prior.verify(changed,deadline_ns=self.deadline())
        self.assertEqual(demo.prior.build(**legacy.fixture(),deadline_ns=self.deadline()),before)

    def test_changed_window_count_order_alias_interpretation_or_extra_block_is_rejected(self):
        for kind in ('window','count','order','alias','interpretation','extra-block','source','seed'):
            d=copy.deepcopy(self.document)
            if kind=='window':d['captures'][0]['measurement_ns']+=1
            elif kind=='count':d['captures'].pop()
            elif kind=='order':d['randomization']['first_block_order_bit']^=1
            elif kind=='alias':d['run_id_encoding']['aliases'][0]['full_run_id']+='X'
            elif kind=='interpretation':d['demo_interpretation']['formal_d402_qualification_permitted']=True
            elif kind=='extra-block':d['block_inputs'].append(d['block_inputs'][0])
            elif kind=='source':d['schedules'][0]['namespace_id']+='X'
            else:d['block_inputs'][0]['seed_hex']='f'*64
            with self.subTest(kind=kind),self.assertRaises(demo.Error):demo.verify(d,deadline_ns=self.deadline())

    def test_bool_controls_source_alias_collision_and_seed_alias_are_rejected(self):
        args=copy.deepcopy(self.arguments);args['source_limits'][0]['maximum_offered_count']=True
        with self.assertRaises(demo.Error):demo.build(**args,deadline_ns=self.deadline())
        args=copy.deepcopy(self.arguments);args['block_inputs'][1]['seed_hex']=args['block_inputs'][0]['seed_hex']
        with self.assertRaises(demo.Error):demo.build(**args,deadline_ns=self.deadline())
        with patch.object(demo.compact,'alias',return_value='R'+'a'*43),self.assertRaises(demo.Error):demo.build(**self.arguments,deadline_ns=self.deadline())

    def test_namespace_and_seed_changes_replay_to_different_source_and_cell_orders(self):
        args=copy.deepcopy(self.arguments);args['declaration_id']='SOFTWARE-DEMO360-OTHER'
        changed=demo.build(**args,deadline_ns=self.deadline())
        self.assertNotEqual(changed['schedules'][0]['namespace_id'],self.document['schedules'][0]['namespace_id'])
        self.assertNotEqual(changed['randomization']['cell_orders_by_block'],self.document['randomization']['cell_orders_by_block'])
        self.assertEqual(demo.verify(changed,deadline_ns=self.deadline()),changed)

    def test_uniform_shuffle_rejection_remains_deadline_bounded(self):
        def zeroes():
            while True:yield 0
        begin=time.monotonic()
        with patch.object(demo.rng,'draws',return_value=zeroes()),self.assertRaises(ValueError):
            demo._shuffle(range(90),'0'*64,'SOFTWARE-DEMO-REJECTION',time.monotonic_ns()+2*10**6)
        self.assertLess(time.monotonic()-begin,1)


if __name__=='__main__':unittest.main()
