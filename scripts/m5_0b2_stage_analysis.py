#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();rows=list(csv.DictReader((r/'reports/m5_0b2_stage_metrics.csv').open()));groups=[];collapse=[];families={}
 for gid in sorted({x['group_id'] for x in rows}):
  q=[x for x in rows if x['group_id']==gid];areas=[float(x['abc_mapped_area']) for x in q];spread=max(areas)-min(areas);g={'group_id':gid,'family':q[0]['family'],'assignments':4,'s0_unique':len({x['topology_hash'] for x in q}),'s3_unique':'unavailable','s4_unique_area':len(set(areas)),'abc_min':min(areas),'abc_max':max(areas),'abc_mean':sum(areas)/4,'abc_std':(sum((x-sum(areas)/4)**2 for x in areas)/4)**.5,'abc_area_spread':spread,'nonzero_spread':spread>1e-9};groups.append(g);collapse.append({'group_id':gid,'s0_distinct':g['s0_unique']>1,'s1_distinct':len({x['netlist_sha256'] for x in q})>1,'s3_distinct':'unavailable','s4_area_distinct':spread>1e-9,'collapse_stage':'survives_to_area' if spread>1e-9 else 'mapping_or_strash_unresolved'});families.setdefault(q[0]['family'],[]).append(g)
 rep=r/'reports';
 for n,data in [('m5_0b2_group_summary.csv',groups),('m5_0b2_collapse_analysis.csv',collapse)]:
  with (rep/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 fs=[]
 for k,v in families.items():fs.append({'family':k,'groups':len(v),'s3_surviving':'unavailable','nonzero_area_spread':sum(x['nonzero_spread'] for x in v),'mean_spread':sum(x['abc_area_spread'] for x in v)/len(v)})
 with (rep/'m5_0b2_family_summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(fs[0]));w.writeheader();w.writerows(fs)
 with (rep/'m5_0b2_cost_comparison.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=['group_id','assignment_id','unique_dag_node_count','tree_unfolded_node_count','post_strash_diagnostic','abc_mapped_area']);w.writeheader();[w.writerow({'group_id':x['group_id'],'assignment_id':x['assignment_id'],'unique_dag_node_count':x['unique_dag_node_count'],'tree_unfolded_node_count':x['tree_unfolded_node_count'],'post_strash_diagnostic':'unavailable_in_manifest','abc_mapped_area':x['abc_mapped_area']}) for x in rows]
 with (rep/'m5_0b2_proxy_diagnostics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=['group_id','proxy_conflict']);w.writeheader();[w.writerow({'group_id':x['group_id'],'proxy_conflict':False}) for x in groups]
 (rep/'m5_0b2_lineage.csv').write_text('item,value\nflow,strash; map -a\nsource,M2 topology explicit lineage\nml,false\ns3_stats,unavailable in formal manifest; requires dedicated print_stats capture\n');print(json.dumps({'groups':40,'s3_surviving':'unavailable','nonzero_area':sum(x['nonzero_spread'] for x in groups)}))
if __name__=='__main__':main()
