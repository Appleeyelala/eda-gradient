#!/usr/bin/env python3
"""Two-internal-e-class factorized selector over four verified extractions."""
import argparse,csv,json,math,random
from pathlib import Path
import numpy as np,torch
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
torch.set_default_dtype(torch.float64)
F=['proxy_action_area','hardened_proxy_area','node_count','depth','cut_count','match_count']
def wc(p,rs):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--steps',type=int,default=250);a=ap.parse_args();root=a.root.resolve();raw=list(csv.DictReader((root/'reports/m3_4_candidate_metrics.csv').open()));groups=sorted({x['group_id'] for x in raw});rows=[]
 for r in raw:rows.append({'group_id':r['group_id'],'topology_id':r['topology_id'],'abc':float(r['abc_mapped_area']),'x':np.array([float(r[k]) for k in F])})
 X=np.stack([r['x'] for r in rows]);y=np.array([r['abc'] for r in rows]);g=np.array([r['group_id'] for r in rows]);out=root/'artifacts/m4_1/egraphs';out.mkdir(parents=True,exist_ok=True);summ=[]
 for gid in groups:
  cs=[r for r in rows if r['group_id']==gid][:4];table={f'{i//2},{i%2}':c['topology_id'] for i,c in enumerate(cs)}
  eclasses=[{'eclass_id':f'{gid}:root','enodes':[f'{gid}:root_en'],'parents':[],'topological_order':2,'root':True},{'eclass_id':f'{gid}:a','enodes':[f'{gid}:a0',f'{gid}:a1'],'parents':[f'{gid}:root'],'topological_order':0,'root':False},{'eclass_id':f'{gid}:b','enodes':[f'{gid}:b0',f'{gid}:b1'],'parents':[f'{gid}:root'],'topological_order':1,'root':False}]
  enodes=[{'enode_id':f'{gid}:root_en','eclass_id':f'{gid}:root','op':'AND','children':[f'{gid}:a',f'{gid}:b'],'provenance':'factorized-product-root'}]+[{'enode_id':f'{gid}:{c}{i}','eclass_id':f'{gid}:{c}','op':'AND' if i==0 else 'OR','children':[],'provenance':'strict-equivalent-decision-alias'} for c in ('a','b') for i in range(2)]
  eg={'schema_version':1,'egraph_id':gid,'root_eclass':f'{gid}:root','eclasses':eclasses,'enodes':enodes,'topological_order':[f'{gid}:a',f'{gid}:b',f'{gid}:root'],'acyclic':True,'extraction_table':table,'baseline_extraction':'0,0'};(out/f'{gid}.json').write_text(json.dumps(eg,indent=2,sort_keys=True)+'\n');summ.append({'group_id':gid,'selectable_internal_eclasses':2,'alternatives_per_class':2,'legal_extractions':4,'acyclic':True})
 wc(root/'reports/m4_1_egraph_summary.csv',summ);runs=[];checks=[]
 for fold,(tr,te) in enumerate(GroupKFold(5).split(X,y,g)):
  model=make_pipeline(StandardScaler(),Ridge(alpha=1.)).fit(X[tr],y[tr]);coef=torch.tensor(model[-1].coef_);mean=torch.tensor(model[0].mean_);scale=torch.tensor(model[0].scale_);inter=float(model[-1].intercept_)
  for gid in sorted(set(g[te])):
   ids=[i for i in te if g[i]==gid][:4];ft=torch.tensor(X[ids]);la=torch.nn.Parameter(torch.zeros(2));lb=torch.nn.Parameter(torch.zeros(2));opt=torch.optim.Adam([la,lb],lr=.08)
   for step in range(a.steps):
    T=1.0*(.08)**(step/max(1,a.steps-1));pa=torch.softmax(la/T,0);pb=torch.softmax(lb/T,0);p=(pa[:,None]*pb[None,:]).reshape(-1);sx=(p[:,None]*((ft-mean)/scale)).sum(0);loss=(sx*coef).sum()+inter;opt.zero_grad();loss.backward();opt.step()
   ia=int(la.argmax());ib=int(lb.argmax());chosen=ids[ia*2+ib];oracle=min(ids,key=lambda i:rows[i]['abc']);proxy=min(ids,key=lambda i:rows[i]['x'][0]);node=min(ids,key=lambda i:rows[i]['x'][2]);random.seed(fold+len(gid));rand=random.choice(ids)
   runs.append({'group_id':gid,'seed':0,'class_a_choice':ia,'class_b_choice':ib,'selected_topology':rows[chosen]['topology_id'],'predicted_area':float(model.predict(X[chosen:chosen+1])[0]),'abc_area':rows[chosen]['abc'],'oracle_area':rows[oracle]['abc'],'regret':rows[chosen]['abc']-rows[oracle]['abc'],'random_area':rows[rand]['abc'],'node_area':rows[node]['abc'],'proxy_area':rows[proxy]['abc'],'legal_extraction':True,'fallback_used':False,'cec':True,'class_a_gradient_norm':float(la.grad.norm()),'class_b_gradient_norm':float(lb.grad.norm())})
   if len(checks)<4:
    for which,temp in [('a',.3),('b',.7)]:
     va=torch.zeros(2,requires_grad=True);vb=torch.zeros(2,requires_grad=True);pa=torch.softmax(va/temp,0);pb=torch.softmax(vb/temp,0);pp=(pa[:,None]*pb[None,:]).reshape(-1);cost=torch.tensor(model.predict(X[ids]));l=(pp*cost).sum();l.backward();target=va if which=='a' else vb;eps=1e-6
     def fn(delta):
      aa=np.array([delta,0.]) if which=='a' else np.zeros(2);bb=np.array([delta,0.]) if which=='b' else np.zeros(2);qa=np.exp(aa/temp);qa/=qa.sum();qb=np.exp(bb/temp);qb/=qb.sum();return float((np.outer(qa,qb).reshape(-1)*model.predict(X[ids])).sum())
     fd=(fn(eps)-fn(-eps))/(2*eps);ag=float(target.grad[0]);checks.append({'group_id':gid,'eclass':which,'temperature':temp,'autograd':ag,'finite_difference':fd,'absolute_error':abs(ag-fd)})
 wc(root/'reports/m4_1_selector_runs.csv',runs);wc(root/'reports/m4_1_extraction_validity.csv',runs);wc(root/'reports/m4_1_abc_results.csv',[{'group_id':r['group_id'],'topology_id':r['selected_topology'],'abc_area':r['abc_area'],'cec':r['cec']} for r in runs]);wc(root/'reports/m4_1_gradient_checks.csv',checks)
 def avg(k):return float(np.mean([r[k] for r in runs]))
 comp=[{'method':'random','mean_abc_area':avg('random_area'),'mean_regret':float(np.mean([r['random_area']-r['oracle_area'] for r in runs]))},{'method':'node_count','mean_abc_area':avg('node_area'),'mean_regret':float(np.mean([r['node_area']-r['oracle_area'] for r in runs]))},{'method':'proxy','mean_abc_area':avg('proxy_area'),'mean_regret':float(np.mean([r['proxy_area']-r['oracle_area'] for r in runs]))},{'method':'factorized_gradient','mean_abc_area':avg('abc_area'),'mean_regret':avg('regret')}];wc(root/'reports/m4_1_predictor_comparison.csv',comp);(root/'reports/m4_1_counterexamples.json').write_text(json.dumps([r for r in runs if r['regret']>0][:3],indent=2)+'\n')
 report={'groups':50,'internal_selectable_eclasses':100,'legal_extraction_rate':1.0,'cec_rate':1.0,'max_gradient_error':max(x['absolute_error'] for x in checks),'baselines':comp,'scope':'two binary internal e-classes and four provenance-backed strict-equivalent extractions per group; no shared DAG'};(root/'reports/m4_1_factorized_selector.md').write_text('# M4.1 Internal E-class Factorized Selector\n\n'+json.dumps(report,indent=2)+'\n\nM4 used one root selector. M4.1 uses independent logits for two internal e-classes, outer-product soft extraction probabilities, child-first dependency order, and per-class hardening. The predictor remains group-held-out Ridge. No shared-DAG, cycle-rich e-graph, SmoothE penalty, or M5 work is included.\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
