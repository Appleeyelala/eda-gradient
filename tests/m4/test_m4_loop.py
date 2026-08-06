import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class M4Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.eg=json.loads((ROOT/'artifacts/m4/egraphs/g000.json').read_text())
  with (ROOT/'reports/m4_eg_selector_runs.csv').open() as f:cls.runs=list(csv.DictReader(f))
  with (ROOT/'reports/m4_eg_predictor_metrics.csv').open() as f:cls.metrics=list(csv.DictReader(f))
  cls.fd=json.loads((ROOT/'reports/m4_eg_finite_difference.json').read_text())
 def test_eclass_alternatives_and_acyclic(self):
  self.assertTrue(self.eg['acyclic']);self.assertGreaterEqual(len(self.eg['enodes']),2);self.assertTrue(all(x['candidate_root'] for x in self.eg['enodes'] if x['eclass_id']==self.eg['root_eclass']))
 def test_legal_cec_and_selector(self):
  self.assertEqual(len(self.runs),50);self.assertTrue(all(x['legal_extraction']=='True' and x['cec']=='True' for x in self.runs))
 def test_gradient_finite_difference(self): self.assertLess(self.fd[0]['absolute_error'],1e-6)
 def test_predictor_baselines(self):
  methods={x['method']:x for x in self.metrics};self.assertIn('gradient_predictor',methods);self.assertGreaterEqual(float(methods['gradient_predictor']['recovery']),0.0)
 def test_negative_cec(self):
  d=json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text());self.assertFalse(d['equivalent'])
if __name__=='__main__':unittest.main()
