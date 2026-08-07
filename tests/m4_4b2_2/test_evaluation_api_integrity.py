import csv
import json
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from m4_4b2_evaluation_api import (decode_joint_choice, encode_joint_choice,
                                    evaluate_selected_candidate,
                                    select_candidate_from_scores)


class EvaluationApiIntegrity(unittest.TestCase):
    def test_encode_decode_all_corners(self):
        for a in (0, 1):
            for b in (0, 1):
                self.assertEqual(decode_joint_choice(encode_joint_choice(a, b)), (a, b))

    def test_minimize_and_deterministic_tie_break(self):
        self.assertEqual(select_candidate_from_scores(np.array([3., 1., 2., 4.])), 1)
        self.assertEqual(select_candidate_from_scores(np.array([2., 1., 1., 4.])), 1)

    def test_selected_candidate_is_not_argmined_again(self):
        result = evaluate_selected_candidate("fixture", 3, np.array([0.1, 0.2, 0.3, 0.4]))
        self.assertEqual(result.selected_candidate_id, 3)
        self.assertAlmostEqual(result.regret, 0.3)

    def test_reject_ambiguous_or_invalid_inputs(self):
        areas = np.array([0.1, 0.2, 0.3, 0.4])
        with self.assertRaises(TypeError): evaluate_selected_candidate("fixture", np.array([0., 0., 1., 0.]), areas)
        with self.assertRaises(TypeError): select_candidate_from_scores(2)
        with self.assertRaises(TypeError): evaluate_selected_candidate("fixture", True, areas)
        with self.assertRaises(TypeError): select_candidate_from_scores(np.array([0., 1., 0., 0.]))
        with self.assertRaises(ValueError): select_candidate_from_scores(np.array([0., np.nan, 2., 3.]))
        with self.assertRaises(ValueError): select_candidate_from_scores(np.array([0., np.inf, 2., 3.]))
        with self.assertRaises(ValueError): evaluate_selected_candidate("fixture", 4, areas)
        with self.assertRaises(TypeError): select_candidate_from_scores(np.array([[1., 2., 3., 4.]]))

    def test_old_bug_fixture_and_direct_gradient_evaluation(self):
        hard_choice = 2
        scores = np.array([4., 3., 1., 2.])
        old_wrong_choice = int(np.argmin(np.eye(4)[hard_choice]))
        self.assertEqual(old_wrong_choice, 0)
        self.assertEqual(select_candidate_from_scores(scores), hard_choice)
        result = evaluate_selected_candidate("fixture", hard_choice, np.array([0.8, 0.7, 0.5, 0.6]))
        self.assertEqual(result.selected_candidate_id, hard_choice)
        self.assertAlmostEqual(result.regret, 0.0)

    def test_join_tie_and_corrected_outputs(self):
        result = evaluate_selected_candidate("fixture", 1, np.array([1., 1., 2., 3.]), candidate_ids=["c00", "c01", "c10", "c11"], topology_hashes=["a", "b", "c", "d"])
        self.assertFalse(result.exact_abc_optimum_recovery)
        self.assertTrue(result.tie_aware_abc_optimum_recovery)
        with self.assertRaises(ValueError):
            evaluate_selected_candidate("fixture", 1, np.array([1., 1., 2., 3.]), candidate_ids=["c00", "c01", "c10", "c11"], topology_hashes=["a", "", "c", "d"])
        final = list(csv.DictReader((ROOT / "reports/m4_4b2_2_corrected_final_diagnostic.csv").open()))
        self.assertTrue(final)
        self.assertTrue(all(x["evaluation_status"] == "post_final_implementation_correction" for x in final))
        self.assertTrue(all(x["abc_mapping_reused"] == "True" for x in final))
        diffs = list(csv.DictReader((ROOT / "reports/m4_4b2_2_original_vs_corrected.csv").open()))
        self.assertEqual(len(diffs), 250)
        self.assertTrue(all(x["choice_changed"] == "True" for x in diffs))

    def test_legal_cec_negative_fixture_unchanged(self):
        final = list(csv.DictReader((ROOT / "artifacts/m4_4b1/final_test_mapping.csv").open()))
        self.assertTrue(all(x["legal_extraction"] == "True" and x["cec"] == "True" for x in final))
        self.assertFalse(json.loads((ROOT / "artifacts/m0_5/cec_negative_result.json").read_text())["equivalent"])


if __name__ == "__main__":
    unittest.main()
