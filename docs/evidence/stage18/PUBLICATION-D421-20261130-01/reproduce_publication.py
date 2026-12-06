"""Constructed native phase publications and original tiny-rate source bodies."""
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[4]/'tools'),str(Path(__file__).resolve().parents[4]/'tests')]
import test_stage18_pilot_publication_v1 as tests


def main():
    cls=tests.PublicationTests;cls.setUpClass();reports={}
    try:
        long=next(c['execution_ordinal'] for c in cls.declaration['captures'] if c['measurement_ns']==200*10**9)
        for name,ordinal,options in [('warmup_full',0,dict(warmup_full=True)),('measurement_full',0,dict(measurement_full=True)),('long_window',long,{})]:
            case=cls('test_native_publication_derives_both_original_raw_phases_and_retains_partial_scope');case.setUp()
            try:
                f=case.fixture(ordinal=ordinal,**options);reports[name]=case.run_case(f,ordinal=ordinal)
            finally:case.doCleanups()
    finally:cls.tearDownClass()
    root=Path(__file__).resolve().parents[4]
    print(json.dumps(dict(data_kind='SOFTWARE_NATIVE_PHASE_PUBLICATIONS_AND_TINY_ORIGINAL_RAW_ONLY',
        expected_rate_mapper_explicitly_substituted=True,software_rate_events_per_second=6,
        constructed_native_observations=True,approved_rate_research_sources_generated=False,
        research_measurements=0,stand_commands=0,operational_window_started=False,execution_authority=False,phase18_authority=False,
        implementation_sha256=hashlib.sha256((root/'tools/stage18_pilot_publication_v1.py').read_bytes()).hexdigest(),reports=reports),indent=2,sort_keys=True))


if __name__=='__main__':main()
