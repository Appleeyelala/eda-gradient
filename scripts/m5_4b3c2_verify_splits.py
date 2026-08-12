#!/usr/bin/env python3
import argparse,json,hashlib
from pathlib import Path
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();l=json.load(open(r/'artifacts/m5_4b3c2/d4_split_lock.json'));b=dict(l);fp=b.pop('fingerprint');assert fp==dig(b);m=json.load(open(r/'artifacts/m5_4b3c2/d4_split_manifest.json'));assert all(len(x['test_groups'])==120 for x in m['P1_d4_source_identity_held_out'].values());assert all(len(x['test_groups'])==100 for x in m['P2_d4_regime_held_out'].values());print(json.dumps({'verified':True,'fingerprint':fp}))
if __name__=='__main__':main()
