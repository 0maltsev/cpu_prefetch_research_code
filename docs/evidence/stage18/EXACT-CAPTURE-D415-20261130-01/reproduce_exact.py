"""SOFTWARE exact-count proof; no approved-rate sources or measurements."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_exact_v1 import fixture,requested,generate_bank,deadline
import stage18_pilot_exact_v1 as exact


def raw_bytes(report):
    return sum(sum(p['raw'].values()) for row in report['captures'] if row['expected_layout'] is not None
               for p in row['expected_layout']['workers']['phases'])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);args=parser.parse_args()
    path=args.native.resolve();raw=path.read_bytes();image=exact.owned.runtime.ImageBinding(path,len(raw),hashlib.sha256(raw).hexdigest())
    declaration,expected=fixture();requests=requested(declaration);now=time.monotonic_ns()
    with tempfile.TemporaryDirectory(prefix='stage18-d415-proof-') as directory:
        records=generate_bank(Path(directory),expected)
        with patch.object(exact.owned.provenance,'_expected',return_value=expected):
            with exact.owned.verified_bank(declaration=declaration,records=records,maximum_source_bytes=1024**2,
                maximum_metadata_bytes=4*1024**2,maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,
                maximum_pair_loading_ns=180*10**9,descriptor_reserve=4,verification_deadline_ns=now+90*10**9,
                valid_until_ns=now+600*10**9) as owner:
                kwargs=dict(declaration=declaration,**requests)
                tight=exact.describe(owner=owner,**kwargs,capacity_policy='TIGHT_EXACT_COUNTS_V1',image=image,deadline_ns=deadline())['report']
                preserved=exact.describe(owner=owner,**kwargs,capacity_policy='PRESERVE_REQUESTED_BOUNDS',image=image,deadline_ns=deadline())['report']
                with owner.pair(0,deadline_ns=deadline()) as pair:
                    templates=exact.prepare_pair_templates(owner=owner,pair=pair,**kwargs,
                        capacity_policy='TIGHT_EXACT_COUNTS_V1',image=image,deadline_ns=pair.deadline_ns)['native_report']
    print(json.dumps(dict(schema_version='cpu-prefetch-stage18-exact-capture-software-proof/1',
        data_kind='SYNTHETIC_TWO_EVENTS_PER_SECOND_EXPECTATIONS_NOT_RESEARCH',
        expected_mapper_substituted_for_software_fixture=True,accepted_generator_substituted=False,
        declaration_sha256=exact.layouts.sha(declaration),native_image_sha256=image.sha256,native_image_size_bytes=image.size_bytes,
        retained_captures=len(tight['captures']),shared_contexts=len(tight['contexts']),source_bindings=288,
        native_compatible_captures=tight['native_compatible_captures'],all_captures_native_compatible=tight['all_captures_native_compatible'],
        source_bound_templates=len(templates['captures']),synthetic_original_events=sum(r['offered_count'] for r in records),
        synthetic_preserved_logical_raw_bytes=raw_bytes(preserved),synthetic_tight_logical_raw_bytes=raw_bytes(tight),
        exact_layout_semantic_sha256=exact.layouts.sha(dict(captures=tight['captures'],contexts=tight['contexts'])),
        template_semantic_sha256=exact.layouts.sha(dict(captures=templates['captures'])),
        approved_rate_research_source_bytes_verified=False,native_capture_ready=False,
        resource_admission_performed=False,operational_window_started=False,new_research_measurements=0,
        stand_commands_issued=False,execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))


if __name__=='__main__':main()
