import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class AlignmentTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with (ROOT/'reports/m3_3_consistency_matrix.csv').open() as f: cls.matrix=list(csv.DictReader(f))
  with (ROOT/'reports/m3_3_action_comparison.csv').open() as f: cls.rows=list(csv.DictReader(f))
 def test_corrected_counterexample_areas(self):
  self.assertEqual([float(x['m0_area']) for x in self.matrix],[.31,.35]);self.assertTrue(all(x['m0_m1_equal']=='True' for x in self.matrix))
 def test_selected_action_costs_align(self):
  direct=[x for x in self.rows if x['same_match']=='True' and x['match_id']!='m34']
  self.assertTrue(direct);self.assertTrue(all(x['same_local_cost']=='True' for x in direct))
 def test_negative_cec_artifact(self):
  d=json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text());self.assertFalse(d['equivalent'])
if __name__=='__main__':unittest.main()
