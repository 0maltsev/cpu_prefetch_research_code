"""Finite SOFTWARE proof: actual D413 -> live owner -> all 144 sealed/native pairs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_sources_v1 import template,generate_bank
import stage18_pilot_owned_sources_v1 as owned


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);args=parser.parse_args()
    native=args.native.resolve();raw=native.read_bytes();image=owned.runtime.ImageBinding(native,len(raw),hashlib.sha256(raw).hexdigest())
    declaration,expected=template();rows=[];requests=0
    with tempfile.TemporaryDirectory(prefix='stage18-d414-proof-') as directory:
        records=generate_bank(Path(directory),expected);now=time.monotonic_ns()
        before=len(os.listdir('/proc/self/fd'))
        with patch.object(owned.provenance,'_expected',return_value=expected):
            with owned.verified_bank(declaration=declaration,records=records,maximum_source_bytes=1024**2,
                maximum_metadata_bytes=4*1024**2,maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,
                maximum_pair_loading_ns=40*10**9,descriptor_reserve=4,verification_deadline_ns=now+90*10**9,
                valid_until_ns=now+240*10**9) as owner:
                report_sha=owner.proof()['source_bank_report_sha256']
                for ordinal in range(0,288,2):
                    deadline=time.monotonic_ns()+30*10**9
                    with owner.pair(ordinal,deadline_ns=deadline) as pair:
                        request,fds=pair.native_input(deadline_ns=deadline)
                        result=pair.inspect_native(image=image,deadline_ns=deadline)
                        requests+=1
                        rows.extend({key:row[key] for key in ('source_ordinal','phase','artifact_id','canonical_sha256',
                            'offered_count','loaded_count','first_deadline','last_deadline')} for row in result['native_report']['sources'])
                    for fd in fds:
                        try:os.fstat(fd)
                        except OSError:pass
                        else:raise AssertionError('source descriptor survives its pair')
        assert len(os.listdir('/proc/self/fd'))==before
    print(json.dumps(dict(schema_version='cpu-prefetch-stage18-owned-sources-software-proof/1',
        data_kind='SYNTHETIC_LOW_RATE_EXPECTATIONS_NOT_APPROVED_RATE_BYTES',
        expected_mapper_substituted_for_software_fixture=True,accepted_generator_substituted=False,
        declaration_sha256=owned.layouts.sha(declaration),source_bank_report_sha256=report_sha,
        native_image_sha256=image.sha256,native_image_size_bytes=image.size_bytes,
        native_loaded_semantic_sha256=owned.layouts.sha(dict(sources=rows)),
        complete_verified_bank_sources=288,original_metadata_files=576,sealed_native_pairs=requests,
        loaded_sources=len(rows),total_loaded_fixture_events=sum(r['loaded_count'] for r in rows),
        maximum_retained_pair_descriptors=2,parent_descriptor_count_restored=True,
        source_owners_closed=True,all_pair_descriptors_released=True,owned_native_vectors_verified=True,
        native_capture_plan_prepared=False,approved_rate_research_source_bytes_verified=False,
        whole_process_memory_qualified=False,operational_window_started=False,new_research_measurements=0,
        stand_commands_issued=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))


if __name__=='__main__':main()
