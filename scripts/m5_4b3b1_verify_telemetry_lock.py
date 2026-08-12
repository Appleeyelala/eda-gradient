#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from m5_4b3b_common import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b3b1';l=json.load(open(o/'d3_stage_telemetry_lock.json'));b=dict(l);fp=b.pop('fingerprint');assert fp==digest(b);assert b['stage_telemetry_sha256']==sha(o/'stage_telemetry.csv');assert b['telemetry_rows']==b['s4_b3b_area_matches']==b['mapped_cec_matches']==2400;print(json.dumps({'verified':True,'fingerprint':fp}))
if __name__=='__main__':main()
