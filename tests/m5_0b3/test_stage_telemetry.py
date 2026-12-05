import csv,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2]
class T(unittest.TestCase):
 def test_b2_equivalence(self):
  x=list(csv.DictReader(open(R/'reports/m5_0b3_b2_equivalence.csv')));self.assertEqual(len(x),160);self.assertTrue(all(a['area_equal']=='True' and a['mapped_cells_equal']=='True' and a['mapped_cec']=='True' for a in x))
 def test_survival(self):
  x=list(csv.DictReader(open(R/'reports/m5_0b3_survival_analysis.csv')));self.assertEqual(len(x),40);self.assertEqual(sum(int(a['s3_unique'])>1 for a in x),40);self.assertEqual(sum(float(a['area_spread'])>0 for a in x),24)
if __name__=='__main__':unittest.main()
