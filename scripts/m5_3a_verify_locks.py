#!/usr/bin/env python3
"""Fail closed when a locked fresh artifact, model, or pre-ABC status changes."""
import argparse,hashlib,json
from pathlib import Path
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();out=r/'artifacts/m5_3a';b=json.loads((out/'fresh_benchmark_lock.json').read_text());pred=json.loads((out/'prediction_lock.json').read_text())
 if sha(out/'fresh_manifest.jsonl')!=b['manifest_sha256']:raise SystemExit('benchmark manifest changed')
 for path,digest in b['artifact_sha256'].items():
  if sha(r/path)!=digest:raise SystemExit('candidate changed: '+path)
 if b['abc_mapped_area_count']!=0 or pred['formal_abc_mapped_area_count']!=0:raise SystemExit('formal ABC labels forbidden in M5.3-A')
 if pred['benchmark_fingerprint']!=b['fingerprint']:raise SystemExit('prediction lock benchmark mismatch')
 if sha(out/'frozen_predictions.csv')!=pred['prediction_csv_sha256']:raise SystemExit('prediction csv changed')
 print(json.dumps({'benchmark_fingerprint':b['fingerprint'],'prediction_fingerprint':pred['fingerprint'],'formal_abc_labels':0}))
if __name__=='__main__':main()
