#!/usr/bin/env python3
import hashlib, json, subprocess, sys
from pathlib import Path
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
 import argparse
 p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,required=True); a=p.parse_args(); r=a.root.resolve(); out=r/'artifacts/m5_4b3c2a'
 before=sha(out/'historical_identity_registry.jsonl')
 subprocess.run([sys.executable, 'scripts/m5_4b3c2a_build_identity_registry.py','--root',str(r)],cwd=r,check=True)
 lock=json.loads((out/'historical_identity_registry_lock.json').read_text()); body=dict(lock); fp=body.pop('fingerprint'); assert fp==hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest(); assert lock['registry_sha256']==before==sha(out/'historical_identity_registry.jsonl'); print(json.dumps({'verified':True,'rows':lock['registry_rows']}))
if __name__=='__main__': main()
