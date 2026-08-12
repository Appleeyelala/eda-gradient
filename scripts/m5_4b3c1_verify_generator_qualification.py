#!/usr/bin/env python3
import argparse,csv,hashlib,json
from collections import Counter
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b3c1';g=[json.loads(x) for x in (o/'qualification_manifest.jsonl').read_text().splitlines()];t=list(csv.DictReader(open(o/'s2_s3_telemetry.csv')));l=json.load(open(o/'generator_v4_qualification_lock.json'));b=dict(l);fp=b.pop('fingerprint');assert fp==dig(b);assert len(g)==120 and len(t)==480 and b['qualification_groups']==120 and b['s3_surviving_groups']>=60;assert set(Counter(x['family'] for x in g).values())=={15};assert set(Counter(x['regime'] for x in g).values())=={20};assert b['map_a_executions']==b['mapped_area_rows']==b['predictor_model_gradient_rows']==0;assert b['manifest_sha256']==sha(o/'qualification_manifest.jsonl');print(json.dumps({'verified':True,'fingerprint':fp,'s3_surviving_groups':b['s3_surviving_groups']}))
if __name__=='__main__':main()
