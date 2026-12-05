import json, math, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class M31ObjectiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads((ROOT/'artifacts/m3_1/summary.json').read_text())
        cls.records = [json.loads(x) for x in (ROOT/'artifacts/m3_1/raw_records.jsonl').read_text().splitlines()]

    def test_recomputed_objective(self):
        self.assertLess(self.summary['objective_max_abs_error'], 1e-8)
        for r in self.records:
            self.assertAlmostEqual(sum(p*c for p,c in zip(r['m3_probabilities'], r['m1_soft_areas'])), r['final_soft_loss'], places=8)

    def test_probability_normalization_and_argmax(self):
        for r in self.records:
            self.assertAlmostEqual(sum(r['m3_probabilities']), 1.0, places=12)
            self.assertEqual(r['topology_ids'][max(range(len(r['m3_probabilities'])), key=r['m3_probabilities'].__getitem__)], r['m3_topology'])

    def test_toy_and_analytic_gradient(self):
        costs = [0.10, 0.20, 0.30]; logits = [0.0, 0.0, 0.0]; T = 0.7
        p = [math.exp(x/T) for x in logits]; z = sum(p); p = [x/z for x in p]
        analytic = [(p[i]/T)*(costs[i] - sum(x*y for x,y in zip(p,costs))) for i in range(3)]
        eps = 1e-6
        def f(v):
            q=[math.exp(x/T) for x in v]; zz=sum(q); q=[x/zz for x in q]
            return sum(x*y for x,y in zip(q,costs))
        finite=[(f([x+(eps if i==j else 0) for i,x in enumerate(logits)])-f([x-(eps if i==j else 0) for i,x in enumerate(logits)]))/(2*eps) for j in range(3)]
        for a,b in zip(analytic,finite): self.assertAlmostEqual(a,b,places=8)

    def test_diagnostic_classification(self):
        self.assertEqual(self.summary['m3_soft_greedy_agreement'], 1.0)
        self.assertEqual(self.summary['cec_rate'], 1.0)

if __name__ == '__main__': unittest.main()
