import csv
import json
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class M2IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "artifacts/m2/candidates.csv").open(newline="") as handle:
            cls.candidates = list(csv.DictReader(handle))
        with (ROOT / "artifacts/m2/results.csv").open(newline="") as handle:
            cls.results = list(csv.DictReader(handle))

    def test_candidate_scale(self):
        self.assertEqual(len(self.candidates), 300)
        self.assertEqual(Counter(row["group_id"] for row in self.candidates),
                         Counter({"g{:03d}".format(i): 6 for i in range(50)}))

    def test_all_candidates_succeeded_and_have_complete_results(self):
        self.assertEqual(len(self.results), 300)
        required = ["m0_area", "mockturtle_area", "abc_fixed_area", "abc_reference_area",
                    "cut_count", "match_count", "runtime_seconds", "structural_signature"]
        for row in self.results:
            self.assertEqual(row["status"], "ok", row["candidate_id"])
            self.assertTrue(all(row[field] not in ("", None) for field in required), row["candidate_id"])

    def test_all_cec_results_passed(self):
        fields = ["reference_cec", "m0_cec", "mockturtle_cec", "abc_fixed_cec", "abc_reference_cec"]
        self.assertTrue(all(row[field] == "True" for row in self.results for field in fields))

    def test_actual_topologies_unique_and_tree_like(self):
        for group_index in range(50):
            rows = [row for row in self.results if row["group_id"] == "g{:03d}".format(group_index)]
            self.assertEqual(len({row["structural_signature"] for row in rows}), 6)
            self.assertTrue(all(row["tree_like"] == "True" for row in rows))

    def test_configuration_is_identical(self):
        self.assertEqual(len({row["config_sha256"] for row in self.results}), 1)

    def test_negative_cec_was_rejected(self):
        decision = json.loads((ROOT / "artifacts/m2/cec_negative.json").read_text())
        self.assertFalse(decision["equivalent"])
        self.assertEqual(decision["status"], "inequivalent")

    def test_m1_validation_recovered_all_runs(self):
        rows = json.loads((ROOT / "artifacts/m2/m1_validation/results.json").read_text())
        self.assertEqual(len(rows), 60)
        self.assertTrue(all(row["recovered"] and row["cec"] for row in rows))

    def test_analysis_is_complete(self):
        analysis = json.loads((ROOT / "artifacts/m2/analysis.json").read_text())
        self.assertEqual(analysis["groups"], 50)
        self.assertEqual(analysis["candidates"], 300)

    def test_consecutive_full_runs_are_deterministic(self):
        decision = json.loads((ROOT / "logs/m2/run/determinism.json").read_text())
        self.assertTrue(decision["deterministic"])
        self.assertEqual(decision["candidates"], 300)


if __name__ == "__main__":
    unittest.main()
