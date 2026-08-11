#!/usr/bin/env python3
import argparse,hashlib,json
from pathlib import Path
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b1a'
 lock=json.loads((o/'combined_split_lock.json').read_text());m=json.loads((o/'combined_split_manifest.json').read_text())
 assert lock['manifest_sha256']==sha(o/'combined_split_manifest.json');assert lock['identity_only_sha256']==sha(o/'identity_only_manifest.jsonl')
 assert len({g for x in m['P1_source_held_out'].values() for g in x['test_groups']})==740
 assert sum(len(x['test_groups']) for x in m['P1_source_held_out'].values())==740
 assert lock['d2_split_lock']==json.loads((r/'artifacts/m5_4b1/d2_split_lock.json').read_text())['fingerprint']
 print(json.dumps({'verified':True,'fingerprint':lock['fingerprint']}))
if __name__=='__main__':main()
