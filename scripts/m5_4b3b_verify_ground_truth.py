#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from m5_4b3b_common import *
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b3b';groups,manifest=flatten_formal(r); rows=list(csv.DictReader((o/'d3_ground_truth_candidates.csv').open()))
 mk={key(x):x for x in manifest}; rk={key(x):x for x in rows}; failures=[]
 for k in mk:
  if k not in rk:failures.append({'key':repr(k),'reason':'missing'})
 for k in rk:
  if k not in mk:failures.append({'key':repr(k),'reason':'extra'})
 if len(rk)!=len(rows):failures.append({'key':'duplicate','reason':'duplicate stable key'})
 for k,x in rk.items():
  if k in mk and (x['candidate_artifact_hash'] != sha(r/mk[k]['netlist_path']) or not math.isfinite(float(x['abc_mapped_area'])) or float(x['abc_mapped_area'])<0 or x['mapped_cec_passed']!='True'):failures.append({'key':repr(k),'reason':'invalid mapped row'})
 write_csv(r/'reports/m5_4b3b_join_failures.csv',failures,fields=['key','reason']); joined=[{'group_id':x['group_id'],'candidate_id':x['candidate_id'],'assignment_id':x['assignment_id'],'family':x['family'],'regime':x['regime'],'abc_mapped_area':x['abc_mapped_area'],'mapped_cec_passed':x['mapped_cec_passed']} for x in rows];write_csv(r/'reports/m5_4b3b_candidate_join.csv',joined)
 if failures or len(rows)!=2400:raise SystemExit('ground truth verification failed')
 lockpath=o/'d3_ground_truth_lock.json'
 if lockpath.exists():
  lock=json.loads(lockpath.read_text());body=dict(lock);fp=body.pop('fingerprint');assert fp==digest(body);assert body['candidate_ground_truth_csv_sha256']==sha(o/'d3_ground_truth_candidates.csv')
 print(json.dumps({'verified':True,'joined':len(rows),'failures':0,'ground_truth_lock':lockpath.exists()}))
if __name__=='__main__':main()
