import csv,unittest
from pathlib import Path
from scripts.m4_3b_target_audit import load,SETS
ROOT=Path(__file__).resolve().parents[2]
class TargetAudit(unittest.TestCase):
 @classmethod
 def setUpClass(c):
  c.rows=load(ROOT);c.summary=list(csv.DictReader(open(ROOT/'reports/m4_3b_objective_summary.csv')))
 def test_corrected_counts(self):self.assertTrue(all(0<=r['f']['cut_count']<1e12 for r in self.rows))
 def test_duplicate_proxy(self):
  import numpy as np
  a=np.array([r['f']['proxy_action_area'] for r in self.rows]);b=np.array([r['f']['hardened_proxy_area'] for r in self.rows])
  self.assertTrue(np.allclose(a,b,rtol=0,atol=1e-12))
 def test_all_targets_and_features(self):self.assertGreaterEqual(len(self.summary),16);self.assertTrue(all(float(x['num_nonfinite'])==0 for x in self.summary))
 def test_abc_unchanged(self):self.assertTrue(all(r['cec'] for r in self.rows))
if __name__=='__main__':unittest.main()
