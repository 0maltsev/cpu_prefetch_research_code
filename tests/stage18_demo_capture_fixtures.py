"""Constructed demo raw/control/checkpoint fixtures, with a real tiny live bank.

The expected-rate mapper is substituted only for software qualification. No
approved scientific source namespace, physical measurement or release admission.
"""
from contextlib import contextmanager
import functools
import hashlib
import struct
from pathlib import Path
import shutil
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import patch

import stage18_demo_input_v1 as inputs
import stage18_pilot_owned_sources_v1 as sources
import stage18_pilot_tail_v1 as tail
import stage18_pilot_arena_v1 as arena
from test_stage18_demo_input_v1 import fixture as declared
from test_stage18_pilot_sources_v1 import generate_bank
from test_stage18_pilot_capture_v1 import fixture as capture, CaptureTests
from test_stage18_pilot_checkpoint_v1 import CheckpointTests


def deadline():return time.monotonic_ns()+90*10**9


@contextmanager
def case(*,full=False,dense_measurement=False,compaction_samples=(b'0\n',)*6,clock_offset_ns=0):
    with tempfile.TemporaryDirectory(prefix='demo-original-software-') as name:
        base=Path(name);bank=base/'bank';bank.mkdir(mode=0o700);built=base/'constructed';built.mkdir(mode=0o700)
        root=base/'originals';root.mkdir(mode=0o700);scratch=base/'scratch';scratch.mkdir(mode=0o700)
        args=declared();args['declaration_id']='SOFTWARE-DEMO-HARDWARE-0'
        for row in args['source_limits']:row['maximum_offered_count']=8192 if dense_measurement else 4096
        d=inputs.build(**args,deadline_ns=deadline());expected=sources.provenance._expected(d)
        for row in expected:row['nominal_offered_rate']=dict(numerator_events=3,denominator_ticks=5*10**11)
        if dense_measurement:expected[d['captures'][0]['native_phase_windows'][1]['source_ordinal']]['nominal_offered_rate']=dict(numerator_events=1,denominator_ticks=5*10**8)
        records=generate_bank(bank,expected);pop=tail.compile_population(d,deadline_ns=deadline())
        with patch.object(sources.provenance,'_expected',return_value=expected):
            with sources.verified_bank(declaration=d,records=records,maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,
                maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,maximum_pair_loading_ns=90*10**9,descriptor_reserve=4,
                verification_deadline_ns=deadline(),valid_until_ns=time.monotonic_ns()+300*10**9) as owner:
                replay=arena.compile_context(d,shared_context_ordinal=d['captures'][0]['shared_context_ordinal'],geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
                    maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,deadline_ns=deadline(),valid_until_ns=time.monotonic_ns()+300*10**9)
                f=capture(built,d,records,replay,full=full)
                if clock_offset_ns:
                    # Preserve every relative interval and count. A positive
                    # SOFTWARE epoch leaves room for the real 60s recovery rule.
                    from stage17_raw_stream_decoder_v1 import row_layout
                    seen=set()
                    def shift(value):
                        if id(value) in seen:return
                        if type(value) is dict:
                            seen.add(id(value))
                            for key,item in value.items():
                                if key=='absolute_nanoseconds':value[key]+=clock_offset_ns
                                else:shift(item)
                        elif type(value) is list:
                            seen.add(id(value))
                            for item in value:shift(item)
                    for value in (f.control,f.final,f.cleanup):shift(value)
                    for phase,run in zip(f.control['phases'],(d['captures'][0]['warmup_run_id'],d['captures'][0]['run_id']),strict=True):
                        prefix,pwidth,cwidth,_=row_layout(run)
                        for role,width,words,indices in (('producer',pwidth,15,(3,5,7,9,11)),('consumer',cwidth,10,(2,4,6,8))):
                            ref=phase[role];path=built/ref['file_name'];raw=path.read_bytes();blocks=[]
                            for pos in range(0,len(raw),width):
                                row=list(struct.unpack('<'+'Q'*words,raw[pos+prefix:pos+width]))
                                for index in indices:
                                    if role=='producer' and index==9 and row[14]==1:continue
                                    row[index]+=clock_offset_ns
                                blocks.append(raw[pos:pos+prefix]+struct.pack('<'+'Q'*words,*row))
                            out=b''.join(blocks);path.write_bytes(out);ref['sha256']=hashlib.sha256(out).hexdigest()
                # Accepted D482 SOFTWARE retained monitor, no actual sysctl read.
                import copy
                import stage18_demo_retained_compaction_v1 as compaction
                from test_stage17_discovery_environment import sample,call
                if compaction_samples:
                    index=len(f.monitoring['environment_sources']);plan=copy.deepcopy(compaction.PLAN)
                    f.monitoring['environment_sources'].append(plan)
                    normalized=copy.deepcopy(plan);normalized['path_bytes']=list(normalized.pop('path').encode())
                    f.control['environment_preparations'].append(dict(attempted=True,released=True,stop=4,
                        open=call(100),close=call(0),plan=normalized))
                    f.control['environment_samples'].extend(sample(raw,plan,index,group) for group,raw in enumerate(compaction_samples))
                if dense_measurement:
                    # Predetermined SOFTWARE service-latency ramp creates finite
                    # tail variance. It is not a hardware timing observation.
                    from stage17_raw_stream_decoder_v1 import row_layout
                    ref=f.control['phases'][1]['consumer'];path=built/ref['file_name'];raw=path.read_bytes()
                    prefix,_,width,_=row_layout(d['captures'][0]['run_id']);changed=[];previous=0
                    for ordinal,offset in enumerate(range(0,len(raw),width)):
                        words=list(struct.unpack('<10Q',raw[offset+prefix:offset+width]))
                        begin=max(words[3],previous)
                        extra=0 if offset+width==len(raw) else ordinal*1000
                        for index,tick in zip((2,4,6,8),(begin,begin+1000,begin+2000+extra,begin+3000+extra),strict=True):
                            words[index]=f.control['native_result_before_publication_returns']['clock_origin']['absolute_nanoseconds']+tick//1000
                            words[index+1]=tick
                        previous=words[9];changed.append(raw[offset:offset+prefix]+struct.pack('<10Q',*words))
                    state=f.control['native_result_before_publication_returns']['session']['scheduled']['lifecycle']['phases'][1]
                    if previous>state['consumer']['last_observed_tick']:raise AssertionError('SOFTWARE ramp exceeds constructed observed end')
                    output=b''.join(changed);path.write_bytes(output);ref['sha256']=hashlib.sha256(output).hexdigest()

                underlying=SimpleNamespace(f=f,root=built,declaration=d,owner=owner,population=pop,replay=replay)
                underlying.write=functools.partial(CaptureTests.write,underlying)
                original=SimpleNamespace(f=f,root=built,case=underlying)
                original.write_checkpoint=functools.partial(CheckpointTests.write_checkpoint,original)
                CheckpointTests.install(original)
                for ref in [original.checkpoint_ref,*original.checkpoint['verified_capture_artifacts']]:
                    shutil.copyfile(built/ref['file_name'],root/ref['file_name']);(root/ref['file_name']).chmod(0o400)
                yield SimpleNamespace(base=base,root=root,scratch=scratch,bank_root=bank,declaration=d,expected=expected,records=records,
                    owner=owner,population=pop,replay=replay,f=f,checkpoint=original.checkpoint,checkpoint_ref=original.checkpoint_ref)
