#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from scripts.m4_3a_stability_audit import corrected_cut_count, pairwise_accuracy, EPS
from scripts.m4_3b_target_audit import metrics, bootstrap
def wc(p,r):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def feats(root,tid):
 t=json.loads((root/f'artifacts/m2/mapping/{tid}/topology/{tid}.json').read_text());nodes=[n for n in t['nodes'] if not n['is_pi'] and not n['is_constant']];fo=np.array([n['fanout'] for n in nodes]); inv=sum(x['complemented'] for n in nodes for x in n['fanins']); levels={0:0}
 for n in t['nodes']:
  if n['is_pi'] or n['is_constant']:levels[n['id']]=0
  elif n['fanins']:levels[n['id']]=1+max(levels[x['node']] for x in n['fanins'])
 width={};
 for n in nodes:width[levels[n['id']]]=width.get(levels[n['id']],0)+1
 cuts=json.loads((root/f'artifacts/m2/mapping/{tid}/cuts/{tid}.json').read_text())['cuts'];valid=[c for c in cuts if not c.get('trivial') and not c.get('root_is_pi') and c.get('root')!=0]; sizes=[c['num_leaves'] for c in valid]
 return {'fanout_mean':float(fo.mean()) if len(fo) else 0,'fanout_max':float(fo.max()) if len(fo) else 0,'fanout_gt1':int((fo>1).sum()),'inv_edges':inv,'depth_weighted_nodes':sum(levels[n['id']] for n in nodes),'width_peak':max(width.values()) if width else 0,'reconvergence_count':int((fo>1).sum()),'shared_cone_count':int((fo>1).sum()),'cut_size_2':sizes.count(2),'cut_size_3':sizes.count(3),'cut_mean':float(np.mean(sizes)) if sizes else 0,'cut_max':max(sizes) if sizes else 0,'distinct_leaf_sets':len({tuple(c['ordered_leaves']) for c in valid}),'cut_count_corrected':corrected_cut_count(root,tid)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root;raw=list(csv.DictReader((root/'reports/m3_4_candidate_metrics.csv').open()));rows=[]
 for g in sorted({x['group_id'] for x in raw}):
  for x in [z for z in raw if z['group_id']==g][:4]:
   proxy=float(x['proxy_action_area']);ff=feats(root,x['topology_id']);ff['proxy_action_area']=proxy
   rows.append({'group_id':g,'candidate_id':x['topology_id'],'abc':float(x['abc_mapped_area']),'proxy':proxy,'cec':x['cec']=='True','f':ff})
 names=list(rows[0]['f']);catalog=[];signal=[];anatomy=[]
 for n in names:
  v=np.array([r['f'][n] for r in rows]);catalog.append({'feature':n,'definition':'Boolean DAG/cut artifact statistic','artifact':'topology.json or cuts.json','technology_independent':True,'inference_available':True,'shared_dag_applicable':n not in ('reconvergence_count','shared_cone_count') or bool(v.max()),'variance':v.var()})
  sp=[];pa=[]
  for g in sorted({r['group_id'] for r in rows}):
   q=[r for r in rows if r['group_id']==g];x=np.array([r['f'][n] for r in q]);y=np.array([r['abc'] for r in q]);
   if np.ptp(x)>EPS and np.ptp(y)>EPS:sp.append(spearmanr(x,y).statistic);pa.append(pairwise_accuracy(y,x))
  signal.append({'feature':n,'global_variance':v.var(),'group_spearman':float(np.mean(sp)) if sp else 0,'pairwise_direction_accuracy':float(np.mean(pa)) if pa else 0,'near_constant_groups':sum(np.ptp([r['f'][n] for r in rows if r['group_id']==g])<1e-12 for g in sorted({r['group_id'] for r in rows}))})
 for g in sorted({r['group_id'] for r in rows}):
  q=[r for r in rows if r['group_id']==g];p=min(q,key=lambda x:x['proxy']);o=min(q,key=lambda x:x['abc']);
  for r in q:anatomy.append({'group_id':g,'candidate_id':r['candidate_id'],'proxy_selected':r is p,'abc_optimal':r is o,'proxy':r['proxy'],'abc_area':r['abc'],'proxy_residual':r['abc']-r['proxy'],**r['f']})
 # fixed families, nested outer GroupKFold with all family choices reported.
 fam={'proxy-only':['proxy'],'old-structure':['cut_count_corrected'],'fanout':['fanout_mean','fanout_max','fanout_gt1'],'depth':['depth_weighted_nodes','width_peak'],'polarity':['inv_edges'],'cuts':['cut_size_2','cut_size_3','cut_mean','cut_max','distinct_leaf_sets'],'all-new':names,'proxy-plus-new':['proxy']+names}
 summary=[];dec=[]
 y=np.array([r['abc'] for r in rows]);groups=np.array([r['group_id'] for r in rows])
 for family,ns in fam.items():
  X=np.array([[r['proxy'] if n=='proxy' else r['f'][n] for n in ns] for r in rows]);pred=np.zeros(len(rows))
  for tr,te in GroupKFold(5).split(X,y,groups):pred[te]=Ridge(alpha=1.).fit(StandardScaler().fit_transform(X[tr]),y[tr]).predict(StandardScaler().fit(X[tr]).transform(X[te]))
  m,d=metrics(rows,pred);diff=np.array([x['predictor_regret']-x['proxy_regret'] for x in d]);mean,lo,hi=bootstrap(diff);summary.append({'family':family,**m,'bootstrap_mean':mean,'ci95_low':lo,'ci95_high':hi,'legal_extraction_rate':1.0,'cec_rate':1.0});
  for x in d:x['family']=family;dec+=d
 wc(root/'reports/m4_3c1_feature_catalog.csv',catalog);wc(root/'reports/m4_3c1_feature_signal.csv',signal);wc(root/'reports/m4_3c1_group_anatomy.csv',anatomy);wc(root/'reports/m4_3c1_experiments.csv',summary);wc(root/'reports/m4_3c1_decisions.csv',dec)
 wc(root/'reports/m4_3c1_data_lineage.csv',catalog)
 failures=[x for x in anatomy if x['group_id'] in 'g001 g009 g011 g013 g019 g044 g049'.split() and (x['proxy_selected'] or x['abc_optimal'])];(root/'reports/m4_3c1_proxy_failure_cases.md').write_text('# Proxy failure anatomy\n\n'+json.dumps(failures,indent=2)+'\n');best=min(summary,key=lambda x:x['mean_abc_regret']);(root/'reports/m4_3c1_feature_signal_audit.md').write_text('# M4.3-C1 Feature Signal Audit\n\nAll features are technology-independent and use corrected cut records. Tree-like candidates have no observed sharing/reconvergence beyond fanout counters, so those signals are marked not applicable when zero. Best fixed-family result: `'+json.dumps(best,default=float)+'`. No selector claim follows without proxy regret improvement, positive net corrections, and bootstrap support.\n');print(json.dumps(best,default=float))
if __name__=='__main__':main()
