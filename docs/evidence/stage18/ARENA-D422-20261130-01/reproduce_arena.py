"""Synthetic seeded context and original tiny-rate raw/node bytes only."""
import hashlib
import json
from pathlib import Path
import sys
import time
sys.path[:0]=[str(Path(__file__).resolve().parents[4]/'tools'),str(Path(__file__).resolve().parents[4]/'tests')]
import test_stage18_pilot_arena_v1 as tests


def main():
    cls=tests.ArenaTests;cls.setUpClass();reports={};bindings={}
    try:
        long=next(c['execution_ordinal'] for c in cls.declaration['captures'] if c['measurement_ns']==200*10**9)
        for name,ordinal,options in [('ordinary',0,{}),('both_full',0,dict(warmup_full=True,measurement_full=True)),('long_window',long,{})]:
            case=cls('test_complete_arena_node_and_raw_publication_binding_retains_partial_scope');case.setUp()
            try:
                context=cls.declaration['captures'][ordinal]['shared_context_ordinal']
                if context!=0:
                    case.replay=tests.arena.compile_context(cls.declaration,shared_context_ordinal=context,geometry=dict(capacity=4096,cache_line_bytes=64,base_page_bytes=4096),
                        maximum_record_count=4096,maximum_replay_payload_bytes=32*4096+12,maximum_record_bytes=4096*64,
                        deadline_ns=tests.previous.previous.raw.deadline(),valid_until_ns=time.monotonic_ns()+900*10**9)
                f,m=case.fixture(ordinal,**options);reports[name]=case.run_case(f,m,ordinal);bindings[name]=case.replay._meta
            finally:case.doCleanups()
    finally:cls.tearDownClass()
    root=Path(__file__).resolve().parents[4]
    print(json.dumps(dict(data_kind='SOFTWARE_DETERMINISTIC_ARENA_NODE_AND_TINY_ORIGINAL_RAW_ONLY',
        expected_rate_mapper_explicitly_substituted=True,software_rate_events_per_second=6,
        constructed_native_observations=True,approved_rate_research_sources_generated=False,research_measurements=0,stand_commands=0,
        operational_window_started=False,execution_authority=False,phase18_authority=False,
        implementation_sha256=hashlib.sha256((root/'tools/stage18_pilot_arena_v1.py').read_bytes()).hexdigest(),
        replay_bindings=bindings,reports=reports),indent=2,sort_keys=True))


if __name__=='__main__':main()
