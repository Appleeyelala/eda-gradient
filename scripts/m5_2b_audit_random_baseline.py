#!/usr/bin/env python3
import argparse,csv,random,statistics
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();rows=list(csv.DictReader((root/'reports/m5_2a_group_baselines.csv').open()));out=[];bias=[]
 all_join=list(csv.DictReader((root/'reports/m5_2a_candidate_join.csv').open()))
 optimum_by_assignment=[0,0,0,0]
 for gid in sorted({x['group_id'] for x in rows}):
  xs=sorted([x for x in rows if x['group_id']==gid and x['method']=='random_seed_0'],key=lambda x:int(x['selected_assignment']))
  # Read four frozen label rows directly, never the random selection output.
  join=[x for x in all_join if x['group_id']==gid];areas=[float(x['abc_mapped_area']) for x in sorted(join,key=lambda x:int(x['assignment_id']))];opt=min(areas);expected=sum(areas)/4-opt
  for i,v in enumerate(areas):
   if abs(v-opt)<=1e-12:optimum_by_assignment[i]+=1
  out.append({'group_id':gid,'area_0':areas[0],'area_1':areas[1],'area_2':areas[2],'area_3':areas[3],'exact_uniform_expected_area':sum(areas)/4,'abc_optimum':opt,'exact_uniform_expected_regret':expected,'random_seed_0_regret':float(xs[0]['regret']) if xs else ''})
 for i in range(4):bias.append({'assignment_id':i,'groups':40,'optimum_frequency':optimum_by_assignment[i]/40})
 means=[]
 for seed in range(5):
  z=[float(x['regret']) for x in rows if x['method']==f'random_seed_{seed}'];means.append({'method':f'random_seed_{seed}','mean_regret':statistics.mean(z),'std_regret':statistics.pstdev(z),'median_regret':statistics.median(z),'worst_regret':max(z)})
 expected=[x['exact_uniform_expected_regret'] for x in out];means.append({'method':'exact_uniform_expectation','mean_regret':statistics.mean(expected),'std_regret':statistics.pstdev(expected),'median_regret':statistics.median(expected),'worst_regret':max(expected)})
 for path,data,fields in [(root/'reports/m5_2b_random_baseline_audit.csv',out,None),(root/'reports/m5_2b_assignment_bias.csv',bias,None),(root/'reports/m5_2b_random_summary.csv',means,None)]:
  with path.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=fields or list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
if __name__=='__main__':main()
