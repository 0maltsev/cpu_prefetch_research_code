"""Deterministic SOFTWARE replay/original fixtures; no physical measurements."""
import array
import copy
import hashlib
import os
from pathlib import Path
import struct
import sys
import time
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage18_pilot_publication_v1 as previous
import stage18_pilot_arena_v1 as arena


def make(f,replay,root):
    for d,o in zip(f['data'],f['observations'],strict=True):
        accepted=0;checksum=3
        for logical,p in enumerate(d['producers']):
            p[1]=replay._order[logical%len(replay._order)]
            if p[14]==15:
                d['consumers'][accepted][1]=p[1];checksum=arena.phase.kernel.mix(checksum,p[1],replay._payload[p[1]]);accepted+=1
        o['expected_checksum']=checksum;paths={role:o['streams'][role]['path'] for role in ('producer','consumer')}
        previous.previous.raw.write_raw(d)
        for role,path in paths.items():o['streams'][role]['path']=path
    publications,capacities=previous.publication(f)
    records=dict(address=0x1000000,bytes=4096*72,expected_node=0);queues=dict(address=0x3000000,bytes=512*1024,expected_node=0)
    g=replay._meta['geometry'];n=g['capacity'];line=g['cache_line_bytes'];page=g['base_page_bytes']
    records['bytes']=((n*(line+8)+page-1)//page)*page;queues['bytes']=((4096+(n+1)*line+page-1)//page)*page
    hashes=replay._meta['arena_hashes'];published=dict(capacity=n,cache_line_bytes=line,base_page_bytes=page,allocated_bytes=n*line,
        distinct_cache_lines=n,distinct_pages=(n*line+page-1)//page,base_page_aligned=True,every_record_line_aligned=True,
        padding_initialized=True,storage_address=records['address'],prepared_content_sha256=hashes[0],publication_content_sha256=hashes[0],
        content_unchanged=True,ordered_index_sha256=hashes[1],address_delta_sha256=hashes[2],ordered_index_error=None,address_delta_error=None)
    context=replay._meta['context'];base=queues['address']
    shared=dict(available=True,stable_identity=True,lifetime='ENTIRE_FAMILY_NOT_PER_CAPTURE',final_family_cleanup_observed=False,
        **{k:context[k] for k in ('placement','working_set_class','arena_namespace','node_order_namespace')},
        arena_object=base,ring_object=base+64,linked_object=base+128,node_bytes=base+4096,node_pattern=copy.deepcopy(replay._meta['node_pattern']))
    data=b''.join(struct.pack('<Q',x) for x in replay._nodes);path=root/'node-order.bin';path.write_bytes(data)
    binding=dict(file_name=path.name,role='STAGE18_NODE_ORDER',schema_identity='NODEORDER-U64LE-v1',size_bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    return dict(publications=publications,capacities=capacities,published=published,shared=shared,regions=[records,queues],node=binding)


class ArenaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous.PublicationTests.setUpClass()
        for name in ('declaration','records','population','owner','bank_root'):setattr(cls,name,getattr(previous.PublicationTests,name))
        cls.replay=arena.compile_context(cls.declaration,shared_context_ordinal=0,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
            maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,
            deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+900*10**9)
    @classmethod
    def tearDownClass(cls):previous.PublicationTests.tearDownClass()
    setUp=previous.PublicationTests.setUp
    candidate=previous.PublicationTests.candidate
    def fixture(self,ordinal=0,**options):
        f=previous.previous.fixture(self.root,self.declaration,self.records,ordinal,**options)
        return f,make(f,self.replay,self.root)
    def run_case(self,f,m,ordinal=0,**changes):
        candidates=changes.pop('candidates',[self.candidate(),self.candidate()])
        with self.owner.pair_for_capture(ordinal,deadline_ns=previous.previous.raw.deadline()) as pair:
            args=dict(declaration=self.declaration,population=self.population,owner=self.owner,pair=pair,execution_ordinal=ordinal,replay=self.replay,
                native_before=f['before'],native_final=f['final'],phase_bounds=f['bounds'],phase_publications=m['publications'],phase_capacities=m['capacities'],
                capacity_policy='TIGHT_EXACT_COUNTS_V1',initial_consumer_state=3,arena_publication=m['published'],shared_publication=m['shared'],
                declared_shared_regions=m['regions'],node_order_artifact=m['node'],node_order_count=len(self.replay._nodes),
                maximum_schedule_payload_bytes=1024**2,candidates=candidates,deadline_ns=pair.deadline_ns)
            args.update(changes);return arena.validate_capture(self.root,**args)

    def test_native_golden_hashes_and_unchanged_generic_replay_agree(self):
        from types import SimpleNamespace
        seed='000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f'
        g=dict(capacity=8,cache_line_bytes=64,base_page_bytes=4096)
        order,payload,nodes,hashes,pattern,node_sha=arena._values(seed,'stage6-test','stage6-test/nodes',g,previous.previous.raw.deadline())
        self.assertEqual(hashes,('a14a1bde2dacaf6622af22ccb0b05b3c98b95a40741f9c25e85625ad2e393d60','af670b376e5b3784d7d3fa5fb326fd630d05f2a9d0e8c2fcf1f325232dbfa73b','e36232c7069da78a765c528361837744233ca7ed54554d836bf58e4c9503aa12'))
        old=arena.common.Arena(SimpleNamespace(geometry=SimpleNamespace(**g),arena_seed=SimpleNamespace(seed_hex=seed,namespace_id='stage6-test')))
        self.assertEqual(order,old.order);self.assertEqual(payload,old.payload)
        import stage17_s180_capture_validation_v1 as legacy
        self.assertEqual(nodes,legacy._node_order(seed,'stage6-test/nodes',9,previous.previous.raw.deadline()))
        self.assertEqual(pattern,legacy._pattern(nodes,64,4096,previous.previous.raw.deadline()))
        self.assertEqual(node_sha,hashlib.sha256(b''.join(struct.pack('<Q',v) for v in nodes)).hexdigest())

    def test_complete_arena_node_and_raw_publication_binding_retains_partial_scope(self):
        f,m=self.fixture();r=self.run_case(f,m);arena._validator().validate(r)
        self.assertTrue(r['deterministic_arena_replayed']);self.assertTrue(r['original_node_order_bytes_verified'])
        self.assertEqual(r['publication_report']['lifecycle_report']['phase_reports'][1]['reconciliation']['accepted_count'],42)
        for key in arena.FALSE_FLAGS:self.assertIs(r[key],False)

    def test_all48_context_bindings_are_seeded_by_block_not_package_or_load(self):
        for i,c in enumerate(self.declaration['shared_contexts']):
            binding=arena._binding(self.declaration,i,dict(capacity=8,cache_line_bytes=64,base_page_bytes=4096))
            self.assertEqual(binding['context'],c);self.assertEqual(binding['block_seed_hex'],self.declaration['block_inputs'][i//6]['seed_hex'])
        cells=[c for c in self.declaration['captures'] if c['shared_context_ordinal']==0]
        self.assertEqual(len(cells),30);self.assertEqual({c['arena_namespace'] for c in cells},{self.replay._meta['context']['arena_namespace']})

    def test_explicit_peak_count_record_and_deadline_limits_fail_before_replay(self):
        args=dict(shared_context_ordinal=0,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),maximum_record_count=4096,
            maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+180*10**9)
        for change in (dict(maximum_record_count=4095),dict(maximum_replay_payload_bytes=32*4096+11),dict(maximum_record_bytes=4096*64-1),dict(deadline_ns=0),dict(shared_context_ordinal=48),dict(geometry=dict(capacity=True,cache_line_bytes=64,base_page_bytes=4096))):
            with self.subTest(change=change),self.assertRaises(arena.Error):arena.compile_context(self.declaration,**dict(args,**change))
        self.assertEqual(arena._requirements(1048577,64),(32*1048577+12,1048577*64))

    def test_changed_seed_context_geometry_or_arena_hash_never_matches_publication(self):
        f,m=self.fixture()
        for key in ('prepared_content_sha256','publication_content_sha256','ordered_index_sha256','address_delta_sha256'):
            bad=copy.deepcopy(m);bad['published'][key]='0'*64
            with self.assertRaises(arena.Error):self.run_case(f,bad)
        bad=copy.deepcopy(m);bad['shared']['arena_namespace']='WRONG'
        with self.assertRaises(arena.Error):self.run_case(f,bad)
        with self.assertRaises(arena.Error):self.run_case(f,m,execution_ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['shared_context_ordinal']!=0))

    def test_original_node_bytes_hash_order_eof_and_role_are_independent(self):
        f,m=self.fixture();path=self.root/'node-order.bin';original=path.read_bytes()
        for mutant in ('hash','word','extra','role','format'):
            bad=copy.deepcopy(m);path.write_bytes(original)
            if mutant=='hash':bad['node']['sha256']='0'*64
            elif mutant=='word':path.write_bytes(original[8:16]+original[:8]+original[16:]);bad['node']['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
            elif mutant=='extra':path.write_bytes(original+b'\0')
            elif mutant=='role':bad['node']['role']='S180_NODE_ORDER'
            else:bad['node']['schema_identity']='WRONG'
            with self.subTest(mutant=mutant),self.assertRaises(arena.Error):self.run_case(f,bad)
        path.write_bytes(original)

    def test_shared_addresses_pattern_alignment_lifetime_and_node_count_are_checked(self):
        f,m=self.fixture()
        for mutant in ('arena','node','objects','extent','align','pattern','lifetime'):
            bad=copy.deepcopy(m)
            if mutant=='arena':bad['published']['storage_address']+=4096
            elif mutant=='node':bad['shared']['node_bytes']+=1
            elif mutant=='objects':bad['shared']['linked_object']=bad['shared']['ring_object']
            elif mutant=='extent':bad['regions'][1]['bytes']=4096
            elif mutant=='align':bad['regions'][0]['address']+=1
            elif mutant=='pattern':bad['shared']['node_pattern']['modal_nonzero_delta_count']+=1
            else:bad['shared']['lifetime']='PER_CAPTURE'
            with self.subTest(mutant=mutant),self.assertRaises(arena.Error):self.run_case(f,bad)
        with self.assertRaises(arena.Error):self.run_case(f,m,node_order_count=4096)

    def test_mutated_owned_replay_latches_failure_and_does_not_recover(self):
        r=arena.compile_context(self.declaration,shared_context_ordinal=0,geometry=dict(capacity=8,cache_line_bytes=64,base_page_bytes=4096),
            maximum_record_count=8,maximum_replay_payload_bytes=268,maximum_record_bytes=512,deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+180*10**9)
        value=r._payload[0];r._payload[0]^=1
        with self.assertRaises(arena.Error):r.check(previous.previous.raw.deadline())
        r._payload[0]=value
        with self.assertRaises(arena.Error):r.check(previous.previous.raw.deadline())

    def test_accepted_4096_reference_matches_all_replayed_arrays_and_summaries(self):
        import stage17_s180_capture_validation_v1 as old
        meta=self.replay._meta;context=meta['context']
        capture=dict(requested_geometry=meta['geometry'],arena_namespace=context['arena_namespace'],node_order_namespace=context['node_order_namespace'])
        a,nodes,pattern=old.ReplayCache().get(capture,meta['block_seed_hex'],previous.previous.raw.deadline())
        self.assertEqual(a.order,self.replay._order);self.assertEqual(a.payload,self.replay._payload);self.assertEqual(nodes,self.replay._nodes)
        self.assertEqual(list(a.hashes),meta['arena_hashes']);self.assertEqual(pattern,meta['node_pattern'])

    def test_metadata_types_and_context_lifetime_are_part_of_owned_integrity(self):
        for mutation in ('float','lifetime'):
            r=arena.compile_context(self.declaration,shared_context_ordinal=0,geometry=dict(capacity=8,cache_line_bytes=64,base_page_bytes=4096),
                maximum_record_count=8,maximum_replay_payload_bytes=268,maximum_record_bytes=512,deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+180*10**9)
            if mutation=='float':r._meta['geometry']['capacity']=8.0
            else:r._until+=1
            with self.assertRaises(arena.Error):r.check(previous.previous.raw.deadline())

    def test_deadline_interrupts_a_rejection_stream_and_large_declared_count_is_not_s180_capped(self):
        import itertools
        with patch.object(arena.common,'draws',return_value=itertools.repeat(0)),self.assertRaises(ValueError):
            arena._shuffle(8,'0'*64,'SOFTWARE','event-order',time.monotonic_ns()+10**7)
        geometry=dict(capacity=2097152,cache_line_bytes=64,base_page_bytes=4096)
        binding=arena._binding(self.declaration,0,geometry);self.assertEqual(binding['geometry']['capacity'],2097152)

    def test_200_second_context_uses_the_same_replayed_inputs_for_both_phases(self):
        ordinal=next(c['execution_ordinal'] for c in self.declaration['captures'] if c['measurement_ns']==200*10**9)
        context=self.declaration['captures'][ordinal]['shared_context_ordinal']
        self.replay=arena.compile_context(self.declaration,shared_context_ordinal=context,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
            maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,
            deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+900*10**9)
        f,m=self.fixture(ordinal);r=self.run_case(f,m,ordinal)
        self.assertEqual(r['publication_report']['lifecycle_report']['phase_reports'][1]['declared_duration_ticks'],200*10**12)
        self.assertEqual(r['measurement_estimability_gate'],'FAIL')

    def test_warmup_and_measurement_full_are_retained_after_arena_binding(self):
        f,m=self.fixture(warmup_full=True,measurement_full=True);r=self.run_case(f,m)
        reports=r['publication_report']['lifecycle_report']['phase_reports']
        self.assertEqual([p['reconciliation']['full_count'] for p in reports],[1,1]);self.assertEqual(r['measurement_estimability_gate'],'FAIL')

    def test_failed_small_node_pattern_is_retained_without_reseeding_or_writes(self):
        self.replay=arena.compile_context(self.declaration,shared_context_ordinal=0,geometry=dict(capacity=8,cache_line_bytes=64,base_page_bytes=4096),
            maximum_record_count=8,maximum_replay_payload_bytes=268,maximum_record_bytes=512,deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+180*10**9)
        self.assertFalse(self.replay._meta['node_pattern']['modal_fraction_at_most_one_percent'])
        with self.assertRaisesRegex(arena.Error, 'context 0: .* in 9; no reseeding'):
            self.replay.require_node_pattern()
        f,m=self.fixture();outputs=[self.candidate(),self.candidate()]
        with self.assertRaisesRegex(arena.Error,'no reseeding'):self.run_case(f,m,candidates=outputs)
        self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])

    def test_d421_root_descriptor_extension_rejects_wrong_identity_before_writes(self):
        f,m=self.fixture();fd=os.open(self.bank_root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            for value in (fd,True,-1):
                outputs=[self.candidate(),self.candidate()]
                with self.assertRaises(arena.publication.Error):
                    previous.PublicationTests.run_case(self,f,candidates=outputs,primary_root_fd=value)
                self.assertEqual([os.fstat(c.fileno()).st_size for c in outputs],[0,0])
        finally:os.close(fd)

    def test_native_nonpower_capacity_is_rejected_before_replay_allocation(self):
        count=1048577
        with patch.object(arena,'_values',side_effect=RuntimeError('replay must not start')) as replay_values,self.assertRaisesRegex(arena.Error,'power-of-two capacity'):
            arena.compile_context(self.declaration,shared_context_ordinal=0,geometry=dict(capacity=count,cache_line_bytes=64,base_page_bytes=4096),
                maximum_record_count=count,maximum_replay_payload_bytes=32*count+12,maximum_record_bytes=count*64,
                deadline_ns=previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+180*10**9)
        replay_values.assert_not_called()

    def test_final_replay_integrity_work_cannot_hide_node_or_candidate_mutation(self):
        f,m=self.fixture();actual=self.replay.check
        for mutate_node in (True,False):
            outputs=[self.candidate(),self.candidate()];calls=0
            def mutate(deadline):
                nonlocal calls
                actual(deadline);calls+=1
                if calls==2:
                    target=(self.root/'node-order.bin').open('r+b') if mutate_node else outputs[0]
                    try:target.seek(0);first=target.read(1);target.seek(0);target.write(first);target.flush()
                    finally:
                        if mutate_node:target.close()
            with self.subTest(node=mutate_node),patch.object(self.replay,'check',side_effect=mutate),self.assertRaises(arena.Error):
                self.run_case(f,m,candidates=outputs)

    def test_outer_schema_mutation_and_node_output_alias_cannot_issue_receipt(self):
        f,m=self.fixture();validator=arena._validator()
        class MutatingValidator:
            def iter_errors(inner,value):
                errors=list(validator.iter_errors(value));p=self.root/'node-order.bin'
                with p.open('r+b') as out:b=out.read(1);out.seek(0);out.write(b);out.flush()
                return iter(errors)
        with patch.object(arena,'_validator',return_value=MutatingValidator()),self.assertRaises(arena.Error):self.run_case(f,m)
        with (self.root/'node-order.bin').open('r+b') as node,self.assertRaises(arena.Error):self.run_case(f,m,candidates=[node,self.candidate()])


if __name__=='__main__':unittest.main()
