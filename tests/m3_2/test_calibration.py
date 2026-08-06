import csv, json, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

class CalibrationDiagnostics(unittest.TestCase):
    def test_failed_groups_and_schema(self):
        with (ROOT/'reports/m3_2_failed_groups.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len({x['group_id'] for x in rows}),10)
        required={'m0_hard_area','m1_soft_area','m1_hardened_area','abc_fixed_area','mockturtle_area','cut_count','match_count','compound_cell_match_count','soft_rank','hard_area_rank'}
        self.assertTrue(required.issubset(rows[0]))

    def test_inversions_are_strict(self):
        with (ROOT/'reports/m3_2_pairwise_inversions.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),32)
        for x in rows:
            self.assertLess((float(x['soft_a'])-float(x['soft_b']))*(float(x['m0_a'])-float(x['m0_b'])),0)

    def test_counterexample_reverses_m0_and_abc(self):
        d=json.loads((ROOT/'reports/m3_2_counterexample.json').read_text());a,b=d['topologies']
        self.assertLess(a['areas']['m1_soft'],b['areas']['m1_soft'])
        self.assertGreater(a['areas']['m0'],b['areas']['m0'])
        self.assertGreater(a['areas']['abc_fixed'],b['areas']['abc_fixed'])

    def test_negative_cec_remains_rejected(self):
        p=ROOT/'artifacts/m0_5/cec_negative_result.json'
        if not p.exists(): p=ROOT/'artifacts/m0_5/cec_negative/result.json'
        self.assertTrue(p.exists())
        d=json.loads(p.read_text());self.assertFalse(d['equivalent'])

if __name__=='__main__':unittest.main()
