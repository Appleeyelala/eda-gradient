#!/usr/bin/env python3
import argparse,json,hashlib
from pathlib import Path
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();l=json.load(open(r/'artifacts/m5_4b3c2/d4_pre_abc_lock.json'));b=dict(l);fp=b.pop('fingerprint');assert fp==dig(b);assert b['formal_groups']==600 and b['formal_candidates']==2400 and b['map_a_executions']==b['mapped_area_rows']==0;print(json.dumps({'verified':True,'fingerprint':fp}))
if __name__=='__main__':main()
