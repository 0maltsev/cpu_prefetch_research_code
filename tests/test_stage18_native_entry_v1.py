"""Actual sealed-entry/start IPC; test-linked dispatch never touches hardware."""
import argparse
import array
import contextlib
import copy
import fcntl
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tests')]
import stage18_pilot_layout_v1 as layout
from test_stage18_pilot_input_v1 import fixture as declared
from test_stage18_native_source_channel_v1 import fixture as source_fixture

CAP = 604800 * 10**9
POLICY = 'a58c6f837dc7a7410e295e12a5e87d86ba1d1f0bec29fec482a49a5254599082'
GOVERNANCE = '3a7fe1193dadd253033fd6f7596878d41e605b358aa62d0fdb21b2d9ba80fa01'
canonical = layout.archive.canonical
def sha(value): return hashlib.sha256(canonical(value)).hexdigest()


def sealed(raw, stack, *, seal=True, readonly=True):
    writer=os.memfd_create('stage18-worker-software',os.MFD_CLOEXEC|os.MFD_ALLOW_SEALING)
    stack.callback(os.close,writer)
    assert os.write(writer,raw)==len(raw)
    if seal:
        fcntl.fcntl(writer,fcntl.F_ADD_SEALS,fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL)
    if not readonly:return writer
    reader=os.open(f'/proc/self/fd/{writer}',os.O_RDONLY|os.O_CLOEXEC)
    stack.callback(os.close,reader)
    return reader


