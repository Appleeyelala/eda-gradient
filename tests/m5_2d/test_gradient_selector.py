import csv,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2]
class T(unittest.TestCase):
 def test_reproduction_and_oof(self):
  r=list(csv.DictReader(open(R/'reports/m5_2d_predictor_reproduction.csv')));self.assertEqual(len(r),160);self.assertLessEqual(max(float(x['absolute_error']) for x in r),1e-12)
 def test_corner_and_gradient(self):
  c=list(csv.DictReader(open(R/'reports/m5_2d_corner_scores.csv')));g=list(csv.DictReader(open(R/'reports/m5_2d_gradient_checks.csv')));self.assertEqual(len(c),160);self.assertEqual(len(g),40);self.assertLess(max(float(x['absolute_error']) for x in g),1e-5)
 def test_gradient_recovers_predictor(self):
  r=list(csv.DictReader(open(R/'reports/m5_2d_gradient_decisions.csv')));self.assertEqual(len(r),40);self.assertTrue(all(x['gradient_recovers_predictor']=='True' for x in r));self.assertTrue(all(x['gradient_recovers_corner']=='True' for x in r))
 def test_summary_and_integrity(self):
  s={x['method']:x for x in csv.DictReader(open(R/'reports/m5_2d_method_summary.csv'))};self.assertAlmostEqual(float(s['gradient']['mean_regret']),float(s['predictor']['mean_regret']));self.assertLess(float(s['gradient']['mean_regret']),float(s['proxy']['mean_regret']));self.assertTrue(all(x['passed']=='True' for x in csv.DictReader(open(R/'reports/m5_2d_input_integrity.csv'))))
if __name__=='__main__':unittest.main()
