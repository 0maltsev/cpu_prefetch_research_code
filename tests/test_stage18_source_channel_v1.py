"""D438 software-only loans over real seqpacket IPC and tiny verified banks."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_source_channel_v1 as wire
import stage18_pilot_exact_v1 as exact
import test_stage18_pilot_owned_sources_v1 as owned_fixture
from test_stage18_pilot_exact_v1 import fixture as declared
from test_stage18_pilot_layout_v1 import fixture as requested
from test_stage18_pilot_sources_v1 import generate_bank


PYTHON_PEER=r'''
import array,fcntl,hashlib,json,os,socket,struct,sys,threading,time
from pathlib import Path
s=socket.socket(fileno=int(sys.argv[1]));f=json.loads(Path(sys.argv[2]).read_bytes())
mode=sys.argv[3];option=json.loads(sys.argv[4])
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
request=dict(schema_version='cpu-prefetch-stage18-source-request/1',binding=dict(f['scope'],**f['identity']),
    maximum_vector_bytes=f['maximum_vector_bytes'],deadline_monotonic_ns=f['deadline_monotonic_ns'],execution_authority=False)
if mode=='request':
    for path,value in option:
        target=request
        for key in path[:-1]:target=target[key]
        target[path[-1]]=value
raw=canonical(request)
if mode=='noncanonical':raw=b' '+raw
if mode=='oversize':raw=b' '*16385
if mode in ('busy','busy_loaded'):
    gate=threading.Event();t=threading.Thread(target=gate.wait);t.start()
    Path(sys.argv[2]+'.ready').write_text('READY')
if mode in ('rights_request','many_rights'):
    fd=os.open('/dev/null',os.O_RDONLY)
    s.sendmsg([raw],[(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array('i',[fd]*(253 if mode=='many_rights' else 1)))]);os.close(fd)
elif mode=='credentials':
    child=os.fork()
    if child==0:s.send(raw);os._exit(0)
    os.waitpid(child,0)
else:s.send(raw)
try:
    raw,controls,flags,_=s.recvmsg(16384,socket.CMSG_SPACE(256),socket.MSG_CMSG_CLOEXEC)
    if not raw:sys.exit(0)
    offer=json.loads(raw);fds=[]
    for level,kind,data in controls:
        if level==socket.SOL_SOCKET and kind==socket.SCM_RIGHTS:
            a=array.array('i');a.frombytes(data);fds.extend(a)
    assert len(fds)==2 and not flags&(socket.MSG_TRUNC|socket.MSG_CTRUNC)
    assert set(offer)==set('schema_version binding maximum_vector_bytes deadline_monotonic_ns block_ordinal context_ordinal sources execution_authority'.split())
    assert offer['binding']==request['binding'] and len(offer['binding'])==11
    assert offer['maximum_vector_bytes']<=request['maximum_vector_bytes']
    rows=[]
    for phase,row,fd in zip(('warmup','measurement'),offer['sources'],fds):
        assert set(row)==set('phase source_ordinal artifact_id canonical_sha256 offered_count origin_ticks horizon_ticks device inode size_bytes offset_bytes'.split())
        st=os.fstat(fd)
        assert (st.st_dev,st.st_ino,st.st_size)==(row['device'],row['inode'],row['size_bytes'])
        assert row['phase']==phase and row['offset_bytes']==os.lseek(fd,0,os.SEEK_CUR)
        assert fcntl.fcntl(fd,fcntl.F_GETFD)&fcntl.FD_CLOEXEC
        assert fcntl.fcntl(fd,fcntl.F_GETFL)&os.O_ACCMODE==os.O_RDONLY
        assert fcntl.fcntl(fd,fcntl.F_GET_SEALS)&15==15
        data=os.pread(fd,st.st_size,0);assert hashlib.sha256(data).hexdigest()==row['canonical_sha256']
        words=struct.unpack('>'+str(len(data)//8)+'Q',data)
        rows.append(dict(row,loaded_count=len(words),first_deadline=words[0] if words else None,
            last_deadline=words[-1] if words else None,descriptor_closed=True))
    if mode=='busy':gate.set();t.join()
    if mode=='offset':os.lseek(fds[0],7,os.SEEK_SET)
    alias=os.dup(fds[0]) if mode=='alias' else None
    for fd in fds:os.close(fd)
    loaded=dict(schema_version='cpu-prefetch-stage18-source-loaded/1',binding=offer['binding'],
        deadline_monotonic_ns=offer['deadline_monotonic_ns'],transfer_sha256=hashlib.sha256(raw).hexdigest(),
        sources=rows,execution_authority=False)
    if mode=='loaded':
        for path,value in option:
            target=loaded
            for key in path[:-1]:target=target[key]
            target[path[-1]]=value
    if mode=='timeout':s.recv(16384);sys.exit(0)
    if mode=='rights_loaded':
        fd=os.open('/dev/null',os.O_RDONLY)
        s.sendmsg([canonical(loaded)],[(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array('i',[fd]))]);os.close(fd)
    else:s.send(canonical(loaded))
    released=s.recv(16384)
    if mode=='busy_loaded':gate.set();t.join()
    if not released:sys.exit(0)
    released=json.loads(released)
    assert released==dict(schema_version='cpu-prefetch-stage18-source-released/1',binding=offer['binding'],
        deadline_monotonic_ns=offer['deadline_monotonic_ns'],transfer_sha256=loaded['transfer_sha256'],
        source_pair_released=True,execution_authority=False)
    print(json.dumps(dict(released=released,offer=offer,loaded=loaded)),flush=True)
    if mode=='repeat':s.send(canonical(request))
    s.recv(16384) # Remain live with the peer open throughout parent observation.
except (BrokenPipeError,ConnectionResetError):pass
'''


class SourceTests(unittest.TestCase):
    peer=None
    demo=False
    bank=owned_fixture.OwnedTests.bank
    deadline=staticmethod(owned_fixture.OwnedTests.deadline)

    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-d438-software-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root=Path(cls.temp.name)
        # A software expectation mapper only; never empirical/qualified sources.
        if cls.demo:
            import stage18_demo_input_v1 as inputs
            from test_stage18_demo_input_v1 import fixture as selected
            args=selected()
            for row in args['source_limits']:row['maximum_offered_count']=1024
            cls.declaration=inputs.build(**args,deadline_ns=time.monotonic_ns()+90*10**9)
            cls.expected=wire.sources.provenance._expected(cls.declaration)
            for row in cls.expected:row['nominal_offered_rate']=dict(numerator_events=1,denominator_ticks=10**11)
        else:cls.declaration,cls.expected=declared()
        cls.records=generate_bank(cls.root,cls.expected)

    def setUp(self):owned_fixture.OwnedTests.setUp(self)

    def fixture(self,owner,*,ordinal=0,maximum=1024**2,duration_ns=30*10**9):
        start=time.monotonic_ns()-10**9;row=self.declaration['captures'][ordinal]
        scope=dict(session_id='SOFTWARE-D438-SOURCE',declaration_sha256=owner._declaration_sha,
            exact_request_sha256='1'*64,program_scope_sha256='2'*64,source_bank_report_sha256=owner._report_sha,
            window_start_monotonic_ns=start,window_end_monotonic_ns=start+(345600000000000 if self.demo else wire.CAP_NS))
        return dict(data_kind='SOFTWARE_STAGE18_SOURCE_PEER',scope=scope,
            identity=dict(execution_ordinal=ordinal,run_id=row['run_id'],warmup_run_id=row['warmup_run_id'],
                prospective_capture_sha256=wire.sources.layouts.sha(row)),
            maximum_vector_bytes=maximum,deadline_monotonic_ns=time.monotonic_ns()+duration_ns)

    @contextmanager
    def running(self,owner,f,*,mode='normal',option=(),cpp=False,changes=None,parent_type=None):
        a,b=wire.create_channel();process=observer=parent=None
        path=self.root.parent/'peer.json';path.write_bytes(wire.archive.canonical(f))
        try:
            if cpp:command=[str(self.peer),str(b.fileno()),str(os.getpid()),str(path)]
            else:command=[sys.executable,'-B','-c',PYTHON_PEER,str(b.fileno()),str(path),mode,json.dumps(option)]
            process=subprocess.Popen(command,pass_fds=[b.fileno()],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            b.close()
            if mode in ('busy','busy_loaded'):
                until=time.monotonic()+5
                while not Path(str(path)+'.ready').exists() and time.monotonic()<until:time.sleep(.005)
                self.assertTrue(Path(str(path)+'.ready').exists())
            observer=wire.PinnedWorker(process.pid)
            args=dict(worker=observer,owner=owner,declaration=self.declaration,scope=f['scope'],maximum_loading_ns=40*10**9)
            args.update(changes or {})
            if parent_type is None:
                if self.demo:
                    from stage18_demo_channels_v1 import SourceParent
                    parent_type=SourceParent
                else:parent_type=wire.SourceParent
            parent=parent_type(a,**args);a.close()
            yield parent,process,observer
        finally:
            if parent is not None:parent.close()
            a.close();b.close()
            if process is not None:
                try:process.communicate(timeout=5)
                except subprocess.TimeoutExpired:process.kill();process.communicate(timeout=5)
            if observer is not None:observer.close()
            Path(str(path)+'.ready').unlink(missing_ok=True)

    def finish(self,parent,process):
        parent.close();out,err=process.communicate(timeout=5)
        self.assertEqual(process.returncode,0,err.decode())
        return json.loads(out)

    def failed(self,parent,owner,*,poisoned=False,pattern=None):
        with self.assertRaisesRegex(wire.Error,pattern or '.'):
            parent.serve(deadline_ns=self.deadline())
        self.assertTrue(parent.stopped);self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,0)
        self.assertIsNone(parent._channel)
        self.assertIsNone(owner._active);self.assertEqual(owner._held,[])
        self.assertEqual(owner._failed,poisoned)
        with self.assertRaises(wire.Error):parent.serve(deadline_ns=self.deadline())

    def test_real_loan_releases_remote_then_local_before_reply_and_preserves_bank(self):
        before={p.name:p.read_bytes() for p in self.root.iterdir()}
        baseline=len(os.listdir('/proc/self/fd'))
        with self.bank(maximum_vector_bytes=65536) as owner:
            f=self.fixture(owner,maximum=131072)
            with self.running(owner,f) as (parent,process,observer):
                send=parent._send;offered=[]
                def observed(packet,deadline,descriptors=()):
                    if packet['schema_version']==wire.OFFER:
                        self.assertIsNotNone(owner._active);offered.extend(descriptors)
                    else:
                        self.assertIsNone(owner._active);self.assertEqual(owner._held,[]);owner._check()
                        for fd in offered:
                            with self.assertRaises(OSError):os.fstat(fd)
                    return send(packet,deadline,descriptors)
                with patch.object(parent,'_send',side_effect=observed):proof=parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                self.assertEqual(parent.ordinal,1);self.assertFalse(parent.failed);self.assertFalse(parent.stopped)
                self.assertEqual(proof['maximum_vector_bytes'],65536)
                self.assertTrue(proof['source_pair_released']);self.assertTrue(proof['remote_descriptor_release_verified'])
                for key in ('execution_authority','phase18_authority','measurement_authority','hardware_state_verified',
                            'hardware_access_performed','native_capture_executed','native_exit_verified','resource_admission_performed'):
                    self.assertIs(proof[key],False)
                result=self.finish(parent,process)
                self.assertEqual(proof['sources'],result['loaded']['sources'])
                self.assertEqual(len(result['offer']['binding']),11)
                for row in result['offer']['sources']:
                    original=owner._rows[row['source_ordinal']]
                    self.assertEqual(row['horizon_ticks'],original['origin_ticks']+original['horizon_ticks'])
                self.assertIsNotNone(observer.descriptor) # Parent borrows this handle.
                parent.close();self.assertFalse(parent.failed)
        self.assertEqual(len(os.listdir('/proc/self/fd')),baseline)
        self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},before)

    def test_actual_retained_alias_refuses_even_when_loaded_asserts_closed(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f,mode='alias') as (parent,process,_):
                self.failed(parent,owner,poisoned=True,pattern='descriptor alias')
                with self.assertRaises(wire.sources.Error):
                    with owner.pair(2,deadline_ns=self.deadline()):pass

    def test_original_offset_change_refuses_and_poisons(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner),mode='offset') as (parent,_,__):
                self.failed(parent,owner,poisoned=True,pattern='offsets')

    def test_loaded_worker_must_really_be_quiescent(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner),mode='busy_loaded') as (parent,_,__):
                self.failed(parent,owner,poisoned=True,pattern='threads')

    def test_borrowed_nonzero_offsets_are_preserved(self):
        original=wire.sources._Pair.native_input
        def positioned(pair,**kwargs):
            request,fds=original(pair,**kwargs)
            for fd,offset in zip(fds,(7,19)):os.lseek(fd,offset,os.SEEK_SET)
            return request,fds
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner)) as (parent,process,_):
                with patch.object(wire.sources._Pair,'native_input',positioned):proof=parent.serve(deadline_ns=self.deadline())
                self.assertEqual([r['offset_bytes'] for r in proof['sources']],[7,19])
                self.finish(parent,process)

    def test_malformed_loaded_fields_and_received_rights_close_without_leaks(self):
        mutations=[([['sources',0,'loaded_count'],999]),([['sources',0,'first_deadline'],0]),
            ([['sources',1,'last_deadline'],0]),([['sources',0,'descriptor_closed'],False]),
            ([['sources',0,'inode'],0]),([['sources',0,'loaded_count'],True]),
            ([['sources',0,'horizon_ticks'],0]),([['binding','run_id'],'foreign']),
            ([['deadline_monotonic_ns'],1]),([['transfer_sha256'],'0'*64]),([['execution_authority'],True]),
            ([['extra'],False])]
        for mutation in [*mutations,None]:
            baseline=len(os.listdir('/proc/self/fd'))
            with self.subTest(mutation=mutation),self.bank() as owner:
                mode='rights_loaded' if mutation is None else 'loaded'
                with self.running(owner,self.fixture(owner),mode=mode,option=[] if mutation is None else [mutation]) as (parent,_,__):
                    self.failed(parent,owner,poisoned=True)
            self.assertEqual(len(os.listdir('/proc/self/fd')),baseline)

    def test_request_identity_deadline_authority_and_shape_refuse_before_pair(self):
        mutations=[([['binding','execution_ordinal'],1]),([['binding','execution_ordinal'],False]),
            ([['binding','run_id'],'foreign']),([['binding','warmup_run_id'],'foreign']),
            ([['binding','prospective_capture_sha256'],'0'*64]),([['binding','source_bank_report_sha256'],'0'*64]),
            ([['binding','checkpoint_sha256'],'0'*64]),([['deadline_monotonic_ns'],1]),
            ([['maximum_vector_bytes'],True]),([['maximum_vector_bytes'],0]),
            ([['maximum_vector_bytes'],2**64]),([['execution_authority'],True]),([['extra'],False])]
        with self.bank() as owner:
            for mutation in mutations:
                with self.subTest(mutation=mutation),self.running(owner,self.fixture(owner),mode='request',option=[mutation]) as (parent,_,__):
                    with patch.object(owner,'pair_for_capture',side_effect=AssertionError('pair must not be acquired')):
                        self.failed(parent,owner)

    def test_noncanonical_oversized_rights_and_foreign_kernel_credentials(self):
        with self.bank() as owner:
            for mode in ('noncanonical','oversize','rights_request','many_rights','credentials'):
                baseline=len(os.listdir('/proc/self/fd'))
                with self.subTest(mode=mode),self.running(owner,self.fixture(owner),mode=mode) as (parent,_,__):
                    self.failed(parent,owner)
                self.assertEqual(len(os.listdir('/proc/self/fd')),baseline)

    def test_vector_peak_budget_refuses_without_poison_or_transfer(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner,maximum=1)) as (parent,_,__):
                self.failed(parent,owner,pattern='peak vector')

    def test_existing_active_pair_is_preserved(self):
        with self.bank() as owner:
            with owner.pair(2,deadline_ns=self.deadline()) as original:
                _,fds=original.native_input(deadline_ns=original.deadline_ns)
                with self.running(owner,self.fixture(owner)) as (parent,_,__):
                    with self.assertRaisesRegex(wire.Error,'already has an active pair'):parent.serve(deadline_ns=self.deadline())
                    self.assertIs(owner._active,original);self.assertFalse(owner._failed)
                    for fd in fds:os.fstat(fd)
                    original._check()

    def test_uncertain_send_poison_precedes_cleanup_and_retains_primary_diagnostics(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner)) as (parent,_,__):
                send=parent._send;invalidate=owner._invalidate_remote_transfer;cleanup=owner._cleanup
                def uncertain(*args,**kwargs):send(*args,**kwargs);raise OSError('primary uncertain transfer')
                def poison(pair):
                    self.assertIs(owner._active,pair);invalidate(pair);raise RuntimeError('secondary poison diagnostic')
                def release():
                    self.assertTrue(owner._failed);cleanup();raise RuntimeError('secondary cleanup diagnostic')
                with patch.object(parent,'_send',side_effect=uncertain),\
                     patch.object(owner,'_invalidate_remote_transfer',side_effect=poison),\
                     patch.object(owner,'_cleanup',side_effect=release):
                    self.failed(parent,owner,poisoned=True,pattern='primary uncertain transfer')
                self.assertTrue(any('secondary poison' in v for v in parent.diagnostics))
                self.assertTrue(any('secondary cleanup' in v for v in parent.diagnostics))

    def test_failed_send_before_delivery_still_invalidates(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner)) as (parent,_,__):
                with patch.object(parent,'_send',side_effect=OSError('sendmsg failed')):
                    self.failed(parent,owner,poisoned=True,pattern='sendmsg failed')

    def test_local_cleanup_failure_withholds_released_after_remote_closure(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner)) as (parent,process,_):
                cleanup=owner._cleanup;send=parent._send
                def release():cleanup();raise RuntimeError('local cleanup failure')
                def sending(packet,*args):
                    self.assertNotEqual(packet['schema_version'],wire.RELEASED)
                    return send(packet,*args)
                with patch.object(owner,'_cleanup',side_effect=release),patch.object(parent,'_send',side_effect=sending):
                    self.failed(parent,owner,pattern='local cleanup failure')
                out,err=process.communicate(timeout=5)
                self.assertEqual(out,b'');self.assertEqual(process.returncode,0,err.decode())

    def test_timeout_keeps_original_deadline_and_poisons(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f,mode='timeout') as (parent,_,__):
                receive=parent._receive;requests=[]
                def expired(deadline):
                    if requests:
                        self.assertEqual(deadline,f['deadline_monotonic_ns'])
                        # Expire after the real OFFER/rights transfer, avoiding
                        # a machine-speed race during declaration verification.
                        with patch.object(wire.time,'monotonic_ns',return_value=deadline):return receive(deadline)
                    requests.append(deadline);return receive(deadline)
                with patch.object(parent,'_receive',side_effect=expired):
                    self.failed(parent,owner,poisoned=True,pattern='expired')

    def test_parent_deadline_and_loading_cap_cannot_be_extended(self):
        with self.bank() as owner:
            f=self.fixture(owner)
            with self.running(owner,f,changes=dict(maximum_loading_ns=1)) as (parent,_,__):
                self.failed(parent,owner,pattern='loading budget')
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,_,__):
                with self.assertRaisesRegex(wire.Error,'loading budget'):
                    parent.serve(deadline_ns=f['deadline_monotonic_ns']-1)
                self.assertFalse(owner._failed);self.assertIsNone(owner._active)

    def test_repeat_is_not_reacquired_and_busy_worker_can_request(self):
        with self.bank() as owner:
            with self.running(owner,self.fixture(owner),mode='repeat') as (parent,process,_):
                parent.serve(deadline_ns=self.deadline());self.assertEqual(parent.ordinal,1)
                with patch.object(owner,'pair_for_capture',side_effect=AssertionError('repeated pair forbidden')):
                    with self.assertRaisesRegex(wire.Error,'scope/order'):parent.serve(deadline_ns=self.deadline())
                self.assertTrue(parent.failed);self.assertEqual(parent.ordinal,1);self.assertFalse(owner._failed)
                self.finish(parent,process)
            with self.running(owner,self.fixture(owner),mode='busy') as (parent,process,_):
                parent.serve(deadline_ns=self.deadline());self.finish(parent,process)

    def test_constructor_actual_types_bad_scope_limits_and_closed_observer_do_not_leak(self):
        with self.bank() as owner:
            for changes in (dict(owner={}),dict(worker={}),dict(maximum_loading_ns=True),
                            dict(scope={}),dict(maximum_loading_ns=0)):
                baseline=len(os.listdir('/proc/self/fd'))
                with self.subTest(changes=changes),self.assertRaises((wire.Error,wire.checkpoint.Error)):
                    with self.running(owner,self.fixture(owner),changes=changes):pass
                self.assertEqual(len(os.listdir('/proc/self/fd')),baseline)
            f=self.fixture(owner)
            with self.running(owner,f) as (parent,_,observer):
                observer.close();self.failed(parent,owner,pattern='closed')

    def test_other_public_profile_cannot_adopt_this_scope_or_declaration(self):
        from stage18_demo_channels_v1 import SourceParent as DemoParent
        with self.bank() as owner:
            with self.assertRaises(wire.Error):
                with self.running(owner,self.fixture(owner),parent_type=wire.SourceParent if self.demo else DemoParent):
                    self.fail('cross-profile parent constructed')
            owner._check();self.assertIsNone(owner._active)

    def test_cpp_peer_acquires_exact_real_sources_without_capture(self):
        if self.peer is None:self.skipTest('--native-peer not supplied')
        # Software-only ASan family parsing precedes source loading; give this
        # fixture its own finite budget rather than borrowing a 30s fast-test cap.
        with self.bank(maximum_pair_loading_ns=120*10**9) as owner:
            f=self.fixture(owner,duration_ns=120*10**9)
            f['family']=exact.prepare(owner=owner,declaration=self.declaration,**requested(self.declaration),
                capacity_policy='TIGHT_EXACT_COUNTS_V1',deadline_ns=self.deadline())
            self.assertEqual(len(f['family']['source_bindings']),72 if self.demo else 288)
            f['deadline_monotonic_ns']=time.monotonic_ns()+120*10**9
            with self.running(owner,f,cpp=True,changes=dict(maximum_loading_ns=120*10**9)) as (parent,process,_):
                proof=parent.serve(deadline_ns=f['deadline_monotonic_ns'])
                result=self.finish(parent,process)
                self.assertTrue(proof['source_pair_released']);self.assertFalse(owner.proof()['active_pair'])
                self.assertFalse(result['native_capture_executed']);self.assertFalse(result['execution_authority'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path)
    parser.add_argument('--native',type=Path)
    parser.add_argument('--demo',action='store_true')
    args,remaining=parser.parse_known_args();SourceTests.demo=args.demo
    if args.native_peer is not None:SourceTests.peer=args.native_peer.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*remaining])
