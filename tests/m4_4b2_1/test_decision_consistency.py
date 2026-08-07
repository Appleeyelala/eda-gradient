import csv,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b2_1_consistency_audit import encode,decode,EPS
class DecisionConsistency(unittest.TestCase):
 def test_encode_decode_all_corners(self):
  for a in (0,1):
   for b in (0,1):self.assertEqual(decode(encode(a,b)),(a,b))
  for i in range(4):self.assertEqual(encode(*decode(i)),i)
 def test_corner_scores_and_joins(self):
  rows=list(csv.DictReader((ROOT/'reports/m4_4b2_1_corner_scores.csv').open()));self.assertEqual(len(rows),1000)
  self.assertTrue(all(float(x['hard_vs_one_hot_abs_error'])<=EPS for x in rows));self.assertTrue(all(x['candidate_id'].endswith(f"c{int(x['joint_candidate_id'])//2}{int(x['joint_candidate_id'])%2}") for x in rows))
 def test_recovery_references_are_explicit(self):
  rows=list(csv.DictReader((ROOT/'reports/m4_4b2_1_decisions.csv').open()));self.assertEqual(len(rows),250)
  self.assertTrue(all(x['gradient_hardened_vs_ridge_hard_greedy_exact_same_candidate']=='True' for x in rows));self.assertTrue(all(x['ridge_hard_greedy_vs_proxy_exact_same_candidate']=='True' for x in rows))
 def test_regret_and_original_difference(self):
  rows=list(csv.DictReader((ROOT/'reports/m4_4b2_1_original_vs_corrected.csv').open()));self.assertEqual(len(rows),250);self.assertTrue(all(x['choice_changed']=='True' for x in rows))
  decisions=list(csv.DictReader((ROOT/'reports/m4_4b2_1_decisions.csv').open()))
  self.assertTrue(all(abs(float(x['regret_gradient_hardened_candidate'])-(float(x['abc_area_gradient_hardened_candidate'])-float(x['abc_min'])))<=EPS for x in decisions))
  failures=list(csv.DictReader((ROOT/'reports/m4_4b2_1_invariant_failures.csv').open()));self.assertEqual(failures[0]['invariant'],'none')
 def test_final_labels_not_model_inputs_and_cec(self):
  rows=list(csv.DictReader((ROOT/'artifacts/m4_4b1/final_test_mapping.csv').open()));self.assertEqual(len(rows),400);self.assertTrue(all(x['cec']=='True' and x['legal_extraction']=='True' for x in rows))
  self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
if __name__=='__main__':unittest.main()
