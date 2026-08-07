#!/usr/bin/env python3
"""Verify that the frozen pre-ABC artifact set has not changed."""
import argparse, hashlib, json
from pathlib import Path
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);a=p.parse_args();root=a.root.resolve();out=root/"artifacts/m4_4b1";lock=json.loads((out/"split_lock.json").read_text());actual=[]
 for x in lock["artifacts"]: actual.append({"path":x["path"],"sha256":sha(root/x["path"])})
 actual.sort(key=lambda x:x["path"]);ok=actual==lock["artifacts"] and sha(root/"configs/m4_4b1_benchmark.json")==lock["config_sha256"] and sha(out/"benchmark_manifest.jsonl")==lock["manifest_sha256"]
 fingerprint=digest({"config":lock["config_sha256"],"manifest":lock["manifest_sha256"],"artifacts":actual})
 if not ok or fingerprint!=lock["fingerprint"]: raise SystemExit("M4.4-B1 lock verification failed: frozen artifact/config/manifest mutation detected")
 print(json.dumps({"verified":True,"fingerprint":fingerprint,"artifacts":len(actual)},sort_keys=True))
if __name__=="__main__":main()
