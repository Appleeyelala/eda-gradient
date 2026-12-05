#!/usr/bin/env python3
import argparse,csv,hashlib,json,statistics
from pathlib import Path
import numpy as np
def rd(p):
 with Path(p).open() as h:return list(csv.DictReader(h))
def wr(p,z):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(z[0]),lineterminator='\n');w.writeheader();w.writerows(z)
def metric(rows,choice):
 area=[float(x['abc_mapped_area']) for x in rows]; opt=min(area); selected=rows[choice]; reg=float(selected['abc_mapped_area'])-opt; tie=abs(reg)<=1e-12; return float(selected['abc_mapped_area']),reg,tie
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();z=rd(r/'reports/m5_3b_candidate_results.csv'); decisions=[]; methods={'random_expectation':[],'proxy':[],'predictor':[],'soft_corner':[],'gradient':[]}
 for gid in sorted({x['group_id'] for x in z}):
  local=sorted([x for x in z if x['group_id']==gid],key=lambda x:int(x['assignment_id'])); area=[float(x['abc_mapped_area']) for x in local];opt=min(area); optset=[i for i,v in enumerate(area) if abs(v-opt)<=1e-12]; proxy=int(local[0]['proxy_candidate']); predictor=int(local[0]['predictor_candidate']); soft=int(local[0]['soft_corner_candidate']); gradient=int(local[0]['gradient_candidate']); choices={'proxy':proxy,'predictor':predictor,'soft_corner':soft,'gradient':gradient}; row={'group_id':gid,'family':local[0]['family'],'area_min':opt,'area_max':max(area),'area_spread':max(area)-opt,'optimum_assignments':json.dumps(optset)}
  for name,ch in choices.items():
   area_sel,reg,tie=metric(local,ch);row[name+'_candidate']=ch;row[name+'_area']=area_sel;row[name+'_regret']=reg;row[name+'_normalized_regret']=reg/opt if opt else 0;row[name+'_exact_recovery']=local[ch]['candidate_id']==local[optset[0]]['candidate_id'];row[name+'_tie_aware_recovery']=tie
   methods[name].append(reg)
  row['random_expected_area']=statistics.mean(area);row['random_expected_regret']=statistics.mean(area)-opt;methods['random_expectation'].append(row['random_expected_regret']); row['gradient_recovers_predictor']=gradient==predictor;row['gradient_recovers_soft_corner']=gradient==soft;decisions.append(row)
 wr(r/'reports/m5_3b_group_results.csv',decisions)
 summary=[]
 for name,vals in methods.items():
  corrections=sum(float(x['proxy_regret'])>float(x.get(name+'_regret',x['random_expected_regret'])) for x in decisions) if name!='proxy' and name!='random_expectation' else 0
  new_errors=sum(float(x['proxy_regret'])<float(x.get(name+'_regret',x['random_expected_regret'])) for x in decisions) if name!='proxy' and name!='random_expectation' else 0
  summary.append({'method':name,'groups':len(vals),'selected_mean_abc_area':statistics.mean([float(x[name+'_area']) for x in decisions]) if name!='random_expectation' else statistics.mean([float(x['random_expected_area']) for x in decisions]),'mean_regret':statistics.mean(vals),'median_regret':statistics.median(vals),'worst_regret':max(vals),'mean_normalized_regret':statistics.mean([float(x[name+'_normalized_regret']) for x in decisions]) if name!='random_expectation' else statistics.mean([x['random_expected_regret']/(x['area_min'] or 1) for x in decisions]),'tie_aware_recovery':statistics.mean([float(x[name+'_tie_aware_recovery']) for x in decisions]) if name!='random_expectation' else 0,'corrections_vs_proxy':corrections,'new_errors_vs_proxy':new_errors,'net_corrections_vs_proxy':corrections-new_errors})
 proxy={x['group_id']:x['proxy_regret'] for x in decisions}; pair=[];rng=np.random.default_rng(2026052)
 for name in ('predictor','soft_corner','gradient'):
  d=np.asarray([float(x[name+'_regret'])-float(x['proxy_regret']) for x in decisions]); boot=np.asarray([rng.choice(d,len(d),replace=True).mean() for _ in range(5000)]);pair.append({'comparison':name+'_minus_proxy','mean_difference':float(d.mean()),'median_difference':float(np.median(d)),'ci95_low':float(np.quantile(boot,.025)),'ci95_high':float(np.quantile(boot,.975)),'wins':int((d<0).sum()),'ties':int((d==0).sum()),'losses':int((d>0).sum()),'bootstrap_resamples':5000,'bootstrap_seed':2026052})
 d=np.asarray([float(x['gradient_regret'])-float(x['predictor_regret']) for x in decisions]);boot=np.asarray([rng.choice(d,len(d),replace=True).mean() for _ in range(5000)]);pair.append({'comparison':'gradient_minus_predictor','mean_difference':float(d.mean()),'median_difference':float(np.median(d)),'ci95_low':float(np.quantile(boot,.025)),'ci95_high':float(np.quantile(boot,.975)),'wins':int((d<0).sum()),'ties':int((d==0).sum()),'losses':int((d>0).sum()),'bootstrap_resamples':5000,'bootstrap_seed':2026052});wr(r/'reports/m5_3b_method_summary.csv',summary);wr(r/'reports/m5_3b_pairwise_method_comparison.csv',pair)
 families=[]
 for fam in sorted({x['family'] for x in decisions}):
  q=[x for x in decisions if x['family']==fam];families.append({'family':fam,'groups':len(q),'area_spread_groups':sum(x['area_spread']>1e-12 for x in q),'proxy_mean_regret':statistics.mean(x['proxy_regret'] for x in q),'predictor_mean_regret':statistics.mean(x['predictor_regret'] for x in q),'gradient_mean_regret':statistics.mean(x['gradient_regret'] for x in q),'corrections':sum(x['proxy_regret']>x['predictor_regret'] for x in q),'new_errors':sum(x['proxy_regret']<x['predictor_regret'] for x in q),'net_corrections':sum(x['proxy_regret']>x['predictor_regret'] for x in q)-sum(x['proxy_regret']<x['predictor_regret'] for x in q)})
 wr(r/'reports/m5_3b_family_summary.csv',families);wr(r/'reports/m5_3b_bootstrap.csv',pair);wr(r/'reports/m5_3b_lineage.csv',[{'item':'evaluation_config_hash','value':hashlib.sha256((r/'configs/m5_3b_independent_evaluation.json').read_bytes()).hexdigest()},{'item':'mapping','value':'one-shot explicit unlock; no prediction mutation'},{'item':'scope','value':'independent confirmation; fresh benchmark consumed'}]);(r/'reports/m5_3b_independent_confirmation.md').write_text('# M5.3-B One-shot ABC Mapping and Independent Confirmation\n\nThe frozen M5.3-A model and choices were joined to one-shot ABC mapping results using stable candidate keys. No retraining, prediction mutation, or candidate filtering was performed after unlock. Results are independent confirmation evidence for this consumed fresh benchmark.\n')
 print(json.dumps({'groups':len(decisions),'gradient_predictor_recovery':sum(x['gradient_recovers_predictor'] for x in decisions)}))
if __name__=='__main__':main()
