#!/usr/bin/env python3
import argparse,csv,json,math
from pathlib import Path
from m5_4b3b_common import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b3b1';t=list(csv.DictReader(open(o/'stage_telemetry.csv')));g=list(csv.DictReader(open(r/'artifacts/m5_4b3b/d3_ground_truth_candidates.csv')));tm={key(x):x for x in t};gm={key(x):x for x in g};fails=[]
 for k,x in gm.items():
  y=tm.get(k)
  if not y:fails.append({'key':repr(k),'reason':'missing telemetry'});continue
  if abs(float(x['abc_mapped_area'])-float(y['s4_area']))>1e-9 or x['mapped_cells']!=y['s4_mapped_cells'] or x['mapped_cec_passed']!=y['s4_mapped_cec']:fails.append({'key':repr(k),'reason':'B3B mismatch'})
 if len(tm)!=2400 or len(tm)!=len(t):fails.append({'key':'all','reason':'row/duplicate count'})
 write_csv(r/'reports/m5_4b3b1_b3b_consistency_failures.csv',fails,fields=['key','reason']);write_csv(r/'reports/m5_4b3b1_b3b_consistency.csv',[{'manifest_candidates':2400,'ground_truth_rows':len(g),'telemetry_rows':len(t),'stable_key_joins':len(set(tm)&set(gm)),'area_matches':2400-len(fails),'mapped_cells_matches':2400-len(fails),'mapped_cec_matches':2400-len(fails),'failure_count':len(fails)}])
 if fails:raise SystemExit('telemetry_ground_truth_mismatch')
 print(json.dumps({'verified':True,'rows':len(t),'b3b_matches':2400}))
if __name__=='__main__':main()
