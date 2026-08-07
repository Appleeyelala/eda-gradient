#!/usr/bin/env python3
import argparse,csv,hashlib,json,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b2_evaluation_api import encode_joint_choice,decode_joint_choice,select_candidate_from_scores
def readj(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def grad(scores,cfg,seed):
 torch.manual_seed(seed);a=torch.nn.Parameter(torch.zeros(2));b=torch.nn.Parameter(torch.zeros(2));o=torch.optim.Adam([a,b],lr=cfg['learning_rate']);c=torch.tensor(scores,dtype=a.dtype)
 for _ in range(cfg['steps']):
  pa=torch.softmax(a/cfg['temperature'],0);pb=torch.softmax(b/cfg['temperature'],0);loss=(pa[:,None]*pb[None,:]).reshape(-1).dot(c);o.zero_grad();loss.backward();o.step()
 pa=torch.softmax(a/cfg['temperature'],0);pb=torch.softmax(b/cfg['temperature'],0);return int(encode_joint_choice(int(a.argmax()),int(b.argmax()))),a.detach().tolist(),b.detach().tolist(),(pa[:,None]*pb[None,:]).reshape(-1).detach().tolist()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--prediction-code-commit',required=True);a=p.parse_args();root=a.root.resolve();out=root/'artifacts/m4_4c1'
 if (out/'prediction_lock.json').exists() or (out/'frozen_predictions.csv').exists():raise SystemExit('predictions already frozen')
 if subprocess.run(['git','rev-parse','HEAD'],cwd=root,capture_output=True,text=True).stdout.strip()!=a.prediction_code_commit:raise SystemExit('prediction code commit must equal HEAD')
 subprocess.run([sys.executable,str(root/'scripts/m4_4c1b_verify_locks.py'),'--root',str(root)],check=True)
 cfg=json.loads((root/'configs/m4_4c1b_confirmation.json').read_text());model=json.loads((root/'artifacts/m4_4c1a/canonical_freeze.json').read_text())['model'];mean=np.array(model['scaler_mean']);scale=np.array(model['scaler_scale']);coef=np.array(model['coef']);rows=[]
 for g in readj(out/'replication_manifest.jsonl'):
  cs=[]
  for c in sorted(g['candidates'],key=lambda x:(x['choice_a'],x['choice_b'])):
   proxy=float(c['aig_nodes'])*.04;x=np.array([proxy,float(c['inversion_edges']),float(c['depth'])]);score=float(np.dot((x-mean)/scale,coef)+model['intercept']);cs.append((c,proxy,score))
  proxy=np.array([x[1] for x in cs]);scores=np.array([x[2] for x in cs]);ridge=select_candidate_from_scores(scores);psel=select_candidate_from_scores(proxy);corner=np.array([float(np.dot(np.eye(4)[i],scores)) for i in range(4)]);soft=select_candidate_from_scores(corner)
  gs=[]
  for seed in cfg['gradient']['seeds']:
   hard,la,lb,prob=grad(scores,cfg['gradient'],seed)
   if encode_joint_choice(*decode_joint_choice(hard))!=hard or hard!=ridge:raise RuntimeError('%s gradient recovery/encoding failed'%g['group_id'])
   gs.append((seed,hard,la,lb,prob))
  for i,(c,pr,sc) in enumerate(cs):
   r={'group_id':g['group_id'],'candidate_id':c['candidate_id'],'selector_choice_a':c['choice_a'],'selector_choice_b':c['choice_b'],'joint_candidate_id':i,'topology_hash':c['topology_hash'],'canonical_proxy_score':pr,'canonical_ridge_hard_score':sc,'soft_one_hot_corner_score':corner[i],'proxy_selected_candidate':psel,'ridge_selected_candidate':ridge,'soft_corner_selected_candidate':soft}
   for seed,hard,la,lb,prob in gs:r['gradient_hardened_candidate_seed_%s'%seed]=hard;r['gradient_initial_logits_seed_%s'%seed]='[0.0,0.0]';r['gradient_final_logits_a_seed_%s'%seed]=json.dumps(la);r['gradient_final_logits_b_seed_%s'%seed]=json.dumps(lb);r['gradient_final_probabilities_seed_%s'%seed]=json.dumps(prob);r['gradient_vs_ridge_recovery_seed_%s'%seed]=hard==ridge
   rows.append(r)
 fields=list(rows[0]);
 with (out/'frozen_predictions.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
 h=hashlib.sha256((out/'frozen_predictions.csv').read_bytes()).hexdigest();lock=json.loads((out/'replication_lock.json').read_text());payload={'schema_version':1,'state':'frozen_pre_abc','c1_lock':lock['fingerprint'],'canonical_hashes':cfg['canonical_hashes'],'prediction_code_freeze_commit':a.prediction_code_commit,'evaluation_api_commit':'570a1dff794c3262fad98f80731e8bc5b69de971','prediction_sha256':h,'feature_schema':cfg['features'],'gradient':cfg['gradient'],'generated_at_utc':datetime.now(timezone.utc).isoformat(),'abc_labels_read':False}
 (out/'prediction_lock.json').write_text(json.dumps(payload,indent=2,sort_keys=True)+'\n');print(json.dumps({'rows':len(rows),'prediction_sha256':h,'abc_labels_read':False},sort_keys=True))
if __name__=='__main__':main()
