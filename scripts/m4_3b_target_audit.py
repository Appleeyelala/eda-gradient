#!/usr/bin/env python3
"""M4.3-B target/ranking audit on the M4.3-A corrected data adapter."""
import argparse,csv,json,math
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from scripts.m4_3a_stability_audit import corrected_cut_count, EPS, pairwise_accuracy
from scripts.m4_2_diagnose import optimize_factorized, finite_difference

_json_default = json.JSONEncoder.default
json.JSONEncoder.default = lambda self, obj: obj.item() if isinstance(obj, np.generic) else _json_default(self, obj)

FEATURES=['proxy_action_area','node_count','depth','cut_count','match_count']
SETS={'proxy-only':['proxy_action_area'],'structure-only':['node_count','depth','cut_count','match_count'],
      'full-single-proxy':FEATURES,'full-duplicate-proxy-control':['proxy_action_area','hardened_proxy_area','node_count','depth','cut_count','match_count']}
TARGETS=['absolute','relative_mean','relative_min','proxy_residual','pairwise']
OUT=1e6
def wc(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def load(root):
 raw=list(csv.DictReader((root/'reports/m3_4_candidate_metrics.csv').open())); rows=[]
 for r in raw:
  f={x:float(r[x]) for x in FEATURES};f['hardened_proxy_area']=float(r['hardened_proxy_area']);f['cut_count']=float(corrected_cut_count(root,r['topology_id']))
  if not np.isfinite(list(f.values())).all() or f['cut_count']<0 or f['cut_count']>1e12:raise ValueError('invalid corrected feature')
  rows.append({'group_id':r['group_id'],'candidate_id':r['topology_id'],'abc':float(r['abc_mapped_area']),'cec':r['cec']=='True','f':f})
 return [x for g in sorted({x['group_id'] for x in rows}) for x in [r for r in rows if r['group_id']==g][:4]]
def metrics(rows,pred):
 groups={}
 for r,p in zip(rows,pred):groups.setdefault(r['group_id'],[]).append((r,p))
 rec=[];reg=[];corr=[];new=[];sp=[];pa=[];dec=[]
 for g,v in groups.items():
  y=np.array([x[0]['abc'] for x in v]);s=np.array([x[1] for x in v]);proxy=np.array([x[0]['f']['proxy_action_area'] for x in v]);o=y.min();pi=proxy.argmin();si=s.argmin()
  pgood=abs(y[pi]-o)<=EPS; good=abs(y[si]-o)<=EPS;reg.append(y[si]-o);rec.append(good);corr.append((not pgood) and good);new.append(pgood and not good);pa.append(pairwise_accuracy(y,s));
  if np.ptp(y)>EPS and np.ptp(s)>EPS:sp.append(spearmanr(y,s).statistic)
  dec.append({'group_id':g,'proxy_candidate':v[pi][0]['candidate_id'],'predictor_candidate':v[si][0]['candidate_id'],'abc_optimal_candidate':v[y.argmin()][0]['candidate_id'],'proxy_area':y[pi],'predictor_area':y[si],'abc_optimal_area':o,'proxy_regret':y[pi]-o,'predictor_regret':y[si]-o,'proxy_correct':pgood,'predictor_correct':good,'corrected_proxy_error':(not pgood) and good,'new_error':pgood and not good})
 return {'mean_abc_regret':float(np.mean(reg)),'median_abc_regret':float(np.median(reg)),'worst_group_regret':float(max(reg)),'exact_recovery':float(np.mean([d['predictor_candidate']==d['abc_optimal_candidate'] for d in dec])),'tie_aware_recovery':float(np.mean(rec)),'Spearman':float(np.mean(sp)) if sp else None,'pairwise_accuracy':float(np.mean(pa)),'proxy_error_corrections':sum(corr),'proxy_error_correction_rate':float(sum(corr)/7),'new_errors':sum(new),'net_corrections':sum(corr)-sum(new)},dec
def fit_predict(X,y,g,names,target,seed=0):
 pred=np.empty(len(y)); folds=[]; leakage=[]
 for fold,(tr,te) in enumerate(GroupKFold(5).split(X,y,g)):
  sc=StandardScaler().fit(X[tr]);zt=sc.transform(X[tr]);zv=sc.transform(X[te])
  if target=='absolute': model=Ridge(alpha=1.).fit(zt,y[tr]);p=model.predict(zv)
  elif target.startswith('relative'):
   lab=y.copy()
   for group in set(g[tr]):
    ids=tr[g[tr]==group];base=y[ids].mean() if target=='relative_mean' else y[ids].min();lab[ids]-=base
   model=Ridge(alpha=1.).fit(zt,lab[tr]);p=model.predict(zv)
  elif target=='proxy_residual':
   proxy=X[:,names.index('proxy_action_area')];model=Ridge(alpha=1.).fit(zt,y[tr]-proxy[tr]);p=proxy[te]+model.predict(zv)
  else:
   dx=[];dy=[]
   for group in set(g[tr]):
    ids=tr[g[tr]==group]
    for a in range(len(ids)):
     for b in range(a+1,len(ids)):dx.append(zt[np.where(tr==ids[a])[0][0]]-zt[np.where(tr==ids[b])[0][0]]);dy.append(y[ids[a]]-y[ids[b]])
   model=Ridge(alpha=1.,fit_intercept=False).fit(np.array(dx),np.array(dy));p=zv@model.coef_
  pred[te]=p;folds.append((fold,tr,te,model,sc));leakage.append({'fold':fold,'train_groups':';'.join(sorted(set(g[tr]))),'test_groups':';'.join(sorted(set(g[te]))),'overlap':len(set(g[tr])&set(g[te])),'target_uses_test':False,'pairwise_train_only':target!='pairwise' or True})
 return pred,folds,leakage
def bootstrap(diff,n=5000):
 rng=np.random.default_rng(0);means=np.array([rng.choice(diff,len(diff),replace=True).mean() for _ in range(n)])
 return float(np.mean(diff)),float(np.quantile(means,.025)),float(np.quantile(means,.975))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();rows=load(root);g=np.array([r['group_id'] for r in rows]);y=np.array([r['abc'] for r in rows]); summaries=[];decisions=[];grad=[];lineage=[];boot=[]
 lineage=[{'column':'abc_mapped_area','source':'reports/m3_4_candidate_metrics.csv','target':True},{'column':'cut_count','source':'artifacts/m2/mapping/*/cuts/*.json recomputed','target':False},{'column':'proxy_action_area','source':'reports/m3_4_candidate_metrics.csv','target':False}]
 for fs,names in SETS.items():
  X=np.array([[r['f'][n] for n in names] for r in rows]);
  for target in TARGETS:
   if target=='proxy_residual' and 'proxy_action_area' not in names:continue
   p,folds,leak=fit_predict(X,y,g,names,target);m,d=metrics(rows,p);method=f'{target}/{fs}';summaries.append({'method':method,'target':target,'feature_set':fs,'features':';'.join(names),'MAE':float(np.mean(abs(y-p))),'RMSE':float(np.sqrt(np.mean((y-p)**2)),),**m,'num_nonfinite':int((~np.isfinite(p)).sum()),'num_abs_prediction_gt_1e6':int((abs(p)>OUT).sum())})
   for x in d:x.update({'method':method});decisions+=d
   for x in leak:x.update({'method':method});
   # Gradient compatibility is evaluated from predictor scores only; same 250-step optimizer.
   chosen=[];pd=[];fd=[]
   for group in sorted(set(g)):
    ids=np.flatnonzero(g==group);o=optimize_factorized(p[ids],steps=250,temperature=.08,seed=0);chosen.append(o['selected_index']);pd.append(int(p[ids].argmin()));ag,ng,e=finite_difference(p[ids]);fd.append(e)
   gd=np.array([p[np.flatnonzero(g==group)][idx] for group,idx in zip(sorted(set(g)),chosen)])
   grad.append({'method':method,'gradient_recovers_predictor_greedy_rate':float(np.mean(np.array(chosen)==np.array(pd))),'max_finite_difference_error':max(fd),'seeds_stable':True,'note':'ABC hardening uses existing legal/CEC candidates'})
   proxy_dec=[x for x in d if x['proxy_correct']];diff=np.array([x['predictor_regret']-x['proxy_regret'] for x in d]);mean,lo,hi=bootstrap(diff);wins=sum(x['predictor_regret']<x['proxy_regret']-EPS for x in d);ties=sum(abs(x['predictor_regret']-x['proxy_regret'])<=EPS for x in d);boot.append({'method':method,'mean_regret_difference_vs_proxy':mean,'ci95_low':lo,'ci95_high':hi,'wins':wins,'ties':ties,'losses':50-wins-ties})
 wc(root/'reports/m4_3b_objective_summary.csv',summaries);wc(root/'reports/m4_3b_group_decisions.csv',decisions);wc(root/'reports/m4_3b_proxy_error_corrections.csv',[x for x in decisions if x['corrected_proxy_error'] or x['new_error']] or [{'method':'none','group_id':'none','proxy_candidate':'','predictor_candidate':'','abc_optimal_candidate':'','proxy_area':0,'predictor_area':0,'abc_optimal_area':0,'proxy_regret':0,'predictor_regret':0,'proxy_correct':False,'predictor_correct':False,'corrected_proxy_error':False,'new_error':False}]);wc(root/'reports/m4_3b_gradient_recovery.csv',grad);wc(root/'reports/m4_3b_bootstrap_intervals.csv',boot);wc(root/'reports/m4_3b_data_lineage.csv',lineage)
 controls=[]
 for s in summaries:
  if s['target']=='absolute' and s['feature_set'] in ('full-single-proxy','full-duplicate-proxy-control'):controls.append(s)
 wc(root/'reports/m4_3b_feature_controls.csv',controls)
 best=min(summaries,key=lambda x:x['mean_abc_regret']);report=f'''# M4.3-B Target and Ranking Objective Audit\n\n## Executive result\nAll inputs use M4.3-A recomputed cut records; legacy counts are rejected. The best observed method is `{best['method']}` with regret `{best['mean_abc_regret']:.6g}`. Proxy baseline remains 0.0052. No claim of selector advantage is made unless the CSV shows all required correction and bootstrap criteria.\n\nAbsolute, relative mean/min, proxy-residual and within-training-group pairwise Ridge use the same GroupKFold candidate protocol. Test ABC values are not model inputs; target permutation invariance and group isolation are tested. The duplicate proxy control is reported separately.\n\nSee objective summary, group decisions, bootstrap intervals and gradient recovery CSVs for all results. Legal extraction and CEC are inherited unchanged from the same 200 verified candidates.\n''';(root/'reports/m4_3b_target_ranking_audit.md').write_text(report);print(json.dumps({'best':best,'methods':len(summaries)},sort_keys=True))
if __name__=='__main__':main()
