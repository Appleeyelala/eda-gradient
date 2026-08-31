from pathlib import Path
import csv
ROOT=Path(__file__).parents[2]
def test_baseline_gate_records_d2_mismatch():
 r=list(csv.DictReader(open(ROOT/'reports/m5_4b2a_baseline_integrity.csv')))
 assert r[-1]['passed']=='blocked_baseline_integrity'
 assert float(r[2]['reconstructed_proxy_mean_regret'])==0.08550000000000005
