import csv, json, subprocess, sys, unittest
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b2_evaluation_api import evaluate_selected_candidate, select_candidate_from_scores


class IndependentReplication(unittest.TestCase):
 def test_frozen_config(self):
  c=json.loads((ROOT/'configs/m4_4c1_replication.json').read_text()); f=json.loads((ROOT/'artifacts/m4_4b2/model_freeze.json').read_text())
  self.assertEqual(c['groups'],200);self.assertEqual(c['candidates_per_group'],4);self.assertEqual(c['frozen_b2']['feature_columns'],['proxy_action_area','inversion_edges','depth']);self.assertEqual(f['alpha'],c['frozen_b2']['ridge_alpha'])
 def test_lock_overlap_and_prediction_freeze(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4c1_verify_locks.py'),'--root',str(ROOT),'--require-predictions'],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stderr+p.stdout)
  overlap=list(csv.DictReader((ROOT/'reports/m4_4c1_overlap_audit.csv').open()));self.assertTrue(overlap);self.assertTrue(all(int(x['overlap_count'])==0 for x in overlap))
  lock=json.loads((ROOT/'artifacts/m4_4c1/prediction_lock.json').read_text());self.assertFalse(lock['abc_labels_read'])
 def test_prediction_is_label_independent_and_explicit_api(self):
  rows=list(csv.DictReader((ROOT/'artifacts/m4_4c1/frozen_predictions.csv').open()));self.assertEqual(len(rows),800);self.assertTrue(all(abs(float(x['ridge_hard_score'])-float(x['soft_one_hot_corner_score']))<=1e-9 for x in rows))
  self.assertEqual(select_candidate_from_scores(np.array([3.,2.,1.,4.])),2);self.assertEqual(evaluate_selected_candidate('x',2,np.array([.5,.6,.4,.7])).selected_candidate_id,2)
 def test_results_joins_metrics_and_cec(self):
  mapped=list(csv.DictReader((ROOT/'artifacts/m4_4c1/replication_mapping.csv').open()));self.assertEqual(len(mapped),800);self.assertTrue(all(x['legal_extraction']=='True' and x['cec']=='True' for x in mapped))
  groups=list(csv.DictReader((ROOT/'reports/m4_4c1_group_results.csv').open()));self.assertTrue(groups);self.assertTrue(all(abs(float(x['regret'])-(float(x['selected_abc_area'])-float(x['minimum_abc_area'])))<=1e-9 for x in groups))
  self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
 def test_equal_candidate_invariant(self):
  rows=list(csv.DictReader((ROOT/'reports/m4_4c1_group_results.csv').open()));by={}
  for r in rows:by.setdefault(r['group_id'],[]).append(r)
  for g in by.values():
   proxy=next(x for x in g if x['method']=='proxy');ridge=next(x for x in g if x['method']=='ridge');gradient=next(x for x in g if x['method']=='gradient_seed_0')
   if proxy['selected_candidate_id']==ridge['selected_candidate_id']==gradient['selected_candidate_id']:
    self.assertEqual(proxy['selected_abc_area'],ridge['selected_abc_area']);self.assertEqual(proxy['regret'],gradient['regret'])
if __name__=='__main__':unittest.main()
