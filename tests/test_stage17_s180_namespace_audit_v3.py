"""Only exact separately reviewed failed consumption leaves the blocking set."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_namespace_audit_v3 as audit


class RecoveredCollisionTests(unittest.TestCase):
    def setUp(self):
        self.row=dict(path='/evidence/ledger/known.json',size_bytes=12,sha256='a'*64,
            matched=['identity_family:CPU-PREFETCH-V5-D310-S180-1'])
        self.review=dict(old_attempted_family_preserved=True,reviewed_consumption_bindings=[{
            k:self.row[k] for k in ('path','size_bytes','sha256')}])

    def test_exact_failed_consumption_remains_visible_with_zero_credit(self):
        result=dict(matches=[self.row]);audit.classify_recovered_matches(result,[self.review])
        self.assertEqual(result['matches'],[])
        self.assertEqual(result['retained_failed_consumption_matches'][0]['matched'],self.row['matched'])
        self.assertEqual(result['retained_failed_consumption_matches'][0]['scientific_credit'],0)
        self.assertFalse(result['retained_failed_consumption_matches'][0]['global_unused_claim'])

    def test_unknown_or_changed_path_size_hash_remains_blocking(self):
        for key,value in [('path','/evidence/other.json'),('size_bytes',13),('sha256','b'*64)]:
            row={**self.row,key:value};result=dict(matches=[row])
            audit.classify_recovered_matches(result,[self.review])
            self.assertEqual(result['matches'],[row]);self.assertEqual(result['retained_failed_consumption_matches'],[])

    def test_unreviewed_or_empty_original_cannot_clear_a_collision(self):
        for review in ([],[dict(self.review,old_attempted_family_preserved=False)]):
            result=dict(matches=[copy.deepcopy(self.row)])
            audit.classify_recovered_matches(result,review)
            self.assertEqual(result['matches'],[self.row])


if __name__=='__main__':unittest.main()
