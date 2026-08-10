#!/usr/bin/env python3
import argparse,csv,hashlib,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_0b_v2';l=json.loads((o/'benchmark_lock.json').read_text());m=o/'benchmark_manifest.jsonl';cfg=r/'configs/m5_0b_topology_bridge.json'
 if l['fingerprint']!='d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035' or l['manifest_sha256']!=hashlib.sha256(m.read_bytes()).hexdigest():raise SystemExit('v2 lock mismatch')
 gs=[json.loads(x) for x in m.read_text().splitlines()]
 if len(gs)!=40 or any(len(g['candidates'])!=4 for g in gs):raise SystemExit('manifest count mismatch')
 for g in gs:
  for c in g['candidates']:
   pth=r/c['netlist_path']
   if hashlib.sha256(pth.read_bytes()).hexdigest()!=c['netlist_sha256']:raise SystemExit('netlist hash mismatch '+c['netlist_path'])
   if not c['legal_extraction'] or not c['cec']:raise SystemExit('pre-ABC validation missing')
 print(json.dumps({'verified':True,'groups':40,'assignments':160,'fingerprint':l['fingerprint']}))
if __name__=='__main__':main()
