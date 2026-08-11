#!/usr/bin/env python3
import csv,json,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 r=Path(__file__).parents[1];rows=list(csv.DictReader(open(r/'reports/m5_4b1c_corrected_baseline_by_dataset.csv')));got={x['dataset']:float(x['corrected_mean_regret']) for x in rows};assert abs(got['D0']-.062)<1e-12 and abs(got['D1']-.08385)<1e-12 and abs(got['D2']-.0855)<1e-12
 l=json.loads((r/'artifacts/m5_4b1c/canonical_proxy_baseline_lock.json').read_text());assert l['split_lock']=='77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2';assert l['corrected_group_result_hash']==sha(r/'reports/m5_4b1c_corrected_baseline_by_group.csv');print(json.dumps({'verified':True,'fingerprint':l['fingerprint']}))
if __name__=='__main__':main()
