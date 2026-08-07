import csv,json,subprocess,sys,unittest
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class FrozenEvaluation(unittest.TestCase):
 def test_lock_remains_valid_after_authorized_final_unlock(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4b1_verify_lock.py'),'--root',str(ROOT)],capture_output=True,text=True);self.assertEqual(p.returncode,0);self.assertIn('e6a6cca1',p.stdout);self.assertTrue((ROOT/'artifacts/m4_4b1/final_test_mapping.csv').exists())
 def test_final_guard_requires_freeze(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4b1_map_split.py'),'--root',str(ROOT),'--split','final_test'],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertIn('locked',p.stderr+p.stdout)
 def test_validation_has_no_selection_search(self):
  c=json.loads((ROOT/'configs/m4_4b2_frozen_eval.json').read_text());self.assertIn('Pre-selected',c['validation_selection_rule']);self.assertEqual(c['ridge_alpha'],1.0);self.assertEqual(c['seeds'],[0,1,2])
 def test_real_abc_and_tie_metrics(self):
  rows=list(csv.DictReader((ROOT/'reports/m4_4b2_validation_results.csv').open()));self.assertTrue(rows);self.assertTrue(all(float(x['mean_abc_regret'])>=0 for x in rows));self.assertTrue(all(0<=float(x['tie_aware_recovery'])<=1 for x in rows))
 def test_negative_fixture_unchanged(self):
  self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
 def test_final_target_permutation_does_not_change_prediction(self):
  sys.path.insert(0,str(ROOT/'scripts'));from m4_4b2_frozen_evaluation import fit_predict,load
  train=load(ROOT,'development');final=load(ROOT,'final_test');features=['proxy_action_area','inversion_edges','depth']
  p1,_=fit_predict(train,final,features,'absolute',1.0);mut=[dict(x) for x in final]
  for i,x in enumerate(mut):x['abc']=final[-1-i]['abc']
  p2,_=fit_predict(train,mut,features,'absolute',1.0);self.assertTrue(np.allclose(p1,p2))
 def test_final_retrain_hash_and_cec(self):
  r=json.loads((ROOT/'artifacts/m4_4b2/final_retrain_model.json').read_text());self.assertEqual(r['retrain_splits'],['development','locked_validation']);rows=list(csv.DictReader((ROOT/'artifacts/m4_4b1/final_test_mapping.csv').open()));self.assertEqual(len(rows),400);self.assertTrue(all(x['cec']=='True' and x['legal_extraction']=='True' for x in rows))
if __name__=='__main__':unittest.main()
