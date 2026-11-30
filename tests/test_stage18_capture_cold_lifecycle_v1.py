"""Whole cold lifecycle over real codecs/filesystems; no scientific observations."""
import argparse
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import test_stage18_cold_store_v4 as fixture
import stage18_capture_cold_lifecycle_v1 as lifecycle
import stage18_cold_archive_v1 as archive
import stage18_cold_store_v1 as custody
import stage18_join_reconstruction_v1 as oracle

sha=lambda data:hashlib.sha256(data).hexdigest()


class LifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.NativeJoinColdTests.setUpClass();cls.codec=fixture.NativeJoinColdTests.codec

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'build');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'capture'
        self.limits=custody.Limits(16*1024**2,0,8*1024**2,256,time.monotonic_ns()+90*10**9)
        self.artifacts={};self.sources={};self.joined={};self.data={};self.calls={}
        for phase,run in (('warmup','w'),('measurement','r')):
            prefix=struct.pack('<I',1)+run.encode()+bytes(3)
            p=[0,11,5,100,10,101,12,102,14,103,16,104,18,0,15]
            q=[0,11,200,15,201,20,202,22,203,25]
            pb=prefix+struct.pack('<15Q',*p);cb=prefix+struct.pack('<10Q',*q)
            if phase=='warmup':
                full=p.copy();full[0]=1;full[9]=full[10]=full[13]=0;full[14]=1
                pb+=prefix+struct.pack('<15Q',*full)
            for worker,raw in (('producer',pb),('consumer',cb)):
                role=phase+'_'+worker;self.data[role]=raw
                self.artifacts[role]=archive.identity(artifact_id=role,size_bytes=len(raw),sha256=sha(raw),worker=worker,phase=phase,run_id=run)
            expected=b''.join(oracle.reconstruct([pb],[cb],run_id=run,offered_count=len(pb)//128,accepted_count=1,deadline_ns=self.limits.deadline_ns))
            self.joined[phase]=dict(artifact_id=phase+'_joined',run_id=run,phase=phase,size_bytes=len(expected),sha256=sha(expected))
        self.data['control']=b'{"opaque_control_evidence":true}'
        self.artifacts['control']=archive.identity(artifact_id='control',size_bytes=len(self.data['control']),sha256=sha(self.data['control']),canonical_format='CONTROL-JSON-v1')
        for role in lifecycle.SOURCES:
            raw=struct.pack('<4Q',0,7,19,33);self.data[role]=raw
            phase=None if role=='node_order' else role.removesuffix('_schedule')
            fmt='NODEORDER-U64LE-v1' if phase is None else 'SCHEDULE-DEADLINES-U64LE-v1'
            self.sources[role]=dict(artifact_id=role,canonical_format=fmt,size_bytes=len(raw),sha256=sha(raw),run_id=None if phase is None else self.artifacts[phase+'_producer']['run_id'],phase=phase,context_id='NEAR_L2_L025',parent_plan_sha256=sha(b'original-plan'))
            self.artifacts[role]=archive.identity(artifact_id=role+'/payload',canonical_format=fmt,size_bytes=len(raw),sha256=sha(raw))
        self.prior=dict(record_id='original-validation',size_bytes=100,sha256=sha(b'validation'))

    def factory(self,role):
        def blocks():
            self.calls[role]=self.calls.get(role,0)+1
            yield self.data[role]
        return blocks

    def run_capture(self,**changes):
        args=dict(capture_id='software-only-capture',codec=self.codec,limits=self.limits,artifacts=self.artifacts,source_identities=self.sources,joined=self.joined,prior_validation=self.prior,block_factories={r:self.factory(r) for r in lifecycle.ROLES})
        args.update(changes)
        return lifecycle.qualify(self.root,**args)

    def test_all_eight_originals_and_two_joined_match_after_complete_reopen(self):
        r=self.run_capture()
        self.assertEqual(self.calls,{k:1 for k in lifecycle.ROLES})
        self.assertEqual(len(r['originals']),8);self.assertEqual(len(r['source_payloads']),3)
        self.assertEqual(len(r['joined']),2);self.assertEqual(len(r['python_qualification']),6)
        self.assertEqual(len(r['reopened_readbacks']),20)
        raw=(self.root/'capture-bytes.json').read_bytes()
        self.assertEqual(archive.canonical(r),raw)
        self.assertEqual(r['status'],'VERIFIED_BYTES')
        self.assertTrue(r['owned_worker_completion_and_successful_exit_required'])
        self.assertEqual((self.root/'capture-bytes.json').stat().st_mode&0o777,0o400)
        self.assertFalse(r['scientific_validation_performed']);self.assertFalse(r['d402_diagnostics_performed'])
        self.assertFalse(r['execution_authority']);self.assertFalse(r['global_resource_admission_performed'])
        self.assertEqual(len(list((self.root/'store/commits').iterdir())),13)
        self.assertFalse(list((self.root/'store/pending').iterdir()))
        for role,ref in r['originals'].items():self.assertEqual(ref['identity']['sha256'],sha(self.data[role]))

    def test_malformed_or_incomplete_contract_fails_before_creating_root(self):
        for change in ('missing_original','missing_source','missing_joined','wrong_phase','context','parent','duplicate','bad_prior'):
            with self.subTest(change=change):
                a=json.loads(json.dumps(self.artifacts));s=json.loads(json.dumps(self.sources));j=json.loads(json.dumps(self.joined));v=self.prior.copy()
                if change=='missing_original':del a['control']
                if change=='missing_source':del s['warmup_schedule']
                if change=='missing_joined':del j['warmup']
                if change=='wrong_phase':s['warmup_schedule']['phase']='measurement'
                if change=='context':s['node_order']['context_id']='FAR_L2_L025'
                if change=='parent':s['node_order']['parent_plan_sha256']='0'*64
                if change=='duplicate':j['warmup']['artifact_id']='control'
                if change=='bad_prior':v['size_bytes']=0
                with self.assertRaises(archive.Error):self.run_capture(artifacts=a,source_identities=s,joined=j,prior_validation=v)
                self.assertFalse(self.root.exists())

    def test_source_error_retains_pending_bytes_without_complete_manifest(self):
        def broken():
            yield self.data['warmup_consumer']
            raise RuntimeError('original source interrupted')
        factories={r:self.factory(r) for r in lifecycle.ROLES};factories['warmup_consumer']=broken
        with self.assertRaisesRegex(RuntimeError,'interrupted'):self.run_capture(block_factories=factories)
        self.assertTrue((self.root/'store/pending/data').exists())
        self.assertFalse((self.root/'capture-bytes.json').exists())
        self.assertEqual(len(list((self.root/'store/intents').iterdir())),1)
        self.assertFalse(list((self.root/'store/commits').iterdir()))

    def test_wrong_canonical_source_hash_cannot_publish_complete_capture(self):
        self.data['control']=b'wrong bytes'
        with self.assertRaises(archive.Error):self.run_capture()
        self.assertFalse((self.root/'capture-bytes.json').exists())
        self.assertEqual(len(list((self.root/'store/commits').iterdir())),4)

    def test_original_join_failure_retains_complete_sources_and_failed_intent(self):
        self.joined['measurement']['sha256']='0'*64
        with self.assertRaisesRegex(archive.Error,'complete joined'):self.run_capture()
        self.assertFalse((self.root/'capture-bytes.json').exists())
        self.assertEqual(len(list((self.root/'store/commits').iterdir())),12)
        self.assertEqual(len(list((self.root/'store/intents').iterdir())),13)

    def test_python_oracle_failure_cannot_be_hidden(self):
        with patch.object(oracle,'reconstruct',side_effect=RuntimeError('qualification oracle failed')):
            with self.assertRaisesRegex(RuntimeError,'oracle failed'):self.run_capture()
        self.assertEqual(len(list((self.root/'store/commits').iterdir())),13)
        self.assertFalse((self.root/'capture-bytes.json').exists())

    def test_changed_object_is_detected_during_reopening(self):
        def corrupt(message):
            if message=='reopen':
                file=next((self.root/'store/objects').iterdir());file.chmod(0o600)
                with file.open('r+b') as f:f.seek(0);f.write(b'X')
                file.chmod(0o400)
        with self.assertRaises(archive.Error):self.run_capture(progress=corrupt)
        self.assertFalse((self.root/'capture-bytes.json').exists())

    def test_input_contract_is_frozen_before_source_callbacks(self):
        original=self.joined['measurement']['sha256']
        def progress(message):
            if message.startswith('publish/'):
                self.joined['measurement']['sha256']='0'*64
        r=self.run_capture(progress=progress)
        self.assertEqual(r['joined']['measurement']['identity']['sha256'],original)

    def test_existing_success_cannot_be_replaced(self):
        self.run_capture();raw=(self.root/'capture-bytes.json').read_bytes()
        with self.assertRaises(FileExistsError):self.run_capture()
        self.assertEqual((self.root/'capture-bytes.json').read_bytes(),raw)

    def test_quota_failure_retains_directory_and_does_not_claim_completion(self):
        with self.assertRaises(archive.Error):self.run_capture(limits=replace(self.limits,quota_bytes=1024))
        self.assertTrue((self.root/'store').exists());self.assertFalse((self.root/'capture-bytes.json').exists())

    def test_manifest_sync_failure_leaves_only_explicitly_uncommitted_evidence(self):
        real=custody._new
        def fail_manifest(directory,name,data):
            if name=='capture-bytes.json':
                with patch.object(os,'fsync',side_effect=OSError('publication sync failed')):
                    return real(directory,name,data)
            return real(directory,name,data)
        with patch.object(custody,'_new',side_effect=fail_manifest):
            with self.assertRaisesRegex(OSError,'publication sync failed'):self.run_capture()
        record=archive.parse((self.root/'capture-bytes.json').read_bytes())
        self.assertEqual(record['status'],'VERIFIED_BYTES')
        self.assertTrue(record['owned_worker_completion_and_successful_exit_required'])
        self.assertFalse((self.root/'capture-complete.json').exists())

    def test_replaced_ancestor_symlink_is_detected_after_final_read(self):
        original=Path(self.temp.name);moved=original.with_name(original.name+'-moved')
        def change(message):
            if message.startswith('reopen/measurement_joined/reference'):
                original.rename(moved);original.symlink_to(moved,target_is_directory=True)
        try:
            with self.assertRaises(archive.Error):self.run_capture(progress=change)
            self.assertFalse((original/'capture-bytes.json').exists())
        finally:
            if original.is_symlink():original.unlink();moved.rename(original)

    def test_oversized_capture_id_is_rejected_before_directory_creation(self):
        with self.assertRaises(archive.Error):self.run_capture(capture_id='x'*257)
        self.assertFalse(self.root.exists())

    def test_deadline_and_symlink_roots_are_rejected(self):
        with self.assertRaises(archive.Error):self.run_capture(limits=replace(self.limits,deadline_ns=1))
        self.assertFalse(self.root.exists())
        self.root.symlink_to(Path(self.temp.name),target_is_directory=True)
        with self.assertRaises(archive.Error):self.run_capture()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('library','zigzag-library','reference-library','join-library','zstd'):parser.add_argument('--'+name,type=Path,required=True)
    args,remaining=parser.parse_known_args()
    for name,value in vars(args).items():setattr(fixture.NativeJoinColdTests,name,value)
    unittest.main(argv=[sys.argv[0],*remaining])