class WorkerTests(unittest.TestCase):
    peer=None
    production=None
    demo=False

    @classmethod
    def setUpClass(cls):
        if cls.demo:
            import stage18_demo_input_v1 as demo_inputs
            from test_stage18_demo_input_v1 import fixture as demo_declared
            cls.declaration=demo_inputs.build(**demo_declared(),deadline_ns=time.monotonic_ns()+120*10**9)
        else:cls.declaration=layout.inputs.build(**declared(),deadline_ns=time.monotonic_ns()+120*10**9)
        cls.family=source_fixture(cls.demo)
        cls.image=cls.peer.read_bytes()
        cls.revision=subprocess.check_output([str(cls.peer),'--software-source-revision'],timeout=20).decode().strip()
        cls.validator=Draft202012Validator(json.loads((ROOT/'config/schemas'/('stage18-demo-native-worker-entry-v1.schema.json' if cls.demo else 'stage18-native-worker-entry-v1.schema.json')).read_bytes()))

    @contextlib.contextmanager
    def case(self, *, change=None, seal=True, readonly=True, production=False, mode=None):
        with tempfile.TemporaryDirectory(prefix='stage18-d452-software-') as temp,contextlib.ExitStack() as stack:
            root=Path(temp)/'native';root.mkdir(mode=0o700)
            directory=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC);stack.callback(os.close,directory)
            channels=[]
            for _ in range(3):
                parent,child=socket.socketpair(socket.AF_UNIX,socket.SOCK_SEQPACKET)
                stack.enter_context(parent);stack.enter_context(child);channels.append((parent,child))
            cap=345600*10**9 if self.demo else CAP
            policy='7e221cd4b3c588eac0bbfbef3040ca30b4ae1f38b3c313b3a7156b4c5dae0f4f' if self.demo else POLICY
            governance='e207aeea5826bab47edacd5168edd5195a7a5c3fe858d28445ef0956659212e7' if self.demo else GOVERNANCE
            start=time.monotonic_ns()-10**9;end=start+cap
            budgets=dict(maximum_input_bytes=64*1024**2,maximum_input_nodes=2_000_000,
                maximum_shared_mapping_bytes=64*1024**2,maximum_vector_bytes=1024**2,
                total_output_bytes=256*1024**3,attempt_bytes=16384,capture_record_bytes=1024**2,
                ledger_bytes=16*1024**2,worker_output_bytes=68*1024**2,checkpoint_bytes=4*1024**2,
                feedback_receipt_bytes=4096,setup_ns=120*10**9,source_loading_ns=30*10**9,
                worker_ns=206*10**9,checkpoint_ns=10*10**9,feedback_ns=30*10**9,finalization_ns=120*10**9,
                publication=dict(total_output_bytes=64*1024**2,encoded_control_bytes=4*1024**2,
                    input_items=4*1024**2,input_text_bytes=4*1024**2))
            scope=dict(session_id='SOFTWARE-D452',declaration_sha256=sha(self.declaration),
                exact_request_sha256=sha(self.family),program_scope_sha256='0'*64,
                source_bank_report_sha256='a'*64,window_start_monotonic_ns=start,window_end_monotonic_ns=end)
            boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
            request=dict(schema_version='cpu-prefetch-stage18-native-worker-request/1',
                profile='STAGE18-DEMO360-ENCODED-NATIVE-WORKER-v1' if self.demo else 'STAGE18-QHCB8-ENCODED-NATIVE-WORKER-v1',source_revision=self.revision,
                worker_sha256=hashlib.sha256(self.image).hexdigest(),worker_size_bytes=len(self.image),synthetic_test_only=True,
                session=dict(family_input=self.family,declaration=self.declaration,scope=scope,
                    window=dict(session_id=scope['session_id'],declaration_sha256=scope['declaration_sha256'],
                        exact_request_sha256=scope['exact_request_sha256'],start_monotonic_ns=start,
                        end_monotonic_ns=end,prospective_runtime_ns=(150_000 if self.demo else 500_000)*10**9),
                    family_id='SOFTWARE-NOT-ADMITTED',requested_boot_id=boot,budgets=budgets),
                custody=dict(store_scope_sha256='b'*64,storage_policy_sha256=policy,governance_sha256=governance),
                sink_limits=dict(maximum_artifact_bytes=68*1024**2,total_bytes=256*1024**3+65536,
                    maximum_files=3242 if self.demo else 12962,reserve_bytes=0,deadline_monotonic_ns=end))
            st=os.fstat(directory);output=dict(device=st.st_dev,inode=st.st_ino)
            program=dict(schema_version='cpu-prefetch-stage18-native-program-scope/1',
                **{k:scope[k] for k in ('session_id','declaration_sha256','exact_request_sha256','source_bank_report_sha256')},
                source_revision=self.revision,worker_sha256=request['worker_sha256'],storage_policy_sha256=policy,
                governance_sha256=governance,namespace_id='SOFTWARE-NO-RANDOM-DRAW',family_id=request['session']['family_id'],
                requested_boot_id=boot,window_start_monotonic_ns=start,window_end_monotonic_ns=end,
                output_directory=output,budgets_sha256=sha(budgets),sink_limits_sha256=sha(request['sink_limits']))
            scope['program_scope_sha256']=sha(program)
            context=dict(schema_version='cpu-prefetch-stage18-native-worker-context/1',request_sha256='0'*64,
                execution_admission_sha256='c'*64,readiness_scope='D463-DEMO360-SCOPED-READY-v1' if self.demo else 'D402-QHCB8-PILOT-SCOPED-READY-v1',
                issued_at_epoch_seconds=int(time.time())-10,expires_at_epoch_seconds=int(time.time())+604900,
                boot_id=boot,output_directory=output,
                channels=dict(source_descriptor=channels[0][1].fileno(),checkpoint_descriptor=channels[1][1].fileno(),
                    start_descriptor=channels[2][1].fileno(),controller_pid=os.getpid()),
                program_scope=program,startup_deadline_monotonic_ns=time.monotonic_ns()+180*10**9,
                synthetic_test_only=True)
            if change:change(request,context,root)
            raw=canonical(request);context['request_sha256']=hashlib.sha256(raw).hexdigest()
            self.last_request=request
            request_fd=sealed(raw,stack,seal=seal,readonly=readonly);context_fd=sealed(canonical(context),stack)
            image=self.production if production else self.peer
            argv=[str(image),mode or ('--execute-stage18-demo360-v1' if self.demo else '--execute-stage18-qhcb8-v1'),'--request-fd',str(request_fd),
                '--context-fd',str(context_fd),'--output-dir-fd',str(directory),'--fixed-dispatch-end']
            process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                pass_fds=(request_fd,context_fd,directory,*[c.fileno() for _,c in channels]))
            try:yield process,root,channels[2][0],context
            finally:
                if process.poll() is None:process.kill()
                process.communicate(timeout=10)

    def entry(self,process,root):
        deadline=time.monotonic()+150
        path=root/'s18-native-worker-entry.json'
        while not path.exists() and process.poll() is None and time.monotonic()<deadline:time.sleep(.02)
        if not path.exists():
            out,error=process.communicate(timeout=10)
            self.fail(f'entry missing: rc={process.returncode} out={out!r} error={error!r}')
        self.assertFalse((root/'software-dispatch.txt').exists())
        self.assertIsNone(process.poll())
        return json.loads(path.read_bytes())

    def grant(self,process,context):
        return dict(schema_version='cpu-prefetch-stage18-native-start-grant/1',
            program_scope_sha256=sha(context['program_scope']),native_pid=process.pid,
            deadline_monotonic_ns=context['startup_deadline_monotonic_ns'],execution_admitted=True)

    def rejected(self,**kwargs):
        with self.case(**kwargs) as (p,root,_,_):
            out,error=p.communicate(timeout=180)
            self.assertNotEqual(p.returncode,0)
            self.assertFalse((root/'software-dispatch.txt').exists())
            self.assertFalse((root/'s18-native-worker-entry.json').exists())
            self.assertTrue(error,(out,error))

    def test_exact_entry_waits_for_actual_parent_before_test_linked_dispatch(self):
        with self.case() as (p,root,gate,context):
            entry=self.entry(p,root)
            self.assertEqual(entry['observed_native_pid'],p.pid)
            self.assertEqual(entry['observed_controller_pid'],os.getpid())
            self.assertEqual(entry['request_sha256'],context['request_sha256'])
            self.assertTrue(entry['synthetic_test_only'])
            self.assertFalse(entry['execution_authority'])
            for value in (self.last_request,context,context['program_scope'],entry,self.grant(p,context)):
                errors=list(self.validator.iter_errors(value))
                if errors:
                    leaves=[]
                    def collect(error):
                        if error.context:
                            for child in error.context:collect(child)
                        else:leaves.append((error.json_path,error.message[:180]))
                    for error in errors:collect(error)
                    self.fail(repr(leaves[:20]))
            time.sleep(.05);self.assertFalse((root/'software-dispatch.txt').exists())
            gate.send(canonical(self.grant(p,context)))
            out,error=p.communicate(timeout=20)
            self.assertEqual(p.returncode,1,(out,error)) # deliberately NOT a research completion
            self.assertEqual((root/'software-dispatch.txt').read_text(),'SOFTWARE_DISPATCH_ONLY_NO_CAPTURE')
            result=json.loads(out);self.assertEqual(result['attempted'],0)
            self.validator.validate(result)
            self.assertFalse(result['native_process_exit_verified'])
            destination=os.environ.get('CPU_PREFETCH_STAGE18_ENTRY_EVIDENCE_DIRECTORY')
            if destination:
                dest=Path(destination);dest.mkdir(parents=True,exist_ok=True)
                for name,value in (('request',self.last_request),('context',context),('entry',entry),('return',result)):
                    (dest/(name+'.json')).write_bytes(canonical(value))

    def test_unsealed_input_rejected(self):self.rejected(seal=False)
    def test_writable_input_rejected(self):self.rejected(readonly=False)
    def test_wrong_executable_rejected(self):
        self.rejected(change=lambda r,c,d:r.update(worker_sha256='0'*64))
    def test_wrong_actual_boot_rejected(self):
        self.rejected(change=lambda r,c,d:c.update(boot_id='0'*36))
    def test_changed_program_budget_rejected(self):
        self.rejected(change=lambda r,c,d:r['session']['budgets'].update(feedback_ns=1))
    def test_changed_original_window_rejected(self):
        self.rejected(change=lambda r,c,d:r['session']['window'].update(end_monotonic_ns=1))
    def test_parent_identity_rejected(self):
        self.rejected(change=lambda r,c,d:c['channels'].update(controller_pid=os.getpid()+1))
    def test_output_inode_rejected(self):
        self.rejected(change=lambda r,c,d:c['output_directory'].update(inode=1))
    def test_nonempty_output_rejected(self):
        self.rejected(change=lambda r,c,d:(d/'unadoptable').write_text('keep'))
    def test_production_worker_rejects_test_dispatch(self):self.rejected(production=True)
    def test_no_grant_channel_close_stops_without_dispatch(self):
        with self.case() as (p,root,gate,context):
            self.entry(p,root);gate.shutdown(socket.SHUT_WR);p.communicate(timeout=20)
            self.assertEqual(p.returncode,2)
            self.assertFalse((root/'software-dispatch.txt').exists())
    def test_expired_startup_cannot_be_reset(self):
        self.rejected(change=lambda r,c,d:c.update(startup_deadline_monotonic_ns=time.monotonic_ns()-1))
    def test_wrong_grant_pid_rejected(self):
        with self.case() as (p,root,gate,context):
            self.entry(p,root);grant=self.grant(p,context);grant['native_pid']+=1
            gate.send(canonical(grant));p.communicate(timeout=20)
            self.assertEqual(p.returncode,2);self.assertFalse((root/'software-dispatch.txt').exists())
    def test_unplanned_descriptor_in_grant_rejected(self):
        with self.case() as (p,root,gate,context):
            self.entry(p,root)
            with open('/dev/null','rb') as fd:
                gate.sendmsg([canonical(self.grant(p,context))],[(socket.SOL_SOCKET,socket.SCM_RIGHTS,array.array('i',[fd.fileno()]))])
            p.communicate(timeout=20)
            self.assertEqual(p.returncode,2);self.assertFalse((root/'software-dispatch.txt').exists())
    def test_grant_from_different_live_sender_rejected(self):
        with self.case() as (p,root,gate,context):
            self.entry(p,root);payload=canonical(self.grant(p,context));sender=os.fork()
            if sender==0:
                try:gate.send(payload)
                finally:os._exit(0)
            os.waitpid(sender,0);p.communicate(timeout=20)
            self.assertEqual(p.returncode,2);self.assertFalse((root/'software-dispatch.txt').exists())


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--peer',type=Path,required=True)
    parser.add_argument('--production',type=Path,required=True);args,rest=parser.parse_known_args()
    WorkerTests.peer=args.peer.resolve(strict=True);WorkerTests.production=args.production.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*rest])
