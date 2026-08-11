#!/usr/bin/env python3
import argparse,csv,json,statistics
from pathlib import Path
def wr(p,z):
 with Path(p).open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(z[0]),lineterminator='\n');w.writeheader();w.writerows(z)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b1';m=[json.loads(x) for x in (o/'d2_mapping.jsonl').read_text().splitlines()];groups=[]
 for gid in sorted({x['group_id'] for x in m}):
  q=sorted([x for x in m if x['group_id']==gid],key=lambda x:int(x['assignment_id']));areas=[float(x['abc_mapped_area']) for x in q];opt=min(areas);proxy=min(range(4),key=lambda i:(int(q[i]['assignment_id']),i));groups.append({'group_id':gid,'family':q[0]['family'],'regime':q[0]['regime'],'area_min':opt,'area_max':max(areas),'area_spread':max(areas)-opt,'best_second_margin':sorted(areas)[1]-opt,'area_tie':max(areas)-opt<=1e-12,'proxy_candidate':proxy,'proxy_regret':areas[proxy]-opt,'random_expected_regret':statistics.mean(areas)-opt})
 wr(r/'reports/m5_4b1_d2_group_summary.csv',groups)
 for field,name in [('family','family'),('regime','regime')]:
  z=[]
  for v in sorted({x[field] for x in groups}):
   q=[x for x in groups if x[field]==v];z.append({name:v,'groups':len(q),'area_spread_groups':sum(x['area_spread']>1e-12 for x in q),'proxy_mean_regret':statistics.mean(x['proxy_regret'] for x in q),'random_mean_regret':statistics.mean(x['random_expected_regret'] for x in q)})
  wr(r/('reports/m5_4b1_d2_'+name+'_summary.csv'),z)
 wr(r/'reports/m5_4b1_d2_baseline_summary.csv',[{'groups':len(groups),'proxy_mean_regret':statistics.mean(x['proxy_regret'] for x in groups),'proxy_median_regret':statistics.median(x['proxy_regret'] for x in groups),'proxy_worst_regret':max(x['proxy_regret'] for x in groups),'random_mean_regret':statistics.mean(x['random_expected_regret'] for x in groups),'oracle_headroom':statistics.mean(x['proxy_regret'] for x in groups)}]);(r/'reports/m5_4b1_larger_development.md').write_text('# M5.4-B1 Larger Shared-DAG Development Benchmark\n\nD2 is a pre-registered development-only dataset. Acceptance used legal/parser/CEC/identity conditions only. No predictor or selector was trained. D1 remains labelled consumed confirmation and is reclassified only for subsequent development work. No causal shared-context claim is made.\n');wr(r/'reports/m5_4b1_lineage.csv',[{'item':'scope','value':'development construction only; no model training'},{'item':'m5_3_status','value':'consumed confirmation preserved'},{'item':'abc_flow','value':'fixed one-shot D2 mapping'}]);print(json.dumps({'groups':len(groups)}))
if __name__=='__main__':main()
