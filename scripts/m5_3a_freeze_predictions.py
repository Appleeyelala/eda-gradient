#!/usr/bin/env python3
"""Run frozen final-model inference and the fixed exact-soft gradient before ABC."""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np, torch
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import topology_descriptors

def sha_file(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write_csv(path,rows):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def canonical_hash(v): return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);args=ap.parse_args();root=args.root.resolve();out=root/'artifacts/m5_3a';lock=json.loads((out/'fresh_benchmark_lock.json').read_text());model=json.loads((out/'final_model.json').read_text());freeze=json.loads((out/'final_model_freeze.json').read_text());cfg=json.loads((root/'configs/m5_2d_gradient_audit.json').read_text())
 if lock['state']!='frozen_pre_abc' or lock['abc_mapped_area_count']!=0:raise SystemExit('fresh benchmark is not pre-ABC locked')
 groups=[json.loads(x) for x in (out/'fresh_manifest.jsonl').read_text().splitlines() if x]
 names=model['feature_names'];mean=np.asarray(model['scaler_mean'],dtype=np.float64);scale=np.asarray(model['scaler_scale'],dtype=np.float64);coef=np.asarray(model['coefficients'],dtype=np.float64);inter=float(model['intercept'])
 rows=[];summary=[]
 for group in groups:
  local=[]
  for c in sorted(group['candidates'],key=lambda x:x['assignment_id']):
   path=root/c['netlist_path'];top,base=candidate_frontend_features(path);_,desc=topology_descriptors(path);f={**base,**desc,'proxy':base['unique_dag_node_count']}
   if top!=c['topology_hash'] or any(n not in f for n in names):raise SystemExit('feature/hash mismatch '+c['candidate_id'])
   score=inter+float(np.dot((np.asarray([f[n] for n in names])-mean)/scale,coef));local.append((c,f,score))
  scores=torch.tensor([x[2] for x in local],dtype=torch.float64);corner=int(torch.argmin(scores));la=torch.zeros(2,dtype=torch.float64,requires_grad=True);lb=torch.zeros(2,dtype=torch.float64,requires_grad=True);opt=torch.optim.Adam((la,lb),lr=cfg['learning_rate'])
  for _ in range(cfg['steps']):
   joint=(torch.softmax(la/cfg['temperature'],0)[:,None]*torch.softmax(lb/cfg['temperature'],0)[None,:]).reshape(4); objective=joint@scores;opt.zero_grad();objective.backward();opt.step()
  gradient=int(torch.argmax(la))*2+int(torch.argmax(lb));proxy=min(range(4),key=lambda i:(float(local[i][1]['proxy']),i))
  hard_error=max(abs(float(scores[i])-(inter+float(np.dot((np.asarray([local[i][1][n] for n in names])-mean)/scale,coef)))) for i in range(4))
  for i,(c,f,score) in enumerate(local): rows.append({'group_id':group['group_id'],'assignment_id':i,'candidate_id':c['candidate_id'],'topology_hash':c['topology_hash'],'netlist_sha256':c['netlist_sha256'],'canonical_proxy_score':f['proxy'],'frozen_ridge_hard_score':score,'soft_corner_score':score,'proxy_candidate':proxy,'predictor_candidate':corner,'soft_corner_candidate':corner,'gradient_candidate':gradient,'gradient_recovers_predictor':gradient==corner,'gradient_recovers_corner':gradient==corner,'final_logits_a':json.dumps(la.detach().tolist()),'final_logits_b':json.dumps(lb.detach().tolist()),'final_probabilities_a':json.dumps(torch.softmax(la/cfg['temperature'],0).detach().tolist()),'final_probabilities_b':json.dumps(torch.softmax(lb/cfg['temperature'],0).detach().tolist())})
  summary.append({'group_id':group['group_id'],'proxy_candidate':proxy,'predictor_candidate':corner,'soft_corner_candidate':corner,'gradient_candidate':gradient,'gradient_recovers_predictor':gradient==corner,'corner_max_error':hard_error,'nan_inf':not bool(torch.isfinite(scores).all()),'abc_mapped_area_present':False})
 write_csv(out/'frozen_predictions.csv',rows);write_csv(root/'reports/m5_3a_prediction_summary.csv',summary)
 prediction_lock={'schema_version':1,'benchmark_fingerprint':lock['fingerprint'],'model_parameter_hash':freeze['parameter_hash'],'model_preprocessing_hash':freeze['preprocessing_hash'],'model_training_lineage_hash':freeze['training_lineage_hash'],'model_freeze_bundle_hash':freeze['freeze_bundle_hash'],'feature_schema_hash':model['preprocessing']['feature_schema_hash'],'gradient_config_hash':sha_file(root/'configs/m5_2d_gradient_audit.json'),'prediction_code_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'prediction_csv_sha256':sha_file(out/'frozen_predictions.csv'),'formal_abc_mapped_area_count':0}
 prediction_lock['fingerprint']=canonical_hash(prediction_lock);(out/'prediction_lock.json').write_text(json.dumps(prediction_lock,sort_keys=True,indent=2)+'\n')
 print(json.dumps({'predictions':len(rows),'gradient_recovery':sum(x['gradient_recovers_predictor'] for x in summary),'lock':prediction_lock['fingerprint']}))
if __name__=='__main__':main()
