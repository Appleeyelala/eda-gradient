import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from m2_analyze import group_analysis, select_m1
from m2_common import RESULT_FIELDS, average_ranks, spearman, topology_metrics
from m2_generate_topologies import (aag_metadata, compile_aag, group_definition,
                                    truth_table)


class M2UnitTests(unittest.TestCase):
    def test_all_rewrite_recipes_are_equivalent(self):
        for group_index in range(50):
            inputs, _, variants = group_definition(group_index)
            reference = truth_table(variants[0][1], inputs)
            self.assertTrue(all(truth_table(expr, inputs) == reference for _, expr in variants))

    def test_generated_topologies_are_unique_and_tree_like(self):
        for group_index in range(50):
            inputs, _, variants = group_definition(group_index)
            metadata = [aag_metadata(compile_aag(expr, inputs)) for _, expr in variants]
            self.assertTrue(all(item["tree_like"] for item in metadata))
            self.assertEqual(len({item["structural_signature"] for item in metadata}), 6)

    def test_group_functions_are_unique(self):
        tables = []
        for group_index in range(50):
            inputs, _, variants = group_definition(group_index)
            tables.append(truth_table(variants[0][1], inputs))
        self.assertEqual(len(set(tables)), 50)

    def test_signature_ignores_node_ids_and_and_order(self):
        first = {"ordered_pis": [{"node": 1}, {"node": 2}],
                 "nodes": [{"id": 0, "is_pi": False, "is_constant": True, "fanins": []},
                           {"id": 1, "is_pi": True, "is_constant": False, "fanins": []},
                           {"id": 2, "is_pi": True, "is_constant": False, "fanins": []},
                           {"id": 3, "is_pi": False, "is_constant": False,
                            "fanins": [{"node": 1, "complemented": False}, {"node": 2, "complemented": False}]}],
                 "outputs": [{"node": 3, "complemented": False}]}
        second = copy.deepcopy(first)
        second["nodes"][-1]["fanins"].reverse()
        self.assertEqual(topology_metrics(first)["structural_signature"],
                         topology_metrics(second)["structural_signature"])

    def test_tree_filter_rejects_internal_sharing(self):
        topology = {"ordered_pis": [{"node": 1}, {"node": 2}, {"node": 3}],
                    "nodes": [{"id": 0, "is_pi": False, "is_constant": True, "fanins": []},
                              {"id": 1, "is_pi": True, "is_constant": False, "fanins": []},
                              {"id": 2, "is_pi": True, "is_constant": False, "fanins": []},
                              {"id": 3, "is_pi": True, "is_constant": False, "fanins": []},
                              {"id": 4, "is_pi": False, "is_constant": False,
                               "fanins": [{"node": 1, "complemented": False}, {"node": 2, "complemented": False}]},
                              {"id": 5, "is_pi": False, "is_constant": False,
                               "fanins": [{"node": 4, "complemented": False}, {"node": 3, "complemented": False}]},
                              {"id": 6, "is_pi": False, "is_constant": False,
                               "fanins": [{"node": 4, "complemented": False}, {"node": 3, "complemented": True}]}],
                    "outputs": [{"node": 6, "complemented": False}]}
        self.assertFalse(topology_metrics(topology)["tree_like"])

    def test_repeated_primary_input_is_tree_like(self):
        topology = {"ordered_pis": [{"node": 1}, {"node": 2}],
                    "nodes": [{"id": 0, "is_pi": False, "is_constant": True, "fanins": []},
                              {"id": 1, "is_pi": True, "is_constant": False, "fanins": []},
                              {"id": 2, "is_pi": True, "is_constant": False, "fanins": []},
                              {"id": 3, "is_pi": False, "is_constant": False,
                               "fanins": [{"node": 1, "complemented": False},
                                           {"node": 2, "complemented": False}]},
                              {"id": 4, "is_pi": False, "is_constant": False,
                               "fanins": [{"node": 1, "complemented": True},
                                           {"node": 3, "complemented": False}]}],
                    "outputs": [{"node": 4, "complemented": False}]}
        self.assertTrue(topology_metrics(topology)["tree_like"])

    def test_average_rank_ties_and_spearman(self):
        self.assertEqual(average_ranks([1, 1, 3]), [1.5, 1.5, 3.0])
        self.assertAlmostEqual(spearman([1, 2, 3], [3, 2, 1]), -1.0)

    def test_group_area_statistics_and_node_error(self):
        rows = [{"group_id": "g", "candidate_id": "a", "abc_fixed_area": .2,
                 "abc_reference_area": .1, "aig_nodes": 1, "cut_count": 2,
                 "match_count": 3, "structural_signature": "a"},
                {"group_id": "g", "candidate_id": "b", "abc_fixed_area": .1,
                 "abc_reference_area": .1, "aig_nodes": 2, "cut_count": 4,
                 "match_count": 5, "structural_signature": "b"}]
        group = group_analysis(rows, 1e-9)[0]
        self.assertAlmostEqual(group["absolute_gap"], .1)
        self.assertFalse(group["minimum_node_is_area_optimal"])

    def test_m1_selection_uses_best_and_worst(self):
        groups = [{"group_id": "g{:02d}".format(i), "absolute_gap": i + 1,
                   "best_candidates": ["b{}".format(i)], "worst_candidates": ["w{}".format(i)]}
                  for i in range(12)]
        selection = select_m1(groups, 10)
        self.assertEqual(len(selection["candidate_ids"]), 20)
        self.assertIn("b11", selection["candidate_ids"])

    def test_result_schema_contains_required_fields(self):
        for field in ("m0_area", "mockturtle_area", "abc_fixed_area",
                      "abc_reference_area", "failure_reason", "config_sha256"):
            self.assertIn(field, RESULT_FIELDS)


if __name__ == "__main__":
    unittest.main()
