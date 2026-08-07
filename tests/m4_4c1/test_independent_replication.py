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
 def test_lock_and_overlap(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4c1_verify_locks.py'),'--root',str(ROOT)],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stderr+p.stdout)
  overlap=list(csv.DictReader((ROOT/'reports/m4_4c1_overlap_audit.csv').open()));self.assertTrue(overlap);self.assertTrue(all(int(x['overlap_count'])==0 for x in overlap))
 def test_missing_frozen_coefficients_blocks_prediction_and_mapping(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4c1_freeze_predictions.py'),'--root',str(ROOT)],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertIn('expected 2e8322e8',p.stderr+p.stdout)
  self.assertFalse((ROOT/'artifacts/m4_4c1/prediction_lock.json').exists());self.assertFalse((ROOT/'artifacts/m4_4c1/replication_mapping.csv').exists())
 def test_explicit_api(self):
  self.assertEqual(select_candidate_from_scores(np.array([3.,2.,1.,4.])),2);self.assertEqual(evaluate_selected_candidate('x',2,np.array([.5,.6,.4,.7])).selected_candidate_id,2)
 def test_preabc_legal_cec_and_negative_fixture(self):
  manifest=[json.loads(x) for x in (ROOT/'artifacts/m4_4c1/replication_manifest.jsonl').read_text().splitlines()];self.assertEqual(len(manifest),200);self.assertTrue(all(c['legal_extraction'] and c['cec'] for g in manifest for c in g['candidates']))
  self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
if __name__=='__main__':unittest.main()
