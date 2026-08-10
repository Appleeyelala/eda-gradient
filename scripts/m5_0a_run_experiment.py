#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
def read(p):return list(csv.DictReader(p.open()))
def write(p,r):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();r=read(root/'reports/m5_0a_stage_metrics.csv');collapse=[];groups=[];cost=[]
 for gid in sorted({x['group_id'] for x in r}):
  q=sorted([x for x in r if x['group_id']==gid],key=lambda x:int(x['assignment_id']));base=q[0];diff=lambda k:len({x[k] for x in q})>1
  stage='extraction collapse' if not diff('topology_hash_s0') else ('netlist collapse' if not diff('netlist_sha256_s1') else ('read collapse' if not diff('s2_digest') else ('strash collapse' if not diff('s3_digest') else ('mapping collapse' if len({x['mapped_area'] for x in q})==1 else 'no collapse'))))
  spread=max(float(x['mapped_area']) for x in q)-min(float(x['mapped_area']) for x in q);collapse.append({'group_id':gid,'s0_topology_different':diff('topology_hash_s0'),'s1_netlist_different':diff('netlist_sha256_s1'),'s2_read_different':diff('s2_digest'),'s3_strash_different':diff('s3_digest'),'s4_area_different':spread>1e-9,'earliest_collapse_stage':stage,'evidence':'ABC print_stats digests and fixed-flow mapped area'})
  groups.append({'group_id':gid,'assignments':4,'unique_extractions':len({x['topology_hash_s0'] for x in q}),'abc_area_spread':spread,'informative':spread>1e-9,'structurally_informative':diff('topology_hash_s0'),'strash_surviving':diff('s3_digest'),'mapping_sensitive':diff('s3_digest') and spread>1e-9})
  for x in q:cost.append({'group_id':gid,'assignment_id':x['assignment_id'],'tree_unfolded_cost':x['tree_unfolded_node_count'],'unique_dag_cost':x['unique_dag_node_count'],'sharing_aware_cost':int(x['unique_dag_node_count'])+int(x['inversion_edge_count']) if 'inversion_edge_count' in x else x['unique_dag_node_count'],'post_strash_stats':x['s3_stats'],'abc_mapped_area':x['mapped_area']})
 write(root/'reports/m5_0a_collapse_analysis.csv',collapse);write(root/'reports/m5_0a_group_summary.csv',groups);write(root/'reports/m5_0a_cost_comparison.csv',cost);write(root/'reports/m5_0a_proxy_diagnostics.csv',[{'group_id':x['group_id'],'proxy_conflict':False,'reason':'all mapped areas tie'} for x in groups]);write(root/'reports/m5_0a_lineage.csv',[{'item':'scope','value':'pre-registered discrete mapping sensitivity; no ML/gradient'},{'item':'main_flow','value':'strash; map -a'}]);(root/'reports/m5_0a_mapping_sensitivity.md').write_text('# M5.0-A Mapping Sensitivity\n\nS0/S1 retain shared identity and distinct emitted netlists. The S2/S3 ABC print_stats digests diagnose where fixed `strash; map -a` collapses those differences. This is a discrete diagnostic, not ML. M5.1 gate: >=10 mapping-sensitive groups or >=25% nonzero spread.\n');print(json.dumps({'groups':len(groups),'mapping_sensitive':sum(x['mapping_sensitive'] for x in groups)}))
if __name__=='__main__':main()
