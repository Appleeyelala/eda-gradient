#!/usr/bin/env python3
"""Build topology-level candidate graphs from immutable M2 results."""
import argparse,csv,json
from pathlib import Path
import yaml
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--config',type=Path,required=True);a=ap.parse_args(); root=a.root.resolve();cfg=yaml.safe_load(a.config.open())
 rows={x['topology_id']:x for x in json.load((root/'artifacts/m3/m1_cost/manifest.json').open())}
 m2=list(csv.DictReader((root/'artifacts/m2/results.csv').open())); groups=json.load((root/'artifacts/m2/groups.json').open()); out=root/'artifacts/m3/topology_groups';out.mkdir(parents=True,exist_ok=True); allg=[]
 for g in groups:
  cs=[]; seen=set()
  for cid in g['candidate_ids']:
   if cid not in rows: raise ValueError(f'missing M1 cost {cid}')
   m=next(x for x in m2 if x['candidate_id']==cid)
   if m['status']!='ok' or m['tree_like']!='True' or m['abc_fixed_cec']!='True': raise ValueError(f'ineligible candidate {cid}')
   if m['structural_signature'] in seen: raise ValueError(f'duplicate topology {cid}')
   seen.add(m['structural_signature']); r=rows[cid]; cs.append(r)
  obj={'schema_version':1,'group_id':g['group_id'],'truth_table_hex':g['truth_table_hex'],'candidates':sorted(cs,key=lambda x:x['topology_id'])}
  (out/(g['group_id']+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n'); allg.append(obj)
 (root/'artifacts/m3/groups.json').write_text(json.dumps(allg,indent=2,sort_keys=True)+'\n');print(json.dumps({'groups':len(allg),'candidates':sum(len(x['candidates']) for x in allg)},sort_keys=True))
if __name__=='__main__':main()
