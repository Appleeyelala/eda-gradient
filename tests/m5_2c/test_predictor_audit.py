import csv,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2]
class T(unittest.TestCase):
 def test_oof_complete(self):
  r=list(csv.DictReader(open(R/'reports/m5_2c_oof_group_decisions.csv')));self.assertEqual(len(r),280)
  for c in {x['config'] for x in r}:self.assertEqual(len({x['group_id'] for x in r if x['config']==c}),40)
 def test_primary_and_proxy(self):
  r={x['config']:x for x in csv.DictReader(open(R/'reports/m5_2c_method_summary.csv'))};self.assertLess(float(r['absolute_proxy_wl']['mean_regret']),float(r['absolute_proxy_only']['mean_regret']));self.assertGreater(int(r['absolute_proxy_wl']['net_corrections']),0)
 def test_train_only_filter_and_alpha(self):
  r=list(csv.DictReader(open(R/'reports/m5_2c_fold_feature_filters.csv')));self.assertTrue(r);self.assertEqual({x['outer_fold'] for x in r},{'0','1','2','3','4'});i=list(csv.DictReader(open(R/'reports/m5_2c_inner_cv.csv')));self.assertEqual(sum(x['selected']=='True' for x in i),35)
 def test_no_leakage_and_stability(self):
  r=list(csv.DictReader(open(R/'reports/m5_2c_input_integrity.csv')));self.assertTrue(all(x['passed']=='True' for x in r));s=list(csv.DictReader(open(R/'reports/m5_2c_numerical_stability.csv')));self.assertTrue(all(x['nan_inf']=='0' for x in s))
 def test_bootstrap_and_unseen(self):
  b=list(csv.DictReader(open(R/'reports/m5_2c_bootstrap.csv')));self.assertEqual(len(b),7);u=list(csv.DictReader(open(R/'reports/m5_2c_unseen_motif_audit.csv')));self.assertEqual(len(u),35)
if __name__=='__main__':unittest.main()
