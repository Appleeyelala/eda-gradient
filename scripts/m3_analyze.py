#!/usr/bin/env python3
import argparse,csv,json,statistics,random
from pathlib import Path
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--config',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();groups=json.load((root/'artifacts/m3/groups.json').open());hard=json.load((root/'artifacts/m3/hardening/results.json').open());by={}
 for x in hard:by.setdefault(x['group_id'],[]).append(x)
 rows=[]
 for g in groups:
  cs=g['candidates'];oracle=min(cs,key=lambda x:(x['m0_area'],x['topology_id']));greedy=min(cs,key=lambda x:(x['m1_soft_area'],x['topology_id']));node=min(cs,key=lambda x:(int(x['aig_nodes']),x['topology_id']));selected=by[g['group_id']];rng=random.Random(0);random_area=statistics.mean(rng.choice(cs)['abc_fixed_area'] for _ in range(5))
  for x in selected:
   x['oracle_topology']=oracle['topology_id'];x['m1_greedy_topology']=greedy['topology_id'];x['node_count_topology']=node['topology_id'];x['oracle_area']=oracle['abc_fixed_area'];x['random_area']=random_area;x['area_gap']=x['abc_fixed_area']-oracle['abc_fixed_area'];x['m3_oracle_recovered']=x['selected_topology']==oracle['topology_id'];x['m1_soft_recovered']=x['selected_topology']==greedy['topology_id'];x['node_count_recovered']=node['topology_id']==oracle['topology_id'];rows.append(x)
 recovery=sum(x['m3_oracle_recovered'] for x in rows)/len(rows);greedy_rate=sum(x['m1_soft_recovered'] for x in rows)/len(rows);node_rate=sum(x['node_count_recovered'] for x in rows)/len(rows);rel=[x['area_gap']/x['oracle_area'] if x['oracle_area'] else 0 for x in rows]
 summary={'groups':len(groups),'candidates':sum(len(x['candidates']) for x in groups),'seeds':len({x['seed'] for x in rows}),'runs':len(rows),'m3_oracle_recovery_rate':recovery,'m1_soft_greedy_recovery_rate':greedy_rate,'node_count_recovery_rate':node_rate,'average_selected_abc_area':statistics.mean(x['abc_fixed_area'] for x in rows),'random_average_area':statistics.mean(x['random_area'] for x in rows),'average_relative_area_gap':statistics.mean(rel),'median_relative_area_gap':statistics.median(rel),'worst_relative_area_gap':max(rel),'cec_rate':sum(x['cec'] for x in rows)/len(rows),'all_seed_choices_stable':all(len({x['selected_topology'] for x in by[g['group_id']]})==1 for g in groups)}
 (root/'artifacts/m3/analysis.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');reports=root/'reports';reports.mkdir(exist_ok=True);(reports/'m3_results.md').write_text('# M3 Results\n\n'+'\n'.join(f'- {k}: {v}' for k,v in summary.items())+'\n');(reports/'m3_summary.md').write_text('# M3 Summary\n\nM3 uses topology-level logits over complete M2 candidates and precomputed M1 soft mapped area. It is a bridge experiment, not e-graph or SmoothE optimization.\n\n'+'\n'.join(f'- {k}: {v}' for k,v in summary.items())+'\n\nM3 does not establish superiority over discrete enumeration, e-node selection, local factorization, shared-DAG optimization, or topology-changing synthesis.\n')
 with (root/'artifacts/m3/results.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
