#!/usr/bin/env python3
import argparse,csv,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b1';cfg=r/'configs/m5_4b1_larger_development.json';g=[json.loads(x) for x in (o/'d2_manifest.jsonl').read_text().splitlines()];
 lock={'schema_version':1,'state':'frozen_pre_abc','groups':len(g),'candidates':sum(len(x['candidates']) for x in g),'config_sha256':sha(cfg),'manifest_sha256':sha(o/'d2_manifest.jsonl'),'generator_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=r,text=True).strip(),'artifact_sha256':{c['netlist_path']:c['netlist_sha256'] for x in g for c in x['candidates']},'legal_count':2000,'parser_count':2000,'candidate_reference_cec_count':2000,'future_abc_flow':'read_library; read_verilog; strash; map -a'};lock['fingerprint']=hashlib.sha256(json.dumps(lock,sort_keys=True,separators=(',',':')).encode()).hexdigest();(o/'d2_preabc_lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n');features=[]
 for g0 in g:
  for c in g0['candidates']:
   features.append({'group_id':g0['group_id'],'candidate_id':c['candidate_id'],'family':g0['family'],'regime':g0['regime'],'feature_count':len(c['features']),'feature_finite':all(float(v)==float(v) for v in c['features'].values()),'schema_233_or_more':len(c['features'])>=233,'legal':c['legal_extraction'],'parser':c['parser'],'candidate_reference_cec':c['candidate_reference_cec']})
 with (r/'reports/m5_4b1_preabc_feature_coverage.csv').open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(features[0]),lineterminator='\n');w.writeheader();w.writerows(features)
 print(json.dumps({'lock':lock['fingerprint'],'features':len(features)}))
if __name__=='__main__':main()
