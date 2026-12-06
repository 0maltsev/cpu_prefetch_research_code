"""Original constructed control files and tiny SOFTWARE source bank only."""
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[4]/'tools'),str(Path(__file__).resolve().parents[4]/'tests')]
import test_stage18_pilot_controls_v1 as tests


def main():
    cls=tests.ControlsTests;cls.setUpClass();reports={}
    try:
        long=next(c['execution_ordinal'] for c in cls.declaration['captures'] if c['measurement_ns']==200*10**9)
        h1=next(c['execution_ordinal'] for c in cls.declaration['captures'] if c['requested_hardware_state']=='H1')
        for name,ordinal in [('h0',0),('h1',h1),('long_window',long)]:
            case=cls('test_all54_observations_hardware_mappings_and_cleanup_are_checked');case.setUp()
            try:
                if ordinal:case.f=tests.fixture(case.root,cls.declaration,cls.records,ordinal)
                if name=='h1':
                    for group in case.f.control['controls']:
                        group['hardware']['requested_state']=1
                        for cpu in group['hardware']['cpus']:cpu.update(raw_bytes=list((15).to_bytes(8,'little')),observed_value=15,expected_value=15)
                reports[name]=case.run_case(ordinal)
            finally:case.doCleanups()
    finally:cls.tearDownClass()
    root=Path(__file__).resolve().parents[4]
    print(json.dumps(dict(data_kind='SOFTWARE_ORIGINAL_CONTROL_FILES_AND_TINY_SOURCE_BANK_ONLY',
        expected_rate_mapper_explicitly_substituted=True,software_rate_events_per_second=6,constructed_native_observations=True,
        approved_rate_research_sources_generated=False,research_measurements=0,stand_commands=0,operational_window_started=False,
        execution_authority=False,phase18_authority=False,
        implementation_sha256=hashlib.sha256((root/'tools/stage18_pilot_controls_v1.py').read_bytes()).hexdigest(),reports=reports),indent=2,sort_keys=True))


if __name__=='__main__':main()
