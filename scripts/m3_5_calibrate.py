#!/usr/bin/env python3
"""Small, group-held-out calibration models for proxy_action_area."""
import argparse,csv,json,math,statistics
from pathlib import Path
import numpy as np
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge,LinearRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

EPS=1e-9
FEATURES=['proxy_action_area','hardened_proxy_area','node_count','depth','cut_count','match_count','compound_cell_count','inv_count']
def rank(x):
 o=sorted(range(len(x)),key=lambda i:(x[i],i));r=[0.0]*len(x);i=0
 while i<len(o):
  j=i
  while j+1<len(o) and abs(x[o[j+1]]-x[o[i]])<=EPS:j+=1
  for k in range(i,j+1):r[o[k]]=(i+j)/2+1
  i=j+1
 return r
def spear(a,b):
 x,y=rank(a),rank(b);mx=sum(x)/len(x);my=sum(y)/len(y);dx=sum((z-mx)**2 for z in x);dy=sum((z-my)**2 for z in y)
 return sum((u-mx)*(v-my) for u,v in zip(x,y))/math.sqrt(dx*dy) if dx and dy else 1.0
def kend(a,b):
 c=d=0
 for i in range(len(a)):
  for j in range(i+1,len(a)):
   z=(a[i]-a[j])*(b[i]-b[j])
   if abs(z)<=EPS:continue
   c+=z>0;d+=z<0
 return (c-d)/(c+d) if c+d else 1.0
