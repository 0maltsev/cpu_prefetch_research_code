"""Original-derived demo analysis, real archives/releases and authenticated ACK.

All observations are constructed SOFTWARE data at substituted tiny source rates.
The private release-admission constructor is test-only; no production issuer or
physical/correctness/launch authority is created by these fixtures.
"""
import argparse
from contextlib import contextmanager,ExitStack
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_archive_final_capture_v1 as final
import stage18_pilot_arena_v1 as arena
import stage18_demo_channels_v1 as channels
import stage18_encoded_retention_v1 as retention
import stage18_pilot_release_v1 as release
import stage18_session_archive_v1 as live
import test_stage18_demo_store_v1 as cold
from stage18_demo_capture_fixtures import case,deadline
ADMISSION=hashlib.sha256(b'SOFTWARE_ONLY_PRIVATE_TEST_ADMISSION_NO_PRODUCTION_ISSUER').hexdigest()


class DemoCaptureTests(unittest.TestCase):
    options=None;peer=None

    @classmethod
    def setUpClass(cls):cold.DemoStoreTests.setUpClass.__func__(cls)

    @contextmanager
    def arguments(self,c,pair):
        with ExitStack() as stack:
            candidates=[stack.enter_context(tempfile.NamedTemporaryFile('w+b',dir=c.base,delete=False)) for _ in range(2)]
            yield dict(declaration=c.declaration,population=c.population,owner=c.owner,pair=pair,execution_ordinal=0,replay=c.replay,
                checkpoint_artifact=c.checkpoint_ref,phase_bounds=c.f.bounds,capacity_policy='TIGHT_EXACT_COUNTS_V1',
                reader_limits=live.reader.Limits(4*1024**2,8*1024**2,108,4096,pair.deadline_ns),scratch_parent=c.scratch,
                maximum_checkpoint_bytes=1024**2,maximum_original_bytes=16*1024**2,maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,
                maximum_record_count=4096,maximum_schedule_payload_bytes=1024**2,candidates=candidates,deadline_ns=pair.deadline_ns)

    @contextmanager
    def pending(self,c,pair,*,exact_request_sha256='1'*64):
        start=time.monotonic_ns()-10**9
        scope=dict(session_id='SOFTWARE_DEMO_LIVE',declaration_sha256=c.owner._declaration_sha,
            exact_request_sha256=exact_request_sha256,program_scope_sha256='2'*64,source_bank_report_sha256=c.owner._report_sha,
            window_start_monotonic_ns=start,window_end_monotonic_ns=start+345600000000000)
        limits=release.base.Limits(128*1024**2,0,8*1024**2,64*1024**2,512,8*1024**2,1000000,pair.deadline_ns+10**9)
        scope_sha=channels.custody.Store.initialize(c.base/'encoded',store_id='SOFTWARE_DEMO',binding_scope=scope,codec=self.codec,reference_joiner=self.reference,limits=limits)
        with channels.custody.Store(c.base/'encoded',scope_sha256=scope_sha,codec=self.codec,reference_joiner=self.reference,limits=limits) as store:
            a,b=channels.checkpoints.prior.create_channel();process=observer=parent=None;directory=None
            row=c.declaration['captures'][0];p=c.checkpoint['native_result_after_private_cleanup']['session']['scheduled']['lifecycle']['phases'][1]['producer']
            fixture=dict(data_kind='SOFTWARE_STAGE18_CHECKPOINT_PEER',scope=scope,
                identity=dict(execution_ordinal=0,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],prospective_capture_sha256=live.checkpoint.family.sha(row)),
                checkpoint=c.checkpoint_ref,native_outcome=dict(native_complete=True,measurement_offered=p['attempted'],measurement_accepted=p['accepted'],measurement_full=p['full']),
                deadline_monotonic_ns=pair.deadline_ns,store_scope_sha256=scope_sha,execution_admission_sha256=ADMISSION)
            path=c.base/'peer.json';path.write_bytes(retention.archive.canonical(fixture))
            try:
                process=subprocess.Popen([str(self.peer),str(b.fileno()),str(os.getpid()),str(path)],pass_fds=(b.fileno(),),stdout=subprocess.PIPE,stderr=subprocess.PIPE);b.close()
                observer=channels.checkpoints.prior.PinnedWorker(process.pid);directory=os.open(c.root,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
                parent=channels.CheckpointParent(a,store=store,execution_admission_sha256=ADMISSION,worker=observer,original_root=c.root,
                    directory_fd=directory,scope=scope,declaration=c.declaration,maximum_checkpoint_bytes=1024**2,maximum_retention_ns=120*10**9)
                a.close();parent.receive(deadline_ns=pair.deadline_ns)
                yield store,parent,observer,process,scope
            finally:
                if parent is not None:parent.close()
                a.close();b.close()
                if directory is not None:os.close(directory)
                if observer is not None:observer.close()
                if process is not None:
                    try:process.communicate(timeout=5)
                    except subprocess.TimeoutExpired:process.kill();process.communicate(timeout=5)

    def test_strict_demo_original_grammar_accepts_demo_and_full_grammar_refuses(self):
        with case() as c:
            self.assertEqual(len(list(c.root.iterdir())),7)
            self.assertFalse(live.checkpoint._validator().is_valid(c.checkpoint))
            self.assertTrue(live.checkpoint._validator(demo=True).is_valid(c.checkpoint))
            changed=json.loads(json.dumps(c.checkpoint));changed['prospective_capture']['measurement_ns']+=1
            self.assertFalse(live.checkpoint._validator(demo=True).is_valid(changed))

    def test_live_originals_reconcile_real_counts_and_keep_undefined_outcomes(self):
        with case() as c,c.owner.pair_for_capture(0,deadline_ns=deadline()) as pair,self.arguments(c,pair) as args:
            before={p.name:p.read_bytes() for p in c.root.iterdir()};result=live.analyze_capture(c.root,**args)
            self.assertEqual(len(result.originals),7);self.assertEqual(result.primary_gate,'UNRESOLVED')
            source=c.records[c.declaration['captures'][0]['native_phase_windows'][1]['source_ordinal']]['offered_count']
            self.assertEqual((result.outcome.measurement_offered,result.outcome.measurement_accepted,result.outcome.measurement_full),(source,source,0))
            self.assertEqual(before,{p.name:p.read_bytes() for p in c.root.iterdir()})
            self.assertEqual(list(c.scratch.iterdir()),[])
            for flag in live.FALSE_FLAGS:self.assertIs(result.claims[flag],False)

    def success(self,full,*,dense=False,finalize=False):
        with case(full=full,dense_measurement=dense) as c,c.owner.pair_for_capture(0,deadline_ns=deadline()) as pair,self.arguments(c,pair) as args:
            with self.pending(c,pair) as (store,parent,worker,process,scope):
                feedback=c.base/'feedback';feedback.mkdir(mode=0o700)
                with store.bounded_operation(pair.deadline_ns):
                    capture=retention.retain_capture(c.root,store=store,feedback_root=feedback,scope=scope,analysis_arguments=args,
                        maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=1000000,metadata_quota_bytes=32*1024**2,reserve_bytes=0)
                    facts=capture.snapshot();self.assertEqual(len(list(c.root.iterdir())),7)
                    probe=release.aliases.RetirementProbe(capture,worker=worker,limits=release.aliases.Limits(4096,1024**2,pair.deadline_ns))
                    admission=release.ExactReleaseAdmission(release._TOKEN,store=store,worker=worker,binding=facts['checkpoint_binding'],
                        original_root=c.root,original_root_identity=facts['original_root_identity'],execution_admission_sha256=ADMISSION,deadline_ns=pair.deadline_ns)
                    completed=release.release_capture(capture,admission=admission,probe=probe)
                ack=parent.acknowledge(completed,deadline_ns=pair.deadline_ns);out,err=process.communicate(timeout=10)
                self.assertEqual(process.returncode,0,err.decode());result=json.loads(out)
                self.assertEqual(result['primary_gate'],'FAIL' if dense else 'UNRESOLVED');self.assertEqual(result['analyzed_capture']['measurement_full'],int(full))
                self.assertEqual(parent.stopped,full);self.assertEqual(result['stopped'],full)
                self.assertFalse(parent.failed);self.assertEqual(parent.ordinal,1)
                self.assertEqual(list(c.root.iterdir()),[]);self.assertEqual(len(list((store.root/'objects').iterdir())),8)
                self.assertTrue(ack['working_copy_release_completed']);self.assertTrue(ack['workspace_credit_committed']);self.assertFalse(ack['execution_authority'])
                with self.assertRaises(ValueError):completed.snapshot()
                if finalize:
                    workspace=c.base/'final-workspace';workspace.mkdir(mode=0o700)
                    settings=dict(declaration=c.declaration,owner=c.owner,pair=pair,execution_ordinal=0,
                        requested_geometry=c.f.geometry,resources=c.f.resources,monitoring=c.f.monitoring,hardware_control=c.f.hardware,
                        expected_layout=c.f.expected_layout,phase_bounds=c.f.bounds,family_context_cleanup=c.f.cleanup,expected_hardware_cpus=c.f.cpus,
                        capacity_policy='TIGHT_EXACT_COUNTS_V1',reader_limits=args['reader_limits'],scratch_parent=c.scratch,
                        maximum_metadata_bytes=4*1024**2,maximum_metadata_nodes=500000,maximum_record_count=4096,deadline_ns=pair.deadline_ns,
                        population=c.population,replay=c.replay)
                    read=store.codec.read;decoded=[]
                    def metadata_only(stream,physical,ident,**settings):
                        self.assertNotIn(ident.get('worker'),('producer','consumer'))
                        decoded.append((ident['canonical_format'],settings['backend']))
                        yield from read(stream,physical,ident,**settings)
                    with store.bounded_operation(pair.deadline_ns),patch.object(store.codec,'read',side_effect=metadata_only), \
                         patch.object(final.checkpoint.phase.kernel,'_derive',side_effect=AssertionError('second raw reconciliation forbidden')), \
                         patch.object(c.population,'analyze_run',side_effect=AssertionError('second numerical analysis forbidden')):
                        result=final.finalize_capture(store=store,transaction_id=facts['transaction_id'],workspace_root=workspace,feedback_root=feedback,
                            limits=final.Limits(8*1024**2,8*1024**2,1000000,32*1024**2,128,0,4096,1024**2,pair.deadline_ns),
                            analysis_arguments=settings,observation_binding=dict(family_id='SOFTWARE_DEMO',boot_id='SOFTWARE_NO_PHYSICAL_BOOT'))
                    self.assertEqual(len(decoded),6)
                    document=json.loads((feedback/result['validation']['file_name']).read_bytes())
                    self.assertTrue(document['raw_reconciliation_reused_from_verified_d444']);self.assertEqual(document['raw_analyses_performed_during_final_validation'],0)
                    self.assertTrue(result['reconstructed_control_released']);self.assertTrue(result['original_archives_preserved'])
                    self.assertEqual(list((workspace/facts['transaction_id']).iterdir()),[])


    def test_actual_demo_archive_release_and_authenticated_native_ack(self):self.success(False)
    def test_demo_post_run_controls_finalize_from_archive_without_second_raw_analysis(self):self.success(False,finalize=True)
    def test_actual_demo_measurement_full_retains_evidence_and_stops(self):self.success(True)
    def test_genuine_low_effective_count_is_retained_and_acknowledged_without_promotion(self):self.success(False,dense=True)

    def test_formal_d402_candidate_and_out_of_range_demo_capture_are_rejected(self):
        with case() as c:
            with self.assertRaisesRegex(ValueError,'formal D402'):c.population.candidate({},deadline_ns=deadline())
            with self.assertRaises(ValueError):c.population._run(360)
            with self.assertRaises(ValueError):arena.compile_context(c.declaration,shared_context_ordinal=12,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
                maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,deadline_ns=deadline(),valid_until_ns=time.monotonic_ns()+90*10**9)

    def test_saved_json_cannot_replace_live_release_on_demo_pending_request(self):
        with case() as c,c.owner.pair_for_capture(0,deadline_ns=deadline()) as pair:
            with self.pending(c,pair) as (store,parent,worker,process,scope):
                with self.assertRaises(ValueError):parent.acknowledge({},deadline_ns=pair.deadline_ns)
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
                self.assertEqual(len(list(c.root.iterdir())),7);self.assertEqual(list((store.root/'objects').iterdir()),[])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();DemoCaptureTests.options=options;DemoCaptureTests.peer=options.native_peer.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
