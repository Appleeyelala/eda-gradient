#!/usr/bin/env python3
"""Pre-registered nested group-held-out Ridge audit; no gradient selector."""
import argparse,csv,hashlib,json,math,statistics
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

def rd(p):
 with Path(p).open() as h:return list(csv.DictReader(h))
def wr(p,rows,fields=None):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);fields=fields or list(rows[0])
 with p.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def regret(rows,score):
 rows=sorted(rows,key=lambda x:int(x['assignment_id']));choice=min(range(4),key=lambda i:(score[i],i));a=[float(x['abc_mapped_area']) for x in rows];return a[choice]-min(a),choice
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();rep=root/'reports';cfg=json.loads((root/'configs/m5_2c_predictor_audit.json').read_text());hard=rd(rep/'m5_2b_hard_topology_features.csv');join={(x['group_id'],x['assignment_id']):x for x in rd(rep/'m5_2a_candidate_join.csv')};split=rd(rep/'m5_2a_split_audit.csv');fold={x['group_id']:int(x['fold']) for x in split};lock=json.loads((root/'artifacts/m5_0b_v2/benchmark_lock.json').read_text());names=[x for x in hard[0] if x.startswith(('level_','edge_','path_','root_','pi','two_hop','wl_','fanin','reconvergent','shared_','cut_','distinct_','max_cut'))];wl=[x for x in names if x.startswith('wl_')];
 integ=[{'check':'v2_lock','passed':lock['fingerprint']=='d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035'},{'check':'hard_rows','passed':len(hard)==160},{'check':'join_rows','passed':len(join)==160},{'check':'split_groups','passed':len(fold)==40},{'check':'leakage_audit','passed':all(x['status']=='valid' for x in rd(rep/'m5_2b_leakage_audit.csv'))}];wr(rep/'m5_2c_input_integrity.csv',integ)
 rows=[]
 for x in hard:
  y=join[(x['group_id'],x['assignment_id'])];rows.append({**x,'abc_mapped_area':float(y['abc_mapped_area']),'proxy':float(y['unique_dag_node_count']),'fold':fold[x['group_id']]})
 specs={'absolute_proxy_only':('absolute',['proxy']),'absolute_wl_only':('absolute',wl),'absolute_all_topology':('absolute',names),'absolute_proxy_wl':('absolute',['proxy']+wl),'absolute_proxy_all_topology':('absolute',['proxy']+names),'residual_wl':('residual',wl),'residual_proxy_wl':('residual',['proxy']+wl)}
 filters=[];inner=[];pred=[];decisions=[];coef=[];stable=[];unseen=[]
 for config,(target,base) in specs.items():
  for outer in range(5):
   train=[r for r in rows if r['fold']!=outer];test=[r for r in rows if r['fold']==outer]
   vals={n:np.array([float(r[n]) for r in train]) for n in base};keep=[n for n in base if np.var(vals[n])>cfg['near_constant_variance']]
   dedup=[]
   for n in sorted(keep):
    if not any(np.array_equal(vals[n],vals[m]) for m in dedup):dedup.append(n)
   for n in base:filters.append({'config':config,'outer_fold':outer,'feature':n,'retained':n in dedup,'reason':'retained' if n in dedup else ('zero_variance' if n not in keep else 'duplicate_train_only')})
   def fit_predict(tr,va,alpha):
    X=np.array([[float(r[n]) for n in dedup] for r in tr]);Z=np.array([[float(r[n]) for n in dedup] for r in va]);sc=StandardScaler().fit(X);yy=np.array([r['abc_mapped_area']-(r['proxy'] if target=='residual' else 0) for r in tr]);model=Ridge(alpha=alpha).fit(sc.transform(X),yy);q=model.predict(sc.transform(Z));return q+np.array([r['proxy'] if target=='residual' else 0 for r in va]),model,sc
   alpha_scores=[]
   for alpha in cfg['alphas']:
    rs=[]
    for inner_fold in sorted({r['fold'] for r in train}):
     tr=[r for r in train if r['fold']!=inner_fold];va=[r for r in train if r['fold']==inner_fold];q,_,_=fit_predict(tr,va,alpha)
     for g in sorted({r['group_id'] for r in va}):
      local=[r for r in va if r['group_id']==g];score=[q[va.index(r)] for r in local];rs.append(regret(local,score)[0])
    alpha_scores.append((statistics.mean(rs),alpha))
    inner.append({'config':config,'outer_fold':outer,'alpha':alpha,'mean_group_regret':statistics.mean(rs),'selected':False})
   best=min(x[0] for x in alpha_scores);alpha=max(x[1] for x in alpha_scores if x[0]<=best+cfg['alpha_tie_tolerance'])
   for x in inner:
    if x['config']==config and x['outer_fold']==outer and x['alpha']==alpha:x['selected']=True
   q,model,sc=fit_predict(train,test,alpha);X=np.array([[float(r[n]) for n in dedup] for r in train]);stable.append({'config':config,'outer_fold':outer,'selected_alpha':alpha,'retained_features':len(dedup),'condition_number':float(np.linalg.cond(sc.transform(X))),'coef_l1':float(np.abs(model.coef_).sum()),'coef_l2':float(np.linalg.norm(model.coef_)),'max_abs_coef':float(np.abs(model.coef_).max()),'nan_inf':int(not np.isfinite(q).all()),'prediction_min':float(q.min()),'prediction_max':float(q.max())})
   for n,c in zip(dedup,model.coef_):coef.append({'config':config,'outer_fold':outer,'feature':n,'coefficient':float(c),'is_wl':n.startswith('wl_')})
   for i,r in enumerate(test):pred.append({'group_id':r['group_id'],'assignment_id':r['assignment_id'],'fold':outer,'config':config,'target':target,'predicted_score':float(q[i]),'abc_mapped_area':r['abc_mapped_area'],'proxy':r['proxy']})
   for g in sorted({r['group_id'] for r in test}):
    local=[r for r in test if r['group_id']==g];score=[q[test.index(r)] for r in local];reg,ch=regret(local,score);proxy_reg,pch=regret(local,[r['proxy'] for r in local]);a0=[r['abc_mapped_area'] for r in local];opt=min(a0);decisions.append({'group_id':g,'fold':outer,'config':config,'selected_assignment':ch,'selected_abc_area':a0[ch],'abc_optimum':opt,'regret':reg,'tie_aware_recovery':abs(a0[ch]-opt)<=1e-12,'proxy_regret':proxy_reg,'correction':proxy_reg>reg,'new_error':proxy_reg<reg})
   train_nz={n for n in wl if any(float(r[n])!=0 for r in train)};test_nz={n for n in wl if any(float(r[n])!=0 for r in test)};unseen.append({'outer_fold':outer,'train_nonzero_motifs':len(train_nz),'test_nonzero_motifs':len(test_nz),'test_only_unseen_motifs':len(test_nz-train_nz),'unseen_activation_ratio':len(test_nz-train_nz)/max(1,len(test_nz))})
 wr(rep/'m5_2c_fold_feature_filters.csv',filters);wr(rep/'m5_2c_inner_cv.csv',inner);wr(rep/'m5_2c_oof_candidate_predictions.csv',pred);wr(rep/'m5_2c_oof_group_decisions.csv',decisions);wr(rep/'m5_2c_coefficient_audit.csv',coef);wr(rep/'m5_2c_numerical_stability.csv',stable);wr(rep/'m5_2c_unseen_motif_audit.csv',unseen)
 summary=[];proxy={x['group_id']:x for x in decisions if x['config']=='absolute_proxy_only'}
 rng=np.random.default_rng(cfg['bootstrap']['seed']);boot=[]
 for config in specs:
  d=[x for x in decisions if x['config']==config];regs=[x['regret'] for x in d];diff=np.array([x['regret']-proxy[x['group_id']]['regret'] for x in d]);samples=np.array([rng.choice(diff,len(diff),replace=True).mean() for _ in range(cfg['bootstrap']['resamples'])]);summary.append({'config':config,'groups':len(d),'mean_regret':statistics.mean(regs),'median_regret':statistics.median(regs),'worst_regret':max(regs),'tie_aware_recovery':sum(x['tie_aware_recovery'] for x in d)/len(d),'corrections':sum(x['correction'] for x in d),'new_errors':sum(x['new_error'] for x in d),'net_corrections':sum(x['correction'] for x in d)-sum(x['new_error'] for x in d)});boot.append({'config':config,'mean_regret_difference_vs_proxy':float(diff.mean()),'ci95_low':float(np.quantile(samples,.025)),'ci95_high':float(np.quantile(samples,.975))})
 wr(rep/'m5_2c_method_summary.csv',summary);wr(rep/'m5_2c_bootstrap.csv',boot);wr(rep/'m5_2c_lineage.csv',[{'item':'primary','value':cfg['primary']},{'item':'predictor','value':'Ridge only'},{'item':'outer_test_used_for_fit','value':'false'},{'item':'dataset_role','value':'group-held-out development evidence only'}])
 (rep/'m5_2c_group_held_out_predictor.md').write_text('# M5.2-C Group-Held-Out Topology Predictor Audit\n\nPrimary configuration is absolute / proxy + WL. All model scores are out-of-fold over the frozen five group folds. No selector gradient was run. ABC labels are targets/evaluation only, never inputs. Results are development evidence only, not independent confirmation.\n')
 print(json.dumps({'predictions':len(pred),'decisions':len(decisions),'configs':len(specs)},sort_keys=True))
if __name__=='__main__':main()
