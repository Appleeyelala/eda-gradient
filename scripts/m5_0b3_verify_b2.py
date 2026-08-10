#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();b2=list(csv.DictReader((r/'reports/m5_0b2_stage_metrics.csv').open()));b3=list(csv.DictReader((r/'reports/m5_0b3_stage_metrics.csv').open()));
 if len(b2)!=160 or len(b3)!=160:raise SystemExit('B2/B3 row count mismatch')
 by={(x['group_id'],x['assignment_id']):x for x in b2}
 for x in b3:
  y=by.get((x['group_id'],x['assignment_id']))
  if y is None or float(y['abc_mapped_area'])!=float(x['b3_area']) or x['mapped_cec']!='True':raise SystemExit('B2/B3 mismatch')
 print(json.dumps({'verified':True,'joined':160}))
if __name__=='__main__':main()
