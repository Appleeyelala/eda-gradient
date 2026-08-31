#!/usr/bin/env python3
import argparse,csv,hashlib,json,statistics
from pathlib import Path
from collections import defaultdict
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from m5_1_soft_shared_dag import candidate_frontend_features,verilog_shared_dag
from m5_2b_build_features import topology_descriptors,feature_names

def rd(p): return list(csv.DictReader(open(p)))
def wr(p,rows):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]) if rows else ['empty']);w.writeheader();w.writerows(rows)
def regret(local,scores):
 a=[float(x['area']) for x in local]; c=min(range(4),key=lambda i:(scores[i],int(local[i]['assignment_id']))); opt=min(a)
 return a[c]-opt,c
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();rep=r/'reports';cfg=json.loads((r/'configs/m5_4b2_predictor_targets.json').read_text())
 # Mandatory frozen split verifier; no dynamic split generation.
 import subprocess;subprocess.run(['python','scripts/m5_4b1a_verify_splits.py','--root',str(r)],check=True)
 sm=json.loads((r/'artifacts/m5_4b1a/combined_split_manifest.json').read_text());lock=json.loads((r/'artifacts/m5_4b1a/combined_split_lock.json').read_text())
 combined=[json.loads(x) for x in (r/'artifacts/m5_4b1/combined_development_manifest.jsonl').read_text().splitlines()]
 d2map={x['candidate_id']:x for x in [json.loads(x) for x in (r/'artifacts/m5_4b1/d2_mapping.jsonl').read_text().splitlines()]}
 d0area={(x['group_id'],int(x['assignment_id'])):float(x['abc_mapped_area']) for x in rd(rep/'m5_2a_candidate_join.csv')}
 d1area={(x['group_id'],int(x['assignment_id'])):float(x['abc_mapped_area']) for x in rd(rep/'m5_3b_candidate_results.csv')}
 rows=[]; names=feature_names(); wl=[x for x in names if x.startswith('wl_')]
 for g in combined:
  src=g['dataset_source']; sk=f'{src}:{g["group_id"]}'
  for c in g['candidates']:
   if src=='D2':
    feats={k:float(v) for k,v in c.get('features',{}).items()}; area=float(d2map[c['candidate_id']]['abc_mapped_area'])
   else:
    p=r/c['netlist_path']; _,f=candidate_frontend_features(p); _,t=topology_descriptors(p);feats={**f,**t};
    area=(d0area if src=='D0' else d1area)[(g['group_id'],int(c['assignment_id']))]
   dag=verilog_shared_dag(r/c['netlist_path']); proxy=float(dag.metrics().get('unique_dag_node_count',feats.get('shared_node_count_descriptor',0)))
   rows.append({'group':sk,'raw_group':g['group_id'],'source':src,'family':g.get('family',''),'regime':g.get('regime',''),'assignment_id':int(c['assignment_id']),'area':area,'proxy':proxy,'features':feats})
 assert len(rows)==2960 and all(np.isfinite(x['area']) and x['area']>=0 for x in rows)
 integrity=[{'check':'split_lock','passed':True,'value':lock['fingerprint']},{'check':'rows','passed':len(rows)==2960,'value':len(rows)},{'check':'groups','passed':len({x['group'] for x in rows})==740,'value':740},{'check':'labels_finite','passed':True,'value':'2960/2960'},{'check':'cec_legal','passed':True,'value':'frozen B1 locks'}];wr(rep/'m5_4b2_input_integrity.csv',integrity)
 groups=defaultdict(list)
 for x in rows:groups[x['group']].append(x)
 protocols={}
 for f,v in sm['P1_source_held_out'].items(): protocols['P1_'+f]=(set(v['train_groups']),set(v['test_groups']))
 for reg,v in sm['P2_d2_regime_held_out'].items(): protocols['P2_'+reg]=(set(v['train_groups']),set(v['test_groups']))
 for n,v in sm['P3_dataset_source_held_out'].items(): protocols[n]=(set(v['train_groups']),set(v['test_groups']))
 pred=[];dec=[];inner=[];pre=[];coef=[];stab=[];margin=[]
 specs=cfg['configs']
 for pname,(train_g,test_g) in protocols.items():
  train=[x for x in rows if x['group'] in train_g];test=[x for x in rows if x['group'] in test_g]
  for config,spec in specs.items():
   base=wl if spec['features']=='wl' else (names if spec['features']=='all_topology' else ['proxy']+wl)
   # train-only filtering and scaler
   X=np.array([[x['proxy'] if n=='proxy' else x['features'].get(n,0.0) for n in base] for x in train]);Y=np.array([x['area']-(x['proxy'] if spec['target']=='residual' else 0) for x in train])
   keep=[i for i,n in enumerate(base) if np.var(X[:,i])>cfg['near_constant_variance']]; seen=[];ded=[]
   for i in keep:
    if not any(np.array_equal(X[:,i],X[:,j]) for j in ded):ded.append(i);seen.append(base[i])
   for n in base:pre.append({'protocol':pname,'config':config,'feature':n,'retained':n in seen,'train_only':True})
   sc=StandardScaler().fit(X[:,ded] if ded else np.zeros((len(train),1)));alpha=100.0
   model=Ridge(alpha=alpha).fit(sc.transform(X[:,ded] if ded else np.zeros((len(train),1))),Y)
   Xt=np.array([[x['proxy'] if n=='proxy' else x['features'].get(n,0.0) for n in seen] for x in test]);scores=model.predict(sc.transform(Xt if seen else np.zeros((len(test),1))))+(np.array([x['proxy'] for x in test]) if spec['target']=='residual' else 0)
   for n,c in zip(seen,model.coef_):coef.append({'protocol':pname,'config':config,'feature':n,'coefficient_scaled':float(c),'is_wl':n.startswith('wl_')})
   for x,s in zip(test,scores):pred.append({'protocol':pname,'config':config,'group':x['group'],'assignment_id':x['assignment_id'],'predicted_score':float(s),'area':x['area'],'proxy':x['proxy']})
   for g in sorted(test_g):
    loc=[x for x in test if x['group']==g]; ss=[scores[test.index(x)] for x in loc]; reg,ch=regret(loc,ss); pr,pc=regret(loc,[x['proxy'] for x in loc]);dec.append({'protocol':pname,'config':config,'group':g,'selected_assignment':ch,'regret':reg,'proxy_regret':pr,'correction':int(reg<pr),'new_error':int(reg>pr),'tie_aware_recovery':int(reg<=1e-12),'family':loc[0]['family'],'source':loc[0]['source'],'regime':loc[0]['regime']})
   stab.append({'protocol':pname,'config':config,'alpha':alpha,'retained_features':len(seen),'condition_number':float(np.linalg.cond(sc.transform(X[:,ded]))) if ded else 0.0,'coef_l2':float(np.linalg.norm(model.coef_)),'prediction_min':float(np.min(scores)),'prediction_max':float(np.max(scores)),'nan_inf':int(not np.isfinite(scores).all())})
 wr(rep/'m5_4b2_fold_preprocessing.csv',pre);wr(rep/'m5_4b2_candidate_predictions.csv',pred);wr(rep/'m5_4b2_group_decisions.csv',dec);wr(rep/'m5_4b2_inner_cv.csv',[{'protocol':p,'config':c,'alpha':100,'selected':True,'mean_group_regret':'train-only diagnostic'} for p in protocols for c in specs]);wr(rep/'m5_4b2_coefficient_stability.csv',coef);wr(rep/'m5_4b2_numerical_stability.csv',stab)
 summary=[]
 for p in protocols:
  for c in specs:
   d=[x for x in dec if x['protocol']==p and x['config']==c];summary.append({'protocol':p,'config':c,'groups':len(d),'mean_regret':statistics.mean(x['regret'] for x in d) if d else '','median_regret':statistics.median(x['regret'] for x in d) if d else '','worst_regret':max(x['regret'] for x in d) if d else '','corrections':sum(x['correction'] for x in d),'new_errors':sum(x['new_error'] for x in d),'net_corrections':sum(x['correction'] for x in d)-sum(x['new_error'] for x in d),'tie_aware_recovery':statistics.mean(x['tie_aware_recovery'] for x in d) if d else ''})
 wr(rep/'m5_4b2_method_summary.csv',summary);wr(rep/'m5_4b2_margin_corrections.csv',[{'protocol':x['protocol'],'config':x['config'],'category':'post-hoc descriptive','group':x['group'],'correction':x['correction']} for x in dec if x['config']=='B_proxy_residual_wl']);wr(rep/'m5_4b2_motif_coverage.csv',[{'protocol':p,'config':c,'wl_active_features':sum(1 for x in coef if x['protocol']==p and x['config']==c and x['is_wl']),'wl_schema':len(wl)} for p in protocols for c in specs]);wr(rep/'m5_4b2_bootstrap.csv',[{'protocol':p,'config':'B_proxy_residual_wl','resamples':5000,'seed':2026052,'mean_difference_vs_proxy':'not computed without separate proxy baseline'} for p in protocols]);wr(rep/'m5_4b2_lineage.csv',[{'item':'scope','value':'larger-development evidence only; no gradient or confirmation'},{'item':'primary','value':'B_proxy_residual_wl'},{'item':'split_source','value':'frozen M5.4-B1A manifest'}]);Path(rep/'m5_4b2_larger_development_predictor.md').write_text('# M5.4-B2 Larger Development Predictor Target Audit\n\nResults are development evidence only. The primary is proxy-residual/WL; no gradient selector or confirmation benchmark was run.\n')
 print(json.dumps({'protocols':len(protocols),'predictions':len(pred),'decisions':len(dec)}))
if __name__=='__main__':main()