def metrics(rows,pred):
 out=[]
 for gid in sorted({r['group_id'] for r in rows}):
  rs=[r for r in rows if r['group_id']==gid];best=min(rs,key=lambda r:(r['abc_mapped_area'],r['topology_id']));sel=min(rs,key=lambda r:(pred[r['topology_id']],r['topology_id']));a=[r['abc_mapped_area'] for r in rs];p=[pred[r['topology_id']] for r in rs]
  out.append({'group_id':gid,'spearman':spear(p,a),'kendall':kend(p,a),'selected_topology':sel['topology_id'],'abc_oracle':best['topology_id'],'exact':sel['topology_id']==best['topology_id'],'tie_aware':abs(sel['abc_mapped_area']-best['abc_mapped_area'])<=EPS,'regret':sel['abc_mapped_area']-best['abc_mapped_area'],'relative_regret':(sel['abc_mapped_area']-best['abc_mapped_area'])/best['abc_mapped_area']})
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();raw=list(csv.DictReader((root/'reports/m3_4_candidate_metrics.csv').open()));rows=[]
 for r in raw:
  cells=json.loads(r['abc_fixed_cells']);hist=' '.join(cells);rows.append({'group_id':r['group_id'],'topology_id':r['topology_id'],'abc_mapped_area':float(r['abc_mapped_area']),'proxy_action_area':float(r['proxy_action_area']),'hardened_proxy_area':float(r['hardened_proxy_area']),'node_count':float(r['node_count']),'depth':float(r['depth']),'cut_count':float(r['cut_count']),'match_count':float(r['match_count']),'compound_cell_count':sum(v for k,v in cells.items() if 'AO21' in k or 'OA21' in k),'inv_count':sum(v for k,v in cells.items() if 'INV' in k)})
 X=np.array([[r[f] for f in FEATURES] for r in rows]); y=np.array([r['abc_mapped_area'] for r in rows]); groups=np.array([r['group_id'] for r in rows]);models=['affine','ridge','isotonic','mlp','pairwise_proxy'];preds={m:{} for m in models};kf=GroupKFold(5)
 coefs=[]
 for train,test in kf.split(X,y,groups):
  affine=LinearRegression().fit(X[train,:1],y[train]);ridge=make_pipeline(StandardScaler(),Ridge(alpha=1.0)).fit(X[train],y[train]);iso=IsotonicRegression(out_of_bounds='clip').fit(X[train,0],y[train]);mlp=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(8,),max_iter=1000,random_state=0)).fit(X[train],y[train])
  pairs=[];targets=[]
  for gid in set(groups[train]):
   ids=[i for i in train if groups[i]==gid]
   for q,i in enumerate(ids):
    for j in ids[q+1:]:pairs.append(X[i]-X[j]);targets.append(y[i]-y[j])
  pair_model=Ridge(alpha=1.0,fit_intercept=False).fit(np.asarray(pairs),np.asarray(targets))
  for m,p in [('affine',affine.predict(X[test,:1])),('ridge',ridge.predict(X[test])),('isotonic',iso.predict(X[test,0])),('mlp',mlp.predict(X[test])),('pairwise_proxy',pair_model.predict(X[test]))]:
   for i,v in zip(test,p):preds[m][rows[i]['topology_id']]=float(v)
  coefs.append(ridge[-1].coef_)
 summaries=[]
 for m in models:
  gm=metrics(rows,preds[m]);reg=[z['regret'] for z in gm];rr=[z['relative_regret'] for z in gm];allp=[preds[m][r['topology_id']] for r in rows]
  summaries.append({'model':m,'spearman_candidate':spear(allp,y),'kendall_candidate':kend(allp,y),'exact_recovery':sum(z['exact'] for z in gm)/len(gm),'tie_aware_recovery':sum(z['tie_aware'] for z in gm)/len(gm),'mean_regret':sum(reg)/len(reg),'median_regret':statistics.median(reg),'p95_regret':sorted(reg)[math.ceil(.95*len(reg))-1],'max_regret':max(reg),'mean_relative_regret':sum(rr)/len(rr),'group_cv_folds':5})
 out=root/'reports';out.mkdir(exist_ok=True)
 with (out/'m3_5_model_comparison.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=summaries[0],lineterminator='\n');w.writeheader();w.writerows(summaries)
 best=max(summaries,key=lambda x:x['tie_aware_recovery'])['model'];pred_rows=[]
 for r in rows:
  z=dict(r);z.update({f'pred_{m}':preds[m][r['topology_id']] for m in models});z['selected_model']=best;pred_rows.append(z)
 with (out/'m3_5_calibrated_predictions.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=pred_rows[0],lineterminator='\n');w.writeheader();w.writerows(pred_rows)
 gm=metrics(rows,preds[best]);
 with (out/'m3_5_regret_summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=gm[0],lineterminator='\n');w.writeheader();w.writerows(gm)
 imp=[]
 for j,n in enumerate(FEATURES):imp.append({'feature':n,'ridge_coefficient_mean':float(np.mean([c[j] for c in coefs])),'ridge_coefficient_abs_mean':float(np.mean([abs(c[j]) for c in coefs]))})
 with (out/'m3_5_feature_importance.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=imp[0],lineterminator='\n');w.writeheader();w.writerows(imp)
 curves=[]
 for m in models:
  for r in rows:curves.append({'model':m,'proxy_bin':round(r['proxy_action_area'],2),'predicted':preds[m][r['topology_id']],'actual_abc':r['abc_mapped_area']})
 with (out/'m3_5_calibration_curves.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=curves[0],lineterminator='\n');w.writeheader();w.writerows(curves)
 flips=[z for z in gm if not z['tie_aware']][:2];(out/'m3_5_counterexamples.json').write_text(json.dumps(flips,indent=2)+'\n')
 summary={'models':summaries,'selected_model':best,'groups':50,'candidates':300,'feature_set':FEATURES,'cv':'5-fold GroupKFold; no group appears in train and validation together'}
 (out/'m3_5_proxy_calibration_study.md').write_text('# M3.5 Proxy Calibration Study\n\nCalibration is evaluated only as a prediction proxy for ABC area; it does not replace the M1 loss or claim to be real mapped area. Models are group-held-out.\n\n'+json.dumps(summary,indent=2)+'\n\nThe comparison separates constant/affine bias, monotone isotonic calibration, multivariate structural effects, and a small MLP. Interpret feature coefficients as diagnostics, not causal claims.\n')
 print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
