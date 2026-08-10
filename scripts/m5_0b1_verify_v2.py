#!/usr/bin/env python3
import argparse,json,hashlib
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();out=r/'artifacts/m5_0b_v2';lock=json.loads((out/'benchmark_lock.json').read_text());m=out/'benchmark_manifest.jsonl';cfg=r/'configs/m5_0b_topology_bridge.json';assert lock['state']=='frozen_pre_abc';assert lock['manifest_sha256']==hashlib.sha256(m.read_bytes()).hexdigest();assert lock['config_sha256']==hashlib.sha256(cfg.read_bytes()).hexdigest();groups=[json.loads(x) for x in m.read_text().splitlines()];assert len(groups)==40 and all(len(g['candidates'])==4 for g in groups);assert all(c['legal_extraction'] and c['cec'] for g in groups for c in g['candidates']);print(json.dumps({'verified':True,'groups':len(groups),'candidates':160,'fingerprint':lock['fingerprint']}))
if __name__=='__main__':main()
