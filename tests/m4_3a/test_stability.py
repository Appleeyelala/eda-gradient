import csv
import json
import unittest
from pathlib import Path
import numpy as np

from scripts.m4_3a_stability_audit import active_features, fit_fold

ROOT = Path(__file__).resolve().parents[2]


class StabilityAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "reports/m4_3a_fold_stability.csv").open() as f: cls.folds = list(csv.DictReader(f))
        with (ROOT / "reports/m4_3a_outlier_contributions.csv").open() as f: cls.contributions = list(csv.DictReader(f))
        with (ROOT / "reports/m4_3a_stability_experiments.csv").open() as f: cls.experiments = list(csv.DictReader(f))

    def test_scaler_train_only_and_column_order(self):
        train = np.array([[1., 1., 5.], [2., 1., 6.]])
        test = np.array([[100., 1., 7.]])
        scaler, _model, _zt, ztest, keep, _zero, _near = fit_fold(train, np.array([.1, .2]), test, ["a", "b", "c"], 1., "drop-zero")
        self.assertEqual(list(keep), [True, False, True])
        self.assertAlmostEqual(scaler.mean_[0], 1.5)
        self.assertGreater(ztest[0, 0], 100.)

    def test_zero_near_and_nonfinite_rules(self):
        with self.assertRaisesRegex(ValueError, "all features filtered"):
            active_features(np.array([[1., 2.], [1., 2. + 1e-14]]), ["a", "b"], "drop-near")
        with self.assertRaises(ValueError): fit_fold(np.array([[1., np.nan], [2., 3.]]), np.array([1., 2.]), np.array([[3., 4.]]), ["a", "b"], 1., "raw")

    def test_contribution_reconstructs_prediction(self):
        by_candidate = {}
        for row in self.contributions: by_candidate.setdefault((row["seed"], row["feature_set"], row["fold_id"], row["candidate_id"]), []).append(row)
        self.assertTrue(by_candidate)
        for rows in by_candidate.values():
            prediction = float(rows[0]["prediction"])
            reconstructed = float(rows[0]["reconstructed_prediction"])
            self.assertLess(abs(prediction - reconstructed) / max(abs(prediction), 1.0), 1e-12)

    def test_corrected_input_eliminates_legacy_outliers(self):
        original = [x for x in self.experiments if x["configuration"] == "A_raw" and x["feature_set"] == "full"][0]
        fixed = [x for x in self.experiments if x["configuration"] == "B_drop_zero" and x["feature_set"] == "full"][0]
        self.assertGreater(int(original["num_abs_predictions_above_1e6"]), 0)
        self.assertEqual(int(fixed["num_abs_predictions_above_1e6"]), 0)

    def test_m42_abc_and_cec_unchanged(self):
        with (ROOT / "reports/m4_2_candidate_diagnostics.csv").open() as f: rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 200); self.assertTrue(all(r["abc_area_source"].endswith(":abc_mapped_area") and r["cec"] == "True" for r in rows))


if __name__ == "__main__": unittest.main()
