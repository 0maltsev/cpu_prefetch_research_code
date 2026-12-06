"""One original SOFTWARE capture; expanded family metadata, not1440 raw runs."""
import copy
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import test_stage18_pilot_family_v1 as tests


def main():
    cls=tests.FamilyTests;cls.setUpClass();reports={};f=tests.FamilyFixture(cls.declaration,cls.template)
    def run(frames,meta):
        return tests.family.validate_family(declaration=cls.declaration,frames=frames,native_result=meta,hardware_control=f.hardware,
            maximum_frame_bytes=1024**2,maximum_metadata_bytes=8*1024**2,maximum_metadata_nodes=100000,
            maximum_total_frame_bytes=128*1024**2,deadline_ns=tests.deadline())
    reports['complete_unresolved']=run(f.frames(),f.metadata)
    for name,full in [('stopped_full',True),('stopped_low',False)]:
        meta=copy.deepcopy(f.metadata);meta['status']='STOPPED';meta['whole_plots']=meta['whole_plots'][:1]
        seen={c['shared_context_ordinal'] for c in cls.declaration['captures'][:10]};meta['contexts']=[c for c in meta['contexts'] if c['shared_context_ordinal'] in seen]
        def frames():
            for i,frame in enumerate(f.frames(10)):
                if i==9:
                    frame['measurement_estimability_gate']='FAIL'
                    if full:frame['phase_counts'][1]['full']=1;frame['phase_counts'][1]['accepted']-=1
                yield frame
        reports[name]=run(frames(),meta)
    def warm():
        for i,frame in enumerate(f.frames()):
            if i==9:frame['phase_counts'][0]['full']=1;frame['phase_counts'][0]['accepted']-=1
            yield frame
    reports['warmup_full_only']=run(warm(),f.metadata)
    print(json.dumps(dict(data_kind='SOFTWARE_ONE_ORIGINAL_CAPTURE_AND_EXPANDED_FAMILY_METADATA_ONLY',
        actual_combined_capture_validation_successes=1,injected_original_guard_failure_rejected=cls.guard_fault_attempted,
        actual_1440_raw_validations_performed=False,matrix_frame_expansion_only=True,
        expected_rate_mapper_explicitly_substituted=True,software_rate_events_per_second=6,constructed_native_observations=True,
        approved_rate_research_sources_generated=False,research_measurements=0,stand_commands=0,operational_window_started=False,
        execution_authority=False,phase18_authority=False,original_software_frame=cls.template,reports=reports,
        implementation_sha256={name:hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest() for name in ('stage18_pilot_family_v1.py','stage18_pilot_capture_v1.py')}),indent=2,sort_keys=True))


if __name__=='__main__':main()
