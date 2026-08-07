import csv,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Audit(unittest.TestCase):
 def test_margin(self):
  r=list(csv.DictReader(open(ROOT/'reports/m4_4a_group_informativeness.csv')));self.assertEqual(len(r),50);self.assertTrue(all(float(x['relative_margin'])>=0 for x in r))
 def test_repeat(self):
  r=list(csv.DictReader(open(ROOT/'reports/m4_4a_mapping_repeatability.csv')));self.assertEqual(len(r),200);self.assertTrue(all(float(x['max_minus_min'])==0 for x in r))
