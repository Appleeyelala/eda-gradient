import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class M34Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with (ROOT/'reports/m3_4_candidate_metrics.csv').open() as f: cls.c=list(csv.DictReader(f))
  with (ROOT/'reports/m3_4_group_summary.csv').open() as f: cls.g=list(csv.DictReader(f))
 def test_proxy_and_abc_fields(self):
  self.assertEqual(len(self.c),300)
  self.assertTrue(all(x['proxy_action_area'] and x['abc_mapped_area'] and x['cec']=='True' for x in self.c))
 def test_regret(self):
  for x in self.g:self.assertGreaterEqual(float(x['abc_regret']),-1e-9)
 def test_counterexample_stable(self):
  c={x['topology_id']:x for x in self.c};self.assertLess(float(c['g001_c00']['proxy_action_area']),float(c['g001_c01']['proxy_action_area']))
  self.assertGreater(float(c['g001_c00']['abc_mapped_area']),float(c['g001_c01']['abc_mapped_area']))
 def test_negative_cec(self):
  d=json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text());self.assertFalse(d['equivalent'])
if __name__=='__main__':unittest.main()
