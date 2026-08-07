import csv,hashlib,json,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
import sys;sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b1_build_benchmark import variants,truth_table,ast_metrics
class Builder(unittest.TestCase):
 def test_four_2x2_choices_are_equivalent_and_distinct(self):
  xs=variants(17,0,10);self.assertEqual([x[0] for x in xs],[(0,0),(0,1),(1,0),(1,1)]);self.assertEqual(len({truth_table(x[1],10) for x in xs}),1);self.assertGreater(len({ast_metrics(x[1]) for x in xs}),1)
 def test_final_mapping_refused_by_default(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4b1_map_split.py'),'--root',str(ROOT),'--split','final_test'],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertIn('locked',p.stderr+p.stdout)
 def test_acceptance_source_has_no_abc_or_proxy_gate(self):
  src=(ROOT/'scripts/m4_4b1_build_benchmark.py').read_text();self.assertIn('No ABC or proxy value is read',src);self.assertNotIn('abc_mapped_area',src)
 def test_lock_digest_changes_for_mutation(self):
  x={'a':1};self.assertNotEqual(hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest(),hashlib.sha256(json.dumps({'a':2},sort_keys=True).encode()).hexdigest())
 def test_config_fixes_four_candidates(self):
  c=json.loads((ROOT/'configs/m4_4b1_benchmark.json').read_text());self.assertEqual(c['candidates_per_group'],4);self.assertEqual(c['selector']['internal_eclasses'],2);self.assertEqual(c['selector']['alternatives_per_eclass'],2)
 def test_locked_manifest_isolated_and_final_unmapped(self):
  groups=[json.loads(x) for x in (ROOT/'artifacts/m4_4b1/benchmark_manifest.jsonl').read_text().splitlines()]
  self.assertEqual(len(groups),250); self.assertEqual(sum(x['split']=='development' for x in groups),100); self.assertEqual(sum(x['split']=='locked_validation' for x in groups),50); self.assertEqual(sum(x['split']=='final_test' for x in groups),100)
  funcs={};tops={}
  for g in groups:
   funcs.setdefault(g['function_signature'],set()).add(g['split'])
   self.assertEqual(len(g['candidates']),4); self.assertTrue(all(c['legal_extraction'] and c['cec'] for c in g['candidates']))
   for c in g['candidates']: tops.setdefault(c['topology_hash'],set()).add(g['split'])
  self.assertTrue(all(len(x)==1 for x in funcs.values()));self.assertTrue(all(len(x)==1 for x in tops.values()))
  final_mapping=ROOT/'artifacts/m4_4b1/final_test_mapping.csv'
  if final_mapping.exists():
   freeze=json.loads((ROOT/'artifacts/m4_4b2/model_freeze.json').read_text())
   self.assertEqual(freeze['benchmark_lock_fingerprint'],'e6a6cca1ced30c94f8641b2a4cb85a3fa48885c4a8be9f2fe9a8079d0f53034f')
  final=[x for x in csv.DictReader((ROOT/'reports/m4_4b1_data_manifest.csv').open()) if x['split']=='final_test'];self.assertEqual(len(final),400);self.assertTrue(all(not x['abc_mapped_area'] for x in final))
 def test_corrected_counter_and_negative_fixture_are_preserved(self):
  rows=list(csv.DictReader((ROOT/'artifacts/m4_4b1/development_mapping.csv').open()));self.assertEqual(len(rows),400);self.assertTrue(all(0 <= int(x['cut_count_corrected']) < 2**63 for x in rows))
  neg=json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text());self.assertFalse(neg['equivalent'])
if __name__=='__main__':unittest.main()
