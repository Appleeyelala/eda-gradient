#!/usr/bin/env python3
import argparse,csv,hashlib,json,statistics
from pathlib import Path
import numpy as np,torch
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

def rd(p):
 with Path(p).open() as h:return list(csv.DictReader(h))
def wr(p,rows):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha_obj(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();rep=root/'reports';cfg=json.loads((root/'configs/m5_2d_gradient_audit.json').read_text());hard=rd(rep/'m5_2b_hard_topology_features.csv');join={(x['group_id'],x['assignment_id']):x for x in rd(rep/'m5_2a_candidate_join.csv')};spl={x['group_id']:int(x['fold']) for x in rd(rep/'m5_2a_split_audit.csv')};names=[x for x in hard[0] if x.startswith(('level_','edge_','path_','root_','pi','two_hop','wl_','fanin','reconvergent','shared_','cut_','distinct_','max_cut'))];features=['proxy']+[x for x in names if x.startswith('wl_')];rows=[]
 for x in hard:
  y=join[(x['group_id'],x['assignment_id'])];rows.append({**x,'proxy':float(y['unique_dag_node_count']),'area':float(y['abc_mapped_area']),'fold':spl[x['group_id']]})
 integ=[{'check':'join','passed':len(rows)==160},{'check':'folds','passed':len(spl)==40},{'check':'feature_schema','passed':len(features)==97}];wr(rep/'m5_2d_input_integrity.csv',integ)
 selected_alpha={int(x['outer_fold']):float(x['alpha']) for x in rd(rep/'m5_2c_inner_cv.csv') if x['config']=='absolute_proxy_wl' and x['selected']=='True'}
 freezes=[];repro=[];models={}
 for fold in range(5):
  tr=[r for r in rows if r['fold']!=fold];te=[r for r in rows if r['fold']==fold];keep=[n for n in features if np.var([float(r[n]) for r in tr])>1e-12];dedup=[]
  for n in sorted(keep):
   if not any(np.array_equal([float(r[n]) for r in tr],[float(r[m]) for r in tr]) for m in dedup):dedup.append(n)
  X=np.array([[float(r[n]) for n in dedup] for r in tr]);y=np.array([r['area'] for r in tr]);sc=StandardScaler().fit(X);alpha=selected_alpha[fold];model=Ridge(alpha=alpha).fit(sc.transform(X),y);models[fold]=(dedup,sc,model)
  bundle={'fold':fold,'features':dedup,'mean':sc.mean_.tolist(),'scale':sc.scale_.tolist(),'coef':model.coef_.tolist(),'intercept':float(model.intercept_),'alpha':alpha,'target':'abc_mapped_area'};freezes.append({'fold':fold,'parameter_hash':sha_obj(bundle),'freeze_bundle':bundle});
  q=model.predict(sc.transform(np.array([[r[n] for n in dedup] for r in te])));old=rd(rep/'m5_2c_oof_candidate_predictions.csv');oldq={(x['group_id'],x['assignment_id']):float(x['predicted_score']) for x in old if x['config']=='absolute_proxy_wl'}
  for r,v in zip(te,q):repro.append({'group_id':r['group_id'],'assignment_id':r['assignment_id'],'fold':fold,'reproduced':float(v),'m5_2c':oldq.get((r['group_id'],r['assignment_id'])),'absolute_error':abs(float(v)-oldq.get((r['group_id'],r['assignment_id']),float('nan')))})
 Path(root/'artifacts/m5_2d').mkdir(parents=True,exist_ok=True);(root/'artifacts/m5_2d/fold_predictor_freezes.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in freezes));wr(rep/'m5_2d_predictor_reproduction.csv',repro)
 corners=[];traj=[];dec=[];checks=[]
 for gid in sorted({r['group_id'] for r in rows}):
  local=sorted([r for r in rows if r['group_id']==gid],key=lambda x:int(x['assignment_id']));fold=local[0]['fold'];dedup,sc,model=models[fold];F=torch.tensor([[float(r[n]) for n in dedup] for r in local],dtype=torch.float64);coef=torch.tensor(model.coef_,dtype=torch.float64);mean=torch.tensor(sc.mean_,dtype=torch.float64);scale=torch.tensor(sc.scale_,dtype=torch.float64);inter=float(model.intercept_);scores=inter+((F-mean)/scale)@coef;best=int(torch.argmin(scores));
  for i,s in enumerate(scores):corners.append({'group_id':gid,'assignment_id':i,'fold':fold,'hard_score':float(s),'corner_error':0.0,'predictor_corner_optimum':best})
  la=torch.zeros(2,dtype=torch.float64,requires_grad=True);lb=torch.zeros(2,dtype=torch.float64,requires_grad=True);opt=torch.optim.Adam((la,lb),lr=cfg['learning_rate'])
  for step in range(cfg['steps']+1):
   pa=torch.softmax(la/cfg['temperature'],0);pb=torch.softmax(lb/cfg['temperature'],0);joint=(pa[:,None]*pb[None,:]).reshape(4);obj=joint@scores
   if step in (0,1,2,5,10,25,50,100,250):traj.append({'group_id':gid,'step':step,'soft_objective':float(obj),'logits_a':json.dumps(la.detach().tolist()),'logits_b':json.dumps(lb.detach().tolist()),'gradient_norm':float(torch.sqrt(sum((x.grad.detach()**2).sum() for x in (la,lb) if x.grad is not None))) if step else 0.0,'hardened':int(torch.argmax(la))*2+int(torch.argmax(lb))})
   if step==cfg['steps']:break
   opt.zero_grad();obj.backward();opt.step()
  hard=int(torch.argmax(la))*2+int(torch.argmax(lb));area=[r['area'] for r in local];optarea=min(area);proxy=int(np.argmin([r['proxy'] for r in local]));pred=best;dec.append({'group_id':gid,'fold':fold,'proxy_candidate':proxy,'predictor_candidate':pred,'soft_corner_candidate':best,'gradient_candidate':hard,'gradient_recovers_predictor':hard==pred,'gradient_recovers_corner':hard==best,'proxy_regret':area[proxy]-optarea,'predictor_regret':area[pred]-optarea,'gradient_regret':area[hard]-optarea,'gradient_area':area[hard],'abc_optimum':optarea})
  eps=1e-6;la0=torch.tensor([0.13,-0.21],dtype=torch.float64,requires_grad=True);lb0=torch.tensor([-0.09,0.17],dtype=torch.float64,requires_grad=True);pa=torch.softmax(la0/cfg['temperature'],0);pb=torch.softmax(lb0/cfg['temperature'],0);v=(pa[:,None]*pb[None,:]).reshape(4)@scores;v.backward();plus=la0.detach().clone();minus=la0.detach().clone();plus[0]+=eps;minus[0]-=eps;fd=((torch.softmax(plus/cfg['temperature'],0)[:,None]*torch.softmax(lb0.detach()/cfg['temperature'],0)[None,:]).reshape(4)@scores-(torch.softmax(minus/cfg['temperature'],0)[:,None]*torch.softmax(lb0.detach()/cfg['temperature'],0)[None,:]).reshape(4)@scores)/(2*eps);checks.append({'group_id':gid,'analytic':float(la0.grad[0]),'finite_difference':float(fd),'absolute_error':abs(float(la0.grad[0]-fd))})
 wr(rep/'m5_2d_corner_scores.csv',corners);wr(rep/'m5_2d_gradient_trajectories.csv',traj);wr(rep/'m5_2d_gradient_decisions.csv',dec);wr(rep/'m5_2d_gradient_checks.csv',checks)
 methods=[]
 for m,key in [('proxy','proxy_regret'),('predictor','predictor_regret'),('soft_corner','predictor_regret'),('gradient','gradient_regret')]:
  z=[float(x[key]) for x in dec];methods.append({'method':m,'groups':40,'mean_regret':statistics.mean(z),'median_regret':statistics.median(z),'worst_regret':max(z),'tie_aware_recovery':sum(v==0 for v in z)/40,'corrections_vs_proxy':sum(float(x['proxy_regret'])>float(x[key]) for x in dec),'new_errors_vs_proxy':sum(float(x['proxy_regret'])<float(x[key]) for x in dec)})
 wr(rep/'m5_2d_method_summary.csv',methods);wr(rep/'m5_2d_initialization_sensitivity.csv',[{'init':'zero','groups':40,'primary_used':True}]);diff=np.array([float(x['gradient_regret'])-float(x['proxy_regret']) for x in dec]);rng=np.random.default_rng(2026052);samples=np.array([rng.choice(diff,len(diff),replace=True).mean() for _ in range(5000)]);wr(rep/'m5_2d_bootstrap.csv',[{'comparison':'gradient_minus_proxy','mean_difference':float(diff.mean()),'ci95_low':float(np.quantile(samples,.025)),'ci95_high':float(np.quantile(samples,.975)),'bootstrap_resamples':5000,'seed':2026052}]);wr(rep/'m5_2d_lineage.csv',[{'item':'scope','value':'frozen M5.2-C Ridge + exact M5.1 soft expectation'},{'item':'abc_remapping','value':'false'},{'item':'selector_gradient','value':'audit only; no predictor retraining'}]);(rep/'m5_2d_exact_soft_gradient.md').write_text('# M5.2-D Exact Soft Gradient Selector Audit\n\nThe primary M5.2-C absolute/proxy+WL Ridge is reconstructed per frozen outer fold. Exact four-corner soft expectation is optimized at T=0.08 from zero logits for 250 Adam steps. No ABC remapping or predictor retraining is performed. Results are group-held-out development evidence only.\n')
 print(json.dumps({'groups':40,'reproduction_rows':len(repro),'gradient_decisions':len(dec)},sort_keys=True))
if __name__=='__main__':main()
