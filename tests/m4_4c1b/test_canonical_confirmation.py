import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class C1B(unittest.TestCase):
 def test_canonical_and_prediction_lock(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4c1b_verify_locks.py'),'--root',str(ROOT),'--require-prediction'],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stderr+p.stdout)
  x=json.loads((ROOT/'artifacts/m4_4c1/prediction_lock.json').read_text());self.assertFalse(x['abc_labels_read']);self.assertEqual(x['canonical_hashes']['parameter_hash'][:8],'b48839bd')
 def test_predictions_and_explicit_invariants(self):
  r=list(csv.DictReader((ROOT/'artifacts/m4_4c1/frozen_predictions.csv').open()));self.assertEqual(len(r),800);self.assertTrue(all(abs(float(x['canonical_ridge_hard_score'])-float(x['soft_one_hot_corner_score']))<=1e-9 for x in r));self.assertTrue(all(x['gradient_vs_ridge_recovery_seed_0']=='True' for x in r))
 def test_mapping_results_and_negative_cec(self):
  m=list(csv.DictReader((ROOT/'artifacts/m4_4c1/replication_mapping.csv').open()));self.assertEqual(len(m),800);self.assertTrue(all(x['cec']=='True' and x['legal_extraction']=='True' for x in m));self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
  g=list(csv.DictReader((ROOT/'reports/m4_4c1b_group_results.csv').open()));self.assertTrue(all(abs(float(x['regret'])-(float(x['selected_abc_area'])-float(x['minimum_abc_area'])))<=1e-9 for x in g))
if __name__=='__main__':unittest.main()
