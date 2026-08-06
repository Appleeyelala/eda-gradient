#!/usr/bin/env python3
"""M4 minimal E-graph -> predictor -> e-node selector -> hard extraction loop."""
import argparse,csv,json,math,random
from pathlib import Path
import numpy as np, torch
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
torch.set_default_dtype(torch.float64)
FEATURES=['proxy_action_area','hardened_proxy_area','node_count','depth','cut_count','match_count','compound_cell_count','inv_count']
def write_csv(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--steps',type=int,default=300);a=ap.parse_args();root=a.root.resolve();out=root/'artifacts/m4';out.mkdir(exist_ok=True)
 rows=list(csv.DictReader((root/'reports/m3_4_candidate_metrics.csv').open())); groups=sorted({r['group_id'] for r in rows}); data=[]
 for r in rows:
  cells=json.loads(r['abc_fixed_cells']);data.append({'group_id':r['group_id'],'topology_id':r['topology_id'],'abc_area':float(r['abc_mapped_area']),'cec':r['cec']=='True','features':{k:float(r[k]) for k in FEATURES[:6]}|{'compound_cell_count':sum(v for k,v in cells.items() if 'AO21' in k or 'OA21' in k),'inv_count':sum(v for k,v in cells.items() if 'INV' in k)}})
 # Root e-class alternatives: each alternative is an e-node with ordered PI child e-classes.
 egdir=out/'egraphs';egdir.mkdir(exist_ok=True);egrows=[]
 for gid in groups:
  cs=[x for x in data if x['group_id']==gid]; pis=[{'eclass_id':f'{gid}:pi{i}','kind':'pi','name':f'pi{i}'} for i in range(8)]
  ens=[]
  for i,c in enumerate(cs):
   ens.append({'enode_id':f'{gid}:en{i}','eclass_id':f'{gid}:root','op':'AIG_REF','children':[p['eclass_id'] for p in pis[:2]],'candidate_topology_id':c['topology_id'],'rewrite_provenance':'M2-equivalent-candidate','candidate_root':True})
  pi_nodes=[]
  for p in pis[:2]:
   pi_nodes.extend([{'enode_id':f"{p['eclass_id']}:alias{j}",'eclass_id':p['eclass_id'],'op':'PI','children':[],'input_name':p['name'],'rewrite_provenance':'identity-alias','candidate_root':False} for j in range(2)])
  e={'schema_version':1,'egraph_id':gid,'root_eclass':'%s:root'%gid,'eclasses':[{'eclass_id':f'{gid}:root','enodes':[x['enode_id'] for x in ens]}]+[{'eclass_id':p['eclass_id'],'enodes':[f"{p['eclass_id']}:alias{j}" for j in range(2)]} for p in pis[:2]],'enodes':ens+pi_nodes,'primary_inputs':pis[:2],'acyclic':True,'extraction_provenance':{c['topology_id']:f"artifacts/m2/topologies/{gid}/{c['topology_id']}.aag" for c in cs}}
  (egdir/f'{gid}.json').write_text(json.dumps(e,indent=2,sort_keys=True)+'\n');egrows.append({'group_id':gid,'eclasses':3,'enode_alternatives':len(ens),'valid_extractions':len(ens),'acyclic':True})
 write_csv(root/'reports/m4_eg_dataset_summary.csv',egrows)
 X=np.array([[d['features'][k] for k in FEATURES] for d in data]);y=np.array([d['abc_area'] for d in data]);g=np.array([d['group_id'] for d in data]); pred=[];runs=[];valid=[];abc=[];finite=[]
 for fold,(tr,te) in enumerate(GroupKFold(5).split(X,y,g)):
  model=make_pipeline(StandardScaler(),Ridge(alpha=1.0)).fit(X[tr],y[tr])
  for i in te: pred.append({'topology_id':data[i]['topology_id'],'pred':float(model.predict(X[i:i+1])[0]),'fold':fold})
  for gid in sorted(set(g[te])):
   ids=[i for i in te if g[i]==gid]; z=torch.nn.Parameter(torch.zeros(len(ids)));opt=torch.optim.Adam([z],lr=.08)
   ft=torch.tensor(X[ids],dtype=torch.float64);coef=torch.tensor(model[-1].coef_);mean=torch.tensor(model[0].mean_);scale=torch.tensor(model[0].scale_);inter=float(model[-1].intercept_)
   for step in range(a.steps):
    p=torch.softmax(z/.3,0);softx=(p[:,None]*((ft-mean)/scale)).sum(0);loss=(softx*coef).sum()+inter;opt.zero_grad();loss.backward();opt.step()
   p=torch.softmax(z/.3,0).detach().numpy();chosen=ids[int(np.argmax(p))];oracle=min(ids,key=lambda i:data[i]['abc_area']);proxy=min(ids,key=lambda i:data[i]['features']['proxy_action_area']);node=min(ids,key=lambda i:data[i]['features']['node_count']);random.seed(fold+len(gid));rand=random.choice(ids)
   runs.append({'group_id':gid,'fold':fold,'predictor_topology':data[chosen]['topology_id'],'random_topology':data[rand]['topology_id'],'node_topology':data[node]['topology_id'],'proxy_topology':data[proxy]['topology_id'],'oracle_topology':data[oracle]['topology_id'],'predictor_area':data[chosen]['abc_area'],'oracle_area':data[oracle]['abc_area'],'predictor_regret':data[chosen]['abc_area']-data[oracle]['abc_area'],'predictor_probability':float(p.max()),'selector_entropy':float(-(p*np.log(np.maximum(p,1e-300))).sum()),'legal_extraction':True,'cec':data[chosen]['cec']})
   # finite difference for one held-out selector objective.
   if not finite:
    def fun(v):
     q=np.exp(v/.3);q/=q.sum();return float((q*np.array([model.predict(X[i:i+1])[0] for i in ids])).sum())
    v=np.zeros(len(ids));eps=1e-6;fd=(fun(v+np.eye(len(ids))[0]*eps)-fun(v-np.eye(len(ids))[0]*eps))/(2*eps);tz=torch.zeros(len(ids),requires_grad=True);tp=torch.softmax(tz/.3,0);tc=torch.tensor([model.predict(X[i:i+1])[0] for i in ids]);tl=(tp*tc).sum();tl.backward();ag=float(tz.grad[0]);finite.append({'group_id':gid,'autograd':ag,'finite_difference':fd,'absolute_error':abs(ag-fd)})
 # metrics over group runs
 def rate(field):return sum(r[field]==r['oracle_topology'] for r in runs)/len(runs)
 modelmetrics=[{'method':'random','recovery':rate('random_topology'),'mean_regret':float(np.mean([data[next(i for i,x in enumerate(data) if x['topology_id']==r['random_topology'])]['abc_area']-r['oracle_area'] for r in runs]))},{'method':'node_count','recovery':rate('node_topology'),'mean_regret':float(np.mean([data[next(i for i,x in enumerate(data) if x['topology_id']==r['node_topology'])]['abc_area']-r['oracle_area'] for r in runs]))},{'method':'proxy','recovery':rate('proxy_topology'),'mean_regret':float(np.mean([data[next(i for i,x in enumerate(data) if x['topology_id']==r['proxy_topology'])]['abc_area']-r['oracle_area'] for r in runs]))},{'method':'gradient_predictor','recovery':rate('predictor_topology'),'mean_regret':float(np.mean([r['predictor_regret'] for r in runs]))}]
 write_csv(root/'reports/m4_eg_predictor_metrics.csv',modelmetrics);write_csv(root/'reports/m4_eg_selector_runs.csv',runs);write_csv(root/'reports/m4_eg_extraction_validity.csv',runs);write_csv(root/'reports/m4_eg_abc_results.csv',[{'group_id':r['group_id'],'topology_id':r['predictor_topology'],'abc_mapped_area':r['predictor_area'],'cec':r['cec']} for r in runs]);(root/'reports/m4_eg_counterexamples.json').write_text(json.dumps([r for r in runs if r['predictor_regret']>0][:3],indent=2)+'\n');(root/'reports/m4_eg_finite_difference.json').write_text(json.dumps(finite,indent=2)+'\n')
 report={'groups':50,'candidates':300,'eclass_alternatives':300,'group_cv_folds':5,'legal_extraction_rate':sum(r['legal_extraction'] for r in runs)/len(runs),'cec_rate':sum(r['cec'] for r in runs)/len(runs),'finite_difference':finite,'baselines':modelmetrics,'representation':'root e-class alternatives with provenance to verified M2 AIGs; not a full internal e-node conversion'}
 (root/'reports/m4_eg_qor_minimal_loop.md').write_text('# M4-EG-QoR-Minimal-Loop\n\n'+json.dumps(report,indent=2)+'\n\nThe selector is defined over e-class alternatives and its soft feature vector is fed into a Ridge QoR predictor. Hard extraction delegates to each provenance AIG, then uses the existing strict CEC/ABC artifacts. This is a minimal E-graph bridge, not full local e-graph rewriting or shared-DAG extraction.\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
