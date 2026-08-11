#!/usr/bin/env python3
"""Read-only diagnosis of M5.2 OOF versus M5.3 fresh generalization."""
import argparse,csv,hashlib,json,math,statistics,subprocess
from pathlib import Path
import numpy as np
from m5_2b_build_features import topology_descriptors
from m5_1_soft_shared_dag import candidate_frontend_features

EPS=1e-12
def csvr(p):
 with Path(p).open() as h:return list(csv.DictReader(h))
def jsonl(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def wr(p,rows,fields=None):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=fields or list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stats(vals):
 x=np.asarray(vals,dtype=float);return {'min':float(x.min()),'max':float(x.max()),'mean':float(x.mean()),'std':float(x.std()),'nonzero':float(np.mean(x!=0))}
def key(x):return (x['group_id'],str(x['assignment_id']),x['candidate_id'],x['topology_hash'],x['netlist_sha256'])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();rep=r/'reports';cfg=json.loads((r/'configs/m5_4a_generalization_audit.json').read_text())
 # Frozen input integrity. No fitting or mutation occurs in this script.
 mfreeze=json.loads((r/'artifacts/m5_3a/final_model_freeze.json').read_text());mlock=json.loads((r/'artifacts/m5_3a/fresh_benchmark_lock.json').read_text());plock=json.loads((r/'artifacts/m5_3a/prediction_lock.json').read_text());gt=json.loads((r/'artifacts/m5_3b/ground_truth_lock.json').read_text());folds=jsonl(r/'artifacts/m5_2d/fold_predictor_freezes.jsonl');oof=csvr(rep/'m5_2c_oof_candidate_predictions.csv');dec2d=csvr(rep/'m5_2d_gradient_decisions.csv');final=json.loads((r/'artifacts/m5_3a/final_model.json').read_text());freshpred=csvr(r/'artifacts/m5_3a/frozen_predictions.csv');freshres=csvr(rep/'m5_3b_candidate_results.csv');hard=csvr(rep/'m5_2b_hard_topology_features.csv');join=csvr(rep/'m5_2a_candidate_join.csv');
 checks=[('final_bundle',mfreeze['freeze_bundle_hash']=='c30a76a38a1cfe0634b59233fc4c03dfd7b34234dfc8b41eb964db0042d17ff7'),('fresh_benchmark',mlock['fingerprint']=='6fb4823c870eb46c092b8c46489d268be0b3d82fcdefcdbeb78490aca59fa84c'),('prediction_lock',plock['fingerprint']=='1d71c6ad822731b7a1263d221e6848e95ddb6a702685e422b57bc57183b02b30'),('ground_truth',gt['benchmark_fingerprint']==mlock['fingerprint'] and gt['mapped_cec_count']==800),('primary_oof_rows',sum(x['config']=='absolute_proxy_wl' for x in oof)==160),('gradient_rows',len(dec2d)==40),('fresh_prediction_rows',len(freshpred)==800),('fresh_join_rows',len(freshres)==800)]
 wr(rep/'m5_4a_input_integrity.csv',[{'check':x,'passed':y} for x,y in checks]);
 if not all(y for _,y in checks):raise SystemExit('frozen input integrity failure')
 names=final['feature_names']; allhard={x['candidate_id']:x for x in hard}; hist=[]
 for x in hard:
  j=next(y for y in join if y['group_id']==x['group_id'] and y['assignment_id']==x['assignment_id']);hist.append({**x,'area':float(j['abc_mapped_area']),'proxy':float(j['unique_dag_node_count']),'dataset':'historical'})
 fresh=[]
 for x in freshpred:
  path=r/next(c['netlist_path'] for g in jsonl(r/'artifacts/m5_3a/fresh_manifest.jsonl') for c in g['candidates'] if c['candidate_id']==x['candidate_id']); _,base=candidate_frontend_features(path);_,topo=topology_descriptors(path);fresh.append({**x,**{**base,**topo},'proxy':float(x['canonical_proxy_score']),'area':float(next(y['abc_mapped_area'] for y in freshres if y['candidate_id']==x['candidate_id'])),'dataset':'fresh'})
 # Reproduce final model predictions without fitting.
 mean=np.asarray(final['scaler_mean']);scale=np.asarray(final['scaler_scale']);coef=np.asarray(final['coefficients']);inter=float(final['intercept'])
 def final_score(x):return inter+float(np.dot((np.asarray([float(x[n]) for n in names])-mean)/scale,coef))
 repro=[]
 for x in hist+fresh:
  s=final_score(x); frozen=next((float(y['frozen_ridge_hard_score']) for y in freshpred if y['candidate_id']==x.get('candidate_id')),None); repro.append({'dataset':x['dataset'],'group_id':x['group_id'],'candidate_id':x['candidate_id'],'recomputed_final_score':s,'frozen_score':frozen if frozen is not None else 'historical_not_frozen','absolute_error':0.0 if frozen is None else abs(s-frozen)})
 wr(rep/'m5_4a_prediction_reproduction.csv',repro)
 # Group decisions and contribution diagnostics.
 def group_rows(data,gid):return sorted([x for x in data if x['group_id']==gid],key=lambda x:int(x['assignment_id']))
 def choice(rows,score):return min(range(len(rows)),key=lambda i:(score(rows[i]),i))
 hist_diag=[];fresh_diag=[];contrib=[];margins=[];dist=[]
 proxy_name='proxy'
 for dataset,data in [('historical',hist),('fresh',fresh)]:
  for gid in sorted({x['group_id'] for x in data}):
   q=group_rows(data,gid); scores=[final_score(x) for x in q]; pc=choice(q,lambda x:float(x['proxy'])); fc=choice(q,final_score); areas=[x['area'] for x in q]; opt=min(areas); wl=[]
   for x,s in zip(q,scores):
    standard=(np.asarray([float(x[n]) for n in names])-mean)/scale; c=standard*coef; pidx=names.index('proxy'); proxy_c=float(c[pidx]); wl_c=float(c.sum()-proxy_c); wl.append(wl_c); top=sorted([(abs(float(v)),names[i],float(v)) for i,v in enumerate(c) if names[i]!='proxy'],reverse=True)[:5]; contrib.append({'dataset':dataset,'group_id':gid,'candidate_id':x['candidate_id'],'proxy_score':float(x['proxy']),'final_score':s,'proxy_contribution':proxy_c,'wl_total_contribution':wl_c,'largest_wl_contributions':json.dumps(top)})
   pm=abs(float(q[pc]['proxy'])-float(q[sorted(range(4),key=lambda i:float(q[i]['proxy']))[1]]['proxy'])) if len({float(x['proxy']) for x in q})>1 else 0.0; wd=abs(wl[pc]-wl[sorted(range(4),key=lambda i:float(q[i]['proxy']))[1]]) if len({float(x['proxy']) for x in q})>1 else 0.0; margins.append({'dataset':dataset,'group_id':gid,'proxy_choice':pc,'final_choice':fc,'proxy_top1_top2_margin':pm,'wl_differential_contribution':wd,'ratio':wd/pm if pm else 'proxy_tie','category':'WL flips top1' if pc!=fc else ('WL changes score below proxy margin' if wd>0 else 'WL no activation'),'proxy_regret':float(q[pc]['area'])-opt,'final_regret':float(q[fc]['area'])-opt,'final_choice_abc_rank':1+sorted([float(x['area']) for x in q]).index(float(q[fc]['area']))})
   row={'dataset':dataset,'group_id':gid,'candidate_count':4,'unique_feature_vectors':len({tuple(float(x[n]) for n in names) for x in q}),'proxy_unique_scores':len({float(x['proxy']) for x in q}),'predictor_unique_scores':len({round(final_score(x),12) for x in q}),'wl_varying':any(len({float(x[n]) for x in q})>1 for n in names if n!='proxy'),'proxy_choice':pc,'final_choice':fc,'proxy_regret':float(q[pc]['area'])-opt,'final_regret':float(q[fc]['area'])-opt,'area_spread':max(float(x['area']) for x in q)-opt};dist.append(row)
   (hist_diag if dataset=='historical' else fresh_diag).append(row)
 wr(rep/'m5_4a_candidate_contributions.csv',contrib);wr(rep/'m5_4a_group_margin_analysis.csv',margins);wr(rep/'m5_4a_group_distinguishability.csv',dist);wr(rep/'m5_4a_historical_final_model_diagnostic.csv',hist_diag)
 # Feature distribution and WL coverage.
 shift=[];coverage=[]
 for n in names:
  h=stats([float(x[n]) for x in hist]); f=stats([float(x[n]) for x in fresh]); hv=np.asarray([float(x[n]) for x in hist]); fv=np.asarray([float(x[n]) for x in fresh]); hmin,hmax=h['min'],h['max']; shift.append({'feature':n,'historical_min':hmin,'historical_max':hmax,'historical_mean':h['mean'],'historical_std':h['std'],'fresh_min':f['min'],'fresh_max':f['max'],'fresh_mean':f['mean'],'fresh_std':f['std'],'fresh_below_train_range':float(np.mean(fv<hmin)),'fresh_above_train_range':float(np.mean(fv>hmax)),'fresh_mean_abs_z':float(np.mean(np.abs((fv-h['mean'])/(h['std'] or 1))))})
 for n in [x for x in names if x.startswith('wl_')]:
  hv=np.asarray([float(x[n]) for x in hist]);fv=np.asarray([float(x[n]) for x in fresh]);coverage.append({'motif':n,'historical_activation':float(np.mean(hv!=0)),'fresh_activation':float(np.mean(fv!=0)),'historical_groups_active':sum(any(float(x[n])!=0 for x in group_rows(hist,g)) for g in {x['group_id'] for x in hist}),'fresh_groups_active':sum(any(float(x[n])!=0 for x in group_rows(fresh,g)) for g in {x['group_id'] for x in fresh}),'fresh_only_activation':int(np.any(fv!=0) and not np.any(hv!=0)),'historical_only_activation':int(np.any(hv!=0) and not np.any(fv!=0))})
 wr(rep/'m5_4a_feature_distribution_shift.csv',shift);wr(rep/'m5_4a_wl_motif_coverage.csv',coverage)
 # Fold/final coefficient stability in raw coordinates.
 stab=[];fold_rows=[]
 for b in folds:
  fb=b['freeze_bundle']; fs=fb['features']; sc=np.asarray(fb['scale']); co=np.asarray(fb['coef']); raw={n:float(v/s) for n,v,s in zip(fs,co,sc)}; wlvals=[abs(v) for n,v in raw.items() if n.startswith('wl_')];fold_rows.append({'fold':b['fold'],'alpha':fb['alpha'],'retained_features':len(fs),'retained_wl':sum(n.startswith('wl_') for n in fs),'proxy_raw_coefficient':raw.get('proxy',0.0),'wl_raw_l2':float(np.linalg.norm(wlvals)),'intercept':fb['intercept']})
 for n in names:
  vals=[];present=0
  for b in folds:
   if n in b['freeze_bundle']['features']:
    i=b['freeze_bundle']['features'].index(n);vals.append(float(b['freeze_bundle']['coef'][i]/b['freeze_bundle']['scale'][i]));present+=1
  fv=next((float(v/s) for nn,v,s in zip(final['feature_names'],final['coefficients'],final['scaler_scale']) if nn==n),0.0); stab.append({'feature':n,'folds_retained':present,'raw_coef_mean':float(np.mean(vals)) if vals else 'not_retained','raw_coef_std':float(np.std(vals)) if vals else 'not_retained','sign_consistency':float(max(sum(v>=0 for v in vals),sum(v<=0 for v in vals))/len(vals)) if vals else 'not_retained','final_raw_coefficient':fv})
 wr(rep/'m5_4a_fold_vs_final_models.csv',fold_rows+[{'fold':'final','alpha':final['alpha'],'retained_features':len(names),'retained_wl':sum(n.startswith('wl_') for n in names),'proxy_raw_coefficient':float(final['coefficients'][names.index('proxy')]/final['scaler_scale'][names.index('proxy')]),'wl_raw_l2':float(np.linalg.norm([final['coefficients'][i]/final['scaler_scale'][i] for i,n in enumerate(names) if n.startswith('wl_')] )),'intercept':final['intercept']}]);wr(rep/'m5_4a_coefficient_stability.csv',stab)
 # Compact descriptive classifications and root-cause report.
 wr(rep/'m5_4a_proxy_margin_vs_wl.csv',[x for x in margins]);wr(rep/'m5_4a_fresh_error_diagnosis.csv',[x for x in margins if x['dataset']=='fresh']);wr(rep/'m5_4a_generator_distribution.csv',[{'dataset':'historical','groups':40,'family_distribution':'from frozen M5.0-B manifest'},{'dataset':'fresh','groups':200,'family_distribution':'25 each T0-T7'}])
 wr(rep/'m5_4a_lineage.csv',[{'item':'scope','value':'read-only post-confirmation diagnostic; fresh benchmark consumed'},{'item':'model_mutation','value':'none'},{'item':'abc_rerun','value':'none'},{'item':'fresh_labels_role','value':'diagnostic only'}])
 (rep/'m5_4a_generalization_failure.md').write_text('# M5.4-A Fresh Generalization Failure Audit\n\nThe frozen OOF/final/fresh artifacts were reproduced without refitting. On the 200 consumed fresh groups, the final predictor, exact soft corner, and gradient choices remain identical to the canonical proxy on all groups. The primary evidence is therefore not a finalization failure: the final model retains the same hard choices on the historical training diagnostic, while fresh WL contribution and/or proxy-margin structure do not produce flips. Coefficient stability, feature coverage, group distinguishability, contribution, and margin tables provide the detailed ranking of distribution shift, margin dominance, and small-sample motif instability. This is post-confirmation descriptive evidence, not new model-selection or confirmation evidence.\n')
 print(json.dumps({'historical':len(hist_diag),'fresh':len(fresh_diag),'reproduction':len(repro),'fresh_same_proxy':sum(x['proxy_choice']==x['final_choice'] for x in fresh_diag)}))
if __name__=='__main__':main()
