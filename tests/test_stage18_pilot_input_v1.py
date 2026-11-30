"""Full D402 matrix declarations; no generated schedules, raw data or stand."""
import copy
import json
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_pilot_input_v1 as inputs
import stage18_pilot_stability_v1 as policy


def fixture():
    method=json.loads((ROOT/'config/stage18/proposals/d402-qhcb8-v1.json').read_bytes())
    # These are explicit synthetic candidate orders/seeds, not selected research
    # randomizations. The compiler must not draw an order or generate a source.
    blocks=[]
    for i,block in enumerate(method['blocks']):
        orders={state:[c for c,h,*_ in inputs.CELLS if h==state] for state in ('H0','H1')}
        if i%2:
            for state in orders:orders[state].reverse()
        blocks.append(dict(block_id=block['block_id'],seed_hex=f'{i+1:064x}',cell_orders=orders))
    limits=[]
    for block in method['blocks']:
        for context in method['contexts']:
            for phase in ('warmup','measurement'):
                limits.append(dict(block_id=block['block_id'],context_id=context['context_id'],phase=phase,
                    origin_ticks=0 if phase=='warmup' else 17,maximum_offered_count=8 if phase=='warmup' else 16))
    return dict(declaration_id='SOFTWARE-D411',platform_id='SOFTWARE-PLATFORM',build_id='SOFTWARE-BUILD',
                block_inputs=blocks,source_limits=limits)


