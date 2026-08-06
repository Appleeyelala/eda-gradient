import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class FactorizedTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.eg=json.loads((ROOT/'artifacts/m4_1/egraphs/g000.json').read_text())
  with (ROOT/'reports/m4_1_selector_runs.csv').open() as f:cls.r=list(csv.DictReader(f))
  with (ROOT/'reports/m4_1_gradient_checks.csv').open() as f:cls.gc=list(csv.DictReader(f))
 def test_two_internal_classes_and_four_extractions(self):
  self.assertEqual(len(self.eg['extraction_table']),4);self.assertEqual(len([x for x in self.eg['eclasses'] if not x['root']]),2)
 def test_gradient_checks(self): self.assertTrue(all(float(x['absolute_error'])<1e-5 for x in self.gc))
 def test_legal_and_cec(self): self.assertEqual(len(self.r),50);self.assertTrue(all(x['legal_extraction']=='True' and x['cec']=='True' for x in self.r))
 def test_independent_gradients(self): self.assertTrue(all(float(x['class_a_gradient_norm'])>=0 and float(x['class_b_gradient_norm'])>=0 for x in self.r))
 def test_negative_cec(self): self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
if __name__=='__main__':unittest.main()
