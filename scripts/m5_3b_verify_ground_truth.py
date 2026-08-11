#!/usr/bin/env python3
import argparse,csv,hashlib,json,math
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
 with Path(p).open() as h:return list(csv.DictReader(h))
def jsonl(p):
 return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();o=r/'artifacts/m5_3b';m=jsonl(r/'artifacts/m5_3a/fresh_manifest.jsonl');maprows=jsonl(o/'formal_mapping.jsonl'); pred=rows(r/'artifacts/m5_3a/frozen_predictions.csv'); keys=lambda x:(x['group_id'],str(x.get('assignment_id',x.get('assignment'))),x['candidate_id'],x['topology_hash'],x['netlist_sha256']); mk={keys(x):x for x in maprows};pk={keys(x):x for x in pred}; joined=[];fail=[]
 for k,p in pk.items():
  q=mk.get(k)
  if q is None: fail.append({'key':repr(k),'reason':'missing_ground_truth'})
  else: joined.append({**p,**{'abc_mapped_area':q['abc_mapped_area'],'mapped_cells':q['mapped_cells'],'mapped_cec':q['mapped_cec'],'mapping_status':q['mapping_status'],'family':q['family']}})
 if len(joined)!=800 or fail: raise SystemExit('ground truth join failed')
 with (r/'reports/m5_3b_candidate_results.csv').open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(joined[0]),lineterminator='\n');w.writeheader();w.writerows(joined)
 with (r/'reports/m5_3b_join_failures.csv').open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=['key','reason'],lineterminator='\n');w.writeheader();w.writerows(fail or [{'key':'none','reason':'none'}])
 print(json.dumps({'joined':len(joined),'failures':len(fail)}))
if __name__=='__main__':main()
