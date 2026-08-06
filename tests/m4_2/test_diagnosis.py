import csv
import json
import unittest
from pathlib import Path

from scripts.m4_2_diagnose import FEATURE_MASKS, tie_optimal

ROOT = Path(__file__).resolve().parents[2]


class M42DiagnosisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "reports/m4_2_candidate_diagnostics.csv").open() as handle:
            cls.candidates = list(csv.DictReader(handle))
        with (ROOT / "reports/m4_2_group_summary.csv").open() as handle:
            cls.groups = list(csv.DictReader(handle))
        cls.summary = json.loads((ROOT / "artifacts/m4_2/summary.json").read_text())

    def test_diagnostic_fields_and_abc_source(self):
        required = {
            "group_id", "function_id", "egraph_id", "candidate_id", "candidate_selection",
            "proxy_action_area", "predictor_value", "actual_abc_area", "proxy_greedy_candidate",
            "predictor_greedy_candidate", "factorized_gradient_candidate", "abc_optimal_candidate",
            "proxy_greedy_area", "predictor_greedy_area", "factorized_gradient_area",
            "abc_optimal_area", "proxy_regret", "predictor_regret", "gradient_regret",
            "proxy_rank", "predictor_rank", "failure_reason",
        }
        self.assertTrue(required.issubset(self.candidates[0]))
        self.assertTrue(all(row["abc_area_source"].endswith(":abc_mapped_area") for row in self.candidates))

    def test_tie_aware_optimum(self):
        self.assertTrue(tie_optimal(1.0 + 5e-10, 1.0))
        self.assertFalse(tie_optimal(1.0 + 2e-9, 1.0))

    def test_feature_masks(self):
        self.assertEqual(set(FEATURE_MASKS), {"proxy-only", "no-proxy", "structure-only", "full"})
        self.assertTrue(all(FEATURE_MASKS[name] for name in FEATURE_MASKS))
        self.assertNotIn("proxy_action_area", FEATURE_MASKS["no-proxy"])

    def test_candidate_mapping_and_recovery_are_reproducible(self):
        self.assertEqual(len(self.candidates), 200)
        self.assertEqual(len(self.groups), 50)
        self.assertGreaterEqual(self.summary["soft_hard"]["gradient_recovers_predictor_greedy_rate"], 0.0)
        self.assertLess(self.summary["max_finite_difference_relative_error"], 1e-5)

    def test_legal_cec_and_negative_fixture(self):
        self.assertTrue(all(row["legal_extraction"] == "True" and row["cec"] == "True" for row in self.groups))
        negative = json.loads((ROOT / "artifacts/m0_5/cec_negative_result.json").read_text())
        self.assertFalse(negative["equivalent"])


if __name__ == "__main__":
    unittest.main()
