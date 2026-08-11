import csv,json
from pathlib import Path
ROOT=Path(__file__).parents[2]
def test_corrected_d2_and_supersession():
 r=list(csv.DictReader(open(ROOT/'reports/m5_4b1c_corrected_baseline_by_dataset.csv')));d={x['dataset']:x for x in r};assert float(d['D2']['corrected_mean_regret'])==0.08550000000000005;assert d['D2']['legacy_status']=='superseded'
def test_lock_and_split_unchanged():
 l=json.load(open(ROOT/'artifacts/m5_4b1c/canonical_proxy_baseline_lock.json'));assert l['split_lock']=='77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2';assert l['benchmark_unchanged'] and l['labels_unchanged']
