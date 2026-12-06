"""The exact D385 retained prefix is reviewable; unknown collisions still block."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage17_s180_namespace_audit_v4 as audit


class RetainedTests(unittest.TestCase):
    def test_new_review_is_bound_to_actual_179_capture_stop_and_full_ledger_tip(self):
        raw=(ROOT/audit.EIGHTH_HISTORY).read_bytes();history=json.loads(raw)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),audit.EIGHTH_HISTORY_SHA)
        self.assertEqual(history['family'],audit.EIGHTH_PLAN_SHA)
        self.assertEqual(history['programme']['ledger_tip'],audit.EIGHTH_TIP)
        self.assertEqual(history['programme']['family_record_binding'],audit.EIGHTH_RECORD)
        self.assertEqual(len(history['programme']['archive_epochs']),179*8)
        self.assertFalse(history['execution_authority'])
        self.assertEqual(history['measurements_added'],0)

    def test_only_exact_reviewed_consumption_leaves_blocking_matches_with_zero_credit(self):
        row=dict(path='/retained/checkpoint.json',size_bytes=17,sha256='a'*64,matched=['source-identity'])
        review=dict(old_attempted_family_preserved=True,reviewed_consumption_bindings=[{
            key:row[key] for key in ('path','size_bytes','sha256')}])
        result=dict(matches=[copy.deepcopy(row)])
        audit.classify_recovered_matches(result,[review])
        self.assertEqual(result['matches'],[])
        self.assertEqual(result['retained_failed_consumption_matches'][0]['scientific_credit'],0)
        for key,value in (('path','/unknown'),('size_bytes',18),('sha256','b'*64)):
            changed=dict(row,**{key:value});result=dict(matches=[changed])
            audit.classify_recovered_matches(result,[review])
            self.assertEqual(result['matches'],[changed])


if __name__=='__main__':unittest.main()
