"""Finite SOFTWARE fixture only; reports persist, temporary fixture bytes do not."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
sys.path[:0]=[str(Path(__file__).resolve().parents[4]/'tools'),str(Path(__file__).resolve().parents[4]/'tests')]
import test_stage18_pilot_raw_phase_v1 as fixture
p=fixture.phase
ROOT=Path(__file__).resolve().parents[4]


def run(tiny):
    with tempfile.TemporaryDirectory(prefix='d419-proof-software-') as directory:
        root=Path(directory);bank_root=root/'bank';bank_root.mkdir();raw_root=root/'raw';raw_root.mkdir()
        declaration,expected,records=fixture.fixture(bank_root,tiny=tiny)
        population=p.tail.compile_population(declaration,deadline_ns=fixture.deadline())
        context,owner=fixture.bank(declaration,expected,records);reports={}
        try:
            if tiny:
                cases=[('empty',next(c['execution_ordinal'] for c in declaration['captures']
                    if Path(records[c['native_phase_windows'][1]['source_ordinal']]['binary']['path']).stat().st_size==0),'MEASUREMENT',())]
            else:
                long=next(c['execution_ordinal'] for c in declaration['captures'] if c['measurement_ns']==200*10**9)
                cases=[('full_and_drain',0,'MEASUREMENT',(1,)),('warmup_full',0,'WARMUP',(1,)),('long_window',long,'MEASUREMENT',())]
            for name,ordinal,kind,full in cases:
                data=fixture.make_raw(raw_root,declaration,records,ordinal,kind=kind,full=full)
                with tempfile.NamedTemporaryFile('w+b',dir=raw_root,delete=False) as output,owner.pair_for_capture(ordinal,deadline_ns=fixture.deadline()) as pair:
                    report=p.validate_phase(raw_root,declaration=declaration,population=population,owner=owner,pair=pair,
                        execution_ordinal=ordinal,phase=kind,observation=data['observation'],record_order=data['order'],payloads=data['payload'],
                        maximum_record_count=2,maximum_schedule_payload_bytes=1024**2,candidate=output,deadline_ns=pair.deadline_ns)
                    output.seek(0);assert hashlib.sha256(output.read()).hexdigest()==report['reconciliation']['joined_sha256']
                    reports[name]=report
        finally:context.__exit__(None,None,None)
        return reports


def main():
    proof=dict(data_kind='SOFTWARE_ORIGINAL_GENERATOR_TINY_RATE_AND_CONSTRUCTED_RAW_ONLY',
        accepted_generator_used=True,expected_rate_mapper_explicitly_substituted=True,
        software_rates_events_per_second=['6','0.01'],approved_rate_research_sources_generated=False,
        research_measurements=0,stand_commands=0,operational_window_started=False,execution_authority=False,phase18_authority=False,
        implementation_sha256=hashlib.sha256((ROOT/'tools/stage18_pilot_raw_phase_v1.py').read_bytes()).hexdigest(),
        reports={**run(False),**run(True)})
    print(json.dumps(proof,indent=2,sort_keys=True))


if __name__=='__main__':main()
