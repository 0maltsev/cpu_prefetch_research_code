"""Read-only SOFTWARE checkpoint peer: a foreign PID supplies a forged ACK."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,'tools')
import stage18_checkpoint_channel_v1 as wire

parser=argparse.ArgumentParser();parser.add_argument('--native-peer',type=Path,required=True)
args=parser.parse_args();peer=args.native_peer.resolve(strict=True)
image_sha=hashlib.sha256(peer.read_bytes()).hexdigest()
start=time.monotonic_ns()-10**9
scope=dict(session_id='SOFTWARE_D437_FOREIGN_ACK_REPRO',declaration_sha256='1'*64,
    exact_request_sha256='2'*64,program_scope_sha256='3'*64,source_bank_report_sha256='4'*64,
    window_start_monotonic_ns=start,window_end_monotonic_ns=start+wire.CAP_NS)
identity=dict(execution_ordinal=0,run_id='software-run',warmup_run_id='software-run:warmup',
    prospective_capture_sha256='5'*64)
checkpoint=dict(role='STAGE18_CAPTURE_CHECKPOINT',schema_identity='cpu-prefetch-stage18-pilot-capture-checkpoint/1',
    media_type='application/json',file_name='s18-e0-checkpoint.json',size_bytes=1,sha256='6'*64)
outcome=dict(native_complete=True,measurement_offered=2,measurement_accepted=2,measurement_full=0)
f=dict(data_kind='SOFTWARE_STAGE18_CHECKPOINT_PEER',scope=scope,identity=identity,
    checkpoint=checkpoint,native_outcome=outcome,deadline_monotonic_ns=time.monotonic_ns()+10*10**9)
a,b=wire.create_channel();process=None
try:
    with tempfile.TemporaryDirectory(prefix='d437-foreign-ack-repro-') as tmp:
        path=Path(tmp)/'fixture.json';path.write_bytes(wire.live.checkpoint.custody.archive.canonical(f))
        process=subprocess.Popen([str(peer),str(b.fileno()),str(os.getpid()),str(path)],
            pass_fds=[b.fileno()],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        b.close();a.settimeout(10)
        request=json.loads(a.recv(8192))
        ack=dict(schema_version=wire.ACK,binding=request['binding'],deadline_monotonic_ns=f['deadline_monotonic_ns'],
            status='RETAINED_AND_ANALYZED',receipt=dict(file_name='s18-e0-live-retention.json',size_bytes=1,sha256='7'*64),
            analyzed_capture=outcome,primary_gate='UNRESOLVED',execution_authority=False,
            final_custody_verified=False,raw_release_authority=False)
        child=os.fork()
        if child==0:
            try:a.send(wire.live.checkpoint.custody.archive.canonical(ack));os._exit(0)
            except BaseException:os._exit(2)
        _,status=os.waitpid(child,0)
        output,error=process.communicate(timeout=10)
        print(json.dumps(dict(data_kind='SOFTWARE_D437_FOREIGN_ACK_REPRO',native_image_sha256=image_sha,
            controller_pid=os.getpid(),actual_ack_sender_pid=child,helper_status=os.waitstatus_to_exitcode(status),
            cpp_exit=process.returncode,cpp_report=json.loads(output) if output else None,stderr=error.decode(),
            retained_receipt_created=False,native_capture_executed=False,execution_authority=False),sort_keys=True))
finally:
    a.close();b.close()
    if process is not None:
        if process.poll() is None:process.kill()
        process.communicate(timeout=10)
