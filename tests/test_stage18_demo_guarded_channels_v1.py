"""Actual demo IPC/archive/release with explicit D482 privileged OS doubles."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools'),str(R/'tests')]
import stage18_demo_channel_guard_v1 as guard
import stage18_demo_retained_compaction_v1 as retained
import stage18_demo_channels_v1 as channels
import test_stage18_demo_platform_v1 as platform_fixture
import test_stage18_source_channel_v1 as source_fixture
import test_stage18_demo_checkpoint_cycle_v1 as cycle_fixture
from test_stage17_discovery_environment import sample


class PlatformMixin:
    def platform_setup(self):
        self.pf=platform_fixture.PlatformTests('runTest');self.pf.setUp();self.addCleanup(self.pf.doCleanups)
        self.platform=None;self.expect_quarantine=False
        self.pf.stack.enter_context(patch.object(guard.platform,'_membership',side_effect=lambda pid:
            '/'+guard.platform.UNIT if pid==os.getpid() else '/'+guard.platform.isolation.UNIT+'/reserved'))

    def bind(self,parent):
        self.pf.f.scope=copy.deepcopy(parent._scope)
        image_path=Path(f'/proc/{parent._worker.pid}/exe');raw=image_path.read_bytes()
        image=guard.platform.runtime.ImageBinding(image_path,len(raw),hashlib.sha256(raw).hexdigest())
        self.platform=self.pf.prepare({role:image if role=='native' else self.pf.image for role in guard.platform.ROLES})
        # Only privileged OS/discovery is simulated; actual native/Python image,
        # pidfd, start identity, witness bytes/epochs and local IPC are checked.
        self.platform.register_worker(parent._worker,role='native')
        self.addCleanup(self.restore)
        return parent.bind_platform(self.platform)

    def restore(self):
        if self.platform is not None and not self.platform.closed:
            if self.expect_quarantine:
                with self.assertRaisesRegex(guard.platform.Error,'quarantined'):self.platform.restore()
                self.assertNotEqual(self.pf.lease.read_bytes(),b'')
            else:self.platform.restore()


class SourceGuardTests(PlatformMixin,unittest.TestCase):
    demo=True;peer=None
    bank=source_fixture.SourceTests.bank
    deadline=source_fixture.SourceTests.deadline
    running=source_fixture.SourceTests.running
    finish=source_fixture.SourceTests.finish

    @classmethod
    def setUpClass(cls):source_fixture.SourceTests.setUpClass.__func__(cls)
    def setUp(self):source_fixture.SourceTests.setUp(self);self.platform_setup()

    def fixture(self,owner):
        f=source_fixture.SourceTests.fixture(self,owner)
        f['scope']['exact_request_sha256']=guard.platform.isolation.native.sha(self.pf.family)
        return f

    def test_registered_actual_peer_transfers_under_live_matching_platform(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                observed=self.bind(parent);self.assertEqual(observed['observed_value'],0)
                result=parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                self.assertTrue(result['source_pair_released']);self.assertEqual(parent.ordinal,1)
                self.assertIsNotNone(worker.descriptor);self.finish(parent,process)

    def test_control_failure_before_offer_sends_no_handles_or_continuation(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                self.bind(parent);send=parent._send
                def change(packet,deadline,descriptors=()):
                    if packet['schema_version']==channels.sources.OFFER:self.pf.control.write_text('1\n')
                    return send(packet,deadline,descriptors)
                with patch.object(parent,'_send',side_effect=change),self.assertRaises(ValueError):
                    parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0);self.assertTrue(self.platform.failed)
                out,_=process.communicate(timeout=5);self.assertEqual(out,b'')

    def test_control_failure_before_release_keeps_native_blocked_after_source_close(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                self.bind(parent);send=parent._send
                def change(packet,deadline,descriptors=()):
                    if packet['schema_version']==channels.sources.RELEASED:self.pf.control.write_text('1\n')
                    return send(packet,deadline,descriptors)
                with patch.object(parent,'_send',side_effect=change),self.assertRaises(ValueError):
                    parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0);self.assertIsNone(owner._active)
                out,_=process.communicate(timeout=5);self.assertEqual(out,b'')

    def test_changed_native_witness_permanently_rejects_source_transfer(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                self.bind(parent);path=guard.platform.ROOT/'worker-native.json';path.chmod(0o600);path.write_bytes(path.read_bytes()+b' ')
                with self.assertRaises(ValueError):parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                self.assertEqual(parent.ordinal,0);self.assertTrue(parent.failed)
                # Altered canonical witness is retained and restoration must
                # quarantine this SOFTWARE lease after the actual peer is reaped.
                self.assertTrue(self.platform.failed);self.expect_quarantine=True

    def test_saved_owner_cannot_arm_a_guarded_source_channel(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                with self.assertRaisesRegex(ValueError,'actual accepted'):parent.bind_platform({})
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)

    def test_bound_parent_cannot_disable_guard_by_clearing_both_mutable_fields(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                self.bind(parent);parent._platform_armed=False;parent._platform_binding=None
                with self.assertRaisesRegex(ValueError,'original live platform binding'):
                    parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0);self.assertTrue(self.platform.failed)

    def test_guard_crossing_loading_deadline_never_sends_offer(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,process,worker):
                self.bind(parent);check=parent.check_platform;send=parent._send;sending=[];timer=None
                def late(*,boundary):
                    nonlocal timer
                    value=check(boundary=boundary)
                    if sending and boundary=='FAMILY_ENTRY' and timer is None:
                        timer=patch.object(channels.sources.time,'monotonic_ns',return_value=f['deadline_monotonic_ns']+1);timer.start()
                    return value
                def sending_now(*args,**kwargs):
                    sending.append(True)
                    try:return send(*args,**kwargs)
                    finally:sending.clear()
                try:
                    with patch.object(parent,'check_platform',side_effect=late),patch.object(parent,'_send',side_effect=sending_now):
                        with self.assertRaisesRegex(ValueError,'expired'):parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                finally:
                    if timer is not None:timer.stop()
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
                out,_=process.communicate(timeout=5);self.assertEqual(out,b'')


class CycleGuardTests(PlatformMixin,unittest.TestCase):
    options=None;peer=None
    prepared=cycle_fixture.CycleTests.prepared
    call=cycle_fixture.CycleTests.call

    @classmethod
    def setUpClass(cls):cycle_fixture.CycleTests.setUpClass.__func__(cls)
    def setUp(self):self.platform_setup()
    def pending(self,c,pair):
        return cycle_fixture.old.DemoCaptureTests.pending(self,c,pair,
            exact_request_sha256=guard.platform.isolation.native.sha(self.pf.family))

    def test_live_guard_allows_original_archive_release_and_both_ack_checks(self):
        with self.prepared() as f:
            self.bind(f.parent);check=f.parent.check_platform;observed=[]
            def collect(*,boundary):observed.append(boundary);return check(boundary=boundary)
            with patch.object(f.parent,'check_platform',side_effect=collect):result=self.call(f)
            self.assertEqual(f.parent.ordinal,1);self.assertFalse(f.parent.failed)
            self.assertEqual(observed.count('BEFORE_RELEASE'),1);self.assertEqual(observed.count('BEFORE_ACK'),2)
            self.assertEqual(result['ack']['primary_gate'],'UNRESOLVED')

    def test_changed_control_before_primary_release_preserves_originals_and_archive(self):
        with self.prepared() as f:
            self.bind(f.parent);check=f.parent.check_platform
            def change(*,boundary):
                if boundary=='BEFORE_RELEASE':self.pf.control.write_text('1\n')
                return check(boundary=boundary)
            with patch.object(f.parent,'check_platform',side_effect=change),self.assertRaises(cycle_fixture.cycle.Error):self.call(f)
            self.assertTrue(f.parent.failed);self.assertEqual(f.parent.ordinal,0)
            self.assertEqual(len(list(f.c.root.iterdir())),7);self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)

    def test_changed_control_at_last_ack_check_keeps_archives_and_never_acknowledges(self):
        with self.prepared() as f:
            self.bind(f.parent);check=f.parent.check_platform;count=[]
            def change(*,boundary):
                if boundary=='BEFORE_ACK':
                    count.append(1)
                    if len(count)==2:self.pf.control.write_text('1\n')
                return check(boundary=boundary)
            with patch.object(f.parent,'check_platform',side_effect=change),self.assertRaises(cycle_fixture.cycle.Error):self.call(f)
            self.assertEqual(len(count),2);self.assertTrue(f.parent.failed);self.assertEqual(f.parent.ordinal,0)
            self.assertEqual(len(list(f.c.root.iterdir())),0);self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)

    def test_bad_retained_phase_value_stops_analysis_before_archive_or_release(self):
        values=[b'0\n']*6;values[4]=b'1\n'
        with self.prepared(compaction_samples=values) as f:
            self.bind(f.parent)
            with self.assertRaisesRegex(cycle_fixture.cycle.Error,'zero readback'):self.call(f)
            self.assertTrue(f.parent.failed);self.assertEqual(f.parent.ordinal,0)
            self.assertEqual(len(list(f.c.root.iterdir())),7);self.assertEqual(len(list((f.store.root/'objects').iterdir())),0)

    def test_missing_retained_monitor_stops_demo_analysis_without_touching_originals(self):
        with self.prepared(compaction_samples=()) as f:
            self.bind(f.parent)
            with self.assertRaisesRegex(cycle_fixture.cycle.Error,'exactly one D482 monitor'):self.call(f)
            self.assertTrue(f.parent.failed);self.assertEqual(f.parent.ordinal,0)
            self.assertEqual(len(list(f.c.root.iterdir())),7);self.assertEqual(len(list((f.store.root/'objects').iterdir())),0)

    def test_last_guard_crossing_checkpoint_deadline_never_sends_ack(self):
        with self.prepared() as f:
            self.bind(f.parent);check=f.parent.check_platform;calls=[];timer=None
            def late(*,boundary):
                nonlocal timer
                value=check(boundary=boundary)
                if boundary=='BEFORE_ACK':
                    calls.append(True)
                    if len(calls)==2:
                        timer=patch.object(channels.checkpoints.prior.time,'monotonic_ns',return_value=f.parent.pending.deadline_ns+1);timer.start()
                return value
            try:
                with patch.object(f.parent,'check_platform',side_effect=late),self.assertRaises(cycle_fixture.cycle.Error):self.call(f)
            finally:
                if timer is not None:timer.stop()
            self.assertEqual(len(calls),2);self.assertEqual(f.parent.ordinal,0);self.assertTrue(f.parent.failed)
            self.assertEqual(len(list((f.store.root/'objects').iterdir())),8)


class RetainedTests(unittest.TestCase):
    def fixture(self):
        plans=[dict(path='/proc/self/smaps',byte_capacity=4096,chunk_bytes=4096,max_data_reads=2,requested=[True]*6),copy.deepcopy(retained.PLAN)]
        return dict(environment_samples=[sample(raw,p,i,g) for i,p in enumerate(plans) for g in range(6)
            for raw in ([b'SOFTWARE other bytes'] if i==0 else [b'0\n'])]),plans

    def test_exact_approved_monitor_and_six_zero_snapshots(self):
        self.assertEqual(retained.PLAN,guard.platform.MONITOR)
        c,p=self.fixture();r=retained.verify(c,p);self.assertEqual(r['recorded_values'],[0]*6)
        self.assertFalse(r['execution_authority']);self.assertFalse(r['continuous_state_inferred'])

    def test_enabled_readback_at_any_group_fails(self):
        for group in range(6):
            c,p=self.fixture();c['environment_samples'][6+group]=sample(b'1\n',p[1],1,group)
            with self.subTest(group=group),self.assertRaisesRegex(ValueError,'zero readback'):retained.verify(c,p)

    def test_missing_duplicate_or_changed_plan_fails(self):
        for kind in ('missing','duplicate','capacity','request'):
            c,p=self.fixture()
            if kind=='missing':p.pop()
            elif kind=='duplicate':p.append(copy.deepcopy(p[1]))
            elif kind=='capacity':p[1]['byte_capacity']=64
            else:p[1]['requested'][3]=False
            with self.subTest(kind=kind),self.assertRaises(ValueError):retained.verify(c,p)

    def test_failed_or_false_typed_raw_delivery_cannot_be_zero(self):
        for kind in ('raw','complete','group','read'):
            c,p=self.fixture();s=c['environment_samples'][6]
            if kind=='raw':s['raw_bytes'][0]=False
            elif kind=='complete':s['stop']=0
            elif kind=='group':s['group_index']=2
            else:s['reads'][0]['observed']['return_value']=-1
            with self.subTest(kind=kind),self.assertRaises(ValueError):retained.verify(c,p)

    def test_no_whole_phase_or_continuous_state_claim_from_six_snapshots(self):
        c,p=self.fixture();r=retained.verify(c,p)
        self.assertEqual(r['recorded_group_count'],6);self.assertFalse(r['continuous_state_inferred'])
        c['environment_samples'][6]=sample(b'0 \n',p[1],1,0)
        self.assertEqual(retained.verify(c,p)['recorded_values'],[0]*6)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
    for key in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):parser.add_argument('--'+key,type=Path,required=True)
    args,remaining=parser.parse_known_args();CycleGuardTests.options=args;CycleGuardTests.peer=args.native_peer.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*remaining])
