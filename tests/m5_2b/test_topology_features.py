import csv, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from m5_0_build_fixtures import fixture
from m5_0_shared_dag import ExtractionError
from m5_1_soft_shared_dag import hard_extractions
from m5_2b_build_features import feature_names,topology_descriptors

class M52BTopologyFeatures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hard=list(csv.DictReader((ROOT/'reports/m5_2b_hard_topology_features.csv').open()))
        cls.signal=list(csv.DictReader((ROOT/'reports/m5_2b_group_signal.csv').open()))
        cls.soft=list(csv.DictReader((ROOT/'reports/m5_2b_soft_topology_checks.csv').open()))

    def test_all_candidates_and_nontrivial_group_signal(self):
        self.assertEqual(len(self.hard),160)
        self.assertEqual(len(feature_names()),233)
        self.assertGreater(sum(float(x['varying_ratio'])>0 for x in self.signal),0)
        self.assertTrue(all(x['feature_status']=='ok' for x in self.hard))

    def test_descriptor_determinism_and_no_hash_feature(self):
        path=ROOT/'artifacts/m5_0b_v2/netlists/m5b_g000_c0.v';a=topology_descriptors(path);b=topology_descriptors(path);self.assertEqual(a,b)
        fields=set(self.hard[0]);self.assertFalse(any('topology_hash'==x or 'abc' in x.lower() for x in fields if x not in {'source_topology_hash'}))

    def test_soft_corner_and_gradient(self):
        self.assertEqual(len(self.soft),120)
        self.assertLessEqual(max(float(x['corner_error']) for x in self.soft),1e-12)
        self.assertLess(max(float(x['gradient_error']) for x in self.soft),1e-5)
        self.assertTrue(all(abs(float(x['explicit_error']))<=1e-12 for x in self.soft))

    def test_random_exact_expectation_and_assignment_bias(self):
        summary=list(csv.DictReader((ROOT/'reports/m5_2b_random_summary.csv').open()));self.assertEqual(len(summary),6)
        exact=next(x for x in summary if x['method']=='exact_uniform_expectation');self.assertAlmostEqual(float(exact['mean_regret']),0.033625,12)
        bias=list(csv.DictReader((ROOT/'reports/m5_2b_assignment_bias.csv').open()));self.assertEqual(len(bias),4);self.assertGreaterEqual(sum(float(x['optimum_frequency']) for x in bias),1.0)

    def test_split_audit_and_cycle_boundary(self):
        split=list(csv.DictReader((ROOT/'reports/m5_2b_split_audit.csv').open()));self.assertEqual(len(split),5);self.assertTrue(all(x['function_overlap']=='False' and x['topology_overlap']=='False' for x in split))
        with self.assertRaises(ExtractionError):hard_extractions(fixture(0,cycle=True))

if __name__=='__main__':unittest.main()
