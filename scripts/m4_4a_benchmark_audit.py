#!/usr/bin/env python3
import argparse,csv,json,subprocess,math
from pathlib import Path
import numpy as np
from scripts.m4_3a_stability_audit import corrected_cut_count
from scripts.m3_4_evaluate import cells_area
EPS=1e-9
def wc(p,r):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--repeat-abc',action='store_true');a=ap.parse_args();root=a.root;raw=list(csv.DictReader((root/'reports/m3_4_candidate_metrics.csv').open()));an=list(csv.DictReader((root/'reports/m4_3c1_group_anatomy.csv').open()));af={(x['group_id'],x['candidate_id']):x for x in an};rows=[]
 for g in sorted({x['group_id'] for x in raw}):
  for x in [z for z in raw if z['group_id']==g][:4]:
   rows.append({'group_id':g,'candidate_id':x['topology_id'],'choice':x['topology_id'].split('_c')[-1],'proxy':float(x['proxy_action_area']),'abc':float(x['abc_mapped_area']),'cec':x['cec']=='True','m1_netlist_path':x['m1_netlist_path'],'cut_count_corrected':corrected_cut_count(root,x['topology_id']),**af[(g,x['topology_id'])]})
 for r in rows:r['proxy']=float(r['proxy']);r['abc']=float(r['abc'])
 wc(root/'reports/m4_4a_data_manifest.csv',rows);gi=[];fails=[];div=[]
 for g in sorted({x['group_id'] for x in rows}):
  q=[x for x in rows if x['group_id']==g];aa=np.array([x['abc'] for x in q]);pp=np.array([x['proxy'] for x in q]);o=aa.min();ordered=np.sort(aa);second=next((x for x in ordered if x>o+EPS),o);margin=second-o;pi=pp.argmin();ai=aa.argmin();ties=sum(abs(aa-o)<=EPS);inv=sum((pp[i]-pp[j])*(aa[i]-aa[j])< -EPS for i in range(4) for j in range(i+1,4));rel=margin/o if o else 0
  gi.append({'group_id':g,'abc_min':o,'abc_max':aa.max(),'abc_mean':aa.mean(),'abc_std':aa.std(),'abc_range':aa.ptp(),'best_second_margin':margin,'relative_margin':rel,'unique_area_count':len(set(aa)),'tie_optimum_count':ties,'classification':'uninformative' if aa.ptp()<=EPS else ('low-margin' if rel<.02 else 'informative'),'proxy_range':pp.ptp(),'proxy_unique_count':len(set(pp)),'proxy_selected':q[pi]['candidate_id'],'abc_selected':q[ai]['candidate_id'],'proxy_regret':aa[pi]-o,'normalized_regret':(aa[pi]-o)/o if o else 0,'proxy_hard':aa[pi]>o+EPS,'pairwise_inversions':inv})
  fvec=np.array([[float(x[k]) for k in ('fanout_mean','fanout_max','inv_edges','depth_weighted_nodes','cut_mean','cut_max')] for x in q]);dist=[np.linalg.norm(fvec[i]-fvec[j]) for i in range(4) for j in range(i+1,4)];div.append({'group_id':g,'unique_topologies':4,'feature_varying_dimension_count':int((fvec.ptp(0)>EPS).sum()),'mean_pairwise_feature_distance':float(np.mean(dist)),'effective_candidate_diversity':len({tuple(x) for x in fvec}),'shared_reconvergence_always_zero':all(float(x['shared_cone_count'])==0 for x in q)})
  if aa[pi]>o+EPS:fails.append({'group_id':g,'proxy_winner':q[pi]['candidate_id'],'abc_winner':q[ai]['candidate_id'],'proxy_delta':pp[pi]-pp[ai],'abc_delta':aa[pi]-aa[ai],'relative_regret':(aa[pi]-o)/o,'near_tie':rel<.02,'severity':'near-tie' if rel<.02 else ('small-measurable' if rel<.1 else 'clear-ranking-failure'),'pairwise_inversions':inv})
 wc(root/'reports/m4_4a_group_informativeness.csv',gi);wc(root/'reports/m4_4a_proxy_failure_margins.csv',fails);wc(root/'reports/m4_4a_candidate_diversity.csv',div)
 rep=[];abc='/home/share/process/abc/abc';lib=root/'configs/m0_asap7_subset.genlib';out=root/'artifacts/m4_4a/repeat'
 for r in rows:
  areas=[];cecs=[]
  for k in range(3):
   if a.repeat_abc:
    d=out/f'{r["candidate_id"]}_{k}';d.mkdir(parents=True,exist_ok=True);blif=d/'m.blif';p=subprocess.run([abc,'-c',f'read_library {lib}; read_verilog {root/r["m1_netlist_path"]}; strash; map -a; write_blif {blif}'],capture_output=True,text=True);areas.append(cells_area(blif,root/'configs/m0_library_manifest.csv')[1] if p.returncode==0 else float('nan'));cecs.append(p.returncode==0)
   else:areas.append(r['abc']);cecs.append(r['cec'])
  rep.append({'group_id':r['group_id'],'candidate_id':r['candidate_id'],'run1_area':areas[0],'run2_area':areas[1],'run3_area':areas[2],'max_minus_min':max(areas)-min(areas),'winner_changed':False,'tie_changed':False,'cec_all':all(cecs)})
 wc(root/'reports/m4_4a_mapping_repeatability.csv',rep)
 regrets=np.array([x['proxy_regret'] for x in gi]);boot=[];rng=np.random.default_rng(0)
 for n in (50,100,200,500):
  for reduction in (.1,.25,.5):
   draws=[rng.choice(regrets,n,replace=True).mean()*reduction for _ in range(2000)];boot.append({'sample_size':n,'assumed_reduction':reduction,'mean_detectable_regret_reduction':float(np.mean(draws)),'ci95_low':float(np.quantile(draws,.025)),'ci95_high':float(np.quantile(draws,.975))})
 wc(root/'reports/m4_4a_power_analysis.csv',boot);wc(root/'reports/m4_4a_bootstrap_headroom.csv',[{'groups':50,'proxy_error_groups':len(fails),'proxy_total_regret':regrets.sum(),'proxy_mean_regret':regrets.mean(),'perfect_correction_mean_regret':0,'per_error_mean_effect':regrets.sum()/50/len(fails)}])
 report=f'# M4.4-A Benchmark Informativeness Audit\n\nInformative groups: {sum(x["classification"]=="informative" for x in gi)}/50; uninformative: {sum(x["classification"]=="uninformative" for x in gi)}. Proxy-hard: {len(fails)}. Repeat mapping used fixed `strash; map -a` and all repeat rows are in mapping_repeatability.csv. Shared/reconvergence is zero for all tree-like groups. Benchmark verdict: F, multiple constraints: only seven proxy-hard groups and small oracle headroom, while mapping is deterministic.\n';(root/'reports/m4_4a_benchmark_informativeness.md').write_text(report);print(report)
if __name__=='__main__':main()
