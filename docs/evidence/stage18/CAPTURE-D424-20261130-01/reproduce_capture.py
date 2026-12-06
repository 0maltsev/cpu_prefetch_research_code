"""Constructed original control/raw/node SOFTWARE receipts; no stand activity."""
import hashlib
import json
from pathlib import Path
import sys
import time
ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage18_pilot_capture_v1 as tests


def main():
    cls=tests.CaptureTests;cls.setUpClass();reports={}
    try:
        long=next(c['execution_ordinal'] for c in cls.declaration['captures'] if c['measurement_ns']==200*10**9)
        h1=next(c['execution_ordinal'] for c in cls.declaration['captures'] if c['requested_hardware_state']=='H1')
        for name,ordinal in [('ordinary',0),('both_full',0),('h1',h1),('long_window',long)]:
            case=cls('test_original_control_derives_both_raw_phases_and_node_replay');case.setUp()
            try:
                if name!='ordinary':
                    case.root=case.base/'proof';case.root.mkdir();context=cls.declaration['captures'][ordinal]['shared_context_ordinal']
                    case.replay=tests.capture.arena.compile_context(cls.declaration,shared_context_ordinal=context,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
                        maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,
                        deadline_ns=tests.arena.previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+300*10**9)
                    case.f=tests.fixture(case.root,cls.declaration,cls.records,case.replay,ordinal,full=name=='both_full')
                if name=='h1':
                    for group in case.f.control['controls']:
                        group['hardware']['requested_state']=1
                        for cpu in group['hardware']['cpus']:cpu.update(raw_bytes=list((15).to_bytes(8,'little')),observed_value=15,expected_value=15)
                reports[name]=case.run_case(ordinal)
                assert not list(case.scratch.iterdir())
            finally:case.doCleanups()
    finally:cls.tearDownClass()
    modules=('stage18_pilot_capture_v1.py','stage18_pilot_controls_v1.py','stage18_pilot_arena_v1.py')
    print(json.dumps(dict(data_kind='SOFTWARE_CONSTRUCTED_ORIGINAL_CONTROL_RAW_NODE_AND_TINY_SOURCE_BANK_ONLY',
        expected_rate_mapper_explicitly_substituted=True,software_rate_events_per_second=6,constructed_native_observations=True,
        approved_rate_research_sources_generated=False,research_measurements=0,stand_commands=0,operational_window_started=False,
        execution_authority=False,phase18_authority=False,temporary_fixture_scratch_removed=True,
        implementation_sha256={name:hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest() for name in modules},reports=reports),indent=2,sort_keys=True))


if __name__=='__main__':main()
