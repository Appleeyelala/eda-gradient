import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class M3IntegrationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.groups=json.loads((ROOT/'artifacts/m3/groups.json').read_text());cls.training=json.loads((ROOT/'artifacts/m3/training/all_results.json').read_text());cls.hard=json.loads((ROOT/'artifacts/m3/hardening/results.json').read_text());cls.analysis=json.loads((ROOT/'artifacts/m3/analysis.json').read_text())
 def test_group_and_candidate_scale(self): self.assertEqual(len(self.groups),50);self.assertEqual(sum(len(g['candidates']) for g in self.groups),300)
 def test_selector_scale_and_membership(self):
  self.assertEqual(len(self.training),250)
  allowed={g['group_id']:{c['topology_id'] for c in g['candidates']} for g in self.groups}
  self.assertTrue(all(x['selected_topology'] in allowed[x['group_id']] for x in self.training))
 def test_hardening_cec(self): self.assertEqual(len(self.hard),250);self.assertTrue(all(x['cec'] for x in self.hard));self.assertEqual(self.analysis['cec_rate'],1.0)
 def test_m1_greedy_and_random_metrics(self): self.assertEqual(self.analysis['m1_soft_greedy_recovery_rate'],1.0);self.assertLess(self.analysis['average_selected_abc_area'],self.analysis['random_average_area'])
if __name__=='__main__':unittest.main()
