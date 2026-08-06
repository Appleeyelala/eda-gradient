import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class CalibrationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with (ROOT/'reports/m3_5_model_comparison.csv').open() as f:cls.models={r['model']:r for r in csv.DictReader(f)}
  with (ROOT/'reports/m3_5_calibrated_predictions.csv').open() as f:cls.pred=list(csv.DictReader(f))
 def test_group_cv_and_ridge_improvement(self):
  self.assertEqual(self.models['ridge']['group_cv_folds'],'5');self.assertLess(float(self.models['ridge']['mean_regret']),float(self.models['affine']['mean_regret']))
 def test_prediction_schema(self):
  self.assertEqual(len(self.pred),300);self.assertTrue(all('pred_ridge' in r and 'group_id' in r for r in self.pred))
 def test_counterexample_and_negative_cec(self):
  x={r['topology_id']:r for r in self.pred};self.assertLess(float(x['g001_c00']['proxy_action_area']),float(x['g001_c01']['proxy_action_area']))
  d=json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text());self.assertFalse(d['equivalent'])
if __name__=='__main__':unittest.main()
