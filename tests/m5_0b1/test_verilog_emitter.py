import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Emitter(unittest.TestCase):
 def test_v2_manifest_and_parser(self):
  g=[json.loads(x) for x in (ROOT/'artifacts/m5_0b_v2/benchmark_manifest.jsonl').read_text().splitlines()];self.assertEqual(len(g),40);self.assertTrue(all(len(x['candidates'])==4 for x in g));self.assertTrue(all(c['legal_extraction'] and c['cec'] for x in g for c in x['candidates']))
 def test_v2_lock_and_smoke(self):
  x=json.loads((ROOT/'artifacts/m5_0b_v2/benchmark_lock.json').read_text());self.assertEqual(x['state'],'frozen_pre_abc');self.assertEqual(len(list((ROOT/'artifacts/m5_0b_v2').glob('smoke_*.blif'))),4)
 def test_invalid_v1_guard(self):
  self.assertIn('abc_ground_truth_usable=false',(ROOT/'reports/m5_0b1_invalid_v1_status.md').read_text());self.assertTrue((ROOT/'artifacts/m5_0b_invalid_v1/benchmark_manifest.jsonl').exists())
if __name__=='__main__':unittest.main()
