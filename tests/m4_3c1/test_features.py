import csv,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Features(unittest.TestCase):
 def test_catalog_and_lineage(self):
  r=list(csv.DictReader(open(ROOT/'reports/m4_3c1_feature_catalog.csv')));self.assertTrue(r);self.assertTrue(all(x['technology_independent']=='True' for x in r))
 def test_anatomy_and_cec(self):
  r=list(csv.DictReader(open(ROOT/'reports/m4_3c1_group_anatomy.csv')));self.assertEqual(len(r),200);self.assertTrue(all(float(x['cut_count_corrected'])<1e12 for x in r))
 def test_no_ids_as_features(self):self.assertNotIn('candidate_id',open(ROOT/'scripts/m4_3c1_feature_audit.py').read().split("fam=")[1].split("summary=")[0])
