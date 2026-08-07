#!/usr/bin/env python3
"""M4.4-B2 fixed-config evaluation; labels are never inputs to prediction."""
import argparse,csv,hashlib,json,math,subprocess,sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_2_diagnose import optimize_factorized,finite_difference
from m4_4b2_evaluation_api import (DEFAULT_TIE_TOLERANCE, evaluate_selected_candidate,
                                    select_candidate_from_scores)

def sha(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read_csv(p):
 with p.open() as f:return list(csv.DictReader(f))
def wc(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 if not rows:return
 fields=[]
 for row in rows:
  for key in row:
   if key not in fields:fields.append(key)
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def load(root, split):
 p=root/'artifacts/m4_4b1'/f'{split}_mapping.csv'
 rows=[]
 groups={g['group_id']:g for g in manifest(root)}
 for x in read_csv(p):
  if not (x['legal_extraction']=='True' and x['cec']=='True'):raise ValueError('illegal/CEC failure in locked data')
  choice=int(x['choice_a'])*2+int(x['choice_b'])
  candidate=groups[x['group_id']]['candidates'][choice]
  if x['candidate_id'] != candidate['candidate_id'] or not x['artifact_path'].endswith(x['candidate_id']):
   raise ValueError(f"{x['group_id']}: mapping candidate/topology artifact join mismatch for choice {choice}")
  inv=float(candidate['inversion_edges'])
  rows.append({'split':split,'group_id':x['group_id'],'candidate_id':x['candidate_id'],'topology_hash':candidate['topology_hash'],'choice':choice,'abc':float(x['abc_mapped_area']),'proxy_action_area':float(x['proxy_action_area']),'aig_nodes':float(x['aig_nodes']),'depth':float(x['depth']),'inversion_edges':inv,'legal':True,'cec':True})
 return sorted(rows,key=lambda x:(x['group_id'],x['choice']))
def manifest(root):return [json.loads(x) for x in (root/'artifacts/m4_4b1/benchmark_manifest.jsonl').read_text().splitlines()]
def fit_predict(train,test,features,target,alpha):
 X=np.array([[r[f] for f in features] for r in train]); xt=np.array([[r[f] for f in features] for r in test]); y=np.array([r['abc']-(r['proxy_action_area'] if target=='proxy_residual' else 0) for r in train])
 if not(np.isfinite(X).all() and np.isfinite(xt).all() and np.isfinite(y).all()):raise ValueError('NaN/Inf input rejected')
 scaler=StandardScaler().fit(X);model=Ridge(alpha=alpha).fit(scaler.transform(X),y);base=np.array([r['proxy_action_area'] for r in test]) if target=='proxy_residual' else 0
 return np.asarray(model.predict(scaler.transform(xt)))+base,{'features':features,'target':target,'alpha':alpha,'scaler_mean':scaler.mean_.tolist(),'scaler_scale':scaler.scale_.tolist(),'coef':model.coef_.tolist(),'intercept':float(model.intercept_)}
def evaluate_groups(rows,score_by_group,selected_by_group,method,split,config,seed):
 """Evaluate explicit selected IDs; selection and evaluation never share an input."""
 out=[];by={}
 for r in rows:by.setdefault(r['group_id'],[]).append(r)
 for gid,q in by.items():
  q=sorted(q,key=lambda x:x['choice']);a=np.array([x['abc'] for x in q],dtype=float);p=np.asarray(score_by_group[gid],dtype=float);proxy=np.array([x['proxy_action_area'] for x in q],dtype=float)
  if p.shape != a.shape:raise ValueError(f'{gid}: score/candidate shape mismatch')
  select_candidate_from_scores(p);xi=select_candidate_from_scores(proxy);ids=[x['candidate_id'] for x in q];topologies=[x['topology_hash'] for x in q];selected=evaluate_selected_candidate(gid,selected_by_group[gid],a,DEFAULT_TIE_TOLERANCE,ids,topologies);proxym=evaluate_selected_candidate(gid,xi,a,DEFAULT_TIE_TOLERANCE,ids,topologies);oi=int(a.argmin());best=selected.minimum_abc_area;pc=selected.selected_abc_area;xc=proxym.selected_abc_area
  out.append({'split':split,'config':config,'method':method,'seed':seed,'group_id':gid,'proxy_selected_candidate':xi,'selected_candidate_id':selected.selected_candidate_id,'abc_optimal_candidate':oi,'proxy_area':xc,'selected_area':pc,'abc_opt_area':best,'proxy_regret':proxym.regret,'regret':selected.regret,'exact_recovery':selected.exact_abc_optimum_recovery,'tie_aware_recovery':selected.tie_aware_abc_optimum_recovery,'proxy_correct':proxym.tie_aware_abc_optimum_recovery,'corrected_proxy_error':not proxym.tie_aware_abc_optimum_recovery and selected.tie_aware_abc_optimum_recovery,'new_error':proxym.tie_aware_abc_optimum_recovery and not selected.tie_aware_abc_optimum_recovery,'spearman':float(spearmanr(a,p).statistic) if np.ptp(a)>1e-9 and np.ptp(p)>1e-9 else 1.0,'pairwise_accuracy':sum((a[i]-a[j])*(p[i]-p[j])>0 for i in range(4) for j in range(i+1,4) if abs(a[i]-a[j])>1e-9)/max(1,sum(abs(a[i]-a[j])>1e-9 for i in range(4) for j in range(i+1,4)))})
 return out
def evaluate_groups_from_scores(rows,pred,method,split,config,seed):
 by={};
 for r,v in zip(rows,pred):by.setdefault(r['group_id'],[]).append((r['choice'],float(v)))
 scores={g:np.array([v for _,v in sorted(q)],dtype=float) for g,q in by.items()}
 return evaluate_groups(rows,scores,{g:select_candidate_from_scores(v) for g,v in scores.items()},method,split,config,seed)
def summary(groups):
 r=np.array([x['regret'] for x in groups]);d=np.array([x['proxy_regret'] for x in groups]);return {'groups':len(groups),'mean_abc_regret':float(r.mean()),'median_abc_regret':float(np.median(r)),'worst_abc_regret':float(r.max()),'exact_recovery':float(np.mean([x['exact_recovery'] for x in groups])),'tie_aware_recovery':float(np.mean([x['tie_aware_recovery'] for x in groups])),'mean_spearman':float(np.mean([x['spearman'] for x in groups])),'mean_pairwise_accuracy':float(np.mean([x['pairwise_accuracy'] for x in groups])),'proxy_error_corrections':sum(x['corrected_proxy_error'] for x in groups),'new_errors':sum(x['new_error'] for x in groups),'net_corrections':sum(x['corrected_proxy_error'] for x in groups)-sum(x['new_error'] for x in groups),'win_groups':sum(x['regret']<x['proxy_regret']-1e-9 for x in groups),'tie_groups':sum(abs(x['regret']-x['proxy_regret'])<=1e-9 for x in groups),'loss_groups':sum(x['regret']>x['proxy_regret']+1e-9 for x in groups)}
def bootstrap(groups,rng=np.random.default_rng(4442)):
 d=np.array([x['regret']-x['proxy_regret'] for x in groups]);draw=np.array([rng.choice(d,len(d),replace=True).mean() for _ in range(5000)]);return {'mean_regret_difference_vs_proxy':float(d.mean()),'ci95_low':float(np.quantile(draw,.025)),'ci95_high':float(np.quantile(draw,.975))}
def configs(c):return [('old_structure_absolute','old_structure_absolute','absolute'),('new_feature_absolute','new_feature_absolute','absolute'),('proxy_new_feature_absolute','proxy_new_feature_absolute','absolute'),('proxy_residual','proxy_residual','proxy_residual')]
def evaluate_dev(root,c):
 rows=load(root,'development');groups=np.array([x['group_id'] for x in rows]);allg=[];summ=[];models=[]
 # Baselines are deterministic and reported once per seed for a common table.
 for seed in c['seeds']:
  for name,feature,target in configs(c):
   pred=np.empty(len(rows));fold_models=[]
   for tr,te in GroupKFold(5).split(rows,groups=groups):
    pp,m=fit_predict([rows[i] for i in tr],[rows[i] for i in te],c['feature_sets'][feature],target,c['ridge_alpha']);pred[te]=pp;fold_models.append(m)
   gs=evaluate_groups_from_scores(rows,pred,'predictor_greedy','development',name,seed);allg+=gs;actual=np.array([x['abc'] for x in rows]);summ.append({'split':'development','config':name,'method':'predictor_greedy','seed':seed,**summary(gs),'mae':float(np.mean(abs(pred-actual))),'rmse':float(np.sqrt(np.mean((pred-actual)**2)))});models.append((name,fold_models))
  proxy=evaluate_groups_from_scores(rows,np.array([x['proxy_action_area'] for x in rows]),'canonical_proxy_greedy','development','canonical_proxy',seed);allg+=proxy;summ.append({'split':'development','config':'canonical_proxy','method':'canonical_proxy_greedy','seed':seed,**summary(proxy),'mae':'','rmse':''})
  node=evaluate_groups_from_scores(rows,np.array([x['aig_nodes'] for x in rows]),'node_count_greedy','development','node_count',seed);allg+=node;summ.append({'split':'development','config':'node_count','method':'node_count_greedy','seed':seed,**summary(node),'mae':'','rmse':''})
  rnd=[]
  for gid in sorted(set(groups)):
   q=[i for i,x in enumerate(rows) if x['group_id']==gid];choice=np.random.default_rng(seed+sum(map(ord,gid))).integers(4);score=np.arange(4,dtype=float);score[choice]=-1.0;rnd+=evaluate_groups([rows[i] for i in q],{gid:score},{gid:int(choice)},'random','development','random',seed)
  allg+=rnd;summ.append({'split':'development','config':'random','method':'random','seed':seed,**summary(rnd),'mae':'','rmse':''})
  # Gradient is only prescribed for the main canonical-proxy + new feature score.
  pred=np.empty(len(rows));
  for tr,te in GroupKFold(5).split(rows,groups=groups):pred[te]=fit_predict([rows[i] for i in tr],[rows[i] for i in te],c['feature_sets']['proxy_new_feature_absolute'],'absolute',c['ridge_alpha'])[0]
  gp=[];recovery=[];fd=[]
  for gid in sorted(set(groups)):
   ids=[i for i,x in enumerate(rows) if x['group_id']==gid];cost=pred[ids];o=optimize_factorized(cost,steps=c['gradient']['steps'],temperature=c['gradient']['temperature'],seed=seed);hard=o['selected_index'];pgr=select_candidate_from_scores(cost);recovery.append(hard==pgr);ag,ng,e=finite_difference(cost,temperature=c['gradient']['temperature']);fd.append(e);gp+=evaluate_groups([rows[i] for i in ids],{gid:cost},{gid:hard},'factorized_gradient','development','proxy_new_feature_absolute',seed)
  allg+=gp;summ.append({'split':'development','config':'proxy_new_feature_absolute','method':'factorized_gradient','seed':seed,**summary(gp),'mae':'','rmse':'','predictor_greedy_recovery':float(np.mean(recovery)),'max_finite_difference_error':max(fd)})
 return allg,summ
def evaluate_fixed(root,c,split,train_splits):
 train=sum((load(root,s) for s in train_splits),[]);test=load(root,split);allg=[];summ=[];models=[]
 for seed in c['seeds']:
  for name,feature,target in configs(c):
   pred,m=fit_predict(train,test,c['feature_sets'][feature],target,c['ridge_alpha']);gs=evaluate_groups_from_scores(test,pred,'predictor_greedy',split,name,seed);allg+=gs;actual=np.array([x['abc'] for x in test]);summ.append({'split':split,'config':name,'method':'predictor_greedy','seed':seed,**summary(gs),'mae':float(np.mean(abs(pred-actual))),'rmse':float(np.sqrt(np.mean((pred-actual)**2)))});models.append((name,m))
  proxy=evaluate_groups_from_scores(test,np.array([x['proxy_action_area'] for x in test]),'canonical_proxy_greedy',split,'canonical_proxy',seed);allg+=proxy;summ.append({'split':split,'config':'canonical_proxy','method':'canonical_proxy_greedy','seed':seed,**summary(proxy),'mae':'','rmse':''})
  pred,m=fit_predict(train,test,c['feature_sets']['proxy_new_feature_absolute'],'absolute',c['ridge_alpha']);gp=[];rec=[];fd=[]
  for gid in sorted({x['group_id'] for x in test}):
   ids=[i for i,x in enumerate(test) if x['group_id']==gid];cost=pred[ids];o=optimize_factorized(cost,steps=c['gradient']['steps'],temperature=c['gradient']['temperature'],seed=seed);rec.append(o['selected_index']==select_candidate_from_scores(cost));ag,ng,e=finite_difference(cost,temperature=c['gradient']['temperature']);fd.append(e);gp+=evaluate_groups([test[i] for i in ids],{gid:cost},{gid:o['selected_index']},'factorized_gradient',split,'proxy_new_feature_absolute',seed)
  allg+=gp;summ.append({'split':split,'config':'proxy_new_feature_absolute','method':'factorized_gradient','seed':seed,**summary(gp),'mae':'','rmse':'','predictor_greedy_recovery':float(np.mean(rec)),'max_finite_difference_error':max(fd)});models.append(('proxy_new_feature_absolute',m))
 return allg,summ,models
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--phase',choices=['development_validation','freeze','final'],required=True);ap.add_argument('--code-commit');a=ap.parse_args();root=a.root.resolve();c=json.loads((root/'configs/m4_4b2_frozen_eval.json').read_text());out=root/'artifacts/m4_4b2';reports=root/'reports';out.mkdir(exist_ok=True)
 check=subprocess.run([sys.executable,str(root/'scripts/m4_4b1_verify_lock.py'),'--root',str(root)],capture_output=True,text=True)
 if check.returncode:raise RuntimeError('benchmark lock verification failed')
 if a.phase=='development_validation':
  gd,sd=evaluate_dev(root,c);gv,sv,_=evaluate_fixed(root,c,'locked_validation',['development']);wc(reports/'m4_4b2_development_results.csv',sd);wc(reports/'m4_4b2_validation_results.csv',sv);wc(reports/'m4_4b2_group_decisions.csv',gd+gv);wc(reports/'m4_4b2_bootstrap.csv',[{'split':'locked_validation','config':x['config'],'method':x['method'],**bootstrap([g for g in gv if g['config']==x['config'] and g['method']==x['method'] and x['seed']==0])} for x in sv if x['seed']==0]);wc(reports/'m4_4b2_lineage.csv',[{'column':'abc_mapped_area','source':'artifacts/m4_4b1/{development,locked_validation}_mapping.csv','role':'target/evaluation'},{'column':'proxy_action_area','source':c['canonical_proxy'],'role':'feature/baseline'},{'column':'inversion_edges','source':'locked benchmark manifest','role':'feature'},{'column':'cut_count','source':'not read; no legacy M2 cut count','role':'excluded'}]);print(json.dumps({'development_rows':len(sd),'validation_rows':len(sv)},sort_keys=True));return
 if a.phase=='freeze':
  if not a.code_commit:raise ValueError('--code-commit is required')
  train=load(root,'development');_,m=fit_predict(train,train,c['feature_sets']['proxy_new_feature_absolute'],'absolute',c['ridge_alpha']);freeze={'schema_version':1,'training_split':'development','selected_feature_set':'proxy_new_feature_absolute','selected_target':'absolute','alpha':c['ridge_alpha'],'scaler_fingerprint':sha({'mean':m['scaler_mean'],'scale':m['scaler_scale']}),'model_coefficients_hash':sha(m),'gradient':c['gradient'],'random_seeds':c['seeds'],'code_commit':a.code_commit,'benchmark_lock_fingerprint':c['benchmark_lock_fingerprint'],'selection_rule':c['validation_selection_rule'],'final_retrain_rule':c['final_retrain_rule']};(out/'model_freeze.json').write_text(json.dumps(freeze,indent=2,sort_keys=True)+'\n');(reports/'m4_4b2_model_freeze.json').write_text(json.dumps(freeze,indent=2,sort_keys=True)+'\n');print(json.dumps(freeze,sort_keys=True));return
 freeze=json.loads((out/'model_freeze.json').read_text());
 if freeze['benchmark_lock_fingerprint']!=c['benchmark_lock_fingerprint']:raise ValueError('freeze/benchmark mismatch')
 gf,sf,models=evaluate_fixed(root,c,'final_test',['development','locked_validation']);wc(reports/'m4_4b2_final_results.csv',sf);existing=read_csv(reports/'m4_4b2_group_decisions.csv');wc(reports/'m4_4b2_group_decisions.csv',existing+gf);existing_b=read_csv(reports/'m4_4b2_bootstrap.csv');wc(reports/'m4_4b2_bootstrap.csv',existing_b+[{'split':'final_test','config':x['config'],'method':x['method'],**bootstrap([g for g in gf if g['config']==x['config'] and g['method']==x['method'] and x['seed']==0])} for x in sf if x['seed']==0]);report=f'# M4.4-B2 Frozen Baseline and Final Evaluation\n\nBenchmark lock: `{c["benchmark_lock_fingerprint"]}`. Configs, target, alpha, scaler rule, seeds and gradient settings were pre-registered in `configs/m4_4b2_frozen_eval.json`. Final mapping occurred only after `model_freeze.json`; final labels are evaluation-only. See CSVs for every pre-registered configuration and group decision. No selector advantage is claimed without the final hard-ABC, correction, bootstrap, and leakage criteria.\n';(reports/'m4_4b2_frozen_baseline_evaluation.md').write_text(report);print(json.dumps({'final_rows':len(sf),'retrain_model_hash':sha(models)},sort_keys=True))
if __name__=='__main__':main()