class InputTests(unittest.TestCase):
    def build(self,args=None,**changes):
        args=fixture() if args is None else copy.deepcopy(args)
        args.update(changes)
        return inputs.build(**args,deadline_ns=time.monotonic_ns()+60*10**9)

    def test_complete_factorial_matrix_and_all_sixteen_fixed_whole_plots(self):
        r=self.build();self.assertEqual(len(r['captures']),1440);self.assertEqual(len(r['whole_plots']),16)
        self.assertEqual([p['requested_hardware_state'] for p in r['whole_plots']][::2],['H0','H1','H1','H0','H1','H0','H0','H1'])
        for i in range(8):
            rows=r['captures'][i*180:(i+1)*180]
            self.assertEqual({x['cell_ordinal'] for x in rows},set(range(180)))
            self.assertEqual([x['execution_ordinal'] for x in rows],list(range(i*180,(i+1)*180)))
            expected={(h,p,place,w,l) for h in ('H0','H1') for p in ('R0','R1','R2','L0','L1') for place in ('NEAR','FAR') for w in ('L2_RESIDENT','LLC_RESIDENT','BEYOND_LLC') for l in ('L025','L050','L075')}
            self.assertEqual({(x['requested_hardware_state'],x['package'],x['placement'],x['working_set_class'],x['load_level']) for x in rows},expected)
        self.assertTrue(all(p['recovery_before_ns']==60*10**9 for p in r['whole_plots']))
        self.assertEqual(sum(p['recovery_before_ns'] for p in r['whole_plots']),960*10**9)
        self.assertEqual(r['minimum_windows_and_recovery_ns'],96080*10**9)
        self.assertFalse(r['whole_operational_eta_qualified'])

    def test_exact_approved_windows_rates_and_original_source_format(self):
        r=self.build();method=json.loads((ROOT/'config/stage18/proposals/d402-qhcb8-v1.json').read_bytes())
        expected={c['context_id']:c['measurement_horizon_ns'] for c in method['contexts']}
        rates={'L025':dict(numerator=1670571,denominator=4),'L050':dict(numerator=1670571,denominator=2),'L075':dict(numerator=5011713,denominator=4)}
        for source in r['schedules']:
            duration=5*10**9 if source['phase']=='warmup' else expected[source['context_id']]
            self.assertEqual(source['duration_ns'],duration)
            self.assertEqual(source['horizon_ticks']-source['origin_ticks'],duration*1000)
            self.assertEqual(source['nominal_rate_events_per_second'],rates[source['load_level']])
            self.assertEqual(source['source_artifact_format'],'SCHEDULE-ABS-U64BE-v1')
            self.assertIsNone(source['offered_count']);self.assertIsNone(source['canonical_sha256'])
        self.assertEqual(r['source_tick_domain'],'LOGICAL_PICOSECONDS_NOT_HARDWARE_TSC')
        self.assertIsNone(r['verified_tsc_hz'])

    def test_paired_sources_and_arena_node_namespaces_have_correct_scope(self):
        r=self.build();self.assertEqual(len(r['schedules']),288)
        self.assertEqual(len(r['shared_contexts']),48)
        self.assertEqual(len({x['arena_namespace'] for x in r['shared_contexts']}),48)
        self.assertEqual(len({x['node_order_namespace'] for x in r['shared_contexts']}),48)
        used={s['source_ordinal']:[] for s in r['schedules']}
        for row in r['captures']:
            for phase in row['native_phase_windows']:used[phase['source_ordinal']].append(row)
            self.assertIsNone(row['verified_hardware_state']);self.assertIsNone(row['requested_geometry']);self.assertIsNone(row['native_layout'])
        for source in r['schedules']:
            rows=used[source['source_ordinal']];self.assertEqual(len(rows),10)
            self.assertEqual({x['requested_hardware_state'] for x in rows},{'H0','H1'})
            self.assertEqual({x['package'] for x in rows},{'R0','R1','R2','L0','L1'})
            self.assertEqual({x['block_id'] for x in rows},{source['block_id']})
        for context in r['shared_contexts']:
            rows=[x for x in r['captures'] if x['shared_context_ordinal']==context['shared_context_ordinal']]
            self.assertEqual(len(rows),30)
            self.assertEqual({x['load_level'] for x in rows},{'L025','L050','L075'})

    def test_distinct_candidate_seeds_ids_and_complete_structured_run_identities(self):
        r=self.build();self.assertEqual(len({x['seed_hex'] for x in r['block_inputs']}),8)
        runs=[x[k] for x in r['captures'] for k in ('run_id','warmup_run_id')]
        self.assertEqual(len(set(runs)),2880)
        for row in r['captures']:
            identity=row['run_identity']
            self.assertEqual(identity['block_id'],row['block_id']);self.assertEqual(identity['platform_id'],'SOFTWARE-PLATFORM')
            self.assertEqual(identity['build_id'],'SOFTWARE-BUILD');self.assertEqual(identity['block_role'],'NONCONFIRMATORY_PILOT')
            self.assertEqual(identity['within_cell_run_ordinal'],0)
        self.assertFalse(r['seed_role_disjointness_verified']);self.assertFalse(r['randomization_provenance_verified'])

    def test_source_limits_are_per_block_not_silently_broadcast_and_bytes_are_checked(self):
        args=fixture();args['source_limits'][0]['maximum_offered_count']=7
        r=self.build(args);self.assertEqual(r['schedules'][0]['maximum_offered_count'],7)
        self.assertEqual(r['schedules'][36]['maximum_offered_count'],8)
        self.assertEqual(r['source_ceiling_model']['payload_bytes'],sum(x['maximum_offered_count']*8 for x in r['schedules']))
        prefix=peak=0
        for s in r['schedules']:
            peak=max(peak,prefix+16*s['maximum_offered_count']);prefix+=8*s['maximum_offered_count']
        self.assertEqual(r['source_ceiling_model']['all_retained_vector_load_peak_bytes'],peak)
        self.assertFalse(r['source_ceiling_model']['whole_process_memory_qualified'])

    def test_missing_duplicate_wrong_state_cells_or_blocks_are_rejected(self):
        for change in ('missing_block','duplicate_seed','wrong_block','duplicate_cell','wrong_state','missing_order'):
            args=fixture()
            if change=='missing_block':args['block_inputs'].pop()
            if change=='duplicate_seed':args['block_inputs'][1]['seed_hex']=args['block_inputs'][0]['seed_hex']
            if change=='wrong_block':args['block_inputs'][0]['block_id']='other'
            if change=='duplicate_cell':args['block_inputs'][0]['cell_orders']['H0'][0]=args['block_inputs'][0]['cell_orders']['H0'][1]
            if change=='wrong_state':args['block_inputs'][0]['cell_orders']['H0'][0]=args['block_inputs'][0]['cell_orders']['H1'][0]
            if change=='missing_order':del args['block_inputs'][0]['cell_orders']['H1']
            with self.subTest(change=change),self.assertRaises(inputs.Error):self.build(args)

    def test_all_288_exact_source_coordinates_are_required(self):
        for change in ('missing','duplicate','unknown_context','unknown_block','wrong_phase','extra'):
            args=fixture()
            if change=='missing':args['source_limits'].pop()
            if change=='duplicate':args['source_limits'][1]=args['source_limits'][0].copy()
            if change=='unknown_context':args['source_limits'][0]['context_id']='NEAR_L1_L025'
            if change=='unknown_block':args['source_limits'][0]['block_id']='none'
            if change=='wrong_phase':args['source_limits'][0]['phase']='PILOT'
            if change=='extra':args['source_limits'][0]['actual_count']=1
            with self.subTest(change=change),self.assertRaises(inputs.Error):self.build(args)

    def test_overflow_lossy_bounds_and_invalid_identities_are_rejected(self):
        for field,value in (('origin_ticks',True),('origin_ticks',-1),('origin_ticks',2**64-1),
                ('maximum_offered_count',0),('maximum_offered_count',1.5),('maximum_offered_count',2**63-1)):
            args=fixture();args['source_limits'][0][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(inputs.Error):self.build(args)
        for key,value in (('declaration_id','../path'),('platform_id','x'*49),('build_id','')):
            with self.subTest(key=key),self.assertRaises(inputs.Error):self.build(**{key:value})
        args=fixture();args['block_inputs'][0]['seed_hex']='A'*64
        with self.assertRaises(inputs.Error):self.build(args)

    def test_integral_floats_and_recursive_inputs_cannot_be_normalized_into_integers(self):
        for key,value in (('origin_ticks',0.0),('maximum_offered_count',1e16)):
            args=fixture();args['source_limits'][0][key]=value
            with self.subTest(key=key),self.assertRaises(inputs.Error):self.build(args)
        args=fixture();args['block_inputs'][0]['cell_orders']['H0'][0]=0.0
        with self.assertRaises(inputs.Error):self.build(args)
        args=fixture();args['block_inputs'][0]['extra']=args['block_inputs']
        with self.assertRaises(inputs.Error):self.build(args)
        r=self.build();r['captures'][0]['execution_ordinal']=0.0
        with self.assertRaises(inputs.Error):inputs.verify(r,deadline_ns=time.monotonic_ns()+60*10**9)

    def test_removing_precanonical_type_guard_reproduces_integral_float_bug(self):
        cases=[]
        args=fixture();args['source_limits'][0]['origin_ticks']=0.0;cases.append(args)
        args=fixture();args['source_limits'][0]['maximum_offered_count']=1e16;cases.append(args)
        args=fixture();args['block_inputs'][0]['cell_orders']['H0'][0]=0.0;cases.append(args)
        for args in cases:
            with self.assertRaises(inputs.Error):self.build(args)
            with patch.object(inputs,'_strict_controls',return_value=None):
                accepted=self.build(args)
            self.assertEqual(accepted['schema_version'],inputs.SCHEMA)
        r=self.build();r['captures'][0]['execution_ordinal']=0.0
        with patch.object(inputs,'_strict_controls',return_value=None):
            replayed=inputs.verify(r,deadline_ns=time.monotonic_ns()+60*10**9)
        self.assertIs(type(replayed['captures'][0]['execution_ordinal']),int)

    def test_maximum_supported_text_still_fits_native_source_identity_limit(self):
        r=self.build(declaration_id='d'*48,platform_id='p'*48,build_id='b'*48)
        self.assertTrue(all(len(s['artifact_id'].encode())<=256 for s in r['schedules']))
        self.assertTrue(all(len(s['namespace_id'].encode())<=256 for s in r['schedules']))

    def test_determinism_freezing_and_full_replay_reject_derived_plan_drift(self):
        args=fixture();original=copy.deepcopy(args);r=self.build(args)
        self.assertEqual(args,original);self.assertEqual(r,self.build(args))
        self.assertEqual(inputs.verify(r,deadline_ns=time.monotonic_ns()+60*10**9),r)
        for mutate in (lambda x:x.update(execution_authority=True),lambda x:x['captures'][0].update(measurement_ns=10**9),
                lambda x:x['schedules'][0].update(offered_count=8),lambda x:x['captures'][0]['native_phase_windows'][0].update(source_ordinal=1),
                lambda x:x['whole_plots'][0].update(recovery_before_ns=0),lambda x:x['captures'][0].update(verified_hardware_state='H0')):
            changed=copy.deepcopy(r);mutate(changed)
            with self.assertRaises(inputs.Error):inputs.verify(changed,deadline_ns=time.monotonic_ns()+60*10**9)

    def test_normalized_source_order_and_independent_cell_ordinal_formula(self):
        args=fixture();r=self.build(args);args['source_limits'].reverse()
        self.assertEqual(r,self.build(args))
        for row in r['captures']:
            p=('R0','R1','R2','L0','L1').index(row['package'])
            h=('H0','H1').index(row['requested_hardware_state'])
            place=('NEAR','FAR').index(row['placement'])
            w=('L2_RESIDENT','LLC_RESIDENT','BEYOND_LLC').index(row['working_set_class'])
            l=('L025','L050','L075').index(row['load_level'])
            self.assertEqual(row['cell_ordinal'],(p*12+h*6+place*3+w)*3+l)

    def test_maximum_endpoint_is_exact_and_generator_is_never_called(self):
        args=fixture();args['source_limits'][0]['origin_ticks']=2**64-1-5*10**12
        with patch('generate_schedule.generate_schedule',side_effect=AssertionError('forbidden source generation')):
            r=self.build(args)
        self.assertEqual(r['schedules'][0]['horizon_ticks'],2**64-1)

    def test_schema_preserves_unknowns_and_rejects_false_readiness_or_window_claims(self):
        from jsonschema import Draft202012Validator
        schema=json.loads((ROOT/'config/schemas/stage18-pilot-input-declaration-v1.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema);validator=Draft202012Validator(schema)
        r=self.build();validator.validate(r)
        for mutate in (lambda x:x.update(execution_authority=True),lambda x:x.update(native_layouts_verified=True),
                lambda x:x['captures'][0].update(measurement_ns=10**9),lambda x:x['schedules'][0].update(offered_count=1),
                lambda x:x['whole_plots'][0].update(recovery_before_ns=0),lambda x:x['captures'].pop(),
                lambda x:x['captures'][0].update(native_layout={}),lambda x:x.update(extra='PASS')):
            changed=copy.deepcopy(r);mutate(changed)
            self.assertTrue(list(validator.iter_errors(changed)))

    def test_legacy_s180_entrypoint_rejects_new_declaration_without_relabeling(self):
        import stage17_s180_plan_prepare_v1 as old
        with self.assertRaises(old.PlanError):old.source_groups(self.build())

    def test_expired_deadline_and_changed_approval_do_not_return_declaration(self):
        with self.assertRaises(inputs.Error):inputs.build(**fixture(),deadline_ns=1)
        with patch.object(policy,'SELECTOR_SHA','0'*64):
            with self.assertRaises(inputs.Error):self.build()

    def test_all_readiness_and_execution_fields_stay_false(self):
        r=self.build()
        for key in inputs.UNQUALIFIED_FIELDS:self.assertIs(r[key],False,key)
        self.assertIsNone(r['window_start_monotonic_ns']);self.assertIsNone(r['window_end_monotonic_ns'])
        self.assertEqual(r['source_count_basis'],'PROSPECTIVE_CEILINGS_ONLY')


if __name__=='__main__':unittest.main()
