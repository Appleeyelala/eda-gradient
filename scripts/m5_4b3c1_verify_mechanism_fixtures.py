#!/usr/bin/env python3
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();x=[json.loads(y) for y in (r/'artifacts/m5_4b3c1/mechanism_fixtures.jsonl').read_text().splitlines()];assert len(x)>=3 and all(z['passed'] for z in x);print(json.dumps({'fixtures':len(x),'passed':True}))
if __name__=='__main__':main()
