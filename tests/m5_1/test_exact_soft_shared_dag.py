import csv, sys, unittest
from pathlib import Path
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from m5_0_build_fixtures import fixture
from m5_0_shared_dag import ExtractionError
from m5_1_soft_shared_dag import (
    FEATURE_NAMES, exact_soft_features, exact_soft_features_from_joint,
    exhaustive_synthetic_optimum, feature_tensor, hard_extractions,
    selector_probabilities, synthetic_sharing_cost,
)


class ExactSoftSharedDagTests(unittest.TestCase):
    def setUp(self):
        self.rows = hard_extractions(fixture(0))

    def test_four_hard_features_and_shared_identity(self):
        self.assertEqual([row.assignment_id for row in self.rows], [0, 1, 2, 3])
        unique = FEATURE_NAMES.index("unique_dag_node_count")
        tree = FEATURE_NAMES.index("tree_unfolded_node_count")
        shared = FEATURE_NAMES.index("shared_node_count")
        self.assertTrue(any(row.features[tree] > row.features[unique] for row in self.rows))
        self.assertTrue(any(row.features[shared] > 0 for row in self.rows))

    def test_exact_expectation_and_one_hot_corners(self):
        a = torch.tensor([0.2, -0.3], dtype=torch.float64)
        b = torch.tensor([-0.4, 0.5], dtype=torch.float64)
        soft, joint = exact_soft_features(self.rows, a, b, 0.7)
        self.assertTrue(torch.allclose(soft, joint @ feature_tensor(self.rows), atol=0, rtol=0))
        for candidate in range(4):
            one_hot = torch.nn.functional.one_hot(torch.tensor(candidate), 4).to(torch.float64)
            self.assertTrue(torch.equal(exact_soft_features_from_joint(self.rows, one_hot), feature_tensor(self.rows)[candidate]))

    def test_duplicate_and_unreachable_choices_preserve_hard_features(self):
        by_hash = {}
        for row in self.rows:
            by_hash.setdefault(row.topology_hash, row.features)
            self.assertEqual(by_hash[row.topology_hash], row.features)
        # fixture(0) makes b unreachable for a=1; assignments 10 and 11 coincide.
        self.assertEqual(self.rows[2].topology_hash, self.rows[3].topology_hash)
        self.assertEqual(self.rows[2].features, self.rows[3].features)

    def test_analytic_gradient_matches_finite_difference(self):
        a = torch.tensor([0.23, -0.19], dtype=torch.float64, requires_grad=True)
        b = torch.tensor([-0.31, 0.41], dtype=torch.float64, requires_grad=True)
        value = exact_soft_features(self.rows, a, b, 0.7)[0][0]
        value.backward()
        eps = 1e-6
        plus = a.detach().clone(); plus[0] += eps
        minus = a.detach().clone(); minus[0] -= eps
        finite = (exact_soft_features(self.rows, plus, b.detach(), 0.7)[0][0] - exact_soft_features(self.rows, minus, b.detach(), 0.7)[0][0]) / (2 * eps)
        self.assertLess(abs(float(a.grad[0] - finite)), 1e-5)

    def test_temperature_and_cycle_boundary(self):
        for temperature in (0.2, 0.7, 2.0):
            _, _, joint = selector_probabilities(torch.tensor([40., -40.]), torch.tensor([-40., 40.]), temperature)
            self.assertEqual(int(joint.argmax()), 1)
        with self.assertRaises(ExtractionError):
            hard_extractions(fixture(0, cycle=True))

    def test_synthetic_frontend_cost_has_exhaustive_optimum(self):
        optimum, costs = exhaustive_synthetic_optimum(self.rows)
        self.assertEqual(float(costs[optimum]), float(synthetic_sharing_cost(self.rows).min()))
        self.assertEqual(costs.shape, (4,))

    def test_generated_artifacts_exclude_abc_inputs(self):
        hard = list(csv.DictReader((ROOT / "reports/m5_1_hard_features.csv").open()))
        checks = list(csv.DictReader((ROOT / "reports/m5_1_gradient_checks.csv").open()))
        recovery = list(csv.DictReader((ROOT / "reports/m5_1_synthetic_recovery.csv").open()))
        self.assertEqual(len(hard), 80)
        self.assertEqual(len(checks), 20)
        self.assertTrue(all(float(row["absolute_error"]) < 1e-5 for row in checks))
        self.assertTrue(all(row["abc_area_read"] == "False" for row in recovery))


if __name__ == "__main__":
    unittest.main()
