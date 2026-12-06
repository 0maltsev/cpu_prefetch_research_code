"""Demo checkpoint-controller construction and rejection on real local resources.

No original capture, archive release, source admission or successful ACK is
invented here. Native ACK mechanics are covered by the separate native suite.
"""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_channels_v1 as demo
import stage18_demo_input_v1 as inputs
import stage18_checkpoint_channel_v2 as prior
import stage18_pilot_store_v1 as base
from test_stage18_demo_input_v1 import fixture as declared
from test_stage18_pilot_input_v1 import fixture as full_declared
import test_stage18_demo_store_v1 as store_fixtures


class DemoControllerTests(unittest.TestCase):
    options=None

    @classmethod
    def setUpClass(cls):
        store_fixtures.DemoStoreTests.setUpClass.__func__(cls)
        cls.declaration=inputs.build(**declared(),deadline_ns=time.monotonic_ns()+90*10**9)
        cls.full=inputs.prior.build(**full_declared(),deadline_ns=time.monotonic_ns()+90*10**9)

    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='demo-checkpoint-transport-software-');self.addCleanup(temp.cleanup)
        self.root=Path(temp.name);self.originals=self.root/'originals';self.originals.mkdir(mode=0o700)

    @contextmanager
    def resources(self,*,declaration=None):
        declaration=self.declaration if declaration is None else declaration
        start=time.monotonic_ns()-10**9
        scope=dict(session_id='SOFTWARE_DEMO_CHECKPOINT',declaration_sha256=base.digest(base.archive.canonical(declaration)),
            exact_request_sha256='2'*64,program_scope_sha256='3'*64,source_bank_report_sha256='4'*64,
            window_start_monotonic_ns=start,window_end_monotonic_ns=start+345600000000000)
        limits=base.Limits(32*1024**2,0,8*1024**2,16*1024**2,256,256*1024,50000,time.monotonic_ns()+90*10**9)
        sha=demo.custody.Store.initialize(self.root/'store',store_id='SOFTWARE',binding_scope=scope,codec=self.codec,reference_joiner=self.reference,limits=limits)
        a,b=prior.prior.create_channel();process=worker=None;fd=None
        try:
            process=subprocess.Popen([sys.executable,'-B','-c','import socket,sys; s=socket.socket(fileno=int(sys.argv[1])); s.recv(8192)',str(b.fileno())],
                pass_fds=(b.fileno(),),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            b.close();worker=prior.prior.PinnedWorker(process.pid);fd=os.open(self.originals,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
            with demo.custody.Store(self.root/'store',scope_sha256=sha,codec=self.codec,reference_joiner=self.reference,limits=limits) as store:
                args=dict(store=store,execution_admission_sha256='d'*64,worker=worker,original_root=self.originals,
                    directory_fd=fd,scope=scope,declaration=declaration,maximum_checkpoint_bytes=1024**2,maximum_retention_ns=30*10**9)
                yield a,args
        finally:
            a.close();b.close()
            if fd is not None:os.close(fd)
            if worker is not None:worker.close()
            if process is not None:
                try:process.communicate(timeout=5)
                except subprocess.TimeoutExpired:process.kill();process.communicate(timeout=5)
            self.assertEqual(list(self.originals.iterdir()),[])

    def test_exact_demo_scope_and_live_pinned_peer_construct_without_execution_claim(self):
        with self.resources() as (channel,args):
            with demo.CheckpointParent(channel,**args) as parent:
                self.assertFalse(parent.failed);self.assertFalse(parent.stopped);self.assertEqual(parent.ordinal,0)
                self.assertEqual(parent._scope,args['scope']);self.assertEqual(len(parent._declaration['captures']),360)
                self.assertEqual(args['store'].accounting()['unreleased_original_files'],0)

    def test_full_public_entry_rejects_demo_scope_without_adoption(self):
        with self.resources() as (channel,args):
            with self.assertRaises(ValueError):prior.CheckpointParent(channel,**args)
            os.fstat(args['directory_fd']);self.assertGreater(channel.fileno(),2)

    def test_demo_public_entry_rejects_full_declaration_even_under_four_day_scope(self):
        with self.resources(declaration=self.full) as (channel,args):
            with self.assertRaisesRegex(ValueError,'profile'):demo.CheckpointParent(channel,**args)

    def test_shifted_or_seven_day_window_is_rejected(self):
        with self.resources() as (channel,args):
            for offset in (1,3*86400*10**9):
                changed=dict(args,scope=dict(args['scope']));changed['scope']['window_end_monotonic_ns']+=offset
                with self.subTest(offset=offset),self.assertRaises(ValueError):demo.CheckpointParent(channel,**changed)

    def test_serialized_receipt_cannot_become_successful_ack_or_advance(self):
        with self.resources() as (channel,args):
            with demo.CheckpointParent(channel,**args) as parent:
                with self.assertRaises(ValueError):parent.acknowledge({},deadline_ns=time.monotonic_ns()+10**9)
                self.assertTrue(parent.failed);self.assertTrue(parent.stopped);self.assertEqual(parent.ordinal,0)

    def test_foreign_store_type_is_rejected_before_borrowed_descriptors_change(self):
        with self.resources() as (channel,args):
            changed=dict(args,store={})
            with self.assertRaises(ValueError):demo.CheckpointParent(channel,**changed)
            os.fstat(args['directory_fd']);self.assertGreater(channel.fileno(),2)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    options,remaining=parser.parse_known_args();DemoControllerTests.options=options
    unittest.main(argv=[sys.argv[0],*remaining])
