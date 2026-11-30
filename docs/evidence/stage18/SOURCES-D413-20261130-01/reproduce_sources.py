"""Finite low-rate SOFTWARE provenance proof; no approved-rate sources generated."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_sources_v1 import template,generate_bank,deadline
import stage18_pilot_sources_v1 as sources


def main():
    declaration,expected=template()
    with tempfile.TemporaryDirectory(prefix='stage18-d413-reproduce-') as directory:
        records=generate_bank(Path(directory),expected)
        # This is an explicit software fixture seam. The production mapper is
        # exercised separately without authoring its much larger research bank.
        with patch.object(sources,'_expected',return_value=expected):
            report=sources.verify_source_bank(declaration=declaration,records=records,
                maximum_source_bytes=1024**2,maximum_metadata_bytes=4*1024**2,deadline_ns=deadline())
        rows=[{k:r[k] for k in ('source_ordinal','block_id','phase','offered_count','schedule_sha256',
            'derivation_record_sha256','decoded_deadlines_sha256','source_artifact')} for r in report['sources']]
        print(json.dumps(dict(schema_version='cpu-prefetch-stage18-source-provenance-software-proof/1',
            data_kind='SYNTHETIC_LOW_RATE_EXPECTATIONS_NOT_APPROVED_RATE_BYTES',
            expected_mapper_substituted_for_software_fixture=True,accepted_generator_substituted=False,
            declaration_sha256=report['declaration_sha256'],source_count=report['source_count'],blocks=report['temporal_blocks'],
            semantic_bank_sha256=hashlib.sha256(sources.original.archive.canonical(rows)).hexdigest(),
            original_source_bytes=report['original_source_bytes'],original_metadata_bytes=report['original_metadata_bytes'],
            total_fixture_events=sum(r['offered_count'] for r in report['sources']),
            zero_counts_by_phase={phase:sum(r['offered_count']==0 and r['phase']==phase for r in report['sources']) for phase in ('warmup','measurement')},
            software_fixture_accepted_generation_verified=report['accepted_generation_verified'],
            approved_rate_research_source_bytes_verified=False,source_owner_created=False,
            research_sources_generated=False,new_research_measurements=0,stand_commands_issued=False,
            execution_authority=False,phase18_authority=False),sort_keys=True,indent=2))


if __name__=='__main__':main()
