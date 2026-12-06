"""Software-only reproduction of D438 controller per-message authentication.

No repository writes, native capture, hardware access or experiment.
Run from the repository root. 'both' matches the original reported reproduction;
'release' isolates a foreign RELEASED following an authentic OFFER and LOADED.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

sys.path[:0]=['tools','tests']
import test_stage18_source_channel_v1 as fixture
import stage18_pilot_exact_v1 as exact
import stage18_source_channel_v1 as wire

parser=argparse.ArgumentParser()
parser.add_argument('--native-peer',type=Path,required=True)
parser.add_argument('--foreign-phase',choices=('both','release'),default='both')
args=parser.parse_args()
peer=args.native_peer.resolve(strict=True)
image_sha=hashlib.sha256(peer.read_bytes()).hexdigest()
fixture.SourceTests.setUpClass()
case=fixture.SourceTests();case.setUp();case.peer=peer
try:
    with case.bank() as owner:
        f=case.fixture(owner)
        f['family']=exact.prepare(owner=owner,declaration=case.declaration,
            **fixture.requested(case.declaration),capacity_policy='TIGHT_EXACT_COUNTS_V1',
            deadline_ns=case.deadline())
        with case.running(owner,f,cpp=True) as (parent,process,observer):
            request=parent._receive(f['deadline_monotonic_ns'])
            with owner.pair_for_capture(0,deadline_ns=f['deadline_monotonic_ns']) as pair:
                offer,loaded,fds=parent._pair_offer(pair,request['binding'],
                    request['maximum_vector_bytes'],f['deadline_monotonic_ns'])
                raw=wire.archive.canonical(offer)
                if args.foreign_phase=='release':
                    parent._send(offer,f['deadline_monotonic_ns'],fds)
                    reply=parent._receive(f['deadline_monotonic_ns'])
                    assert reply['schema_version']==wire.LOADED
                child=os.fork()
                if child==0:
                    try:
                        if args.foreign_phase=='both':parent._send(offer,f['deadline_monotonic_ns'],fds)
                        for fd in fds:os.close(fd)
                        if args.foreign_phase=='both':
                            reply=parent._receive(f['deadline_monotonic_ns'])
                            assert reply['schema_version']==wire.LOADED
                        released=dict(schema_version=wire.RELEASED,binding=request['binding'],
                            deadline_monotonic_ns=f['deadline_monotonic_ns'],
                            transfer_sha256=hashlib.sha256(raw).hexdigest(),
                            source_pair_released=True,execution_authority=False)
                        parent._send(released,f['deadline_monotonic_ns'])
                        os._exit(0)
                    except BaseException as error:
                        os.write(2,('foreign helper: '+str(error)+'\n').encode()[:2048])
                        os._exit(2)
                _,status=os.waitpid(child,0)
                output,error=process.communicate(timeout=10)
                report=json.loads(output) if output else None
                print(json.dumps(dict(data_kind='SOFTWARE_D438_FOREIGN_CONTROLLER_REPRO',
                    foreign_phase=args.foreign_phase,native_image_sha256=image_sha,
                    controller_pid=os.getpid(),actual_packet_sender_pid=child,
                    helper_status=os.waitstatus_to_exitcode(status),cpp_exit=process.returncode,
                    original_owner_pair_still_active=owner._active is pair,
                    parent_release_observed=None if report is None else report['parent_release_observed'],
                    cpp_report=report,stderr=error.decode(),native_capture_executed=False,
                    execution_authority=False),sort_keys=True))
finally:
    case.doCleanups();fixture.SourceTests.doClassCleanups()
