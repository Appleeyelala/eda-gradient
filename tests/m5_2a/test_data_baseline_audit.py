import csv, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from m5_1_soft_shared_dag import hard_extractions
from m5_0_build_fixtures import fixture

class M52ADataAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.join=list(csv.DictReader((ROOT/'reports/m5_2a_candidate_join.csv').open()))
        cls.integrity=list(csv.DictReader((ROOT/'reports/m5_2a_input_integrity.csv').open()))
        cls.schema=list(csv.DictReader((ROOT/'reports/m5_2a_feature_schema.csv').open()))

    def test_join_is_complete_and_not_row_position_only(self):
        self.assertEqual(len(self.join),160)
        keys={(x['group_id'],x['assignment_id'],x['candidate_id'],x['netlist_sha256']) for x in self.join}
        self.assertEqual(len(keys),160)
        self.assertTrue(all(x['mapped_cec']=='True' and x['legal_extraction']=='True' for x in self.join))
        self.assertTrue(all(x['passed']=='True' for x in self.integrity))

    def test_schema_excludes_abc_internal_and_identity_fields(self):
        by={x['feature_name']:x for x in self.schema}
        for name in ('S2_stats','S3_stats','post_strash_nodes','mapped_cells','abc_mapped_area','abc_winner','group_id','candidate_id','fixture_family','source_function_signature'):
            self.assertEqual(by[name]['soft_compatible'],'False',name)
        for name in ('unique_dag_node_count','tree_unfolded_node_count','shared_node_count'):
            self.assertEqual(by[name]['depends_on_ABC'],'False',name)

    def test_duplicate_shared_feature_and_cycle_boundary(self):
        rows=hard_extractions(fixture(0));self.assertEqual(rows[2].topology_hash,rows[3].topology_hash);self.assertEqual(rows[2].features,rows[3].features)
        with self.assertRaises(Exception): hard_extractions(fixture(0,cycle=True))

    def test_soft_corners_and_gradient_checks(self):
        checks=list(csv.DictReader((ROOT/'reports/m5_2a_soft_feature_checks.csv').open()))
        self.assertEqual(len(checks),120)
        self.assertLessEqual(max(float(x['corner_max_abs_error']) for x in checks),1e-12)
        self.assertLess(max(float(x['gradient_abs_error']) for x in checks),1e-5)
        self.assertTrue(all(abs(float(x['joint_sum'])-1)<1e-12 for x in checks))

    def test_baseline_tie_break_random_seed_and_headroom(self):
        rows=list(csv.DictReader((ROOT/'reports/m5_2a_group_baselines.csv').open()))
        self.assertEqual(len(rows),360)
        for seed in range(5):
            selected=[x['selected_assignment'] for x in rows if x['method']==f'random_seed_{seed}']
            self.assertEqual(len(selected),40)
        head=list(csv.DictReader((ROOT/'reports/m5_2a_oracle_headroom.csv').open()))
        self.assertEqual(sum(x['informative']=='True' for x in head),24)
        self.assertTrue(any(float(x['regret'])>0 for x in rows if x['method']=='sharing_aware_frontend'))

    def test_split_has_no_source_overlap(self):
        rows=list(csv.DictReader((ROOT/'reports/m5_2a_split_audit.csv').open()))
        self.assertEqual(len(rows),40)
        for key in ('source_function_signature','source_topology_hash'):
            seen={}
            for x in rows: seen.setdefault((key,x[key]),set()).add(x['fold'])
            self.assertTrue(all(len(folds)==1 for folds in seen.values()))

    def test_matched_control_is_not_fabricated(self):
        rows=list(csv.DictReader((ROOT/'reports/m5_2a_matched_control_audit.csv').open()))
        self.assertTrue(rows);self.assertTrue(all(int(x['matched_topology_only_shared_context_pairs'])==0 for x in rows))

if __name__=='__main__':unittest.main()
