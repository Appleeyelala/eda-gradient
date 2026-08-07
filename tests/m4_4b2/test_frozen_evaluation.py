import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class FrozenEvaluation(unittest.TestCase):
 def test_lock_and_final_unmapped_before_unlock(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4b1_verify_lock.py'),'--root',str(ROOT)],capture_output=True,text=True);self.assertEqual(p.returncode,0);self.assertIn('e6a6cca1',p.stdout);self.assertFalse((ROOT/'artifacts/m4_4b1/final_test_mapping.csv').exists())
 def test_final_guard_requires_freeze(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4b1_map_split.py'),'--root',str(ROOT),'--split','final_test'],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertIn('locked',p.stderr+p.stdout)
 def test_validation_has_no_selection_search(self):
  c=json.loads((ROOT/'configs/m4_4b2_frozen_eval.json').read_text());self.assertIn('Pre-selected',c['validation_selection_rule']);self.assertEqual(c['ridge_alpha'],1.0);self.assertEqual(c['seeds'],[0,1,2])
 def test_real_abc_and_tie_metrics(self):
  rows=list(csv.DictReader((ROOT/'reports/m4_4b2_validation_results.csv').open()));self.assertTrue(rows);self.assertTrue(all(float(x['mean_abc_regret'])>=0 for x in rows));self.assertTrue(all(0<=float(x['tie_aware_recovery'])<=1 for x in rows))
 def test_negative_fixture_unchanged(self):
  self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
if __name__=='__main__':unittest.main()
