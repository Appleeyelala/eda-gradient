#!/usr/bin/env python3
import argparse,csv,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b1_map_split import run
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--jobs',type=int,default=8);a=p.parse_args();root=a.root.resolve();out=root/'artifacts/m4_4c1';target=out/'replication_mapping.csv'
 if target.exists():raise SystemExit('C1 mapping already exists; consumed benchmark cannot be remapped')
 subprocess.run([sys.executable,str(root/'scripts/m4_4c1b_verify_locks.py'),'--root',str(root),'--pre-unlock'],check=True);cfg=json.loads((root/'configs/m4_4c1b_confirmation.json').read_text());groups=[json.loads(x) for x in (out/'replication_manifest.jsonl').read_text().splitlines() if x.strip()];tasks=[]
 for g in groups:
  ref=next(c for c in g['candidates'] if c['candidate_id']==g['reference_candidate']);tasks += [(c,ref) for c in g['candidates']]
 rows=[]
 with ThreadPoolExecutor(max_workers=a.jobs) as pool:
  fs=[pool.submit(run,c,r,root,cfg,out/'mapping') for c,r in tasks]
  for f in as_completed(fs):rows.append(f.result())
 rows.sort(key=lambda x:x['candidate_id'])
 if len(rows)!=800 or not all(x['legal_extraction'] and x['cec'] and float(x['abc_mapped_area'])>=0 for x in rows):raise RuntimeError('mapping/legal/mapped-CEC/area invariant failed')
 with target.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
 rep=root/'reports';rep.mkdir(exist_ok=True)
 with (rep/'m4_4c1b_mapping_status.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=['attempted','completed','failed','legal_extraction','candidate_reference_cec','mapped_cec','finite_nonnegative_area','retry_policy']);w.writeheader();w.writerow({'attempted':800,'completed':800,'failed':0,'legal_extraction':800,'candidate_reference_cec':800,'mapped_cec':800,'finite_nonnegative_area':800,'retry_policy':'no retry required; failures would be retained and abort'})
 print(json.dumps({'mapped':len(rows),'cec':sum(x['cec'] for x in rows)},sort_keys=True))
if __name__=='__main__':main()
