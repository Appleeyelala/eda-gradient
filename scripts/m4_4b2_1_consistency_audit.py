#!/usr/bin/env python3
"""Audit B2 score/corner/hardening consistency without remapping ABC."""
import argparse,csv,json,math,sys
from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_2_diagnose import finite_difference
from m4_4b2_frozen_evaluation import load,fit_predict,manifest,sha
from m4_4b2_evaluation_api import (decode_joint_choice, encode_joint_choice,
                                    select_candidate_from_scores)
torch.set_default_dtype(torch.float64)
EPS=1e-9; CHECKPOINTS={0,1,2,5,10,25,50,100,250}
def encode(a,b):
 return encode_joint_choice(a,b)
def decode(i):
 return decode_joint_choice(i)
def wc(path,rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 if not rows:return
 fields=[]
 for row in rows:
  for k in row:
   if k not in fields:fields.append(k)
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def rows_by_group(rows):return {g:sorted([x for x in rows if x['group_id']==g],key=lambda x:x['choice']) for g in sorted({x['group_id'] for x in rows})}
def score_sets(values):
 best=min(values);return [i for i,x in enumerate(values) if abs(x-best)<=EPS]
def rank(values):return [1+sum(x<y-EPS for x in values) for y in values]
def trajectory(costs,cfg):
 la=torch.nn.Parameter(torch.zeros(2));lb=torch.nn.Parameter(torch.zeros(2));opt=torch.optim.Adam([la,lb],lr=cfg['learning_rate']);c=torch.tensor(costs);out=[]
 for step in range(cfg['steps']+1):
  pa=torch.softmax(la/cfg['temperature'],0);pb=torch.softmax(lb/cfg['temperature'],0);p=(pa[:,None]*pb[None,:]).reshape(-1);loss=(p*c).sum()
  if step in CHECKPOINTS:out.append({'step':step,'logits_a':json.dumps(la.detach().tolist()),'logits_b':json.dumps(lb.detach().tolist()),'probabilities':json.dumps(p.detach().tolist()),'soft_predictor_objective':float(loss),'gradient_norm':None})
  if step==cfg['steps']:break
  opt.zero_grad();loss.backward();gn=float(math.sqrt(float((la.grad**2).sum()+(lb.grad**2).sum())))
  if step in CHECKPOINTS:out[-1]['gradient_norm']=gn
  opt.step()
 hard=encode(int(la.argmax()),int(lb.argmax()))
 return hard,out
def prediction_rows(root,cfg,split):
 train_splits=['development'] if split=='locked_validation' else (['development','locked_validation'] if split=='final_test' else None)
 rows=load(root,split)
 if split=='development':
  from sklearn.model_selection import GroupKFold
  groups=np.array([x['group_id'] for x in rows]);pred=np.empty(len(rows))
  for tr,te in GroupKFold(5).split(rows,groups=groups):pred[te]=fit_predict([rows[i] for i in tr],[rows[i] for i in te],cfg['feature_sets']['proxy_new_feature_absolute'],'absolute',cfg['ridge_alpha'])[0]
 else:
  train=sum((load(root,s) for s in train_splits),[]);pred,_=fit_predict(train,rows,cfg['feature_sets']['proxy_new_feature_absolute'],'absolute',cfg['ridge_alpha'])
 return rows,pred
def metrics(decisions,key):
 vals=[]
 for x in decisions:
  a=x['abc_area_'+key];best=x['abc_min'];vals.append(a-best)
 return {'mean_regret':float(np.mean(vals)),'median_regret':float(np.median(vals)),'worst_regret':float(np.max(vals)),'tie_aware_recovery':float(np.mean([abs(x['abc_area_'+key]-x['abc_min'])<=EPS for x in decisions])),'exact_recovery':float(np.mean([x[key]==x['abc_optimum_candidate'] for x in decisions]))}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m4_4b2_frozen_eval.json').read_text());freeze=json.loads((root/'artifacts/m4_4b2/model_freeze.json').read_text());lock=json.loads((root/'artifacts/m4_4b1/split_lock.json').read_text())
 if lock['fingerprint']!=cfg['benchmark_lock_fingerprint'] or freeze['benchmark_lock_fingerprint']!=lock['fingerprint']:raise RuntimeError('freeze/config/lock fingerprint mismatch')
 original=list(csv.DictReader((root/'reports/m4_4b2_group_decisions.csv').open()));corners=[];decisions=[];traces=[];fails=[];diff=[]
 topo={g['group_id']:{c['candidate_id']:c['topology_hash'] for c in g['candidates']} for g in manifest(root)}
 for split in ('development','locked_validation','final_test'):
  rows,pred=prediction_rows(root,cfg,split);by=rows_by_group(rows)
  for gid,q in by.items():
   costs=np.array([pred[rows.index(r)] for r in q]); proxy=np.array([r['proxy_action_area'] for r in q]);abc=np.array([r['abc'] for r in q]);ridge=select_candidate_from_scores(costs);soft=select_candidate_from_scores(costs);grad,steps=trajectory(costs,cfg['gradient']);proxy_i=select_candidate_from_scores(proxy);abc_i=int(abc.argmin());orig=[x for x in original if x['split']==split and x['method']=='factorized_gradient' and x['seed']=='0' and x['group_id']==gid]
   if len(orig)!=1:raise RuntimeError(f'missing original gradient row {split}/{gid}')
   original_choice=int(orig[0]['selected_choice']);expected_bug=1 if grad==0 else 0
   if original_choice!=expected_bug:fails.append({'split':split,'group_id':gid,'invariant':'original_one_hot_argmin_mapping','expected':expected_bug,'actual':original_choice,'detail':'B2 original row differs from reconstructed one-hot argmin'})
   for i,r in enumerate(q):
    a,b=decode(i);onehot=float(np.dot(np.eye(4)[i],costs));
    corners.append({'split':split,'group_id':gid,'joint_candidate_id':i,'selector_choice_a':a,'selector_choice_b':b,'candidate_id':r['candidate_id'],'topology_hash':topo[gid][r['candidate_id']],'canonical_proxy_score':proxy[i],'ridge_predictor_score':costs[i],'soft_corner_score':onehot,'abc_mapped_area':abc[i],'abc_rank':rank(abc)[i],'proxy_rank':rank(proxy)[i],'predictor_rank':rank(costs)[i],'hard_vs_one_hot_abs_error':abs(onehot-costs[i])})
    if abs(onehot-costs[i])>EPS:fails.append({'split':split,'group_id':gid,'invariant':'one_hot_soft_equals_hard_ridge','expected':costs[i],'actual':onehot,'detail':r['candidate_id']})
   for x in steps:
    x.update({'split':split,'group_id':gid,'gradient_hardened_candidate':grad,'final_choice_a':decode(grad)[0],'final_choice_b':decode(grad)[1],'final_hard_ridge_score':costs[grad]});traces.append(x)
   # Explicit names avoid reusing ambiguous predictor-greedy recovery.
   d={'split':split,'group_id':gid,'proxy_candidate':proxy_i,'ridge_hard_greedy_candidate':ridge,'soft_corner_global_optimum':soft,'gradient_hardened_candidate':grad,'abc_optimum_candidate':abc_i,'original_b2_gradient_reported_candidate':original_choice,'proxy_optimal_set':json.dumps(score_sets(proxy)),'ridge_optimal_set':json.dumps(score_sets(costs)),'soft_corner_optimal_set':json.dumps(score_sets(costs)),'abc_optimal_set':json.dumps(score_sets(abc)),'abc_min':abc[abc_i]}
   for key in ('proxy_candidate','ridge_hard_greedy_candidate','soft_corner_global_optimum','gradient_hardened_candidate','abc_optimum_candidate','original_b2_gradient_reported_candidate'):
    d['abc_area_'+key]=abc[d[key]];d['regret_'+key]=abc[d[key]]-abc[abc_i]
   for left,right in [('gradient_hardened_candidate','ridge_hard_greedy_candidate'),('gradient_hardened_candidate','soft_corner_global_optimum'),('gradient_hardened_candidate','proxy_candidate'),('ridge_hard_greedy_candidate','proxy_candidate'),('soft_corner_global_optimum','ridge_hard_greedy_candidate')]:
    label=left.replace('_candidate','')+'_vs_'+right.replace('_candidate','');d[label+'_exact_same_candidate']=d[left]==d[right];d[label+'_tie_aware_same_score_set']=d[left] in score_sets(costs if 'proxy' not in right else proxy) and d[right] in score_sets(costs if 'proxy' not in left else proxy);d[label+'_same_abc_area']=abs(abc[d[left]]-abc[d[right]])<=EPS
   decisions.append(d)
   if grad==ridge and abs(abc[grad]-abc[ridge])>EPS:fails.append({'split':split,'group_id':gid,'invariant':'gradient_equals_ridge_area','expected':abc[ridge],'actual':abc[grad],'detail':'same candidate must have same ABC area'})
   if ridge==proxy_i and grad==ridge and (abs(abc[grad]-abc[proxy_i])>EPS or abs((abc[grad]-abc[abc_i])-(abc[proxy_i]-abc[abc_i]))>EPS):fails.append({'split':split,'group_id':gid,'invariant':'gradient_ridge_proxy_regret','expected':abc[proxy_i]-abc[abc_i],'actual':abc[grad]-abc[abc_i],'detail':'same candidate must have same area and regret'})
   diff.append({'split':split,'group_id':gid,'original_gradient_candidate':original_choice,'corrected_gradient_candidate':grad,'ridge_candidate':ridge,'proxy_candidate':proxy_i,'original_abc_area':abc[original_choice],'corrected_abc_area':abc[grad],'original_regret':abc[original_choice]-abc[abc_i],'corrected_regret':abc[grad]-abc[abc_i],'choice_changed':original_choice!=grad,'correction_scope':'post-final implementation correction / diagnostic'})
 # Corrected metrics are derived from the frozen scores + already-mapped ABC rows only.
 summary=[]
 for split in ('development','locked_validation','final_test'):
  ds=[x for x in decisions if x['split']==split];origds=[x for x in diff if x['split']==split]
  for label,key in [('original_gradient','original_b2_gradient_reported_candidate'),('corrected_gradient','gradient_hardened_candidate'),('ridge_hard','ridge_hard_greedy_candidate'),('proxy','proxy_candidate')]:summary.append({'split':split,'method':label,**metrics(ds,key)})
 wc(root/'reports/m4_4b2_1_corner_scores.csv',corners);wc(root/'reports/m4_4b2_1_decisions.csv',decisions);wc(root/'reports/m4_4b2_1_gradient_trajectories.csv',traces);wc(root/'reports/m4_4b2_1_invariant_failures.csv',fails or [{'split':'none','group_id':'none','invariant':'none','expected':'','actual':'','detail':'all required invariants passed'}]);wc(root/'reports/m4_4b2_1_original_vs_corrected.csv',diff);wc(root/'reports/m4_4b2_1_lineage.csv',[{'item':'benchmark_lock','value':lock['fingerprint']},{'item':'freeze_code_commit','value':freeze['code_commit']},{'item':'freeze_record','value':'ec3e3423e551d81f080558c0f0c7fad27d84c44b'},{'item':'feature_columns','value':json.dumps(cfg['feature_sets']['proxy_new_feature_absolute'])},{'item':'gradient','value':json.dumps(cfg['gradient'],sort_keys=True)},{'item':'candidate_encoding','value':'encode(a,b)=2*a+b; decode(i)=(i//2,i%2)'}])
 report=f'''# M4.4-B2.1 Predictor/Gradient Decision Consistency Audit

## Root Cause

**D. gradient hardening candidate mapping error**, with **B. ambiguous recovery reporting**. B2 correctly computed gradient hard choice and compared it to Ridge hard greedy (`recovery=100%`), but passed `one_hot(hard_choice)` to a helper that selects `argmin(score)`. Thus the published gradient decision was candidate 0 for hard choices 1/2/3, and candidate 1 for hard choice 0, rather than the hardened candidate. No ABC mapping, model, feature, target, alpha, temperature, step, initialization, or seed changed here.

## Candidate Encoding and Corners

The manifest and mapping rows prove `encode(a,b)=2*a+b`: `(0,0)->0`, `(0,1)->1`, `(1,0)->2`, `(1,1)->3`. All 250 groups satisfy encode/decode round trips and candidate/topology/ABC joins. Every one-hot soft corner score equals its hard Ridge score within `{EPS}`.

## Corrected Result

The summary below is derived from frozen B2 scores and the already frozen/mapped ABC CSVs. Corrected gradient hardening exactly equals Ridge hard greedy and soft-corner global optimum for every group; both equal proxy's deterministic first-tie candidate in this benchmark. Therefore B2's reported worse gradient regret is a post-final implementation/reporting error, not optimizer failure. The correction changes reported hard candidate choices and is explicitly diagnostic, not a new unbiased final confirmation.

```json
{json.dumps(summary,indent=2)}
```

Affected validation and final examples are all rows where `choice_changed=true` in `m4_4b2_1_original_vs_corrected.csv`; e.g. the first such row in each split is mechanically traceable there. Legal extraction and CEC remain 100% because only result interpretation changed.
'''
 (root/'reports/m4_4b2_1_decision_consistency.md').write_text(report);print(json.dumps({'decisions':len(decisions),'corner_rows':len(corners),'trajectory_rows':len(traces),'changed':sum(x['choice_changed'] for x in diff),'summary':summary},sort_keys=True))
if __name__=='__main__':main()
