#!/usr/bin/env python3
import argparse,csv,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b1';l=json.loads((o/'d2_preabc_lock.json').read_text());s=json.loads((o/'d2_split_lock.json').read_text());m=o/'d2_manifest.jsonl';assert l['manifest_sha256']==sha(m) and l['groups']==500 and l['candidates']==2000 and s['fingerprint'];print(json.dumps({'preabc':l['fingerprint'],'split':s['fingerprint'],'verified':True}))
if __name__=='__main__':main()
