"""Prove ID regressions detect the reviewed defect, in memory only."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_sources_v1 import SourceTests
import stage18_pilot_sources_v1 as sources


def without_id_bound(files,binding,schema):
    with files.open(binding) as stream:raw=stream.read(binding['size_bytes']+1)
    sources._structure(raw,files.deadline)
    return sources.original.metadata._metadata(raw,{k:binding[k] for k in ('artifact_id','size_bytes','sha256')},schema)


if __name__=='__main__':
    print('EXPECTED MUTANT FAILURE: only the D413 derivation-ID byte guard is removed in memory.',flush=True)
    suite=unittest.TestSuite([SourceTests('test_derivation_record_identity_uses_a_256_byte_bound')])
    with patch.object(sources._Files,'document',without_id_bound):result=unittest.TextTestRunner(verbosity=2).run(suite)
    assert not result.wasSuccessful() and len(result.failures)==2 and not result.errors
    print('PASS: the regression rejects the old acceptance of both ASCII 257-byte and UTF8 258-byte IDs.')
