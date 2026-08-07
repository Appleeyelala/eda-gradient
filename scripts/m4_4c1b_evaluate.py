#!/usr/bin/env python3
import argparse,csv,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b2_evaluation_api import evaluate_selected_candidate
def wc(p,rows):
 fields=[]
 for r in rows:
  for k in r:
   if k not in fields:fields.append(k)
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def boot(d,c):
 rng=np.random.default_rng(c['bootstrap']['seed']);x=np.asarray(d);z=[rng.choice(x,len(x),replace=True).mean() for _ in range(c['bootstrap']['iterations'])];return float(x.mean()),float(np.quantile(z,.025)),float(np.quantile(z,.975))
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();out=root/'artifacts/m4_4c1';cfg=json.loads((root/'configs/m4_4c1b_confirmation.json').read_text());pred=list(csv.DictReader((out/'frozen_predictions.csv').open()));maps={x['candidate_id']:x for x in csv.DictReader((out/'replication_mapping.csv').open())};by={}
 for r in pred:by.setdefault(r['group_id'],[]).append(r)
 gr=[];cr=[];eps=cfg['tie_tolerance']
 for gid,rs in sorted(by.items()):
  rs=sorted(rs,key=lambda x:int(x['joint_candidate_id']));ids=[r['candidate_id'] for r in rs];tops=[r['topology_hash'] for r in rs];areas=np.array([float(maps[i]['abc_mapped_area']) for i in ids]);aset=[i for i,x in enumerate(areas) if abs(x-areas.min())<=eps]
  methods={'proxy':int(rs[0]['proxy_selected_candidate']),'ridge':int(rs[0]['ridge_selected_candidate']),'soft_corner':int(rs[0]['soft_corner_selected_candidate'])}
  for s in cfg['gradient']['seeds']:methods['gradient_seed_%s'%s]=int(rs[0]['gradient_hardened_candidate_seed_%s'%s])
  for i,r in enumerate(rs):cr.append({'group_id':gid,'candidate_id':ids[i],'topology_hash':tops[i],'joint_candidate_id':i,'abc_mapped_area':areas[i],'canonical_proxy_score':r['canonical_proxy_score'],'canonical_ridge_hard_score':r['canonical_ridge_hard_score'],'soft_one_hot_corner_score':r['soft_one_hot_corner_score'],'abc_optimal':i in aset})
  pm=evaluate_selected_candidate(gid,methods['proxy'],areas,eps,ids,tops)
  for m,choice in methods.items():
   q=evaluate_selected_candidate(gid,choice,areas,eps,ids,tops)
   if choice==methods['proxy']==methods['ridge'] and (q.regret!=pm.regret or q.selected_abc_area!=pm.selected_abc_area):raise RuntimeError('same candidate metrics mismatch')
   gr.append({'group_id':gid,'method':m,'selected_candidate_id':choice,'proxy_selected_candidate':methods['proxy'],'ridge_selected_candidate':methods['ridge'],'soft_corner_selected_candidate':methods['soft_corner'],'abc_optimal_candidate':int(areas.argmin()),'abc_optimal_set':json.dumps(aset),'selected_abc_area':q.selected_abc_area,'minimum_abc_area':q.minimum_abc_area,'regret':q.regret,'exact_recovery':q.exact_abc_optimum_recovery,'tie_aware_recovery':q.tie_aware_abc_optimum_recovery,'proxy_hard':not pm.tie_aware_abc_optimum_recovery,'corrected_proxy_error':not pm.tie_aware_abc_optimum_recovery and q.tie_aware_abc_optimum_recovery,'new_error':pm.tie_aware_abc_optimum_recovery and not q.tie_aware_abc_optimum_recovery,'gradient_recovers_ridge':choice==methods['ridge'] if m.startswith('gradient') else ''})
 sm=[];bp=[];pair=[];proxy=[x for x in gr if x['method']=='proxy']
 for m in sorted({x['method'] for x in gr}):
  r=[x for x in gr if x['method']==m];d=[x['regret']-y['regret'] for x,y in zip(r,proxy)];mean,lo,hi=boot(d,cfg);sm.append({'method':m,'groups':len(r),'mean_abc_regret':np.mean([x['regret'] for x in r]),'median_abc_regret':np.median([x['regret'] for x in r]),'worst_abc_regret':max(x['regret'] for x in r),'selected_mean_abc_area':np.mean([x['selected_abc_area'] for x in r]),'exact_recovery':np.mean([x['exact_recovery'] for x in r]),'tie_aware_recovery':np.mean([x['tie_aware_recovery'] for x in r]),'proxy_hard_groups':sum(x['proxy_hard'] for x in r),'corrections':sum(x['corrected_proxy_error'] for x in r),'new_errors':sum(x['new_error'] for x in r),'net_corrections':sum(x['corrected_proxy_error'] for x in r)-sum(x['new_error'] for x in r),'wins':sum(x['regret']<y['regret']-eps for x,y in zip(r,proxy)),'ties':sum(abs(x['regret']-y['regret'])<=eps for x,y in zip(r,proxy)),'losses':sum(x['regret']>y['regret']+eps for x,y in zip(r,proxy)),'mean_regret_difference_vs_proxy':mean,'ci95_low':lo,'ci95_high':hi,'candidate_agreement_with_proxy':np.mean([x['selected_candidate_id']==y['selected_candidate_id'] for x,y in zip(r,proxy)]),'gradient_recovers_ridge':np.mean([x['gradient_recovers_ridge'] for x in r]) if m.startswith('gradient') else ''});bp.append({'method':m,'mean':mean,'ci95_low':lo,'ci95_high':hi,'seed':cfg['bootstrap']['seed'],'iterations':cfg['bootstrap']['iterations']})
 for left,right in [('proxy','ridge'),('ridge','soft_corner'),('ridge','gradient_seed_0'),('proxy','gradient_seed_0')]:
  l=[x for x in gr if x['method']==left];rr=[x for x in gr if x['method']==right];pair.append({'left':left,'right':right,'exact_candidate_agreement':np.mean([x['selected_candidate_id']==y['selected_candidate_id'] for x,y in zip(l,rr)]),'tie_aware_same_abc_area':np.mean([abs(x['selected_abc_area']-y['selected_abc_area'])<=eps for x,y in zip(l,rr)])})
 rep=root/'reports';wc(rep/'m4_4c1b_candidate_results.csv',cr);wc(rep/'m4_4c1b_group_results.csv',gr);wc(rep/'m4_4c1b_method_summary.csv',sm);wc(rep/'m4_4c1b_pairwise_method_comparison.csv',pair);wc(rep/'m4_4c1b_bootstrap.csv',bp);wc(rep/'m4_4c1b_lineage.csv',[{'item':'declaration','value':cfg['declaration']},{'item':'prediction','value':'frozen before ABC; reused after mapping'},{'item':'canonical_freeze','value':'artifacts/m4_4c1a/canonical_freeze.json'}]);(rep/'m4_4c1b_canonical_independent_confirmation.md').write_text('# M4.4-C1B Canonical Independent Confirmation\n\nThis is an independent confirmation of a newly canonicalized frozen model, not an exact B2 replication. Results are in the CSVs; C1 is consumed after this single mapping pass.\n');print(json.dumps({'groups':len(by),'methods':len(sm)},sort_keys=True))
if __name__=='__main__':main()
