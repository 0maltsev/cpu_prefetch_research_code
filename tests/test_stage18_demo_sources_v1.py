"""Tiny accepted-generator SOFTWARE sources and real demo native byte loading.

Only expected rates are substituted for positive source-byte tests. Production
approved-rate replay is checked to reject these fixtures; no scientific bank.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_input_v1 as demo
import stage18_pilot_sources_v1 as sources
import stage18_pilot_sources_v2 as parallel
import stage18_pilot_owned_sources_v1 as owned
import stage18_pilot_exact_v1 as exact
from test_stage18_demo_input_v1 import fixture as declared
from test_stage18_pilot_sources_v1 import generate_bank
from test_stage18_pilot_layout_v1 import fixture as requested


def deadline():return time.monotonic_ns()+90*10**9


def image(path):
    raw=path.read_bytes();return owned.runtime.ImageBinding(path,len(raw),hashlib.sha256(raw).hexdigest())


class DemoSourcesTests(unittest.TestCase):
    native=None;exact_native=None

    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-demo-software-sources-');cls.addClassCleanup(cls.temp.cleanup)
        args=declared()
        for row in args['source_limits']:row['maximum_offered_count']=1024
        cls.declaration=demo.build(**args,deadline_ns=deadline());cls.expected=sources._expected(cls.declaration)
        for row in cls.expected:row['nominal_offered_rate']=dict(numerator_events=1,denominator_ticks=5*10**11)
        cls.records=generate_bank(Path(cls.temp.name),cls.expected)

    def arguments(self):return dict(declaration=self.declaration,records=copy.deepcopy(self.records),maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,deadline_ns=deadline())

    def verify(self,**changes):
        args=self.arguments();args.update(changes)
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            return sources.verify_source_bank(**args)

    def bank(self,**changes):
        now=time.monotonic_ns()
        args=dict(declaration=self.declaration,records=copy.deepcopy(self.records),maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,
            maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,maximum_pair_loading_ns=30*10**9,descriptor_reserve=4,
            verification_deadline_ns=now+90*10**9,valid_until_ns=now+300*10**9)
        args.update(changes);return owned.verified_bank(**args)

    def test_exact_approved_expectations_are_72_disjoint_demo_sources_with_original_rates(self):
        rows=sources.expected_sources(self.declaration,deadline_ns=deadline())
        self.assertEqual(len(rows),72);self.assertEqual({r['block_id'] for r in rows},set(demo.BLOCK_IDS))
        self.assertEqual(len({r['namespace_id'] for r in rows}),72)
        for row,decl in zip(rows,self.declaration['schedules'],strict=True):
            rate=decl['nominal_rate_events_per_second'];fraction=sources.Fraction(rate['numerator'],rate['denominator']*10**12)
            self.assertEqual(row['nominal_offered_rate'],dict(numerator_events=fraction.numerator,denominator_ticks=fraction.denominator))
            self.assertEqual(row['horizon_ticks'],(5 if row['phase']=='warmup' else 1)*10**12)

    def test_all72_originals_replay_without_changes_and_have_strict_demo_provenance(self):
        before={p.name:p.read_bytes() for p in Path(self.temp.name).iterdir()};report=self.verify(records=list(reversed(self.records)))
        self.assertEqual((report['source_count'],report['temporal_blocks'],len(report['sources'])),(72,2,72))
        self.assertEqual(report['schema_version'],sources.DEMO_SCHEMA)
        Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-demo-source-provenance-v1.schema.json').read_bytes())).validate(report)
        self.assertTrue(report['accepted_generation_verified']);self.assertFalse(report['execution_authority'])
        self.assertFalse(report['namespace_freshness_verified']);self.assertFalse(report['source_owner_created'])
        self.assertEqual(before,{p.name:p.read_bytes() for p in Path(self.temp.name).iterdir()})

    def test_partial_duplicated_or_cross_profile_catalog_is_rejected(self):
        for kind in ('partial','duplicate','extra','ordinal'):
            rows=copy.deepcopy(self.records)
            if kind=='partial':rows.pop()
            elif kind=='duplicate':rows[1]=rows[0]
            elif kind=='extra':rows=rows*4
            else:rows[0]['source_ordinal']=72
            with self.subTest(kind=kind),self.assertRaises(ValueError):self.verify(records=rows)

    def test_unpatched_scientific_rates_refuse_tiny_software_fixture(self):
        with self.assertRaises(ValueError):sources.verify_source_bank(**self.arguments())

    def test_live_owner_seals_all36_pairs_and_enforces_demo_capture_bounds(self):
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            with self.bank() as owner:
                self.assertEqual(owner.proof()['source_count'],72);self.assertFalse(owner.proof()['whole_bank_sealed'])
                self.assertEqual(owner.proof()['schema_version'],'cpu-prefetch-stage18-demo-live-source-owner/1')
                schema=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-demo-source-pair-native-input-v1.schema.json').read_bytes()))
                for ordinal in range(0,72,2):
                    with owner.pair(ordinal,deadline_ns=time.monotonic_ns()+20*10**9) as pair:
                        request,fds=pair.native_input(deadline_ns=pair.deadline_ns);schema.validate(request)
                        self.assertEqual(request['sources'][0]['source_ordinal'],ordinal);self.assertEqual(len(fds),2)
                    self.assertFalse(owner.proof()['active_pair'])
                with owner.pair_for_capture(359,deadline_ns=time.monotonic_ns()+20*10**9):pass
                with self.assertRaises(ValueError):owner.pair_for_capture(360,deadline_ns=deadline()).__enter__()
            with self.assertRaises(ValueError):owner.proof()

    def test_serialized_provenance_cannot_substitute_for_live_owner(self):
        report=self.verify()
        with self.assertRaises(ValueError):exact.prepare(owner=report,declaration=self.declaration,**requested(self.declaration),capacity_policy='TIGHT_EXACT_COUNTS_V1',deadline_ns=deadline())

    def test_real_native_pair_loader_accepts_demo_hashes_and_preserves_owned_descriptors(self):
        if self.native is None:self.skipTest('native source executable not requested')
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            with self.bank() as owner:
                for ordinal in (0,70):
                    with owner.pair(ordinal,deadline_ns=time.monotonic_ns()+20*10**9) as pair:
                        proof=pair.inspect_native(image=image(self.native),deadline_ns=pair.deadline_ns)
                        self.assertFalse(proof['execution_authority']);self.assertEqual(len(proof['native_report']['sources']),2)

    def test_native_source_entry_refuses_schema_hash_and_block_rebinding(self):
        if self.native is None:self.skipTest('native source executable not requested')
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            with self.bank() as owner:
                with owner.pair(0,deadline_ns=time.monotonic_ns()+20*10**9) as pair:
                    request,fds=pair.native_input(deadline_ns=pair.deadline_ns)
                    for kind in ('schema','selector','contract','block'):
                        changed=copy.deepcopy(request)
                        if kind=='schema':changed['schema_version']='cpu-prefetch-stage18-source-pair-native-input/1'
                        elif kind=='selector':changed['approved_selector_sha256']='a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382a5e2cd'
                        elif kind=='contract':changed['approved_method_contract_sha256']='bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6'
                        else:changed['block_ordinal']=2
                        with self.subTest(kind=kind),self.assertRaises(ValueError):
                            owned._run(image(self.native),sources.original.archive.canonical(changed),pair.deadline_ns,fds)
                    pair._check()

    def test_real_exact_demo_layouts_and_ten_paired_templates_use_actual_original_counts(self):
        if self.exact_native is None:self.skipTest('native exact executable not requested')
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            with self.bank() as owner:
                args=dict(owner=owner,declaration=self.declaration,**requested(self.declaration),capacity_policy='TIGHT_EXACT_COUNTS_V1',image=image(self.exact_native),deadline_ns=deadline())
                proof=exact.describe(**args);report=proof['report']
                self.assertEqual((len(report['captures']),len(report['contexts'])),(360,12));self.assertFalse(proof['execution_authority'])
                compatible=10*sum(r['offered_count']>0 for r in self.records if r['phase']=='measurement')
                self.assertEqual(report['native_compatible_captures'],compatible)
                ordinal=next(i-1 for i,r in enumerate(self.records) if r['phase']=='measurement' and r['offered_count']>0)
                with owner.pair(ordinal,deadline_ns=time.monotonic_ns()+20*10**9) as pair:
                    args['deadline_ns']=pair.deadline_ns;templates=exact.prepare_pair_templates(pair=pair,**args)
                    self.assertEqual(len(templates['native_report']['captures']),10);self.assertFalse(templates['native_capture_ready'])

    def test_actual_process_backed_demo_replay_keeps_exact_v1_report_and_live_observation(self):
        try:os.readlink('/proc/1/ns/pid')
        except PermissionError:self.skipTest('PID namespace observation denied; root stand required')
        end=deadline();resources=parallel.Resources(tuple(sorted(os.sched_getaffinity(0))[:2]),parallel.pool.Limits(512*1024**2,30,128,512*1024**2,10*10**9,end))
        with patch.object(sources,'_expected',return_value=copy.deepcopy(self.expected)):
            with self.bank(verification_deadline_ns=end,verification_resources=resources) as owner:
                report=json.loads(owner.report());observation=json.loads(owner.verification_observation())
                self.assertEqual(report,self.verify());self.assertEqual(observation['source_count'],72)
                self.assertTrue(observation['actual_workers_reaped']);self.assertTrue(observation['observed_cleanup']['process_group_gone'])
                self.assertEqual(observation['source_bank_report_sha256'],owner.proof()['source_bank_report_sha256'])
                with owner.pair(70,deadline_ns=time.monotonic_ns()+20*10**9):pass


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path);parser.add_argument('--exact',type=Path)
    args,remaining=parser.parse_known_args();DemoSourcesTests.native=None if args.native is None else args.native.resolve();DemoSourcesTests.exact_native=None if args.exact is None else args.exact.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
