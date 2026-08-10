import csv,unittest
from pathlib import Path
R=Path('/data/wushangge/eda-gradient-m3')
class T(unittest.TestCase):
 def test_counts(self):
  s=list(csv.DictReader(open(R/'reports/m5_0b2_mapping_status.csv')));self.assertEqual(len(s),160);self.assertTrue(all(x['mapped_cec']=='True' for x in s))
  g=list(csv.DictReader(open(R/'reports/m5_0b2_group_summary.csv')));self.assertEqual(len(g),40);self.assertEqual(sum(float(x['abc_area_spread'])>0 for x in g),24)
if __name__=='__main__':unittest.main()
