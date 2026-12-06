import json,time,tempfile,functools
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import stage18_demo_input_v1 as inputs
import stage18_pilot_owned_sources_v1 as sources
import stage18_pilot_tail_v1 as tail
import stage18_pilot_arena_v1 as arena
import stage18_pilot_checkpoint_v1 as checkpoint
from test_stage18_demo_input_v1 import fixture as declared
from test_stage18_pilot_sources_v1 import generate_bank
from test_stage18_pilot_capture_v1 import fixture as capture, CaptureTests
from test_stage18_pilot_checkpoint_v1 import CheckpointTests

deadline=lambda:time.monotonic_ns()+90*10**9
with tempfile.TemporaryDirectory(prefix='demo-original-software-probe-') as name:
 root=Path(name);bank=root/'bank';bank.mkdir();raw=root/'raw';raw.mkdir()
 args=declared();args['declaration_id']='SOFTWARE-DEMO-HARDWARE-0'
 for row in args['source_limits']:row['maximum_offered_count']=4096
 d=inputs.build(**args,deadline_ns=deadline());expected=sources.provenance._expected(d)
 for row in expected:row['nominal_offered_rate']=dict(numerator_events=3,denominator_ticks=5*10**11)
 records=generate_bank(bank,expected);pop=tail.compile_population(d,deadline_ns=deadline())
 with patch.object(sources.provenance,'_expected',return_value=expected):
  with sources.verified_bank(declaration=d,records=records,maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,
    maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,maximum_pair_loading_ns=90*10**9,descriptor_reserve=4,
    verification_deadline_ns=deadline(),valid_until_ns=time.monotonic_ns()+180*10**9) as owner:
   replay=arena.compile_context(d,shared_context_ordinal=d['captures'][0]['shared_context_ordinal'],geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
    maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,deadline_ns=deadline(),valid_until_ns=time.monotonic_ns()+180*10**9)
   f=capture(raw,d,records,replay)
   case=SimpleNamespace(f=f,root=raw,declaration=d,owner=owner,population=pop,replay=replay)
   case.write=functools.partial(CaptureTests.write,case)
   obj=SimpleNamespace(f=f,root=raw,case=case)
   obj.write_checkpoint=functools.partial(CheckpointTests.write_checkpoint,obj)
   CheckpointTests.install(obj)
   errors=list(checkpoint._validator().iter_errors(obj.checkpoint))
   print(json.dumps(dict(kind='SOFTWARE_DEMO_ORIGINAL_GRAMMAR_PROBE',research_measurements=0,constructed_probe_entries=len(list(raw.iterdir())),
       first_capture=dict(package=d['captures'][0]['package'],hardware=d['captures'][0]['requested_hardware_state'],context=d['captures'][0]['shared_context_ordinal']),
       schema_errors=[dict(path=e.json_path,message=e.message[:180]) for e in errors[:6]]),sort_keys=True))
