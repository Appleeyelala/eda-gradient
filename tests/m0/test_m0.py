import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class M0Tests(unittest.TestCase):
  @classmethod
  def setUpClass(cls):
    with open(ROOT/"artifacts/m0/results.json") as f: cls.rows={r["circuit"]:r for r in json.load(f)}
  def cov(self,n):
    with open(ROOT/f"artifacts/m0/coverings/{n}.json") as f: return json.load(f)
  def test_1_and(self): self.assertAlmostEqual(self.rows["case1_and2"]["our_dp_area"],.09,9)
  def test_2_recursive(self): self.assertAlmostEqual(self.rows["case2_and_tree"]["our_dp_area"],.18,9)
  def test_3_compound(self):
    c=self.cov("case3_and_or"); self.assertAlmostEqual(c["tree_expanded_area"],.09,9)
    self.assertIn("AO21",c["expanded_selections"][0]["selection"]["cell_name"])
  def test_4_compound_ablation_falls_back(self):
    c=self.cov("case3_and_or_no_compound")
    self.assertAlmostEqual(c["tree_expanded_area"],.21,9)
    self.assertFalse(any(x in s["selection"].get("cell_name","") for s in c["expanded_selections"] for x in ("AO21","OA21")))
  def test_5_truth_tables(self):
    expected={"case1_and2":"8","case2_and_tree":"80","case3_and_or":"f8","case4_distributive_a":"a8","case5_distributive_b":"a8"}
    for n,v in expected.items():
      with open(ROOT/f"artifacts/m0/topology/{n}.json") as f: self.assertEqual(json.load(f)["truth_table_hex"],v)
  def test_6_matches_verified(self):
    for p in (ROOT/"artifacts/m0/matches").glob("*.json"):
      with open(p) as f: self.assertTrue(all(m["truth_verified"] for m in json.load(f)["matches"]))
  def test_7_cec(self):
    for r in self.rows.values(): self.assertTrue(all(r["cec"].values()),r)
    self.assertIn("equivalent",(ROOT/"logs/m0/abc/case3_and_or_no_compound_cec.stdout.log").read_text().lower())
  def test_8_deterministic(self):
    self.assertEqual(self.cov("case3_and_or"),self.cov("case3_and_or_repeat"))
    self.assertEqual((ROOT/"artifacts/m0/netlists/case3_and_or_our.v").read_text(),(ROOT/"artifacts/m0/netlists/case3_and_or_repeat.v").read_text())
  def test_9_sharing_reported(self):
    c=self.cov("case6_shared"); self.assertTrue(c["has_repeated_counting"]); self.assertGreater(c["tree_expanded_area"],c["unique_selected_cell_area"])
if __name__=="__main__": unittest.main()
