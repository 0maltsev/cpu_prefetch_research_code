"""D451 archival controls/full cleanup reuse; actual SOFTWARE byte custody."""
import argparse
from contextlib import contextmanager
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_archive_final_capture_v1 as final
import test_stage18_pilot_release_v1 as fixtures


class FinalTests(unittest.TestCase):
    options=None
    @classmethod
    def setUpClass(cls):
        fixtures.ReleaseTests.options=cls.options;fixtures.ReleaseTests.setUpClass()
        cls.addClassCleanup(fixtures.ReleaseTests.doClassCleanups)

    def setUp(self):
        self.fixture=fixtures.ReleaseTests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.case=self.fixture.case

    @contextmanager
    def ready(self,*,baseline=False):
        c=self.case
        with self.fixture.context() as (store,capture,probe,admission,process):
            pair=c.fixture.case.owner._active
            args=c.fixture.args(pair,checkpoint_artifact=c.checkpoint_ref,scratch_parent=c.scratch,
                candidates=[c.candidate(),c.candidate()])
            if baseline:self.expected=final.checkpoint.validate_capture(c.root,**args)
            observation=args.pop('observation_binding')
            args={k:args[k] for k in final.ARGUMENTS}
            completed=fixtures.release.release_capture(capture,admission=admission,probe=probe)
            self.facts=completed.snapshot();self.tx=self.facts['transaction_id']
            process.communicate(input='exit\n',timeout=5);self.assertEqual(process.returncode,0)
            workspace=c.base/'final-workspace';workspace.mkdir(mode=0o700)
            self.workspace=workspace
            limits=final.Limits(8*1024**2,8*1024**2,1000000,32*1024**2,128,0,4096,1024**2,pair.deadline_ns)
            kwargs=dict(store=store,transaction_id=self.tx,workspace_root=workspace,feedback_root=c.feedback,
                limits=limits,analysis_arguments=args,observation_binding=observation)
            yield kwargs

    def test_exact_full_validator_equivalence_without_raw_reanalysis_or_raw_decode(self):
        with self.ready(baseline=True) as kwargs:
            store=kwargs['store'];read=store.codec.read;seen=[]
            def observed(stream,physical,ident,**settings):
                seen.append((ident['canonical_format'],settings['backend']))
                self.assertNotEqual(ident.get('worker'),'producer');self.assertNotEqual(ident.get('worker'),'consumer')
                yield from read(stream,physical,ident,**settings)
            with patch.object(store.codec,'read',side_effect=observed),\
                 patch.object(final.checkpoint.phase.kernel,'_derive',side_effect=AssertionError('raw replay forbidden')),\
                 patch.object(kwargs['analysis_arguments']['population'],'analyze_run',side_effect=AssertionError('numerical recomputation forbidden')):
                result=final.finalize_capture(**kwargs)
            document=json.loads((self.case.feedback/result['validation']['file_name']).read_bytes())
            self.assertEqual(document['capture_report'],self.expected['capture_report'])
            self.assertEqual(document['family_capture_frame'],self.expected['family_capture_frame'])
            self.assertEqual(len(seen),6)
            self.assertTrue(document['raw_reconciliation_reused_from_verified_d444'])
            self.assertEqual(document['raw_analyses_performed_during_final_validation'],0)
            self.assertTrue(result['reconstructed_control_released']);self.assertTrue(result['original_archives_preserved'])
            self.assertEqual(list((self.workspace/self.tx).iterdir()),[])
            self.assertEqual(list(self.case.root.iterdir()),[])
            self.assertEqual(len(list((self.case.store_root/'objects').iterdir())),8)
            done=json.loads((self.case.feedback/result['completion']['file_name']).read_bytes())
            self.assertEqual(done['status'],'COMPLETED');self.assertTrue(done['workspace_directory_fsync_completed'])
            if output:=os.environ.get('D451_SOFTWARE_EVIDENCE_DIRECTORY'):
                destination=Path(output);destination.mkdir(mode=0o700,parents=True,exist_ok=False)
                for name,value in [('validation',document),('completion',done),('result',result)]:
                    (destination/(name+'.json')).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')

    def test_wrong_frozen_phase_controls_stop_before_reconstruction(self):
        with self.ready() as kwargs:
            args=dict(kwargs['analysis_arguments']);args['phase_bounds']=list(args['phase_bounds'])
            args['phase_bounds']=[dict(r) for r in args['phase_bounds']];args['phase_bounds'][0]['consumer_poll_limit']+=1
            with self.assertRaisesRegex(final.Error,'arena/phase controls'):final.finalize_capture(**dict(kwargs,analysis_arguments=args))
            self.assertTrue(kwargs['store'].failed);self.assertEqual(list(self.workspace.iterdir()),[])

    def test_changed_archive_stops_and_keeps_authoritative_archives(self):
        with self.ready() as kwargs:
            store=kwargs['store'];manifest=store._record('manifests',self.tx+'.json')
            row=next(r for r in manifest['objects'] if r['original']['path'].endswith('-control.json'))
            path=self.case.store_root/'objects'/row['file_name'];os.chmod(path,0o600);data=bytearray(path.read_bytes());data[-1]^=1;path.write_bytes(data);os.chmod(path,0o400)
            with self.assertRaises(final.Error):final.finalize_capture(**kwargs)
            self.assertTrue(store.failed);self.assertEqual(len(list((self.case.store_root/'objects').iterdir())),8)

    def test_late_control_mutation_is_retained_and_never_unlinked(self):
        real=final.controls._validated_control_file
        @contextmanager
        def changed(root,**arguments):
            with real(root,**arguments) as checked:
                yield checked
                path=Path(root)/arguments['control_artifact']['file_name'];os.chmod(path,0o600);path.write_bytes(path.read_bytes()+b' ');os.chmod(path,0o400)
        with self.ready() as kwargs,patch.object(final.controls,'_validated_control_file',side_effect=changed):
            with self.assertRaises(final.Error):final.finalize_capture(**kwargs)
            self.assertTrue((self.workspace/self.tx/'s18-e0-control.json').is_file())
            self.assertFalse((self.case.feedback/'s18-e0-reconstruction-release-completion.json').exists())

    def test_descriptor_alias_withholds_cache_release(self):
        real=final.controls._validated_control_file;held=[]
        @contextmanager
        def aliased(root,**arguments):
            with real(root,**arguments) as checked:
                held.append(os.open(Path(root)/arguments['control_artifact']['file_name'],os.O_RDONLY))
                yield checked
        try:
            with self.ready() as kwargs,patch.object(final.controls,'_validated_control_file',side_effect=aliased):
                with self.assertRaisesRegex(final.Error,'descriptor alias'):final.finalize_capture(**kwargs)
                self.assertTrue((self.workspace/self.tx/'s18-e0-control.json').is_file())
        finally:
            for fd in held:os.close(fd)

    def test_metadata_quota_failure_retains_regenerated_control(self):
        with self.ready() as kwargs:
            kwargs['limits']=replace(kwargs['limits'],metadata_quota_bytes=1)
            with self.assertRaisesRegex(final.Error,'metadata quota'):final.finalize_capture(**kwargs)
            self.assertTrue((self.workspace/self.tx/'s18-e0-control.json').is_file())
            self.assertTrue(kwargs['store'].failed)

    def test_repeat_finalization_never_adopts_old_workspace_or_overwrites_evidence(self):
        with self.ready() as kwargs:
            result=final.finalize_capture(**kwargs)
            original=(self.case.feedback/result['validation']['file_name']).read_bytes()
            with self.assertRaises(final.Error):final.finalize_capture(**kwargs)
            self.assertEqual((self.case.feedback/result['validation']['file_name']).read_bytes(),original)

    def test_primary_failure_survives_close_error_and_all_descriptors_close(self):
        with self.ready() as kwargs:
            expected=str(self.workspace/self.tx);real_close=os.close;armed=False
            def failing_publish(*args,**settings):
                nonlocal armed
                armed=True
                raise final.Error('primary metadata failure')
            def close(fd):
                nonlocal armed
                try:target=os.readlink('/proc/self/fd/'+str(fd))
                except OSError:target=None
                real_close(fd)
                if armed and target==expected:
                    armed=False
                    raise OSError('secondary directory close failure')
            before=set(os.listdir('/proc/self/fd'))
            with patch.object(final,'_publish',side_effect=failing_publish),patch.object(final.os,'close',side_effect=close):
                with self.assertRaisesRegex(final.Error,'primary metadata failure') as caught:final.finalize_capture(**kwargs)
            self.assertTrue(any('secondary directory close failure' in n for n in caught.exception.__notes__))
            self.assertEqual(set(os.listdir('/proc/self/fd')),before)
            self.assertTrue((self.workspace/self.tx/'s18-e0-control.json').is_file())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
        parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();FinalTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
