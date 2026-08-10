import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Audit(unittest.TestCase):
 def test_lock_and_no_abc_acceptance(self):
  x=json.loads((ROOT/'artifacts/m5_0a/benchmark_lock.json').read_text());self.assertEqual(x['state'],'frozen_pre_abc');self.assertFalse(x['abc_read_during_acceptance'])
 def test_stage_join_and_strash_collapse(self):
  r=list(csv.DictReader((ROOT/'reports/m5_0a_stage_metrics.csv').open()));self.assertEqual(len(r),160);self.assertTrue(all(x['cec']=='True' and x['s3_stats']!='unavailable' for x in r));c=list(csv.DictReader((ROOT/'reports/m5_0a_collapse_analysis.csv').open()));self.assertEqual(len(c),40);self.assertTrue(all(x['earliest_collapse_stage']=='strash collapse' for x in c))
 def test_zero_spread_retained(self):
  r=list(csv.DictReader((ROOT/'reports/m5_0a_group_summary.csv').open()));self.assertEqual(len(r),40);self.assertTrue(all(float(x['abc_area_spread'])==0 for x in r))
if __name__=='__main__':unittest.main()
